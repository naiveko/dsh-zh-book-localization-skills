# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit internal links, page anchors and spine order against the source EPUB."""
import os, re, sys, posixpath
from urllib.parse import unquote
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from collections import Counter, defaultdict

NS = {'x': 'http://www.w3.org/1999/xhtml', 'opf': 'http://www.idpf.org/2007/opf'}

def lname(tag):
    return tag.rsplit('}', 1)[-1]

def load(epub_path):
    z = ZipFile(epub_path)
    docs = {}
    for n in z.namelist():
        if n.endswith(('.xhtml', '.html', '.htm')):
            try:
                docs[n] = ET.fromstring(z.read(n))
            except Exception as e:
                print('PARSE FAIL', n, e)
    opf_name = next(n for n in z.namelist() if n.endswith('.opf'))
    opf = ET.fromstring(z.read(opf_name))
    spine = []
    for it in opf.iter():
        if lname(it.tag) == 'itemref':
            spine.append(it.attrib.get('idref'))
    items = {}
    for it in opf.iter():
        if lname(it.tag) == 'item':
            items[it.attrib.get('id')] = it.attrib.get('href')
    base = posixpath.dirname(opf_name)
    spine_hrefs = [posixpath.normpath(posixpath.join(base, items[i])) for i in spine if i in items]
    return z, docs, spine_hrefs

def doc_info(root):
    """Return (ids->(block ordinal, block tag/class), ordered links, anchors)."""
    ids = {}
    links = []
    anchors_by_id = {}
    counter = [0]
    def walk(el, cur_block):
        tag = lname(el.tag)
        cls = el.attrib.get('class', '')
        is_block = tag in ('p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'td', 'th', 'blockquote', 'figure', 'table')
        if is_block:
            counter[0] += 1
            cur_block = (counter[0], tag, cls)
        if 'id' in el.attrib:
            i = el.attrib['id']
            ids[i] = cur_block
            anchors_by_id[i] = cur_block
        if tag == 'a' and 'href' in el.attrib:
            txt = ''.join(el.itertext()).strip()
            links.append((el.attrib['href'], txt))
        for ch in list(el):
            walk(ch, cur_block)
    body = root
    for ch in root:
        if lname(ch.tag) == 'body':
            body = ch
            break
    walk(body, (0, 'body', ''))
    return ids, links, anchors_by_id

def resolve(src_doc, href):
    if href.startswith('#'):
        return src_doc, unquote(href[1:])
    path, _, frag = href.partition('#')
    target = posixpath.normpath(posixpath.join(posixpath.dirname(src_doc), unquote(path.split('?', 1)[0])))
    return target, unquote(frag)

def is_external(h):
    return h.startswith(('http://', 'https://', 'mailto:', 'tel:'))

def audit(src_path, out_path):
    print('SOURCE:', src_path)
    print('OUTPUT:', out_path)
    zs, sdocs, sspine = load(src_path)
    zo, odocs, ospine = load(out_path)
    common = sorted(set(sdocs) & set(odocs))
    print('docs src/out:', len(sdocs), len(odocs), 'common:', len(common))
    print('spine src/out:', len(sspine), len(ospine), 'out-minus-src:', [x for x in ospine if x not in sspine], 'src-minus-out:', [x for x in sspine if x not in ospine])
    # id / path preservation
    changed_ids = []
    missing_ids = []
    for d in common:
        si, _, _ = doc_info(sdocs[d])
        oi, _, _ = doc_info(odocs[d])
        for k, v in si.items():
            if k not in oi:
                missing_ids.append((d, k))
            elif oi[k][0] != v[0] or oi[k][1:] != v[1:]:
                changed_ids.append((d, k, v, oi[k]))
    print('ids missing:', len(missing_ids), 'ids block-position changed:', len(changed_ids), changed_ids[:8])
    # links comparison
    src_internal = []
    src_external = []
    out_links = []
    out_external = []
    for d in sorted(sdocs):
        _, links, _ = doc_info(sdocs[d])
        for href, txt in links:
            (src_external if is_external(href) else src_internal).append((d, href, txt))
    for d in sorted(odocs):
        _, links, _ = doc_info(odocs[d])
        for href, txt in links:
            (out_external if is_external(href) else out_links).append((d, href, txt))
    print('links src internal/external:', len(src_internal), len(src_external))
    print('links out internal/external:', len(out_links), len(out_external))
    src_pairs = [(d, h) for d, h, t in src_internal]
    out_pairs = [(d, h) for d, h, t in out_links]
    print('ordered internal (doc,href) identical:', src_pairs == out_pairs)
    if src_pairs != out_pairs:
        for i, (a, b) in enumerate(zip(src_pairs, out_pairs)):
            if a != b:
                print('first diff', i, a, b)
                break
    # target resolution in output
    broken = []
    for d, href, _ in out_links:
        if is_external(href):
            continue
        tdoc, frag = resolve(d, href)
        if tdoc not in odocs:
            broken.append((d, href, 'missing doc', tdoc))
            continue
        if frag:
            oi, _, _ = doc_info(odocs[tdoc])
            if frag not in oi:
                broken.append((d, href, 'missing anchor', tdoc, frag))
    print('broken internal links in output:', len(broken), broken[:5])
    # page anchors: count, sequence and target block path in source vs output
    src_page = {}
    out_page = {}
    for d in sdocs:
        ids, _, _ = doc_info(sdocs[d])
        src_page[d] = [(k, v[0], v[1]) for k, v in ids.items() if k.startswith('page_')]
    for d in odocs:
        ids, _, _ = doc_info(odocs[d])
        out_page[d] = [(k, v[0], v[1]) for k, v in ids.items() if k.startswith('page_')]
    src_total = sum(len(v) for v in src_page.values())
    out_total = sum(len(v) for v in out_page.values())
    print('page anchors total src/out:', src_total, out_total)
    bad_docs = [(d, len(src_page.get(d, [])), len(out_page.get(d, []))) for d in sorted(set(src_page) | set(out_page)) if src_page.get(d, []) != out_page.get(d, [])]
    print('page anchor docs with sequence/path differences:', len(bad_docs), bad_docs[:8])
    # page link text (printed page numbers) preservation
    def page_link_texts(docs):
        out = []
        for d in sorted(docs):
            root = docs[d]
            for el in root.iter():
                if lname(el.tag) == 'a' and 'href' in el.attrib and '#page_' in el.attrib['href']:
                    out.append((d, el.attrib['href'], ''.join(el.itertext()).strip()))
        return out
    spt = page_link_texts(sdocs)
    opt = page_link_texts(odocs)
    print('page links src/out:', len(spt), len(opt))
    diff_text = [(a, b) for a, b in zip(spt, opt) if a[1] != b[1] or (a[2].isdigit() and b[2].isdigit() and a[2] != b[2])]
    print('page links href or numeric text changed:', len(diff_text), diff_text[:5])
    # page anchor -> containing block path matches source, and all page links point to existing anchor
    out_broken_page = [(d, h) for d, h, _ in out_links if '#page_' in h and resolve(d, h)[1] not in doc_info(odocs[resolve(d, h)[0]])[0]]
    print('broken page links:', len(out_broken_page), out_broken_page[:5])
    return src_pairs == out_pairs and not missing_ids and not broken and src_total == out_total and not bad_docs and not diff_text

if __name__ == '__main__':
    src = sys.argv[1]
    out = sys.argv[2]
    ok = audit(src, out)
    print('AUDIT', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)