#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract a Gibbon EPUB volume into chapter metadata and segmented source txt."""
import sys, os, re, json, zipfile
from bs4 import BeautifulSoup

ROMAN = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII','XXIV','XXV','XXVI','XXVII','XXVIII','XXIX','XXX','XXXI','XXXII','XXXIII','XXXIV','XXXV','XXXVI','XXXVII','XXXVIII','XXXIX','XL','XLI','XLII','XLIII','XLIV','XLV','XLVI','XLVII','XLVIII','XLIX','L','LI','LII','LIII','LIV','LV','LVI','LVII','LVIII','LIX','LX','LXI','LXII','LXIII','LXIV','LXV','LXVI','LXVII','LXVIII','LXIX','LXX','LXXI']

def norm(s):
    s = s.replace('\u00a0',' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def main():
    epub = sys.argv[1]
    vol = int(sys.argv[2])
    outroot = sys.argv[3]
    src = os.path.join(outroot, 'source_txt')
    os.makedirs(src, exist_ok=True)
    z = zipfile.ZipFile(epub)
    chapters = []
    chapter_files = sorted([n for n in z.namelist() if re.match(r'OEBPS/ch\d+\.xhtml$', n)])
    for cf in chapter_files:
        soup = BeautifulSoup(z.read(cf).decode('utf-8'), 'lxml')
        h1 = soup.find('h1')
        h3 = soup.find('h3', class_='subtitle')
        if not h1: continue
        roman = norm(h1.get_text()).replace('Chapter', '').strip()
        if roman not in ROMAN:
            continue
        num = ROMAN.index(roman) + 1
        subtitle = norm(h3.get_text()) if h3 else ''
        cbase = os.path.basename(cf)[:-6]
        secs = []
        secfiles = sorted([n for n in z.namelist() if re.match(r'OEBPS/' + cbase + r's\d+\.xhtml$', n)])
        for sf in secfiles:
            ssoup = BeautifulSoup(z.read(sf).decode('utf-8'), 'lxml')
            h2 = ssoup.find('h2', class_='title') or ssoup.find('h2')
            heading = norm(h2.get_text()) if h2 else ''
            # body p excluding those inside titlepage div
            ps = []
            for p in ssoup.find_all('p'):
                if p.find_parent('div', class_='titlepage'):
                    continue
                t = norm(p.get_text())
                if t:
                    ps.append(t)
            sname = 'ch%02ds%02d' % (num, len(secs)+1)
            with open(os.path.join(src, sname + '.txt'), 'w', encoding='utf-8') as f:
                f.write('[[TITLE]] ' + heading + '\n\n')
                f.write('[[HEADING]] ' + heading + '\n\n')
                for i, t in enumerate(ps, 1):
                    f.write('[[P%d]] %s\n\n' % (i, t))
            secs.append({'id': sname, 'heading': heading, 'source_html': os.path.basename(sf), 'paragraphs': len(ps)})
        chapters.append({'num': num, 'roman': roman, 'subtitle': subtitle, 'chapter_html': os.path.basename(cf), 'sections': secs})
    if not chapters:
        print('ERROR: no chapters matched OEBPS/chNN.xhtml with an English Chapter <h1>; this extractor expects the original English EPUB, not the built Chinese EPUB', file=sys.stderr)
        return 1
    meta = {'volume': vol, 'epub': os.path.abspath(epub), 'chapters': chapters}
    with open(os.path.join(outroot, 'meta.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print('vol', vol, 'chapters', len(chapters), 'sections', sum(len(c['sections']) for c in chapters))
    for c in chapters[:3]:
        print(c['num'], c['subtitle'], [s['id'] for s in c['sections']])

if __name__ == '__main__':
    sys.exit(main())
