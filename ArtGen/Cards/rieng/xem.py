# -*- coding: utf-8 -*-
"""Tờ soi tranh thẻ riêng: mỗi hàng một tướng = chân dung trong game (ảnh mẫu 1) + tấm GPT vẽ, để so tướng có đúng hình không.

    py -3 -I ArtGen/Cards/rieng/xem.py [mã tướng ...]     -> xem/soi_<n>.png (3 tướng mỗi tờ)
    py -3 -I ArtGen/Cards/rieng/xem.py --cat              -> xem/cat_<n>.png: ảnh đã cắt (cat/), 4 tướng mỗi tờ, nền tối như thẻ khoá
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAI = os.path.join(HERE, "tai_ve")
CAT = os.path.join(HERE, "cat")
OUT = os.path.join(HERE, "xem")
VAO = os.path.join(HERE, "_vao", "tat_ca.json")


def latest(hid):
    import re
    best, bn = None, -1
    for f in os.listdir(TAI):
        m = re.fullmatch(re.escape(hid) + r"(?:_(\d+))?\.png", f)
        if m and int(m.group(1) or 1) > bn:
            best, bn = f, int(m.group(1) or 1)
    return best


def font(n):
    try:
        return ImageFont.truetype("arial.ttf", n)
    except OSError:
        return ImageFont.load_default()


def soi(rows):
    os.makedirs(OUT, exist_ok=True)
    rows = [h for h in rows if latest(h["hero_id"])]
    per = 3
    for k in range(0, len(rows), per):
        part = rows[k:k + per]
        RW, RH = 410 + 960 + 30, 640 + 40
        page = Image.new("RGB", (RW, RH * len(part)), (255, 255, 255))
        d = ImageDraw.Draw(page)
        for i, h in enumerate(part):
            y = i * RH
            d.text((10, y + 8), f"{h['hero_id']}  ({h['form']}, {h['elem']})", fill=(0, 0, 0), font=font(24))
            por = Image.open(h["portrait"]).convert("RGB")
            por.thumbnail((400, 500))
            page.paste(por, (5, y + 40))
            sh = Image.open(os.path.join(TAI, latest(h["hero_id"]))).convert("RGB").resize((960, 640), Image.LANCZOS)
            page.paste(sh, (420, y + 40))
        p = os.path.join(OUT, f"soi_{k // per + 1}.png")
        page.save(p)
        print(p)


def cat(rows):
    os.makedirs(OUT, exist_ok=True)
    rows = [h for h in rows if all(os.path.exists(os.path.join(CAT, c["id"] + ".png")) for c in h["cards"])]
    per = 4
    for k in range(0, len(rows), per):
        part = rows[k:k + per]
        page = Image.new("RGBA", (3 * 458 + 10, len(part) * 290 + 10), (70, 62, 55, 255))
        for i, h in enumerate(part):
            for j, c in enumerate(h["cards"]):
                im = Image.open(os.path.join(CAT, c["id"] + ".png")).convert("RGBA")
                page.alpha_composite(im, (10 + j * 458, 10 + i * 290))
        p = os.path.join(OUT, f"cat_{k // per + 1}.png")
        page.save(p)
        print(p)


def main(argv):
    rows = json.load(open(VAO, encoding="utf-8"))
    ids = [a for a in argv if not a.startswith("--")]
    if ids:
        rows = [h for h in rows if h["hero_id"] in ids]
    (cat if "--cat" in argv else soi)(rows)


if __name__ == "__main__":
    main(sys.argv[1:])
