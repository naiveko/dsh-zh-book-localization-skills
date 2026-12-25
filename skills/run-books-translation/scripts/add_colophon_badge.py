# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Append the project colophon/licence block to an EPUB copyright page.

The block is intentionally small (Noto Sans SC 400, 0.85em, relative units only)
and contains exactly four visual lines:
  License
  译文授权见随书许可声明。
  翻译：Deepseek V4.1 Flash-1214
  [powered_by-dsh.png badge]

It is idempotent: if a `.project-colophon` block already exists, the EPUB is left
untouched. It preserves all existing IDs/links/block positions by appending at
the end of the copyright container (or, for `--inline-para-contains`, as a
block-level inline span inside the last copyright paragraph when the copyright
document shares a spine file with TOC/body content). It also adds the PNG to the
OPF manifest and, if needed, extends the four embedded Noto TTFs with missing
glyphs from `--master-epub` so the new fixed text never falls back to a system
font.

Typical use (auto-detect copyright page, append to body end):
  python add_colophon_badge.py --epub book.epub --master-epub reference.epub

Options for tricky layouts:
  --doc OEBPS/copyright.xhtml
  --container-id colophon_0      (append inside element with this id)
  --container-class copyright-wrap
  --inline-para-contains TEXT    (append inline span at end of matching <p>)
  --image-dir OEBPS/images
  --backup-dir <dir>
"""
from __future__ import annotations

import argparse
import io
import os
import posixpath
import re
import shutil
import sys
import zipfile
from copy import copy

from lxml import etree

XHTML = "http://www.w3.org/1999/xhtml"
COLOPHON_LINES = [
    "License",
    "译文授权见随书许可声明。",
    "翻译：Deepseek V4.1 Flash-1214",
]
COLOPHON_CHARS = "".join(COLOPHON_LINES) + "License"
BADGE_NAME = "powered_by-dsh.png"
DEFAULT_BADGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", BADGE_NAME)

CSS_START = "/* project-colophon-badge:start */"
CSS_END = "/* project-colophon-badge:end */"
CSS_BLOCK = """%s
.project-colophon {
  display: block;
  margin: 1.4em 0 1em;
  padding: 0;
  font-family: "Noto Sans SC", "Heiti SC", "SimHei", sans-serif;
  font-size: 0.85em;
  font-weight: 400;
  font-style: normal;
  line-height: 1.5;
  text-align: left;
  text-indent: 0;
  page-break-inside: avoid;
  break-inside: avoid;
}
.project-colophon p,
.project-colophon .colophon-line {
  display: block;
  margin: 0.15em 0;
  padding: 0;
  font-family: inherit;
  font-size: inherit;
  font-weight: inherit;
  font-style: inherit;
  line-height: inherit;
  text-align: left;
  text-indent: 0;
}
.project-colophon p:first-child,
.project-colophon .colophon-line:first-child {
  margin-top: 0;
}
.project-colophon .colophon-icon {
  display: block;
  margin: 0.35em 0 0;
  padding: 0;
  line-height: 1;
  text-indent: 0;
}
.project-colophon img {
  display: block;
  width: 9.075em;
  height: 1.5em;
  max-width: 100%%;
  margin: 0;
  padding: 0;
  border: 0;
}
%s
""" % (CSS_START, CSS_END)


def qname(tag):
    return "{%s}%s" % (XHTML, tag)


def local_name(el):
    return etree.QName(el).localname.lower()


def class_tokens(el):
    return (el.get("class") or "").split()


def parse_xml(raw):
    parser = etree.XMLParser(resolve_entities=False, recover=False, huge_tree=True)
    return etree.fromstring(raw, parser=parser)


def serialize_xml(root, raw):
    doctype = "<!DOCTYPE html>" if re.search(br"<!DOCTYPE", raw[:600], re.I) else None
    had_decl = bool(raw.lstrip().startswith(b"<?xml"))
    return etree.tostring(
        root,
        xml_declaration=had_decl,
        encoding="utf-8",
        doctype=doctype,
    )


def iter_xhtml(names):
    for n in names:
        if n.lower().endswith((".xhtml", ".html", ".htm")):
            yield n


def find_existing_colophon(z):
    for n in iter_xhtml(z.namelist()):
        try:
            root = parse_xml(z.read(n))
        except Exception:
            continue
        for el in root.iter():
            if "project-colophon" in class_tokens(el):
                return n
    return None


def find_copyright_doc(z):
    """Heuristic: choose the standalone copyright page, not a TOC/body doc."""
    best = None
    for n in iter_xhtml(z.namelist()):
        low = n.lower()
        if any(x in low for x in ("nav.", "toc.", "ncx", "cover", "titlepage")):
            continue
        try:
            raw = z.read(n)
            root = parse_xml(raw)
        except Exception:
            continue
        body = None
        for ch in root:
            if local_name(ch) == "body":
                body = ch
                break
        if body is None:
            continue
        txt = "".join(body.itertext())
        score = 0
        if any(k in low for k in ("copyright", "colophon", "credit")):
            score += 60
        for key, pts in (("版权所有", 25), ("©", 8), ("ISBN", 10), ("版权", 8), ("在版编目", 12)):
            if key in txt:
                score += pts
        links = len(body.findall(".//" + qname("a")))
        if links > 25:  # likely a TOC or index
            score -= 40
        if len(txt) > 12000:
            score -= 20
        if score > 0 and (best is None or score > best[0]):
            best = (score, n)
    if best is None:
        raise SystemExit("ERROR: 未找到版权页，请用 --doc 显式指定文档")
    return best[1]


def find_container(body, args):
    if args.container_id:
        for el in body.iter():
            if el.get("id") == args.container_id:
                return el
        raise SystemExit("ERROR: 找不到 id=%s 的容器" % args.container_id)
    if args.container_class:
        classes = args.container_class.split()
        for el in body.iter():
            toks = class_tokens(el)
            if all(c in toks for c in classes):
                return el
        raise SystemExit("ERROR: 找不到 class=%s 的容器" % args.container_class)
    return body


def build_colophon(inline, img_rel):
    """Return the wrapper element (div, or span when inline)."""
    if inline:
        wrap = etree.Element(qname("span"), {"class": "project-colophon"})
        line_tag = qname("span")
        line_cls = "colophon-line"
        icon_cls = "colophon-icon"
    else:
        wrap = etree.Element(qname("div"), {"class": "project-colophon"})
        line_tag = qname("p")
        line_cls = "colophon-line"
        icon_cls = "colophon-icon"
    for text in COLOPHON_LINES:
        el = etree.SubElement(wrap, line_tag, {"class": line_cls})
        el.text = text
    icon = etree.SubElement(wrap, line_tag, {"class": icon_cls})
    img = etree.SubElement(icon, qname("img"), {"src": img_rel, "alt": "powered by dsh"})
    return wrap


def strip_css_block(css):
    pat = re.compile(r"\n?/\* project-colophon-badge:start \*/.*?/\* project-colophon-badge:end \*/\n?", re.S)
    return pat.sub("", css)


def choose_image_dir(z, doc, doc_root, opf_dir):
    for img in doc_root.iter(qname("img")):
        src = img.get("src") or ""
        if not src or src.startswith(("data:", "http:", "https:")):
            continue
        full = posixpath.normpath(posixpath.join(posixpath.dirname(doc), src.split("?", 1)[0]))
        if full in z.namelist():
            return posixpath.dirname(full)
    # fallback: pick the image directory with the most image files
    counts = {}
    for n in z.namelist():
        if n.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".svg")):
            d = posixpath.dirname(n)
            counts[d] = counts.get(d, 0) + 1
    # prefer conventional */images or */image dirs
    cand = [(c, d) for d, c in counts.items() if d.endswith("images") or d.endswith("image") or d == ""]
    if cand:
        cand.sort(reverse=True)
        return cand[0][1]
    if counts:
        return max(counts, key=counts.get)
    return posixpath.join(opf_dir, "images")


def ensure_fonts_cover(payload, master_epub, needed_chars):
    """Extend embedded TTF files if any needed glyph is missing.

    Merger order is [current, master], so current font's weight/OS/2 metadata is
    retained while missing glyphs/outlines are pulled from the master font.
    """
    from fontTools.ttLib import TTFont
    from fontTools.merge import Merger

    need = {ord(c) for c in needed_chars if not c.isspace()}
    ttf_names = [n for n in payload if n.lower().endswith(".ttf")]
    if not ttf_names:
        print("WARN: EPUB 中未找到 TTF 字体，跳过缺字检查")
        return []
    master_map = {}
    missing_before = {}
    for n in ttf_names:
        f = TTFont(io.BytesIO(payload[n]), lazy=True)
        cmap = set(f.getBestCmap() or {})
        f.close()
        miss = need - cmap
        if miss:
            missing_before[n] = (cmap, miss)
    if not missing_before:
        return []
    if not master_epub or not os.path.exists(master_epub):
        names = ", ".join("%s(缺%s)" % (n, "".join(chr(c) for c in sorted(m))) for n, (_, m) in missing_before.items())
        raise SystemExit("ERROR: 嵌入字体缺版权声明字符：%s；请提供 --master-epub 指向含完整 Noto 字体的 EPUB" % names)
    with zipfile.ZipFile(master_epub) as mz:
        for mn in mz.namelist():
            if mn.lower().endswith(".ttf"):
                master_map[posixpath.basename(mn)] = mz.read(mn)

    changed = []
    for n in ttf_names:
        if n not in missing_before:
            continue
        old_cmap, miss = missing_before[n]
        bname = posixpath.basename(n)
        mbytes = master_map.get(bname)
        if mbytes is None:
            raise SystemExit("ERROR: --master-epub 中缺少同名字体 %s" % bname)
        mf = TTFont(io.BytesIO(mbytes), lazy=True)
        mcmap = set(mf.getBestCmap() or {})
        mf.close()
        if not (miss <= mcmap):
            lack = "".join(chr(c) for c in sorted(miss - mcmap))
            raise SystemExit("ERROR: 母版字体 %s 也缺少字符：%s" % (bname, lack))
        merged = Merger().merge([io.BytesIO(payload[n]), io.BytesIO(mbytes)])
        buf = io.BytesIO()
        merged.save(buf)
        new_bytes = buf.getvalue()
        nf = TTFont(io.BytesIO(new_bytes), lazy=True)
        ncmap = set(nf.getBestCmap() or {})
        nf.close()
        union = old_cmap | mcmap | need
        if not union <= ncmap:
            lack = "".join(chr(c) for c in sorted(union - ncmap))
            raise SystemExit("ERROR: 合并后 %s 仍缺字符：%s" % (bname, lack))
        payload[n] = new_bytes
        changed.append("%s(+%d glyphs, %d->%d chars, %d bytes)" % (bname, len(miss), len(old_cmap), len(ncmap), len(new_bytes)))
    return changed


def update_opf(opf_raw, img_href, opf_base):
    text = opf_raw.decode("utf-8-sig")
    if not re.search(r"<manifest\b[^>]*>", text):
        raise SystemExit("ERROR: OPF 缺少 manifest")
    if "<manifest" in text and re.search(r"<manifest\b[^>]*/>", text):
        raise SystemExit("ERROR: OPF manifest 是自闭合形式，请人工检查")
    href_esc = img_href.replace("&", "&amp;").replace('"', "&quot;")
    if re.search(r'href="%s"' % re.escape(href_esc), text):
        return opf_raw, False
    item_id = "project-colophon-badge"
    i = 2
    while re.search(r'id="%s"' % re.escape(item_id), text):
        item_id = "project-colophon-badge-%d" % i
        i += 1
    item = '    <item id="%s" href="%s" media-type="image/png"/>\n' % (item_id, href_esc)
    m = re.search(r"</manifest>", text)
    if not m:
        raise SystemExit("ERROR: OPF manifest 非标准闭合，请人工检查")
    new_text = text[:m.start()] + item + text[m.start():]
    return new_text.encode("utf-8"), True


def copy_into_archive(zin, payload, new_entries, out_path):
    tmp = out_path + ".colophon.tmp"
    with zipfile.ZipFile(tmp, "w") as zout:
        for info in zin.infolist():
            data = payload.get(info.filename)
            if data is None:
                data = zin.read(info.filename)
            ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            ni.compress_type = info.compress_type
            ni.comment = info.comment
            ni.extra = info.extra
            ni.create_system = info.create_system
            ni.external_attr = info.external_attr
            ni.internal_attr = info.internal_attr
            zout.writestr(ni, data)
        for name, data, compress in new_entries:
            ni = zipfile.ZipInfo(name, date_time=(2026, 12, 22, 12, 0, 0))
            ni.compress_type = compress
            ni.external_attr = 0o644 << 16
            zout.writestr(ni, data)
    os.replace(tmp, out_path)


def verify(path, doc):
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit("ERROR: zip CRC 失败: %s" % bad)
        if z.namelist()[0] != "mimetype":
            raise SystemExit("ERROR: mimetype 不是首项")
        if z.getinfo("mimetype").compress_type != zipfile.ZIP_STORED:
            raise SystemExit("ERROR: mimetype 未以 STORED 存储")
        for n in z.namelist():
            if n.lower().endswith((".xhtml", ".html", ".htm", ".opf", ".ncx", ".xml")):
                parse_xml(z.read(n))
        count = 0
        for n in iter_xhtml(z.namelist()):
            root = parse_xml(z.read(n))
            for el in root.iter():
                if "project-colophon" in class_tokens(el):
                    count += 1
        if count != 1:
            raise SystemExit("ERROR: 修改后项目声明块数量=%d（应为1）" % count)
        root = parse_xml(z.read(doc))
        txt = "".join(root.itertext())
        for line in COLOPHON_LINES:
            if line not in txt:
                raise SystemExit("ERROR: 声明文字未写入: %s" % line)
        if not any(n.endswith("/" + BADGE_NAME) for n in z.namelist()):
            raise SystemExit("ERROR: 徽章 PNG 未打包")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epub", required=True)
    ap.add_argument("--doc", help="copyright XHTML member in zip")
    ap.add_argument("--container-id")
    ap.add_argument("--container-class")
    ap.add_argument("--inline-para-contains", help="append as inline span in <p> containing this text")
    ap.add_argument("--image-dir", help="zip dir for badge image")
    ap.add_argument("--badge-png", default=DEFAULT_BADGE)
    ap.add_argument("--master-epub", help="reference EPUB with full Noto TTFs for missing-glyph merge")
    ap.add_argument("--backup-dir")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(args.epub):
        raise SystemExit("ERROR: EPUB 不存在: %s" % args.epub)
    if not os.path.exists(args.badge_png):
        raise SystemExit("ERROR: 徽章 PNG 不存在: %s" % args.badge_png)
    badge_png = open(args.badge_png, "rb").read()

    with zipfile.ZipFile(args.epub) as z:
        if find_existing_colophon(z):
            print("ALREADY PRESENT: %s (%s)" % (args.epub, find_existing_colophon(z)))
            return 0
        names = z.namelist()
        doc = args.doc or find_copyright_doc(z)
        if doc not in names:
            raise SystemExit("ERROR: zip 中无文档 %s" % doc)
        opf_name = next((n for n in names if n.lower().endswith(".opf")), None)
        if not opf_name:
            raise SystemExit("ERROR: 找不到 OPF")
        opf_dir = posixpath.dirname(opf_name)
        raw = z.read(doc)
        root = parse_xml(raw)
        body = None
        for ch in root:
            if local_name(ch) == "body":
                body = ch
                break
        if body is None:
            raise SystemExit("ERROR: %s 没有 body" % doc)

        # Locate where to insert (before creating image path because inline needs p)
        inline = bool(args.inline_para_contains)
        if inline:
            target_p = None
            needle = args.inline_para_contains
            for p in body.iter(qname("p")):
                if needle in "".join(p.itertext()):
                    target_p = p
            if target_p is None:
                raise SystemExit("ERROR: 找不到包含文字的 <p>: %s" % needle)
            container = target_p
        else:
            container = find_container(body, args)

        img_dir = args.image_dir
        if not img_dir:
            img_dir = choose_image_dir(z, doc, root, opf_dir)
        img_path = posixpath.normpath(posixpath.join(img_dir, BADGE_NAME))
        img_href = posixpath.relpath(img_path, posixpath.dirname(doc))
        if img_href.startswith("./"):
            img_href = img_href[2:]

        wrap = build_colophon(inline, img_href)
        container.append(wrap)
        new_doc_raw = serialize_xml(root, raw)

        # CSS linked from this doc
        css_refs = []
        for link in root.iter(qname("link")):
            rel = (link.get("rel") or "").lower()
            if "stylesheet" in rel and link.get("href"):
                css_refs.append(link.get("href"))
        if not css_refs:
            raise SystemExit("ERROR: 版权页没有引用样式表")
        css_path = posixpath.normpath(posixpath.join(posixpath.dirname(doc), css_refs[0].split("?", 1)[0]))
        if css_path not in names:
            raise SystemExit("ERROR: CSS 不存在: %s" % css_path)
        css_raw = z.read(css_path)
        try:
            css_text = css_raw.decode("utf-8-sig")
            css_enc = "utf-8"
        except UnicodeDecodeError:
            css_text = css_raw.decode("utf-8", errors="replace")
            css_enc = "utf-8"
        css_text = strip_css_block(css_text).rstrip() + "\n\n" + CSS_BLOCK
        new_css_raw = css_text.encode(css_enc)

        # OPF: add PNG manifest item relative to OPF directory
        img_opf_href = posixpath.relpath(img_path, opf_dir)
        opf_raw = z.read(opf_name)
        new_opf_raw, added_manifest = update_opf(opf_raw, img_opf_href, opf_dir)

        payload = {doc: new_doc_raw, css_path: new_css_raw, opf_name: new_opf_raw}
        if img_path in names:
            payload[img_path] = badge_png
        new_entries = [] if img_path in names else [(img_path, badge_png, zipfile.ZIP_DEFLATED)]

        missing_info = [k for k in payload if k not in names]
        # Only new image is allowed as a brand-new zip entry
        for k in missing_info:
            if k != img_path:
                raise SystemExit("ERROR: 内部错误，修改了不存在的 zip 成员: %s" % k)

        # Load embedded TTFs into payload so ensure_fonts_cover can inspect/extend them.
        for n in names:
            if n.lower().endswith(".ttf") and n not in payload:
                payload[n] = z.read(n)
        font_changes = ensure_fonts_cover(payload, args.master_epub, COLOPHON_CHARS)
        # Keep all unchanged zip members in memory so copy_into_archive does not
        # touch the source ZipFile after it is closed (Windows os.replace).
        for _n in names:
            if _n not in payload:
                payload[_n] = z.read(_n)

        summary = {
            "epub": args.epub,
            "doc": doc,
            "insert_mode": "inline-span-in-p" if inline else "block-div",
            "container": ("<p> contains %r" % args.inline_para_contains) if inline else (container.get("id") or container.get("class") or "body"),
            "css": css_path,
            "image": img_path,
            "image_href_in_doc": img_href,
            "manifest_item_added": added_manifest,
            "font_changes": font_changes,
        }
        print("PLAN:", summary)
        if args.dry_run:
            return 0

        if args.backup_dir:
            os.makedirs(args.backup_dir, exist_ok=True)
            bak = os.path.join(args.backup_dir, os.path.basename(args.epub))
            if not os.path.exists(bak):
                shutil.copy2(args.epub, bak)
                summary["backup"] = bak
            else:
                summary["backup"] = bak + " (existing, kept)"

        # ZipFile must be closed before os.replace on Windows.
    copy_into_archive(z, payload, new_entries, args.epub)

    verify(args.epub, doc)
    print("OK:", summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())