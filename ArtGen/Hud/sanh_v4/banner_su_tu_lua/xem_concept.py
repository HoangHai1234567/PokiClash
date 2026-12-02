# -*- coding: utf-8 -*-
"""Tờ xem 3 concept banner Tiểu Quỷ Lava: mỗi concept cắt đúng cửa sổ y 286..738, thu về 1020 px ngang, xếp dọc, nhãn A / B / C.
Vạch đứt mảnh đánh dấu khung game hình thang: mép trái khuất (7 %) và mép phải xiên (góc trên phải xuống 74 % bề ngang ở đáy).

    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/xem_concept.py [a=concept_a.png b=... c=...]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(HERE, "xem_concept.jpg")
WIN = (286, 738)
TW = 1020
GAP = 14
INK = (24, 18, 30)


def dashed(d, p0, p1, color, width=2, dash=12, gap=9):
    (x0, y0), (x1, y1) = p0, p1
    n = max(1, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 / (dash + gap)))
    for i in range(n):
        a, b = i / n, (i + dash / (dash + gap)) / n
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=color, width=width)


def main(args):
    pick = {"a": "concept_a.png", "b": "concept_b.png", "c": "concept_c.png"}
    for a in args:
        k, v = a.split("=", 1)
        pick[k] = v
    rows = []
    for k in "abc":
        im = Image.open(os.path.join(TAI, pick[k])).convert("RGB")
        if im.size != (1536, 1024):
            im = im.resize((1536, 1024), Image.LANCZOS)
        crop = im.crop((0, WIN[0], 1536, WIN[1]))
        th = round(crop.height * TW / crop.width)
        rows.append((k, crop.resize((TW, th), Image.LANCZOS)))
    H = sum(r.height for _, r in rows) + GAP * (len(rows) + 1)
    sheet = Image.new("RGB", (TW + 2 * GAP, H), INK)
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arialbd.ttf", 30)
    except OSError:
        font = ImageFont.load_default()
    y = GAP
    for k, r in rows:
        sheet.paste(r, (GAP, y))
        w, h = r.size
        xl = GAP + round(w * 0.07)
        dashed(d, (xl, y), (xl, y + h), (255, 255, 255))
        dashed(d, (GAP + w - 1, y), (GAP + round(w * 0.74), y + h), (255, 255, 255))
        d.rounded_rectangle((GAP + 8, y + 8, GAP + 52, y + 50), 8, fill=INK)
        d.text((GAP + 30, y + 29), k.upper(), fill=(255, 236, 200), font=font, anchor="mm")
        y += h + GAP
    sheet.save(OUT, quality=90)
    print(OUT, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1:])
