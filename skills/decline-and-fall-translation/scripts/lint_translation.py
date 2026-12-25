#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Scan translated Decline and Fall text for known style and term defects.

Usage:
    python lint_translation.py [--translated DIR] [--glossary TSV]

Set GIBBON_ROOT to the project data root to use the conventional paths; an
explicit --translated (and optionally --glossary) overrides the default.
Exit code 0 = no errors (warnings may still be present).
"""
import argparse
import csv
import glob
import os
import re
import sys

PROJECT_ROOT = os.environ.get("GIBBON_ROOT", "")
WORKSPACE = os.path.join(PROJECT_ROOT, "项目工作区") if PROJECT_ROOT else ""

MIXED_PRONOUN = re.compile(r"他\/她|她\/他|他或她|她或他|他（她）|她（他）|他\(她\)|她\(他\)|他她们")
PROMO = re.compile(r"https?://|www\.|epubbooks|\.com\b|\.net\b|\.org\b", re.I)
TITLE_CYCLING = re.compile(r"(?:这位|那位)(?:皇帝|君主|王子|将军|暴君|统帅|国王|女王|恺撒|奥古斯都)")
CLASSICAL = re.compile(r"乃父|乃兄|(?<!高)乃(?!至)|(?<!既)遂|亦(?!即)|矣|焉|哉|曰")
# “犹太会堂”与《启示录》固定译语“撒旦的会堂”不是半文半白的“聚会场所”用法。
HALF_SYNAGOGUE = re.compile(r"(?<!犹太)(?<!撒旦的)会堂")
SENT_SPLIT = re.compile(r"[。！？!?]+")


def strip_markers(line):
    if line.startswith("[[TITLE]] ") or line.startswith("[[HEADING]] "):
        return ""
    m = re.match(r"^\[\[P\d+\]\]\s*(.*)$", line)
    return m.group(1) if m else line


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--translated")
    ap.add_argument("--glossary")
    args = ap.parse_args()
    if not args.translated:
        if not WORKSPACE:
            ap.error("请用 --translated 指定译文目录，或设置 GIBBON_ROOT 环境变量指向项目资料根目录")
        args.translated = os.path.join(WORKSPACE, "epub_work", "translated")
    if not args.glossary:
        args.glossary = os.path.join(WORKSPACE, "glossary.tsv") if WORKSPACE else ""

    files = sorted(glob.glob(os.path.join(args.translated, "*.txt")))
    if not files:
        print("ERROR: no .txt files in", args.translated)
        return 2

    errors = []
    warnings = []
    for path in files:
        name = os.path.basename(path)
        raw = open(path, encoding="utf-8").read().replace("\r\n", "\n").replace("\r", "\n")
        # paragraph numbering sequence
        nums = [int(x) for x in re.findall(r"^\[\[P(\d+)\]\]", raw, re.M)]
        if nums != list(range(1, len(nums) + 1)):
            errors.append((name, "paragraph numbering is not sequential: %s" % nums[:20]))
        for ln, line in enumerate(raw.split("\n"), 1):
            body = strip_markers(line).strip()
            if not body:
                continue
            if re.search(r"[A-Za-z]", body):
                errors.append((name, "line %d: Latin letters: %s" % (ln, body[:80])))
            if MIXED_PRONOUN.search(body):
                errors.append((name, "line %d: mixed pronoun: %s" % (ln, body[:80])))
            if PROMO.search(body):
                errors.append((name, "line %d: promo/URL/site: %s" % (ln, body[:80])))
            m = TITLE_CYCLING.search(body)
            if m:
                warnings.append((name, "line %d: title cycling '%s': %s" % (ln, m.group(0), body[:90])))
            m = HALF_SYNAGOGUE.search(body)
            if m:
                warnings.append((name, "line %d: standalone 会堂: %s" % (ln, body[:90])))
            for m in CLASSICAL.finditer(body):
                # “圣哉”是《三圣颂》（Trisagion）固定礼仪用语，不是文白夹杂。
                if m.group(0) == "哉" and m.start() > 0 and body[m.start() - 1] == "圣":
                    continue
                warnings.append((name, "line %d: classical-looking '%s': ...%s..." % (
                    ln, m.group(0), body[max(0, m.start() - 12):m.start() + 18])))
            # very short sentences are only a heuristic; ignore headings/quotes
            for s in SENT_SPLIT.split(body):
                # 编者按语常用全角方括号包住整段；括号本身不是独立短句。
                # 先剥离句段两端的方括号，避免把单独的“］”误报为残句。
                raw_seg = s.strip()
                # 第六卷沿用的 [数字] 是源文即有的脚注引用锚点，不是残句或正文数字。
                if re.fullmatch(r"[［\[]\s*\d+\s*[］\]]", raw_seg):
                    continue
                s = raw_seg.strip("［］[]").strip()
                if not s:
                    continue
                # 源文脚注锚点单独成为句段时只是结构性的 *，不是残句。
                if re.fullmatch(r"\*+", s):
                    continue
                # 各卷末尾的“第N卷终”是固定结构标记，不是残句。
                if re.fullmatch(r"第[一二三四五六七八九十百]+卷(?:终|完)", s):
                    continue
                if 0 < len(s) <= 4 and not re.search(r"[，,：:；;“”‘’《》—…]", s):
                    warnings.append((name, "line %d: short sentence '%s': %s" % (ln, s, body[:90])))

    print("files:", len(files))
    print("errors:", len(errors))
    for name, msg in errors:
        print("  ERROR", name, msg)
    print("warnings:", len(warnings))
    for name, msg in warnings[:80]:
        print("  WARN", name, msg)
    if len(warnings) > 80:
        print("  ... %d more warnings" % (len(warnings) - 80))
    if args.glossary and os.path.exists(args.glossary):
        rows = list(csv.DictReader(open(args.glossary, encoding="utf-8"), delimiter="\t"))
        print("glossary rows:", len(rows))
    else:
        warnings.append((os.path.basename(args.glossary), "glossary not found"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
