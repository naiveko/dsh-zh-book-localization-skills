#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Scan translated run-books text for marker, style and terminology defects.

Usage:
    python lint_translation.py --translated epub_work/translated \
        [--glossary glossary.tsv] [--allow-file allow_latin.txt] [--manifest manifest.json] \
        [--verbatim 21_sec21.txt ...]

Exit code 0 = no errors (warnings may still be present and need review).
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _epub_common import (  # noqa: E402
    HINT_MARKERS, HINT_ROW, HINT_TABLE, HINT_TABLE_END,
    load_glossary, parse_translated_text, strip_inline_markup,
)

# Units and abbreviations that may stay in Latin letters in the Chinese body.
# Book-specific extras (zone letters E/M/T/I/R, SOS, VDOT, ...) go to allow_latin.txt.
DEFAULT_LATIN_OK = {
    "km", "kmh", "kph", "m", "cm", "mm", "kg", "g", "mg", "lb", "lbs", "oz",
    "mi", "yd", "ft", "min", "mins", "sec", "secs", "hr", "hrs", "kcal", "kj",
    "ml", "bpm", "vo2max", "vvo2max", "hrmax", "hrr", "hrv", "1rm", "rpe",
    "maf", "doms", "itbs", "bmi", "bmd", "hiit", "trimp", "atp", "ph", "am",
    "pm", "pr", "pb", "gps", "lsd", "5k", "10k", "15k", "21k", "42k", "50k", "k",
}

LATIN_TOKEN_RE = re.compile(r"\d*[A-Za-z][A-Za-z0-9]*")
MIXED_PRONOUN = re.compile(r"他[/／]她|她[/／]他|他或她|她或他|他（她）|她（他）|他\(她\)|她\(他\)|他她们")
PROMO = re.compile(r"https?://|www\.|z-library|z-lib\b|1lib\b|epubbooks|\.com\b|\.net\b|\.org\b|\.sk\b", re.I)
TITLE_CYCLING = re.compile(
    r"(?:这位|那位)(?:教练|专家|博士|教授|作者|医生|医师|营养师|运动员|选手|跑者|冠军|"
    r"研究者|科学家|学者|训练师|大师|传奇|先生|女士)"
)
CLASSICAL = re.compile(r"乃父|乃兄|(?<!高)乃(?!至)|(?<!既)遂|亦(?!即)|矣|焉|哉|曰")
HALF_PUNCT = re.compile(r"[\u4e00-\u9fff][,;:!?]|[,;:!?][\u4e00-\u9fff]")
STRAIGHT_QUOTE = re.compile(r"[\"'][\u4e00-\u9fff]|[\u4e00-\u9fff][\"']")
# 中文与拉丁字母、阿拉伯数字、百分号之间不应有空格（数值与拉丁单位符号之间如 400 IU 除外，因为两侧都不是汉字）
CJK_LATIN_SPACE = re.compile(r"[\u4e00-\u9fff][ \u00a0]+[A-Za-z0-9%]|[A-Za-z0-9%][ \u00a0]+[\u4e00-\u9fff]")
# 列举序号 a) / b) / d) 与后面的中文之间不应有空格
ENUM_CJK_SPACE = re.compile(r"[A-Za-z0-9]\)[ \u00a0]+[\u4e00-\u9fff]")
# 方括号里只有一个汉字，通常是占位符/编辑插入记号样式
PLACEHOLDER_BRACKET = re.compile(r"\[[\u4e00-\u9fff]{1,4}\]")
SENT_SPLIT = re.compile(r"[。！？!?]+")
SUBSCRIPT_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹", "01234567890123456789")


def split_variants(value):
    return [v.strip() for v in re.split(r"[;；、]", value or "") if v.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--translated", default=os.path.join("epub_work", "translated"))
    ap.add_argument("--glossary", default="glossary.tsv")
    ap.add_argument("--allow-file", default="allow_latin.txt")
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--verbatim", nargs="*", default=[],
                    help="文件名列表：这些文件按学术惯例保留原文（如参考文献），跳过文风/拉丁词检查，仍校验标记序列与编号")
    ap.add_argument("--max-warnings", type=int, default=80)
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.translated, "*.txt")))
    if not files:
        print("ERROR: no .txt files in", args.translated)
        return 2
    verbatim_names = {os.path.basename(p) for p in args.verbatim}

    latin_ok = set(DEFAULT_LATIN_OK)
    if args.allow_file and os.path.exists(args.allow_file):
        raw = open(args.allow_file, encoding="utf-8-sig").read()
        # 按行解析：整行注释和行尾 # 注释都不进入白名单
        for line in raw.splitlines():
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            for tok in re.split(r"[\s,，]+", line):
                tok = tok.strip().lower()
                if tok:
                    latin_ok.add(tok)

    glossary_rows = []
    if args.glossary and os.path.exists(args.glossary):
        glossary_rows, fields = load_glossary(args.glossary)
        missing_cols = [c for c in ("original", "zh", "category", "note", "forbidden") if c not in fields]
        if missing_cols:
            print("WARNING: glossary missing columns:", ", ".join(missing_cols))
    elif args.glossary:
        print("WARNING: glossary not found:", args.glossary)

    forbidden_map = []
    for r in glossary_rows:
        zh = (r.get("zh") or "").strip()
        for v in split_variants(r.get("forbidden")):
            forbidden_map.append((v, zh))

    manifest_blocks = {}
    if args.manifest and os.path.exists(args.manifest):
        with open(args.manifest, encoding="utf-8") as f:
            man = json.load(f)
        for d in man.get("docs", []):
            if d.get("txt"):
                manifest_blocks[d["txt"]] = d.get("blocks", [])

    errors = []
    warnings = []
    block_count = 0
    for path in files:
        name = os.path.basename(path)
        raw_text = open(path, encoding="utf-8").read().replace("\r\n", "\n").replace("\r", "\n")
        blocks, hints, perrs = parse_translated_text(raw_text)
        for ln, msg in perrs:
            errors.append((name, "line %d: %s" % (ln, msg)))
        block_count += len(blocks)

        # marker sequence vs manifest
        if manifest_blocks:
            expect = manifest_blocks.get(name)
            if expect is None:
                warnings.append((name, "not listed in manifest"))
            elif [m for m, _ in blocks] != expect:
                errors.append((name, "marker sequence differs from manifest"))

        # numbering per unit type
        nums = {}
        for m, _ in blocks:
            mm = re.match(r"^(P|LI|CELL|CAP)(\d+)$", m)
            if mm:
                nums.setdefault(mm.group(1), []).append(int(mm.group(2)))
        for key, seq in nums.items():
            if seq != list(range(1, len(seq) + 1)):
                errors.append((name, "%s 编号不是从 1 连续递增: %s..." % (key, seq[:12])))

        # hint balance
        depth = 0
        for ln, h in hints:
            if h == HINT_TABLE:
                depth += 1
            elif h == HINT_ROW:
                if depth == 0:
                    warnings.append((name, "line %d: [[ROW]] 不在 [[TABLE]] 内" % ln))
            elif h == HINT_TABLE_END:
                depth -= 1
                if depth < 0:
                    warnings.append((name, "line %d: 多余的 [[/TABLE]]" % ln))
                    depth = 0
        if depth:
            warnings.append((name, "[[TABLE]] 未闭合 x%d" % depth))

        # verbatim files: markdown-style reference lists kept in the source language
        if name in verbatim_names:
            for idx, (marker, text) in enumerate(blocks):
                if not text.strip():
                    errors.append((name, "block %d [[%s]]: 空译文块" % (idx + 1, marker)))
            continue

        # text checks per block
        for idx, (marker, text) in enumerate(blocks):
            check = strip_inline_markup(text)
            norm = check.translate(SUBSCRIPT_MAP)

            # latin residue
            bad_tokens = sorted({t for t in LATIN_TOKEN_RE.findall(norm) if t.lower() not in latin_ok})
            if bad_tokens:
                errors.append((name, "block %d [[%s]]: 未译/未登记拉丁词 %s | %s" %
                               (idx + 1, marker, ",".join(bad_tokens), text[:70])))

            if MIXED_PRONOUN.search(check):
                errors.append((name, "block %d [[%s]]: 混合人称 | %s" % (idx + 1, marker, text[:70])))
            if PROMO.search(check):
                errors.append((name, "block %d [[%s]]: 推广/链接/站名 | %s" % (idx + 1, marker, text[:70])))
            for variant, zh in forbidden_map:
                if variant in check:
                    errors.append((name, "block %d [[%s]]: 禁用译法 '%s'（应用 '%s'）| %s" %
                                   (idx + 1, marker, variant, zh, text[:60])))

            m = TITLE_CYCLING.search(check)
            if m:
                warnings.append((name, "block %d [[%s]]: 头衔轮换 '%s' | %s" %
                                 (idx + 1, marker, m.group(0), text[:70])))
            for m in CLASSICAL.finditer(check):
                warnings.append((name, "block %d [[%s]]: 文言疑似 '%s' | ...%s..." %
                                 (idx + 1, marker, m.group(0),
                                  text[max(0, m.start() - 10):m.start() + 16])))
            if HALF_PUNCT.search(check):
                warnings.append((name, "block %d [[%s]]: 半角标点 | %s" % (idx + 1, marker, text[:70])))
            if STRAIGHT_QUOTE.search(check):
                warnings.append((name, "block %d [[%s]]: 英文直引号 | %s" % (idx + 1, marker, text[:70])))
            sm = CJK_LATIN_SPACE.search(check)
            if sm:
                errors.append((name, "block %d [[%s]]: 中文与拉丁/数字间有空格 '%s' | %s" %
                               (idx + 1, marker, sm.group(0), text[:70])))
            em = ENUM_CJK_SPACE.search(check)
            if em:
                errors.append((name, "block %d [[%s]]: 序号后多余空格 '%s' | %s" %
                               (idx + 1, marker, em.group(0), text[:70])))
            pm = PLACEHOLDER_BRACKET.search(check)
            if pm:
                warnings.append((name, "block %d [[%s]]: 方括号占位符样式 '%s' | %s" %
                                 (idx + 1, marker, pm.group(0), text[:70])))

            if marker.startswith(("P", "LI", "CAP")):
                for s in SENT_SPLIT.split(check):
                    s = s.strip()
                    if 0 < len(s) <= 4 and not re.search(r"[，,：:；;“”‘’《》—…、]", s):
                        warnings.append((name, "block %d [[%s]]: 疑似电报体短句 '%s' | %s" %
                                         (idx + 1, marker, s, text[:60])))

    print("files:", len(files), " blocks:", block_count,
          " verbatim:", len(verbatim_names & {os.path.basename(p) for p in files}))
    print("glossary rows:", len(glossary_rows), " forbidden variants:", len(forbidden_map))
    print("allow latin tokens:", len(latin_ok))
    print("errors:", len(errors))
    for name, msg in errors[:args.max_warnings]:
        print("  ERROR", name, msg)
    if len(errors) > args.max_warnings:
        print("  ... %d more errors" % (len(errors) - args.max_warnings))
    print("warnings:", len(warnings))
    for name, msg in warnings[:args.max_warnings]:
        print("  WARN", name, msg)
    if len(warnings) > args.max_warnings:
        print("  ... %d more warnings" % (len(warnings) - args.max_warnings))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())