#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Structural QA for a rebuilt run-books EPUB.

Usage:
    python qa_epub.py --epub epub_work/build/中文书名.epub \
        --manifest epub_work/manifest.json --translated epub_work/translated \
        [--source BOOK.epub]

Checks: zip/mimetype, XML parseability, marker sequence match, rebuilt block text
match, new broken local references, translation progress.
Exit code 0 = QA pass (warnings may remain).
"""
import argparse
import json
import os
import posixpath
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _epub_common import (  # noqa: E402
    body_of, element_text, leaf_blocks, normalize_text, normalized_body,
    parse_translated_text, parse_xhtml, strip_inline_markup, zip_member_name,
)

XML_EXT = (".xhtml", ".html", ".htm", ".xml", ".opf", ".ncx")
SCHEME_RE = __import__("re").compile(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:")


def strip_project_colophon(root):
    """Ignore the post-build project colophon block on the copyright page.

    add_colophon_badge.py inserts `.project-colophon` after build/translation;
    it is not part of manifest/source blocks, so remove it before block
    comparison. Works for both div.project-colophon and an inline
    span.project-colophon appended inside the last copyright <p>.
    """
    body = body_of(root)
    for parent in list(body.iter()):
        for child in list(parent):
            cls = (child.get("class") or "").split()
            if "project-colophon" in cls:
                parent.remove(child)
    return root


def is_xhtml_name(name):
    return name.lower().endswith((".xhtml", ".html", ".htm"))


def check_local_refs(z, label, errors, warnings):
    names = set(n.lower() for n in z.namelist())
    missing = []
    for name in z.namelist():
        if not is_xhtml_name(name):
            continue
        try:
            root = parse_xhtml(z.read(name))
        except Exception:
            continue
        docdir = posixpath.dirname(name)
        for el in root.iter():
            for attr in ("src", "href", "poster"):
                val = el.attrib.get(attr)
                if not val:
                    continue
                val = val.strip()
                if not val or val.startswith("#"):
                    continue
                if val.startswith("//") or SCHEME_RE.match(val):
                    continue
                target = val.split("#", 1)[0].split("?", 1)[0]
                if not target:
                    continue
                from urllib.parse import unquote
                target = unquote(target)
                full = posixpath.normpath(posixpath.join(docdir, target)).lstrip("/")
                if full.lower() not in names:
                    missing.append((name, val))
    return missing


def check_internal_links(z):
    """Return list of broken #fragment links inside XHTML docs."""
    ids = {}
    docs = {}
    for name in z.namelist():
        if not is_xhtml_name(name):
            continue
        root = parse_xhtml(z.read(name))
        docs[name] = root
        ids[name] = set(el.attrib.get("id") for el in root.iter() if el.attrib.get("id"))
    from urllib.parse import unquote
    broken = []
    for name, root in docs.items():
        docdir = posixpath.dirname(name)
        for el in root.iter():
            for attr in ("href", "src"):
                val = (el.attrib.get(attr) or "").strip()
                if not val or SCHEME_RE.match(val) or val.startswith("//") or "#" not in val:
                    continue
                target, frag = val.split("#", 1)
                if not frag:
                    continue
                if target:
                    target = unquote(target.split("?", 1)[0])
                    full = posixpath.normpath(posixpath.join(docdir, target)).lstrip("/")
                else:
                    full = name
                if full not in ids:
                    broken.append((name, val, "目标文档不存在"))
                elif unquote(frag) not in ids[full]:
                    broken.append((name, val, "目标锚点不存在"))
    return broken


def count_page_anchors(z):
    out = {}
    for name in z.namelist():
        if not is_xhtml_name(name):
            continue
        root = parse_xhtml(z.read(name))
        cnt = 0
        for el in root.iter():
            i = el.attrib.get("id") or ""
            if i.startswith("page_"):
                cnt += 1
        if cnt:
            out[name] = cnt
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epub", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--translated", required=True)
    ap.add_argument("--source", default=None)
    args = ap.parse_args()

    with open(args.manifest, encoding="utf-8") as f:
        manifest = json.load(f)
    source_path = args.source or manifest.get("source_epub")

    errors = []
    warnings = []

    # 1. zip / mimetype
    try:
        z = zipfile.ZipFile(args.epub)
    except Exception as e:
        print("QA FAIL: cannot open epub:", e)
        return 1
    if z.testzip() is not None:
        errors.append("zip CRC 校验失败: %s" % z.testzip())
    infos = z.infolist()
    if not infos or infos[0].filename != "mimetype":
        errors.append("mimetype 不是压缩包第一个条目")
    elif infos[0].compress_type != zipfile.ZIP_STORED:
        errors.append("mimetype 未使用 STORED 存储")
    elif z.read("mimetype") != b"application/epub+zip":
        errors.append("mimetype 内容不正确")
    names = z.namelist()

    # 2. XML parseability
    parse_fail = 0
    for n in names:
        if n.lower().endswith(XML_EXT):
            try:
                parse_xhtml(z.read(n))
            except Exception as e:
                parse_fail += 1
                errors.append("XML 解析失败 %s: %s" % (n, e))

    # 3/4/5. marker sequence + rebuilt text match + progress
    src_z = None
    if source_path and os.path.exists(source_path):
        try:
            src_z = zipfile.ZipFile(source_path)
        except Exception:
            warnings.append("无法打开原书进行进度统计: %s" % source_path)
    else:
        warnings.append("找不到原书路径，跳过翻译进度统计: %s" % source_path)

    total_blocks = 0
    translated_blocks = 0
    pending_docs = []
    for doc in manifest["docs"]:
        if not doc.get("txt"):
            continue
        txt_name = doc["txt"]
        txt_path = os.path.join(args.translated, txt_name)
        if not os.path.exists(txt_path):
            errors.append("%s: 缺少译文文件" % txt_name)
            continue
        blocks, _hints, perrs = parse_translated_text(open(txt_path, encoding="utf-8").read())
        for ln, msg in perrs[:3]:
            errors.append("%s:%d %s" % (txt_name, ln, msg))
        got = [m for m, _ in blocks]
        if got != doc["blocks"]:
            first = next((i for i, (a, b) in enumerate(zip(got, doc["blocks"])) if a != b), None)
            if first is None:
                first = min(len(got), len(doc["blocks"]))
            errors.append("%s: 标记序列与 manifest 不一致（译文 %d 块，应有 %d 块，首个差异 #%d）"
                          % (txt_name, len(got), len(doc["blocks"]), first + 1))
            continue
        member = zip_member_name(z, doc["href"])
        if member is None:
            errors.append("%s: 成品 EPUB 中缺少该文档" % doc["href"])
            continue
        root = strip_project_colophon(parse_xhtml(z.read(member)))
        els = leaf_blocks(normalized_body(root))
        if len(els) != len(blocks):
            errors.append("%s: 成品文档块数 %d 与译文块数 %d 不一致" % (txt_name, len(els), len(blocks)))
            continue
        mismatch = 0
        for el, (_m, text) in zip(els, blocks):
            if element_text(el) != normalize_text(strip_inline_markup(text)):
                mismatch += 1
        if mismatch:
            errors.append("%s: 成品文本与译文不一致的块: %d" % (txt_name, mismatch))
        if src_z is not None:
            src_member = zip_member_name(src_z, doc["href"])
            if src_member is not None:
                src_els = leaf_blocks(normalized_body(parse_xhtml(src_z.read(src_member))))
                if len(src_els) == len(blocks):
                    changed = 0
                    for sel, (_m, text) in zip(src_els, blocks):
                        total_blocks += 1
                        if element_text(sel) != normalize_text(text):
                            changed += 1
                    translated_blocks += changed
                    if changed < len(blocks):
                        pending_docs.append((changed, len(blocks), txt_name))
                else:
                    total_blocks += len(blocks)
                    translated_blocks += len(blocks)
            else:
                total_blocks += len(blocks)
                translated_blocks += len(blocks)
        else:
            total_blocks += len(blocks)

    # 6. local refs (new ones only are errors)
    out_missing = check_local_refs(z, "out", errors, warnings)
    if src_z is not None:
        src_missing = check_local_refs(src_z, "src", errors, warnings)
        src_set = set(src_missing)
        new_missing = [m for m in out_missing if m not in src_set]
        if new_missing:
            errors.append("新增缺失本地引用: %d（示例 %s）" % (len(new_missing), new_missing[:3]))
        if src_missing:
            warnings.append("原书既有缺失本地引用: %d" % len(src_missing))
    elif out_missing:
        warnings.append("缺失本地引用: %d（示例 %s）" % (len(out_missing), out_missing[:3]))

    # 7. internal fragment links and page anchors
    broken = check_internal_links(z)
    new_broken = broken
    if src_z is not None:
        src_broken = set(check_internal_links(src_z))
        new_broken = [b for b in broken if b not in src_broken]
        if src_broken:
            warnings.append("原书既有失效内部链接: %d" % len(src_broken))
    if new_broken:
        errors.append("新增失效内部链接/锚点: %d（示例 %s）" % (len(new_broken), new_broken[:5]))
    else:
        print("internal fragment links: OK (%d docs checked)" % sum(1 for n in names if is_xhtml_name(n)))
    if src_z is not None:
        out_anchors = count_page_anchors(z)
        src_anchors = count_page_anchors(src_z)
        if out_anchors != src_anchors:
            errors.append("原书页码锚点数量/文档分布不一致（源 %s / 成品 %s）" % (
                sum(src_anchors.values()), sum(out_anchors.values())))
        else:
            print("page anchors preserved:", sum(out_anchors.values()))

    # report
    print("epub:", os.path.abspath(args.epub))
    print("xml parse failures:", parse_fail)
    if total_blocks:
        pct = 100.0 * translated_blocks / total_blocks
        print("translation progress: %d / %d blocks (%.1f%% changed from source)" %
              (translated_blocks, total_blocks, pct))
        pending_docs.sort(reverse=True)
        if pending_docs:
            print("docs not fully translated (changed/total):", len(pending_docs))
            for c, t, nm in pending_docs[:8]:
                print("  - %s: %d/%d" % (nm, c, t))
    print("warnings:", len(warnings))
    for w in warnings[:20]:
        print("  WARN", w)
    print("errors:", len(errors))
    for e in errors[:40]:
        print("  ERROR", e)
    print("QA " + ("PASS" if not errors else "FAIL"))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())