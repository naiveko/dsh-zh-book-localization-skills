#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract an EPUB's spine documents into paragraph-marker source_txt files.

Usage:
    python extract_epub.py --epub BOOK.epub --out epub_work/source_txt \
        --manifest epub_work/manifest.json

Outputs:
    <out>/NN_slug.txt      one file per spine document that has text blocks
    <manifest>             JSON manifest (block marker sequence per document)
"""
import argparse
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _epub_common import (  # noqa: E402
    element_text, is_xhtml_doc, iter_events, load_spine,
    marker_for_tag, normalized_body, parse_xhtml, zip_member_name,
)


def slugify(href, maxlen=40):
    base = os.path.splitext(os.path.basename(href))[0]
    base = re.sub(r"[^A-Za-z0-9_-]+", "_", base).strip("_")
    return (base or "doc")[:maxlen]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epub", required=True)
    ap.add_argument("--out", required=True, help="output directory for source_txt")
    ap.add_argument("--manifest", required=True, help="output manifest.json path")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    manifest_dir = os.path.dirname(os.path.abspath(args.manifest))
    if manifest_dir:
        os.makedirs(manifest_dir, exist_ok=True)

    with zipfile.ZipFile(args.epub) as z:
        opf_path, spine = load_spine(z)
        manifest = {
            "source_epub": os.path.abspath(args.epub),
            "opf": opf_path,
            "docs": [],
        }
        for doc in spine:
            entry = {
                "spine_index": doc["spine_index"],
                "href": doc["href"],
                "txt": None,
                "blocks": [],
            }
            if not is_xhtml_doc(doc):
                manifest["docs"].append(entry)
                continue
            member = zip_member_name(z, doc["href"])
            if member is None:
                entry["error"] = "missing in zip"
                manifest["docs"].append(entry)
                continue
            root = parse_xhtml(z.read(member))
            body = normalized_body(root)
            counters = {}
            lines = []
            markers = []
            for kind, value in iter_events(body):
                if kind == "hint":
                    lines.append(value)
                    continue
                marker = marker_for_tag(value, counters)
                text = element_text(value)
                lines.append("[[%s]] %s" % (marker, text))
                markers.append(marker)
            if markers:
                name = "%02d_%s.txt" % (doc["spine_index"], slugify(doc["href"]))
                with open(os.path.join(args.out, name), "w", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(lines) + "\n")
                entry["txt"] = name
                entry["blocks"] = markers
            manifest["docs"].append(entry)

    with open(args.manifest, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    docs_with_txt = [d for d in manifest["docs"] if d["txt"]]
    total_blocks = sum(len(d["blocks"]) for d in docs_with_txt)
    print("source docs with text:", len(docs_with_txt), "/", len(manifest["docs"]))
    print("total blocks:", total_blocks)
    print("source_txt:", os.path.abspath(args.out))
    print("manifest:", os.path.abspath(args.manifest))
    return 0


if __name__ == "__main__":
    sys.exit(main())