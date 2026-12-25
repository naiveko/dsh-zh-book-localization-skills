#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Append container-scoped full-width image overrides to an EPUB's CSS.

Fixes paginated readers that shrink full-width table images because the original
CSS sets max-height: 100% on div.w100 / img.w100. The 100%-width rule is scoped
to images inside the full-page container only, so small inline images in other
pages (e.g. a copyright-page logo using the same class) are not stretched.

Usage:
    python fix_image_layout.py --epub BUILT.epub [--class-name w100]
    python fix_image_layout.py --epub BUILT.epub --class-name imgclr --container-class art
    python fix_image_layout.py --epub BUILT.epub --class-name img1 --container-selector figure
"""
import argparse
import os
import zipfile


def patch_css(css, cls, container_cls=None, container_selector=None):
    if "localized table layout: full-width" in css or "localized image layout: full-width" in css:
        return css, False
    container = container_cls or cls
    marker = "/* localized image layout: full-width, no page-height shrink (%s%s) */" % (
        cls, " in " + container_selector if container_selector else "")
    rules = "\n\n" + marker + "\n"
    if container_selector:
        selector = "%s img.%s" % (container_selector, cls)
    else:
        selector = "div.%s img.%s" % (container, cls)
        if container == cls:
            rules += (
                "div.%s {\n"
                "\tmax-height: none !important;\n"
                "\tline-height: 0 !important;\n"
                "}\n" % cls
            )
    rules += (
        "%s {\n"
        "\twidth: 100%% !important;\n"
        "\theight: auto !important;\n"
        "\tmax-height: none !important;\n"
        "\tdisplay: block !important;\n"
        "\tpage-break-inside: avoid;\n"
        "\tbreak-inside: avoid;\n"
        "}\n" % selector
    )
    css += rules
    return css, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epub", required=True)
    ap.add_argument("--class-name", default="w100", help="图片容器/图片的 class（原书常见为 w100）")
    ap.add_argument("--container-class", default="", help="只对 div.<container-class> 内的 img.<class-name> 应用满宽规则；留空则默认与 --class-name 相同")
    ap.add_argument("--container-selector", default="", help="任意 CSS 容器选择器（如 figure），优先于 --container-class；用于图片放在 figure 等非 div 容器的书")
    args = ap.parse_args()
    cls = args.class_name.lstrip(".")
    container = args.container_class.lstrip(".") or cls
    container_selector = args.container_selector.strip() or None

    with zipfile.ZipFile(args.epub) as z:
        infos = z.infolist()
        payloads = {i.filename: z.read(i.filename) for i in infos}

    targets = []
    for name in payloads:
        if not name.lower().endswith(".css"):
            continue
        try:
            css = payloads[name].decode("utf-8")
        except UnicodeDecodeError:
            continue
        if ("." + cls) not in css:
            continue
        new_css, changed = patch_css(css, cls, container, container_selector)
        if changed:
            payloads[name] = new_css.encode("utf-8")
            targets.append(name)

    if not targets:
        print("no CSS matched .%s (or already patched)" % cls)
        return 0

    tmp = args.epub + ".tmp"
    with zipfile.ZipFile(tmp, "w") as zout:
        for item in infos:
            zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            zi.compress_type = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, payloads[item.filename])
    os.replace(tmp, args.epub)
    print("layout css patched:", len(targets), "->", ", ".join(targets))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())