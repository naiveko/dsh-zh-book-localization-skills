#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Normalize Chinese/Latin typography in epub_work/translated/*.txt.

Rule: no spaces between Chinese characters and Latin letters / digits / %,
no space after enumeration labels such as a) / b) before Chinese.
Spaces inside English phrases, between numbers and Latin units (400 IU),
after list numbers (1. ) and after (c) are left untouched.

Usage:
    python fix_typography.py --translated epub_work/translated            # dry run
    python fix_typography.py --translated epub_work/translated --apply    # edit + backup
    python fix_typography.py --translated ... --apply --join "MAF 180=MAF180"
"""
import argparse
import glob
import os
import re
import shutil

LINE_RE = re.compile(r"^(\[\[[^\]]+\]\] ?)(.*)$")

CJK_ALNUM_1 = re.compile(r"(?<=[\u4e00-\u9fff]) +(?=[A-Za-z0-9])")
CJK_ALNUM_2 = re.compile(r"(?<=[A-Za-z0-9]) +(?=[\u4e00-\u9fff])")
CJK_PCT_1 = re.compile(r"(?<=[\u4e00-\u9fff]) +(?=%)")
CJK_PCT_2 = re.compile(r"(?<=%) +(?=[\u4e00-\u9fff])")
ENUM_CJK = re.compile(r"(?<=[A-Za-z0-9]\))( +)(?=[\u4e00-\u9fff])")


def fix_body(s, joins):
    n = 0
    s, k = CJK_ALNUM_1.subn("", s); n += k
    s, k = CJK_ALNUM_2.subn("", s); n += k
    s, k = CJK_PCT_1.subn("", s); n += k
    s, k = CJK_PCT_2.subn("", s); n += k
    s, k = ENUM_CJK.subn("", s); n += k
    for old, new in joins:
        if old in s:
            n += s.count(old)
            s = s.replace(old, new)
    return s, n


def parse_join(spec):
    if "=" not in spec:
        raise argparse.ArgumentTypeError("--join 需要 OLD=NEW 形式: %r" % spec)
    return tuple(spec.split("=", 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--translated", default=os.path.join("epub_work", "translated"))
    ap.add_argument("--apply", action="store_true", help="写回文件（默认只预览）")
    ap.add_argument("--backup", default=None,
                    help="改前备份目录，默认 <translated>_before_typography")
    ap.add_argument("--join", action="append", type=parse_join, default=[],
                    help="额外术语连写替换，可重复：--join \"MAF 180=MAF180\"")
    ap.add_argument("--samples", type=int, default=12)
    args = ap.parse_args()

    trans = args.translated
    if not os.path.isdir(trans):
        raise SystemExit("找不到译文目录: " + trans)
    backup = args.backup or (os.path.normpath(trans) + "_before_typography")

    files = sorted(glob.glob(os.path.join(trans, "*.txt")))
    total = changed_files = 0
    samples = []
    for path in files:
        raw = open(path, encoding="utf-8").read()
        out_lines = []
        file_n = 0
        for line in raw.splitlines():
            m = LINE_RE.match(line)
            if not m:
                out_lines.append(line)
                continue
            prefix, body = m.group(1), m.group(2)
            new_body, k = fix_body(body, args.join)
            if k:
                file_n += k
                if len(samples) < args.samples:
                    samples.append((os.path.basename(path), body, new_body))
            out_lines.append(prefix + new_body)
        new_raw = "\n".join(out_lines) + ("\n" if raw.endswith("\n") else "")
        if file_n:
            changed_files += 1
            total += file_n
            if args.apply:
                os.makedirs(backup, exist_ok=True)
                shutil.copy2(path, os.path.join(backup, os.path.basename(path)))
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new_raw)
    print(("APPLIED" if args.apply else "DRY-RUN"),
          "files changed:", changed_files, "edits:", total)
    if args.apply and total:
        print("backup:", backup)
    for name, old, new in samples:
        print("-", name)
        print("  OLD:", old[:110])
        print("  NEW:", new[:110])


if __name__ == "__main__":
    main()