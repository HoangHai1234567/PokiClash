# -*- coding: utf-8 -*-
"""Tờ xem 3 concept banner Thiết Tinh Nhi: mỗi concept cắt đúng cửa sổ y 286..738, thu về 1020 px ngang, đặt khung xiên thật của game
(Assets/03 Art/Hud/v4/khung_xien.png, chỉ đọc) lên trên; phần ngoài khung để mờ tối cho thấy chỗ bị cắt, 7 % trái (tràn khỏi màn ở sảnh)
cũng mờ. Nhãn A / B / C ở góc trái.

    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/xem_concept.py [a=tên_ảnh b=... c=...]   -> xem_concept.jpg
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
KHUNG = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4", "khung_xien.png")
MAT = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4", "mat_xien.png")
WIN = (286, 738)
W, H = 1020, 300
GAP, PAD = 16, 16


def row(path, label):
    im = Image.open(path).convert("RGB")
    if im.size != (1536, 1024):
        im = im.resize((1536, 1024), Image.LANCZOS)
    art = im.crop((0, WIN[0], 1536, WIN[1])).resize((W, H), Image.LANCZOS)
    hole = Image.open(MAT).getchannel("A").resize((W, H), Image.LANCZOS)
    dim = Image.new("RGB", (W, H), (20, 16, 28))
    out = Image.composite(art, Image.blend(art, dim, 0.62), hole)
    left = int(W * 0.07)
    out.paste(Image.blend(out.crop((0, 0, left, H)), dim.crop((0, 0, left, H)), 0.45), (0, 0))
    frame = Image.open(KHUNG).convert("RGBA").resize((W, H), Image.LANCZOS)
    out = out.convert("RGBA")
    out.alpha_composite(frame)
    d = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("arialbd.ttf", 40)
    except OSError:
        font = ImageFont.load_default()
    d.rounded_rectangle((10, 10, 62, 62), 10, fill=(255, 244, 214), outline=(58, 42, 30), width=4)
    d.text((36, 37), label, font=font, fill=(58, 42, 30), anchor="mm")
    return out.convert("RGB")


def main(args):
    pick = dict(a.split("=", 1) for a in args if "=" in a)
    rows = []
    for code in "abc":
        name = pick.get(code, f"concept_bo_cap_{code}.png")
        p = os.path.join(TAI, name)
        if os.path.exists(p):
            rows.append(row(p, code.upper()))
        else:
            print("thiếu", p)
    sheet = Image.new("RGB", (W + 2 * PAD, PAD + len(rows) * (H + GAP)), (24, 20, 32))
    for k, r in enumerate(rows):
        sheet.paste(r, (PAD, PAD + k * (H + GAP)))
    out = os.path.join(HERE, "xem_concept.jpg")
    sheet.save(out, quality=90)
    print(out, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1:])
