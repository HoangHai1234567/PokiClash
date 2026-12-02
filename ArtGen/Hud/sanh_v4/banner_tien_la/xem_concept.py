# -*- coding: utf-8 -*-
"""Tờ xem 3 concept banner Cầu Gai: mỗi concept cắt đúng cửa sổ y 286..738, thu về 1020 px ngang, xếp dọc, nhãn A / B / C.
Phần khung game che (7% trái tràn khỏi màn, tam giác dưới phải sau mép xiên) phủ tối nhẹ + nét đứt để người dùng thấy chỗ bị cắt.

    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/xem_concept.py [a=concept_a_2.png ...]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(HERE, "xem_concept.jpg")
WIN = (286, 738)
OW = 1020
GAP = 12
NAMES = {"a": "Rodeo bọ tê giác", "b": "Múa lân đêm hội", "c": "Khinh khí cầu bồ công anh"}
FONT = "C:/Windows/Fonts/arialbd.ttf"
# Bản chọn đưa người dùng (2026-12-02): A lượt 4, B lượt 3, C lượt 1 (lý do ở build_concept.py).
PICK = {"a": "concept_a4.png", "b": "concept_b3.png", "c": "concept_c.png"}


def dashed(d, p0, p1, fill, width=2, dash=10):
    (x0, y0), (x1, y1) = p0, p1
    n = max(1, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 // dash))
    for i in range(0, n, 2):
        a, b = i / n, min(1, (i + 1) / n)
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=fill, width=width)


def row(path, code):
    im = Image.open(path).convert("RGB")
    if im.size != (1536, 1024):
        im = im.resize((1536, 1024), Image.LANCZOS)
    im = im.crop((0, WIN[0], 1536, WIN[1])).resize((OW, round(OW * (WIN[1] - WIN[0]) / 1536)), Image.LANCZOS)
    w, h = im.size
    shade = Image.new("L", im.size, 0)
    sd = ImageDraw.Draw(shade)
    hide = round(w * 0.07)
    sd.rectangle([0, 0, hide, h], fill=95)
    sd.polygon([(w, 0), (w, h), (round(w * 0.74), h)], fill=95)
    im = Image.composite(Image.new("RGB", im.size, (20, 14, 30)), im, shade)
    d = ImageDraw.Draw(im)
    dashed(d, (hide, 0), (hide, h), (255, 255, 255))
    dashed(d, (w, 0), (round(w * 0.74), h), (255, 255, 255))
    f = ImageFont.truetype(FONT, 40)
    fs = ImageFont.truetype(FONT, 20)
    d.rounded_rectangle([10, 10, 66, 66], radius=10, fill=(20, 14, 30), outline=(255, 255, 255), width=3)
    d.text((38, 39), code.upper(), font=f, fill=(255, 255, 255), anchor="mm")
    label = NAMES.get(code, "")
    tw = d.textlength(label, font=fs)
    d.rounded_rectangle([74, 22, 74 + tw + 18, 54], radius=8, fill=(20, 14, 30))
    d.text((83, 38), label, font=fs, fill=(255, 255, 255), anchor="lm")
    return im


def main(args):
    pick = dict(PICK)
    pick.update({k: v for k, v in (a.split("=", 1) for a in args if "=" in a)})
    rows = []
    for code in "abc":
        p = os.path.join(TAI, pick.get(code, f"concept_{code}.png"))
        if not os.path.exists(p):
            print("thiếu", p)
            continue
        rows.append(row(p, code))
    if not rows:
        return
    h = sum(r.height for r in rows) + GAP * (len(rows) + 1)
    sheet = Image.new("RGB", (OW + 2 * GAP, h), (20, 14, 30))
    y = GAP
    for r in rows:
        sheet.paste(r, (GAP, y))
        y += r.height + GAP
    sheet.save(OUT, quality=90)
    print(OUT, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1:])
