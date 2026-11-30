# -*- coding: utf-8 -*-
"""Tờ duyệt ảnh thẻ theo hệ: mỗi dạng một ô (chân dung trong game nhỏ ở góc + thẻ mới cắt khung 4:5 như trên thẻ), ghi tên, dạng,
độ hiếm, màu phông; dạng chưa có ảnh để ô trống. Ra tai_ve/_duyet_<hệ>.png.

    py -3 -I ArtGen/Heroes/the_tuong/to_duyet.py [hệ ...]
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
ART = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Resources")
sys.path.insert(0, HERE)
import build_the as B  # noqa: E402
from dua_vao_game import window  # noqa: E402

CW, CH, PAD, TXT = 288, 360, 16, 58
COLS = 6


def font(sz):
    for f in (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def latest(form):
    c = sorted(f for f in os.listdir(TAI) if f.startswith(form + "_the") and f.endswith(".png"))
    return os.path.join(TAI, c[-1]) if c else None


def sheet(elem):
    heroes, _ = B.load()
    bgs = json.load(open(os.path.join(B.MOTA, "_nen.json"), encoding="utf-8"))
    cells = []
    for h in heroes:
        if h["elem"] != elem:
            continue
        for idx, form, fname in B.forms_of(h):
            cells.append((h, idx, form, fname))
    rows = (len(cells) + COLS - 1) // COLS
    W = COLS * (CW + PAD) + PAD
    H = rows * (CH + TXT + PAD) + PAD + 40
    img = Image.new("RGB", (W, H), (238, 230, 214))
    d = ImageDraw.Draw(img)
    f1, f2 = font(20), font(16)
    have = 0
    d.text((PAD, 8), f"Ảnh thẻ hệ {B.ELEM_VI[elem]} ({len(cells)} dạng)", fill=(60, 40, 30), font=font(24))
    for i, (h, idx, form, fname) in enumerate(cells):
        x = PAD + (i % COLS) * (CW + PAD)
        y = 48 + (i // COLS) * (CH + TXT + PAD)
        p = latest(form)
        if p:
            have += 1
            card = window(Image.open(p).convert("RGB")).resize((CW, CH), Image.LANCZOS)
            img.paste(card, (x, y))
        else:
            d.rectangle([x, y, x + CW, y + CH], outline=(150, 130, 110), width=2)
            d.text((x + 90, y + CH // 2), "chưa có", fill=(150, 130, 110), font=f1)
        port = os.path.join(ART, form, form + "_portrait.png")
        if os.path.exists(port):
            th = Image.open(port).convert("RGBA").resize((72, 90), Image.LANCZOS)
            bg = Image.new("RGBA", th.size, (255, 255, 255, 230))
            bg.alpha_composite(th)
            img.paste(bg.convert("RGB"), (x + CW - 76, y + CH - 94))
        bg = bgs[h["id"]]
        d.text((x, y + CH + 4), f"{fname} ({idx}) · {B.RAR_VI.get(h['rarity'], h['rarity'])}", fill=(60, 40, 30), font=f1)
        d.text((x, y + CH + 30), f"{form} · phông {bg['name']}", fill=(110, 90, 70), font=f2)
    out = os.path.join(TAI, f"_duyet_{elem}.png")
    img.save(out)
    print(out, f"{have}/{len(cells)}")
    return out


if __name__ == "__main__":
    for e in sys.argv[1:] or ["hoa", "thuy", "moc", "kim", "tho"]:
        sheet(e)
