# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared EPUB post-processing helpers: merged CJK fonts, CSS hierarchy, anchors/links."""
import os, re, html, zipfile, posixpath, shutil, copy
from lxml import etree
from fontTools.ttLib import TTFont

XHTML_NS = 'http://www.w3.org/1999/xhtml'
BLOCK_TAGS = {'p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'td', 'th', 'blockquote', 'figure', 'table'}

def lname(el):
    return etree.QName(el).localname if isinstance(el.tag, str) else ''

def read_epub(path):
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        payload = {i.filename: z.read(i.filename) for i in infos}
        order = [i.filename for i in infos]
        meta = {i.filename: (i.date_time, i.external_attr) for i in infos}
    return order, payload, meta

def write_epub(path, order, payload, meta, mimetype_name='mimetype'):
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w') as zout:
        seen = set()
        for name in order:
            if name not in payload or name in seen:
                continue
            seen.add(name)
            dt, ea = meta.get(name, ((2020, 1, 1, 0, 0, 0), 0))
            zi = zipfile.ZipInfo(name, date_time=dt)
            zi.compress_type = zipfile.ZIP_STORED if name == mimetype_name else zipfile.ZIP_DEFLATED
            zi.external_attr = ea
            zout.writestr(zi, payload[name])
        for name in sorted(payload):
            if name in seen:
                continue
            zi = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, payload[name])
    os.replace(tmp, path)

def parse_xml(data):
    parser = etree.XMLParser(remove_blank_text=False, resolve_entities=False, huge_tree=True)
    return etree.fromstring(data, parser)

def serialize_xml(doc):
    doctype = doc.getroottree().docinfo.doctype
    kw = dict(xml_declaration=True, encoding='utf-8')
    if doctype:
        kw['doctype'] = doctype
    return etree.tostring(doc, **kw)

def _body(root):
    for ch in root:
        if lname(ch) == 'body':
            return ch
    return root

def block_records(root):
    """Return id -> (block_ordinal, block_el, block_tag, block_class) and ordinal -> block_el."""
    rec = {}
    blocks = {}
    counter = [0]
    def walk(el, cur=None):
        tag = lname(el)
        if tag in BLOCK_TAGS:
            counter[0] += 1
            cur = el
            blocks[counter[0]] = el
        if 'id' in el.attrib:
            rec[el.attrib['id']] = (counter[0], cur, lname(cur) if cur is not None else '', cur.attrib.get('class', '') if cur is not None else '')
        for ch in el:
            if isinstance(ch.tag, str):
                walk(ch, cur)
    walk(_body(root))
    return rec, blocks

def restore_inline_anchors(src_root, out_root, log=None):
    """Reinsert empty <a id> anchors lost inside translated blocks, matched by block ordinal."""
    srec, _ = block_records(src_root)
    orec, oblocks = block_records(out_root)
    added = 0
    for i, (sid, (ord_, sel, stag, scls)) in enumerate(srec.items()):
        if sid in orec:
            continue
        oel = oblocks.get(ord_)
        if oel is None:
            if log is not None: log.append(('anchor_no_block', sid, ord_))
            continue
        # insert anchor at start of the corresponding output block
        a = etree.Element('{%s}a' % XHTML_NS)
        a.set('id', sid)
        oel.insert(0, a)
        added += 1
    return added

def restore_full_block_links(src_root, out_root):
    """If the whole source block text sits in one <a href>, wrap the plain output block text in the same link."""
    srec, sblocks = block_records(src_root)
    orec, oblocks = block_records(out_root)
    added = 0
    for ord_, sel in sblocks.items():
        # direct link covering whole block text
        links = [a for a in sel.iter('{%s}a' % XHTML_NS) if a.get('href')]
        if len(links) != 1:
            continue
        a = links[0]
        # skip if link is nested in another block below sel (e.g. p inside div)
        nested_block = False
        p = a.getparent()
        while p is not None and p is not sel:
            if lname(p) in BLOCK_TAGS:
                nested_block = True; break
            p = p.getparent()
        if nested_block:
            continue
        stext = ''.join(sel.itertext()).strip()
        atext = ''.join(a.itertext()).strip()
        if not stext or stext != atext:
            continue
        oel = oblocks.get(ord_)
        if oel is None or lname(oel) != lname(sel) or oel.get('class', '') != sel.get('class', ''):
            continue
        # don't touch if already has href link
        if any(x.get('href') for x in oel.iter('{%s}a' % XHTML_NS)):
            continue
        if not ''.join(oel.itertext()).strip():
            continue
        outer = etree.Element('{%s}a' % XHTML_NS)
        outer.set('href', a.get('href'))
        # move children (skip existing id anchors as siblings before link)
        for ch in list(oel):
            oel.remove(ch)
            if isinstance(ch.tag, str) and lname(ch) == 'a' and ch.get('id') and not ch.get('href'):
                oel.append(ch)
            else:
                outer.append(ch)
        oel.append(outer)
        added += 1
    return added

def derive_font_overrides(css_text, skip_substrings=()):
    """Parse existing CSS rules; map generic serif/sans-serif declarations to Noto Serif/Sans selectors."""
    sans, serif = [], []
    # strip comments for parsing
    clean = re.sub(r'/\*.*?\*/', '', css_text, flags=re.S)
    for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', clean):
        sels = ' '.join(m.group(1).split())
        if sels.lstrip().startswith('@'):
            continue  # skip @font-face/@media etc. when deriving selector overrides
        body = m.group(2)
        fm = re.search(r'font-family\s*:\s*([^;]+)', body, re.I)
        if not fm:
            continue
        if any(x in sels for x in skip_substrings):
            continue
        fam = fm.group(1).lower()
        if 'monospace' in fam or 'dingbat' in fam or 'zapf' in fam:
            continue
        if 'sans-serif' in fam or any(k in fam for k in ['overpass', 'helvetica', 'arial', 'gotham', 'trade gothic', 'myriad', 'lucida', 'optima', 'verdana', 'tahoma']):
            sans.append(sels)
        elif 'serif' in fam or any(k in fam for k in ['garamond', 'times', 'georgia', 'baskerville', 'charis', 'minion']):
            serif.append(sels)
    def emit(sels, fam):
        lines = []
        seen = set()
        for s in sels:
            if s in seen: continue
            seen.add(s)
            lines.append(s + ' {\n    font-family: ' + fam + ';\n}')
        return '\n'.join(lines)
    return emit(serif, "'Noto Serif SC', 'Songti SC', 'SimSun', serif"), emit(sans, "'Noto Sans SC', 'Heiti SC', 'SimHei', sans-serif")

def font_face_css(css_rel_to_fonts, files=('NotoSerifSC-Regular.ttf', 'NotoSerifSC-Bold.ttf', 'NotoSansSC-Regular.ttf', 'NotoSansSC-Bold.ttf')):
    rel = css_rel_to_fonts.rstrip('/') + '/' if css_rel_to_fonts else ''
    faces = [
        ("Noto Serif SC", 400, files[0]), ("Noto Serif SC", 700, files[1]),
        ("Noto Sans SC", 400, files[2]), ("Noto Sans SC", 700, files[3]),
    ]
    lines = ['/* Embedded open-source CJK fonts: Noto Serif SC (body) + Noto Sans SC (headings/tables/captions). */']
    for fam, wt, fn in faces:
        lines.append("@font-face { font-family: '%s'; font-style: normal; font-weight: %d; font-display: swap; src: url('%s%s') format('truetype'); }" % (fam, wt, rel, fn))
    return '\n'.join(lines)

def patch_css_fonts(payload, css_path, opf_path, font_dir, master_dir, remove_font_item_markers=(), extra_css='', skip_override_selectors=()):
    """Append @font-face + body + derived overrides, embed 4 fonts, update OPF manifest."""
    css = payload[css_path].decode('utf-8')
    marker = '/* Embedded open-source CJK fonts:'
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    # remove old embedded font-face blocks for fonts we replace (Overpass / Charis) only at CSS level? keep original prefix untouched except appended section.
    rel_to_fonts = posixpath.relpath(font_dir, posixpath.dirname(css_path))
    ff = font_face_css(rel_to_fonts)
    serif_ov, sans_ov = derive_font_overrides(css, skip_substrings=tuple(skip_override_selectors))
    body = "body { font-family: 'Noto Serif SC', 'Songti SC', 'SimSun', serif; }"
    addition = '\n'.join(x for x in [ff, body, serif_ov, sans_ov, extra_css] if x)
    payload[css_path] = (css.rstrip() + '\n\n' + addition + '\n').encode('utf-8')
    # embed fonts
    files = ('NotoSerifSC-Regular.ttf', 'NotoSerifSC-Bold.ttf', 'NotoSansSC-Regular.ttf', 'NotoSansSC-Bold.ttf')
    for fn in files:
        payload[posixpath.join(font_dir, fn)] = open(os.path.join(master_dir, fn), 'rb').read()
    # OPF manifest
    opf = payload[opf_path].decode('utf-8')
    # remove old font items matching markers (href/id)
    if remove_font_item_markers:
        def drop(m):
            tag = m.group(0)
            return '' if any(k.lower() in tag.lower() for k in remove_font_item_markers) else tag
        opf = re.sub(r'<item\b[^>]*/>', drop, opf)
    # remove existing Noto entries to stay idempotent
    opf = re.sub(r'<item\b[^>]*(?:NotoSerifSC|NotoSansSC)[^>]*/>', '', opf)
    opf_dir = posixpath.dirname(opf_path)
    new_items = []
    for i, fn in enumerate(files, 1):
        href = posixpath.relpath(posixpath.join(font_dir, fn), opf_dir)
        new_items.append('<item id="noto-cjk-%02d" href="%s" media-type="application/x-font-ttf" />' % (i, href))
    if '</manifest>' not in opf:
        raise RuntimeError('no </manifest> in ' + opf_path)
    opf = opf.replace('</manifest>', ''.join(new_items) + '\n</manifest>', 1)
    payload[opf_path] = opf.encode('utf-8')
    return addition
def _wrap_text_node(parent, attr, label, href):
    text = getattr(parent, attr)
    if not text or label not in text:
        return False
    before, after = text.split(label, 1)
    setattr(parent, attr, before)
    a = etree.Element('{%s}a' % XHTML_NS)
    a.set('href', href)
    a.text = label
    a.tail = after
    if attr == 'text':
        parent.insert(0, a)
    else:
        # attr == 'tail' -> wrap belongs after the owner element
        owner = parent  # caller passes (owner_el, 'tail')
        owner.addnext(a)
    return True

def wrap_first_unlinked_label(block, label, href):
    """Wrap the first occurrence of label in block text, skipping text already inside <a href>."""
    def walk(node, inside_link=False):
        if node.text and not inside_link and label in node.text:
            before, after = node.text.split(label, 1)
            node.text = before
            a = etree.Element('{%s}a' % XHTML_NS)
            a.set('href', href); a.text = label; a.tail = after
            node.insert(0, a)
            return True
        for child in list(node):
            if not isinstance(child.tag, str):
                continue
            is_link = (lname(child) == 'a' and child.get('href'))
            if not is_link:
                if walk(child, inside_link):
                    return True
            elif child.text and label in child.text:
                pass  # already linked; don't wrap
            # tail of child is outside any link on child
            if child.tail and label in child.tail:
                before, after = child.tail.split(label, 1)
                child.tail = before
                a = etree.Element('{%s}a' % XHTML_NS)
                a.set('href', href); a.text = label; a.tail = after
                child.addnext(a)
                return True
        return False
    return walk(block)

def _block_sig(el):
    img = ''
    for x in el.iter('{%s}img' % XHTML_NS):
        img = x.get('src', ''); break
    return (lname(el), el.get('class', ''), img)

def block_list(root):
    out = []
    def walk(el):
        if lname(el) in BLOCK_TAGS:
            out.append(el)
        for ch in el:
            if isinstance(ch.tag, str):
                walk(ch)
    walk(_body(root))
    return out

def node_path(el, root):
    parts = []
    cur = el
    while cur is not None and cur is not root:
        p = cur.getparent()
        if p is None: break
        parts.append(p.index(cur))
        cur = p
    return tuple(reversed(parts))

def align_blocks(src_root, out_root):
    """Map each source block element (by structural path) to its output block."""
    import difflib
    sb = block_list(src_root); ob = block_list(out_root)
    sm = difflib.SequenceMatcher(a=[_block_sig(x) for x in sb], b=[_block_sig(x) for x in ob], autojunk=False)
    mapping = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                mapping[node_path(sb[i1 + k], src_root)] = ob[j1 + k]
        elif tag == 'replace':
            for k in range(min(i2 - i1, j2 - j1)):
                if lname(sb[i1 + k]) == lname(ob[j1 + k]):
                    mapping[node_path(sb[i1 + k], src_root)] = ob[j1 + k]
    return mapping

def align_get(amap, src_root, el):
    if el is None: return None
    return amap.get(node_path(el, src_root))

def find_block_of(el):
    cur = el
    while cur is not None:
        if isinstance(cur.tag, str) and lname(cur) in BLOCK_TAGS:
            return cur
        cur = cur.getparent()
    return None

def restore_anchors_aligned(src_root, out_root, log=None):
    """Insert missing anchor ids into the aligned output block (or right before aligned sibling if block has no text)."""
    amap = align_blocks(src_root, out_root)
    srec, _ = block_records(src_root)
    orec, _ = block_records(out_root)
    oids = set(orec)
    added = 0
    for el in src_root.iter():
        if not isinstance(el.tag, str): continue
        sid = el.get('id')
        if not sid or sid in oids: continue
        # find source block containing or nearest following block
        sblk = find_block_of(el)
        tblk = align_get(amap, src_root, sblk)
        if tblk is None:
            # anchor between blocks: find next block sibling
            nxt = el.getnext()
            while nxt is not None and not (isinstance(nxt.tag, str) and lname(nxt) in BLOCK_TAGS):
                nxt = nxt.getnext()
            if nxt is not None: tblk = align_get(amap, src_root, nxt)
        if tblk is None:
            if log is not None: log.append(('anchor_unmapped', sid))
            continue
        # If the source anchor sits in a text paragraph that precedes an image block,
        # attach to the image paragraph when available (figure anchor semantics).
        nxt_img_blk = None
        if sblk is not None:
            for sib in sblk.itersiblings():
                if not isinstance(sib.tag, str): continue
                if lname(sib) == 'a' or len(''.join(sib.itertext()).strip()) == 0:
                    continue
                if any(True for _ in sib.iter('{%s}img' % XHTML_NS)):
                    nxt_img_blk = sib
                break
        if nxt_img_blk is not None and align_get(amap, src_root, nxt_img_blk) is not None:
            target = align_get(amap, src_root, nxt_img_blk)
            a = etree.Element('{%s}a' % XHTML_NS); a.set('id', sid)
            target.insert(0, a)
        else:
            a = etree.Element('{%s}a' % XHTML_NS); a.set('id', sid)
            tblk.insert(0, a)
        oids.add(sid); added += 1
    return added
