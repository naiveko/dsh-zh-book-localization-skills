#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild a translated EPUB from the source EPUB + manifest + translated txt files.

The original EPUB is used as the template: every non-spine resource (CSS, images,
fonts, nav, NCX) is copied unchanged. For each spine document with a txt file,
each leaf text block is replaced by the matching translated block in order.
Inline images inside a block are kept in front of the translated text.

Usage:
    python build_epub.py --source BOOK.epub --manifest epub_work/manifest.json \
        --translated epub_work/translated --out epub_work/build/中文书名.epub \
        [--lang zh-CN] [--title "中文书名"] [--toc-map toc_map.tsv]

--toc-map: TSV with two columns (source label <TAB> translated label).
It localizes EPUB3 nav.xhtml links and EPUB2 toc.ncx navLabels, which live
outside the spine and therefore are not rebuilt from translated txt files.
"""
import argparse
import copy
import html
import json
import os
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _epub_common import (  # noqa: E402
    XHTML_NS, XML_NS, iter_inline_events, leaf_blocks, local, normalize_text,
    normalized_body, parse_xhtml, parse_translated_text, serialize_xhtml,
    zip_member_name, strip_inline_markup,
)

DC_NS = "http://purl.org/dc/elements/1.1/"
OPF_NS = "http://www.idpf.org/2007/opf"
# Inline wrappers kept when they carry the whole text of a leaf block
# (e.g. <h2><b class="overpass-bold">Title</b></h2>, <p><a href="...">Click here</a></p>).
WRAPPER_TAGS = ("a", "b", "strong", "i", "em", "span")


def _is_empty_id_anchor(node):
    return (local(node.tag) == "a" and bool(node.attrib.get("id"))
            and not node.attrib.get("href")
            and not normalize_text("".join(node.itertext())))


def _wrapper_chain(el):
    """Return [outer, ..., inner] wrappers if a single inline chain covers all text."""
    chain = []
    cur = el
    while True:
        kids = [ch for ch in list(cur)
                if isinstance(ch.tag, str) and not _is_empty_id_anchor(ch)]
        # Only whitespace or empty-anchor tails may sit outside the single wrapper.
        if len(kids) != 1 or local(kids[0].tag) not in WRAPPER_TAGS:
            break
        w = kids[0]
        cur_text = normalize_text("".join(cur.itertext()))
        w_text = normalize_text("".join(w.itertext()))
        if cur_text != w_text or not w_text:
            break
        chain.append(w)
        cur = w
        if len(chain) >= 6:
            break
    return chain


def _append_inline_content(parent, text):
    """Parse ⟦a:...⟧ / ⟦span:...⟧ / ⟦b⟧ markup into XML children."""
    stack = [parent]
    for kind, tag, attrs in iter_inline_events(text):
        if kind == "text":
            cur = stack[-1]
            if len(cur):
                cur[-1].tail = (cur[-1].tail or "") + tag
            else:
                cur.text = (cur.text or "") + tag
        elif kind == "open":
            node = ET.SubElement(stack[-1], "{%s}%s" % (XHTML_NS, tag))
            for k, v in (attrs or {}).items():
                node.set(k, v)
            stack.append(node)
        else:
            if len(stack) <= 1:
                raise ValueError("多余的闭合行内标记: ⟦/%s⟧" % tag)
            node = stack.pop()
            if local(node.tag) != tag:
                raise ValueError("行内标记不匹配: 期望 ⟦/%s⟧，实际 ⟦/%s⟧" % (local(node.tag), tag))
    if len(stack) != 1:
        raise ValueError("行内标记未闭合: ⟦%s⟧" % local(stack[-1].tag))


def apply_block_text(el, text):
    imgs = [copy.deepcopy(im) for im in el.iter() if local(im.tag) in ("img", "svg")]
    anchors = []
    for node in el.iter():
        if node is el:
            continue
        if _is_empty_id_anchor(node):
            cp = copy.deepcopy(node)
            cp.tail = None
            anchors.append(cp)
    wrapper_chain = [] if imgs else [copy.deepcopy(w) for w in _wrapper_chain(el)]
    for ch in list(el):
        el.remove(ch)
    el.text = None
    for a in anchors:
        a.tail = None
        el.append(a)
    if imgs:
        for im in imgs:
            im.tail = None
            el.append(im)
        imgs[-1].tail = strip_inline_markup(text) if "⟦" in text else text
        return
    if wrapper_chain:
        # Rebuild wrapper chain without its old text/children, then put translated content innermost.
        for w in wrapper_chain:
            for ch in list(w):
                w.remove(ch)
            w.text = None
            w.tail = None
        for outer, inner in zip(wrapper_chain, wrapper_chain[1:]):
            outer.append(inner)
        _append_inline_content(wrapper_chain[-1], text)
        el.append(wrapper_chain[0])
    else:
        _append_inline_content(el, text)

def patch_head_title(root, new_title):
    """Localize <head><title> without touching visible body blocks."""
    if not new_title:
        return
    for el in root.iter():
        if local(el.tag) == "title":
            el.text = new_title
            return


def patch_opf(raw, title=None, lang=None):
    root = parse_xhtml(raw)
    if title:
        node = root.find(".//{%s}title" % DC_NS)
        if node is None:
            node = root.find(".//{*}title")
        if node is not None:
            node.text = title
    if lang:
        node = root.find(".//{%s}language" % DC_NS)
        if node is None:
            node = root.find(".//{*}language")
        if node is not None:
            node.text = lang
        root.set("{%s}lang" % XML_NS, lang)
    # Serialize the OPF with its own default namespace (keep <package>, not <ns0:package>).
    ET.register_namespace("", OPF_NS)
    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    ET.register_namespace("", XHTML_NS)
    return data


def load_toc_map(path):
    mapping = {}
    with open(path, encoding="utf-8-sig") as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2 or not parts[0].strip() or not parts[1].strip():
                raise ValueError("toc_map line %d: 需要两列（原文<TAB>译文）" % ln)
            key = parts[0].strip().replace("\u2019", "'")
            mapping[key] = parts[1].strip()
    return mapping


def _lookup_label(raw_label, toc_map):
    key = re.sub(r"\s+", " ", raw_label.replace("\u00a0", " ").replace("\u2019", "'")).strip()
    return toc_map.get(key)


def patch_nav(raw, toc_map, title=None, lang=None):
    """Localize link labels inside an EPUB3 nav.xhtml."""
    from _epub_common import normalize_text
    root = parse_xhtml(raw)
    for a in root.iter():
        if local(a.tag) != "a":
            continue
        label = normalize_text("".join(a.itertext()))
        zh = _lookup_label(label, toc_map)
        if zh:
            for ch in list(a):
                a.remove(ch)
            a.text = zh
    if title:
        for el in root.iter():
            if local(el.tag) == "title":
                el.text = title
                break
    if lang:
        root.set("lang", lang)
        root.set("{%s}lang" % XML_NS, lang)
    return serialize_xhtml(root)


def patch_ncx(raw, toc_map, title=None, lang=None):
    """Localize <text> labels in an EPUB2 toc.ncx (regex-based, namespace-safe)."""
    text = raw.decode("utf-8-sig", errors="replace")

    def repl(m):
        raw_label = html.unescape(m.group(1))
        zh = _lookup_label(raw_label, toc_map)
        if not zh:
            return m.group(0)
        return "<text>%s</text>" % html.escape(zh, quote=False)

    text = re.sub(r"<text>(.*?)</text>", repl, text, flags=re.S)
    if title:
        text = re.sub(r"(<docTitle>\s*<text>).*?(</text>)",
                      lambda m: m.group(1) + html.escape(title, quote=False) + m.group(2),
                      text, count=1, flags=re.S)
    if lang:
        text = re.sub(r'(<ncx\b[^>]*?)\bxml:lang="[^"]*"',
                      lambda m: m.group(1) + 'xml:lang="%s"' % lang, text, count=1)
    return text.encode("utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--translated", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lang", default=None, help="e.g. zh-CN: set html lang and dc:language")
    ap.add_argument("--title", default=None, help="replace dc:title in OPF")
    ap.add_argument("--toc-map", default=None,
                    help="TSV: 原文目录标签<TAB>译文目录标签；本地化 nav.xhtml 与 toc.ncx")
    args = ap.parse_args()

    with open(args.manifest, encoding="utf-8") as f:
        manifest = json.load(f)
    toc_map = load_toc_map(args.toc_map) if args.toc_map else {}

    problems = []
    rebuilt = {}   # member name -> bytes
    stats = {"docs": 0, "blocks": 0}

    with zipfile.ZipFile(args.source) as z:
        all_names = set(z.namelist())
        for doc in manifest["docs"]:
            if not doc.get("txt"):
                if toc_map or args.lang:
                    member = zip_member_name(z, doc["href"])
                    if member is not None:
                        root = parse_xhtml(z.read(member))
                        if toc_map:
                            for el in root.iter():
                                if local(el.tag) == "title":
                                    raw_label = normalize_text("".join(el.itertext()))
                                    zh = _lookup_label(raw_label, toc_map)
                                    if zh:
                                        el.text = zh
                                    break
                        if args.lang:
                            root.set("lang", args.lang)
                            root.set("{%s}lang" % XML_NS, args.lang)
                        rebuilt[member] = serialize_xhtml(root)
                continue
            txt_path = os.path.join(args.translated, doc["txt"])
            if not os.path.exists(txt_path):
                problems.append("%s: 缺少译文文件 %s" % (doc["href"], doc["txt"]))
                continue
            raw_txt = open(txt_path, encoding="utf-8").read()
            blocks, _hints, errs = parse_translated_text(raw_txt)
            for ln, msg in errs[:5]:
                problems.append("%s:%d %s" % (doc["txt"], ln, msg))
            got_markers = [m for m, _ in blocks]
            if got_markers != doc["blocks"]:
                exp = doc["blocks"]
                first = next((i for i, (a, b) in enumerate(zip(got_markers, exp)) if a != b), None)
                if first is None:
                    first = min(len(got_markers), len(exp))
                detail = "译文 %d 块 / 原文 %d 块，首个差异位置 #%d" % (len(got_markers), len(exp), first + 1)
                if first < len(got_markers) and first < len(exp):
                    detail += "（译文 [[%s]]，原文 [[%s]]）" % (got_markers[first], exp[first])
                problems.append("%s: 标记序列不匹配：%s" % (doc["txt"], detail))
                continue
            member = zip_member_name(z, doc["href"])
            if member is None:
                problems.append("%s: 原 EPUB 中找不到该文档" % doc["href"])
                continue
            root = parse_xhtml(z.read(member))
            els = leaf_blocks(normalized_body(root))
            if len(els) != len(blocks):
                problems.append("%s: 原文档块数 %d 与译文块数 %d 不一致" % (doc["txt"], len(els), len(blocks)))
                continue
            for el, (_marker, text) in zip(els, blocks):
                apply_block_text(el, text)
            title_parts = [text for marker, text in blocks if marker == "TITLE"]
            if not title_parts and blocks:
                first_marker, first_text = blocks[0]
                if first_marker in ("HEADING", "P1", "P"):
                    title_parts = [first_text]
            patch_head_title(root, " ".join(p.strip() for p in title_parts if p.strip()))
            if args.lang:
                root.set("lang", args.lang)
                root.set("{%s}lang" % XML_NS, args.lang)
            rebuilt[member] = serialize_xhtml(root)
            stats["docs"] += 1
            stats["blocks"] += len(blocks)

        if problems:
            print("BUILD FAILED: %d problem(s)" % len(problems))
            for p in problems[:40]:
                print("  -", p)
            if len(problems) > 40:
                print("  ... %d more" % (len(problems) - 40))
            return 1

        opf_path = manifest.get("opf")
        opf_member = zip_member_name(z, opf_path) if opf_path else None
        if (args.title or args.lang) and opf_member:
            rebuilt[opf_member] = patch_opf(z.read(opf_member), args.title, args.lang)

        # Locate EPUB3 nav / EPUB2 NCX (usually outside the spine) via the OPF.
        if args.toc_map and opf_member:
            opf_path = manifest.get("opf") or ""
            base = posixpath.dirname(opf_path)
            opf_root = parse_xhtml(z.read(opf_member))
            items = {it.attrib.get("id"): it.attrib for it in opf_root.iter() if local(it.tag) == "item"}
            nav_href = ncx_href = None
            for it in items.values():
                if "nav" in (it.get("properties") or "").split() and nav_href is None:
                    nav_href = posixpath.normpath(posixpath.join(base, it.get("href", ""))).lstrip("/")
            toc_id = None
            for el in opf_root.iter():
                if local(el.tag) == "spine":
                    toc_id = el.attrib.get("toc")
            if toc_id and toc_id in items:
                ncx_href = posixpath.normpath(posixpath.join(base, items[toc_id].get("href", ""))).lstrip("/")
            if ncx_href is None:
                for it in items.values():
                    if (it.get("media-type") or "").lower() == "application/x-dtbncx+xml":
                        ncx_href = posixpath.normpath(posixpath.join(base, it.get("href", ""))).lstrip("/")
                        break
            for member, kind in ((zip_member_name(z, nav_href) if nav_href else None, "nav"),
                                 (zip_member_name(z, ncx_href) if ncx_href else None, "ncx")):
                if not member:
                    continue
                raw = z.read(member)
                if kind == "nav":
                    rebuilt[member] = patch_nav(raw, toc_map, args.title, args.lang)
                else:
                    rebuilt[member] = patch_ncx(raw, toc_map, args.title, args.lang)
                stats["toc_" + kind] = member

        out_dir = os.path.dirname(os.path.abspath(args.out))
        os.makedirs(out_dir, exist_ok=True)
        tmp_out = args.out + ".tmp"
        with zipfile.ZipFile(tmp_out, "w") as zout:
            # mimetype must be first and stored uncompressed
            info = zipfile.ZipInfo("mimetype")
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            zout.writestr(info, b"application/epub+zip")
            for item in z.infolist():
                if item.filename == "mimetype":
                    continue
                data = rebuilt.get(item.filename)
                if data is None:
                    data = z.read(item.filename)
                zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = item.external_attr
                zout.writestr(zi, data)
        os.replace(tmp_out, args.out)

    print("rebuilt docs:", stats["docs"], "blocks:", stats["blocks"])
    if stats.get("toc_nav"):
        print("localized nav:", stats["toc_nav"])
    if stats.get("toc_ncx"):
        print("localized ncx:", stats["toc_ncx"])
    print("output:", os.path.abspath(args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())