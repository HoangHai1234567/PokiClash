# -*- coding: utf-8 -*-
"""Tờ xem 3 concept banner Sọ Thạch Nhi: mỗi concept cắt đúng cửa sổ y 286..738, thu về 1020 x 300, xếp dọc, nhãn A / B / C ở cột
trái. Phần khung game che (góc dưới phải sau mép xiên, theo mặt nạ Assets/03 Art/Hud/v4/mat_xien.png; ~7 % trái tràn khỏi màn ở sảnh)
tô mờ nhẹ để người dùng thấy bố cục trong khung.

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/xem_concept.py [a=concept_a.png b=... c=...]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
MASK = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4", "mat_xien.png")
OUT = os.path.join(HERE, "xem_concept.jpg")
WIN = (286, 738)
W, H, M, GAP = 1020, 300, 70, 16


def font(sz):
    for f in ("segoeuib.ttf", "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def panel(path):
    im = Image.open(path).convert("RGB")
    if im.size != (1536, 1024):
        im = im.resize((1536, 1024), Image.LANCZOS)
    im = im.crop((0, WIN[0], 1536, WIN[1])).resize((W, H), Image.LANCZOS)
    a = np.asarray(Image.open(MASK).getchannel("A").resize((W, H), Image.LANCZOS), dtype=np.float32) / 255.0
    a[:, : int(W * 0.07)] *= 0.55  # phần trái tràn khỏi màn ở sảnh
    k = 0.55 + 0.45 * a  # ngoài khung tối đi còn 55 %
    arr = np.asarray(im, dtype=np.float32) * k[..., None]
    out = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    x7 = int(W * 0.07)
    for y in range(0, H, 14):
        d.line((x7, y, x7, y + 7), fill=(255, 255, 255), width=1)
    return out


def main(args):
    pick = {"a": "concept_a.png", "b": "concept_b.png", "c": "concept_c.png"}
    for s in args:
        k, v = s.split("=", 1)
        pick[k] = v
    codes = [c for c in "abc" if os.path.exists(os.path.join(TAI, pick[c]))]
    sheet = Image.new("RGB", (M + W + GAP, GAP + len(codes) * (H + GAP)), (28, 22, 34))
    d = ImageDraw.Draw(sheet)
    f = font(54)
    for i, c in enumerate(codes):
        y = GAP + i * (H + GAP)
        sheet.paste(panel(os.path.join(TAI, pick[c])), (M, y))
        d.text((M // 2, y + H // 2), c.upper(), fill=(255, 240, 210), font=f, anchor="mm")
    sheet.save(OUT, quality=90)
    print(OUT, sheet.size, {c: pick[c] for c in codes})


if __name__ == "__main__":
    main(sys.argv[1:])
