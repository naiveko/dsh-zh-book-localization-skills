#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Swap OEBPS images/* (or OEBPS/image/*) inside a built EPUB with localized images.

Usage:
    python replace_images.py --epub <built.epub> --images <dir with same filenames>
"""
import argparse
import os
import zipfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epub", required=True)
    ap.add_argument("--images", required=True)
    args = ap.parse_args()

    img_dir = args.images
    names = sorted(os.listdir(img_dir))
    epub = args.epub
    tmp = epub + ".tmp"

    replaced = 0
    with zipfile.ZipFile(epub) as z, zipfile.ZipFile(tmp, "w") as zout:
        for item in z.infolist():
            data = z.read(item.filename)
            base = os.path.basename(item.filename)
            if ((("/images/" in "/" + item.filename or "/image/" in "/" + item.filename)
                    or item.filename.lower() in ("cover.jpeg", "cover.jpg"))
                    and item.filename.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp"))
                    and base in names):
                with open(os.path.join(img_dir, base), "rb") as f:
                    data = f.read()
                replaced += 1
            zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            if item.filename == "mimetype":
                zi.compress_type = zipfile.ZIP_STORED
            else:
                zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    os.replace(tmp, epub)
    print("replaced images:", replaced, "->", pdf_ok(epub))


def pdf_ok(path):
    return path


if __name__ == "__main__":
    main()