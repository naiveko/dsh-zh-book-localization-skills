#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared helpers for run-books-translation EPUB tooling (Python stdlib only).

Marker protocol (one block per line, UTF-8):
    [[TITLE]] text          h1
    [[HEADING]] text        h2-h6
    [[P1]] text ...         p, leaf div / blockquote / dt / dd
    [[LI1]] text ...        li
    [[CELL1]] text ...      td / th
    [[CAP1]] text ...       figcaption / caption
    [[TABLE]] [[ROW]] [[/TABLE]]   structure hints, no translated text
"""

import html.entities
import posixpath
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote

XHTML_NS = "http://www.w3.org/1999/xhtml"
XML_NS = "http://www.w3.org/XML/1998/namespace"

ET.register_namespace("", XHTML_NS)
ET.register_namespace("epub", "http://www.idpf.org/2007/ops")
ET.register_namespace("svg", "http://www.w3.org/2000/svg")
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
ET.register_namespace("math", "http://www.w3.org/1998/Math/MathML")

BLOCK_TAGS = {
    "h1", "h2", "h3", "h4", "h5", "h6",
    "p", "li", "td", "th", "figcaption", "caption",
    "dt", "dd", "blockquote", "div",
}
HINT_TABLE = "[[TABLE]]"
HINT_ROW = "[[ROW]]"
HINT_TABLE_END = "[[/TABLE]]"
HINT_MARKERS = {HINT_TABLE, HINT_ROW, HINT_TABLE_END}

BLOCK_LINE_RE = re.compile(r"^\[\[(TITLE|HEADING|(?:P|LI|CELL|CAP)\d+)\]\](?: (.*))?$")
MARKER_COUNTER_RE = re.compile(r"^(P|LI|CELL|CAP)(\d+)$")
_UNIT_COUNTERS = ("P", "LI", "CELL", "CAP")

_ENTITY_RE = re.compile(r"&([A-Za-z][A-Za-z0-9]+);")
_XML_DECL_RE = re.compile(r"^\s*<\?xml[^>]*\?>", re.S)


def local(tag):
    if not isinstance(tag, str):
        return ""
    return tag.rsplit("}", 1)[-1].lower()


def normalize_text(text):
    text = text.replace("\u00a0", " ").replace("\u200b", "").replace("\u00ad", "")
    return re.sub(r"\s+", " ", text).strip()


def element_text(el):
    return normalize_text("".join(el.itertext()))


def has_block_descendant(el):
    for d in el.iter():
        if d is not el and local(d.tag) in BLOCK_TAGS:
            return True
    return False


def marker_for_tag(el, counters):
    tag = local(el.tag)
    if tag == "h1":
        return "TITLE"
    if tag in ("h2", "h3", "h4", "h5", "h6"):
        return "HEADING"
    if tag == "li":
        key = "LI"
    elif tag in ("td", "th"):
        key = "CELL"
    elif tag in ("figcaption", "caption"):
        key = "CAP"
    else:
        key = "P"
    counters[key] = counters.get(key, 0) + 1
    return "%s%d" % (key, counters[key])


def _walk_events(el, in_table):
    tag = local(el.tag)
    if tag == "table":
        inner = []
        for ch in list(el):
            inner.extend(_walk_events(ch, True))
        if any(kind == "block" for kind, _ in inner):
            yield ("hint", HINT_TABLE)
            yield from inner
            yield ("hint", HINT_TABLE_END)
        return
    if tag == "tr" and in_table:
        inner = []
        for ch in list(el):
            inner.extend(_walk_events(ch, True))
        if any(kind == "block" for kind, _ in inner):
            yield ("hint", HINT_ROW)
            yield from inner
        return
    if tag in BLOCK_TAGS:
        if has_block_descendant(el):
            for ch in list(el):
                yield from _walk_events(ch, in_table)
        else:
            if element_text(el):
                yield ("block", el)
        return
    for ch in list(el):
        yield from _walk_events(ch, in_table)


def iter_events(body):
    """Yield ('hint', marker) / ('block', element) in document order."""
    yield from _walk_events(body, False)


def leaf_blocks(body):
    return [el for kind, el in iter_events(body) if kind == "block"]


def body_of(root):
    body = root.find("{%s}body" % XHTML_NS)
    if body is None:
        body = root.find(".//{*}body")
    return body if body is not None else root


def wrap_loose_text(el):
    """Wrap stray text nodes inside block containers into <p> elements.

    Some converted EPUBs leave paragraph text directly inside a <div> next to
    <p> siblings. Without this pass that text would never become a block.
    """
    for ch in list(el):
        wrap_loose_text(ch)
    if not has_block_descendant(el):
        return
    if normalize_text(el.text or ""):
        p = ET.Element("{%s}p" % XHTML_NS)
        p.text = normalize_text(el.text)
        el.text = None
        el.insert(0, p)
    for ch in list(el):
        if ch.tail and normalize_text(ch.tail):
            p = ET.Element("{%s}p" % XHTML_NS)
            p.text = normalize_text(ch.tail)
            ch.tail = None
            children = list(el)
            el.insert(children.index(ch) + 1, p)


def normalized_body(root):
    body = body_of(root)
    wrap_loose_text(body)
    return body


def _sanitize_entities(text):
    def repl(m):
        name = m.group(1)
        if name in ("amp", "lt", "gt", "quot", "apos"):
            return m.group(0)
        cp = html.entities.name2codepoint.get(name)
        if cp:
            return "&#%d;" % cp
        return m.group(0)
    return _ENTITY_RE.sub(repl, text)


def parse_xhtml(raw):
    """Parse an XHTML / XML byte string tolerantly (UTF-8, named HTML entities)."""
    text = raw.decode("utf-8-sig", errors="replace")
    text = _XML_DECL_RE.sub("", text, count=1)
    text = _sanitize_entities(text)
    return ET.fromstring(text.encode("utf-8"))


def serialize_xhtml(root):
    body = ET.tostring(root, encoding="utf-8", xml_declaration=False)
    return b'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n' + body


def zip_member_name(zipf, path):
    names = zipf.namelist()
    if path in names:
        return path
    low = path.lower()
    for n in names:
        if n.lower() == low:
            return n
    return None


def load_spine(zipf):
    """Return (opf_path, [ {spine_index, idref, href, media_type} ... ])."""
    container = parse_xhtml(zipf.read("META-INF/container.xml"))
    rootfile = container.find(".//{*}rootfile")
    if rootfile is None:
        raise ValueError("META-INF/container.xml has no rootfile")
    opf_path = rootfile.attrib["full-path"]
    opf_member = zip_member_name(zipf, opf_path)
    opf_root = parse_xhtml(zipf.read(opf_member))
    manifest = {}
    for it in opf_root.iter():
        if local(it.tag) == "item":
            manifest[it.attrib.get("id")] = it.attrib
    base = posixpath.dirname(opf_path)
    docs = []
    idx = 0
    for it in opf_root.iter():
        if local(it.tag) != "itemref":
            continue
        idref = it.attrib.get("idref")
        item = manifest.get(idref)
        if not item:
            continue
        href = unquote(item.get("href", ""))
        full = posixpath.normpath(posixpath.join(base, href)).lstrip("/")
        media = (item.get("media-type") or "").lower()
        docs.append({
            "spine_index": idx,
            "idref": idref,
            "href": full,
            "media_type": media,
        })
        idx += 1
    return opf_path, docs


def is_xhtml_doc(doc):
    href = doc["href"].lower()
    media = doc["media_type"]
    if "html" in media:
        return True
    return href.endswith((".xhtml", ".html", ".htm"))


def parse_translated_text(raw):
    """Parse a translated txt file.

    Returns (blocks, hints, errors):
      blocks: [(marker, text), ...] in order
      hints:  [(line_no, marker), ...]
      errors: [(line_no, message), ...]
    """
    blocks = []
    hints = []
    errors = []
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    for ln, line in enumerate(text.split("\n"), 1):
        s = line.strip()
        if not s:
            continue
        if s in HINT_MARKERS:
            hints.append((ln, s))
            continue
        m = BLOCK_LINE_RE.match(s)
        if not m:
            errors.append((ln, "无法识别的行（必须以标记开头）: %s" % s[:70]))
            continue
        marker = m.group(1)
        body = (m.group(2) or "").strip()
        if not body:
            errors.append((ln, "空译文块: [[%s]]" % marker))
        blocks.append((marker, body))
    return blocks, hints, errors




INLINE_TAG_RE = re.compile(r"⟦(/?)([^⟧]+)⟧")


def strip_inline_markup(text):
    """Remove inline translation markup (links and style spans), keep visible text."""
    return INLINE_TAG_RE.sub("", text)


def iter_inline_events(text):
    """Yield ('text', str) / ('open', tag, attrs) / ('close', tag, attrs)."""
    pos = 0
    for m in INLINE_TAG_RE.finditer(text):
        if m.start() > pos:
            yield ("text", text[pos:m.start()], None)
        closing = bool(m.group(1))
        raw = m.group(2)
        if closing:
            if raw not in ("a", "span", "b", "i", "small", "em", "strong"):
                raise ValueError("未知行内闭合标记: ⟦/%s⟧" % raw)
            tag, attrs = raw, {}
        elif raw.startswith("a:"):
            tag, attrs = "a", {"href": raw[2:]}
        elif raw.startswith("span:"):
            tag, attrs = "span", {"class": raw[5:]}
        elif raw in ("b", "i", "small", "em", "strong"):
            tag, attrs = raw, {}
        else:
            raise ValueError("未知行内标记: ⟦%s⟧" % raw)
        yield ("close" if closing else "open", tag, attrs)
        pos = m.end()
    if pos < len(text):
        yield ("text", text[pos:], None)


def split_tokens(text):
    return text.split()


def load_glossary(path):
    """Read glossary.tsv, return (rows, header_ok)."""
    import csv
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = [r for r in reader]
        fields = reader.fieldnames or []
    return rows, fields