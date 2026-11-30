# -*- coding: utf-8 -*-
"""Đưa ảnh thẻ tướng (tai_ve/<dạng>_the.png, Codex vẽ theo gói build_the.py) vào game: cắt khung 4:5 của thẻ (ảnh 1024x1536 lấy giữa
y 128..1408; ảnh đã 4:5 thì giữ cả), thu về 384x480, lưu Assets/03 Art/HeroCards/Resources/HeroCards/<dạng>.png. Game nạp bằng
HeroArt.Card (PokiArt.LoadSprite("HeroCards/<dạng>")), HeroTile phủ ảnh lên phần trên thẻ khi tướng đã có.

    py -3 -I ArtGen/Heroes/the_tuong/dua_vao_game.py [dạng ...]     (không ghi dạng: mọi ảnh trong tai_ve/)
    ảnh khác bản đầu: tai_ve/<dạng>_the_2.png ... thì ghi rõ: dạng=tên_file, ví dụ ti_tach_1=ti_tach_1_the_2
"""
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards")
SIZE = (384, 480)  # 4:5; ô ảnh trên thẻ ~278 x 300 điểm (máy 1080 ngang ~1:1, máy 1440 phóng nhẹ)


def window(im):
    w, h = im.size
    nh = round(w * 5 / 4)
    if abs(h - nh) <= 4:
        return im
    if h > nh:  # ảnh dọc cao hơn 4:5 (1024x1536): lấy giữa
        top = (h - nh) // 2
        return im.crop((0, top, w, top + nh))
    nw = round(h * 4 / 5)  # rộng hơn 4:5: lấy giữa theo ngang
    left = (w - nw) // 2
    return im.crop((left, 0, left + nw, h))


def main(args):
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    if args:
        for a in args:
            form, _, src = a.partition("=")
            jobs.append((form, (src or form + "_the") + ".png"))
    else:
        for f in sorted(os.listdir(TAI)):
            if f.endswith("_the.png"):
                jobs.append((f[:-len("_the.png")], f))
    for form, src in jobs:
        im = Image.open(os.path.join(TAI, src)).convert("RGB")
        out = window(im).resize(SIZE, Image.LANCZOS)
        dst = os.path.join(OUT, form + ".png")
        out.save(dst, optimize=True)
        print(f"{src} {im.size} -> {dst}")


if __name__ == "__main__":
    main(sys.argv[1:])
