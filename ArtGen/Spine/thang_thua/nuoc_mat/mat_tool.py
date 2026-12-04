# -*- coding: utf-8 -*-
"""Công cụ đánh dấu MẮT của tướng (để vẽ nước mắt khi thua, AolaTears.cs). Ảnh ghi vào thang_thua/xem/mat/, khung ảnh idle
(box, tỉ lệ) ghi vào meta/_<dạng>.json: điểm trong diem_*.json tính theo đúng khung đó.
    py -3 -I mat_tool.py ve <dạng>                         ảnh idle khung 0 cả con (cạnh dài 800 px) có lưới toạ độ → <dạng>.png
    py -3 -I mat_tool.py zoom <dạng> <x> <y> [nửa=50] [k=5]  cận quanh (x, y) (toạ độ ảnh <dạng>.png), lưới 5 px → <dạng>_z.png
    py -3 -I mat_tool.py kt <dạng> <x,y,w> [<x,y,w> ...]    vẽ dấu lên ảnh: chấm đỏ ở (x, y) + vạch ngang dài w → <dạng>_kt.png
Toạ độ luôn tính theo ảnh <dạng>.png (gốc trên trái, y xuống), dù xem ở ảnh zoom.
"""
import glob, json, os, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
META = os.path.join(HERE, "meta")
IMG = os.path.join(HERE, "..", "xem", "mat")  # ảnh nháp (thang_thua/xem: gitignore)
os.makedirs(IMG, exist_ok=True)
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Spine", "mo_xe"))
import atomik_dang as A  # noqa: E402

F = "C:/Windows/Fonts/arial.ttf"
LONG = 800


def find(form):
    ps = glob.glob(os.path.join(PROJ, "Assets", "03 Art", "Heroes", "*", form, form + ".atomik"))
    if not ps:
        sys.exit(f"không thấy {form}")
    return ps[0]


def base(form):
    """ảnh idle khung 0 không lưới + meta (box, sc); có sẵn thì đọc lại."""
    mp = os.path.join(META, f"_{form}.json")
    ip = os.path.join(IMG, f"_{form}.png")
    if os.path.exists(mp) and os.path.exists(ip):
        return Image.open(ip).convert("RGB"), json.load(open(mp))
    J, img, _ = A.load(find(form))
    P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    x0, y0, x1, y1 = A.bounds(P)
    pad = 0.04 * max(x1 - x0, y1 - y0)
    box = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    sc = LONG / max(box[2] - box[0], box[3] - box[1])
    im = A.render(J, img, P, box, sc, bg=(235, 235, 235), ss=2).convert("RGB")
    im.save(ip)
    meta = {"box": box, "sc": sc, "size": im.size}
    json.dump(meta, open(mp, "w"))
    return im, meta


def ve(form):
    im, _ = base(form)
    W, H = im.size
    im = im.copy()
    d = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(F, 12)
    for x in range(0, W, 25):
        d.line([(x, 0), (x, H)], fill=(0, 90, 255, 70 if x % 100 else 150), width=1)
    for y in range(0, H, 25):
        d.line([(0, y), (W, y)], fill=(0, 90, 255, 70 if y % 100 else 150), width=1)
    for x in range(0, W, 100):
        d.text((x + 2, 2), str(x), fill=(200, 0, 0), font=f)
        d.text((x + 2, H - 14), str(x), fill=(200, 0, 0), font=f)
    for y in range(100, H, 100):
        d.text((2, y + 1), str(y), fill=(200, 0, 0), font=f)
        d.text((W - 26, y + 1), str(y), fill=(200, 0, 0), font=f)
    out = os.path.join(IMG, f"{form}.png")
    im.save(out)
    print(out, im.size)


def zoom(form, cx, cy, half=50, k=5):
    im, _ = base(form)
    x0, y0 = int(cx - half), int(cy - half)
    crop = Image.new("RGB", (2 * half, 2 * half), (235, 235, 235))
    crop.paste(im.crop((max(0, x0), max(0, y0), min(im.width, x0 + 2 * half), min(im.height, y0 + 2 * half))),
               (max(0, -x0), max(0, -y0)))
    big = crop.resize((2 * half * k, 2 * half * k), Image.LANCZOS)
    d = ImageDraw.Draw(big, "RGBA")
    f = ImageFont.truetype(F, 13)
    for v in range((x0 // 5) * 5, x0 + 2 * half + 1, 5):
        X = (v - x0) * k
        d.line([(X, 0), (X, big.height)], fill=(0, 90, 255, 60 if v % 10 else 140), width=1)
        if v % 10 == 0:
            d.text((X + 2, 2), str(v), fill=(200, 0, 0), font=f)
    for v in range((y0 // 5) * 5, y0 + 2 * half + 1, 5):
        Y = (v - y0) * k
        d.line([(0, Y), (big.width, Y)], fill=(0, 90, 255, 60 if v % 10 else 140), width=1)
        if v % 10 == 0:
            d.text((2, Y + 1), str(v), fill=(200, 0, 0), font=f)
    out = os.path.join(IMG, f"{form}_z.png")
    big.save(out)
    print(out, big.size, f"vùng x {x0}..{x0 + 2 * half}, y {y0}..{y0 + 2 * half}")


def kt(form, pts):
    im, _ = base(form)
    im = im.copy()
    d = ImageDraw.Draw(im)
    for p in pts:
        x, y, w = p
        d.line([(x - w / 2, y), (x + w / 2, y)], fill=(255, 0, 0), width=2)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 0, 0))
    out = os.path.join(IMG, f"{form}_kt.png")
    im.save(out)
    print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "ve":
        for fm in a[1:]:
            ve(fm)
    elif a[0] == "zoom":
        zoom(a[1], float(a[2]), float(a[3]), int(a[4]) if len(a) > 4 else 50, int(a[5]) if len(a) > 5 else 5)
    elif a[0] == "kt":
        kt(a[1], [tuple(float(v) for v in s.split(",")) for s in a[2:]])
