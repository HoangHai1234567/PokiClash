# -*- coding: utf-8 -*-
"""Bố cục ghép cho lượt 2 concept banner Sọ Thạch Nhi. Lượt 1 (tai_ve/concept_<a|b|c>.png) đúng tướng, đúng nét nhưng sai cỡ so với
khung: viền khung (mat_xien) che ~50 px trên / dưới cửa sổ y 286..738, phần nhìn thấy chỉ là y 335..688, x 50..mép xiên (1429 ở trên,
1050 ở dưới), ~7 % trái còn tràn khỏi màn ở sảnh. A: tảng đá nằm gần hết dưới viền; B: chân tướng dưới viền; C: tướng cao ~490 px, đỉnh
sọ bị cắt. Script cắt / thu / dời mảnh của chính concept lượt 1 thành ảnh bố cục đúng cỡ, GPT vẽ lại sạch theo bố cục đó (đưa concept
cũ nguyên cỡ thì GPT chép luôn cỡ cũ).

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/bo_cuc.py   -> bo_cuc/bo_cuc_<a|b|c>.png + bo_cuc/xem_bo_cuc.jpg
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(HERE, "bo_cuc")
MASK = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4", "mat_xien.png")
W, H = 1536, 1024
WIN = (286, 738)


def load(code):
    return Image.open(os.path.join(TAI, f"concept_{code}.png")).convert("RGB").resize((W, H), Image.LANCZOS)


def scaled(im, box, s):
    c = im.crop(box)
    return c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)


def soft_paste(dst, src, xy, feather=10):
    """Dán mảnh chữ nhật, mép mềm vài px cho đỡ lộ đường cắt."""
    m = Image.new("L", src.size, 0)
    ImageDraw.Draw(m).rectangle((feather, feather, src.width - 1 - feather, src.height - 1 - feather), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather / 2))
    dst.paste(src, xy, m)


def key_paste(dst, src, xy, sky=(74, 69, 178), lo=38, hi=70):
    """Dán mảnh, bỏ phần trời (màu gần màu trời) để lớp sau lộ ra (mây sau đảo, sau tướng)."""
    a = np.asarray(src, np.float32)
    dist = np.sqrt(((a - np.array(sky, np.float32)) ** 2).sum(-1))
    m = Image.fromarray((np.clip((dist - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    dst.paste(src, xy, m)


def extend(im, s, off):
    """Thu cả ảnh theo s, đặt ở off, phần lề kéo dài mép rồi làm nhoè (chỉ là chỗ giữ để GPT vẽ tiếp cảnh)."""
    small = im.resize((round(W * s), round(H * s)), Image.LANCZOS)
    a = np.asarray(small)
    ox, oy = off
    pad = ((oy, H - oy - a.shape[0]), (ox, W - ox - a.shape[1]), (0, 0))
    big = Image.fromarray(np.pad(a, pad, mode="edge")).filter(ImageFilter.GaussianBlur(22))
    big.paste(small, (ox, oy))
    return big


def bo_cuc_a():
    im = load("a")
    s, off = 0.70, (100, 109)
    out = extend(im, s, off)
    # tảng đá to hơn ~1,3 lần, đỉnh vẫn ngay dưới chân tướng (đỉnh gốc ở (700, 690))
    k = s * 1.3
    rock = scaled(im, (430, 684, 980, 1024), k)
    top = (off[0] + 700 * s, off[1] + 690 * s)
    soft_paste(out, rock, (round(top[0] - (700 - 430) * k), round(top[1] - (690 - 684) * k)), 6)
    # tướng dán lại lên trên để chân không bị tảng đá đè
    hero = scaled(im, (300, 320, 940, 688), s)
    soft_paste(out, hero, (round(off[0] + 300 * s), round(off[1] + 320 * s)), 8)
    # kền kền: xoá chỗ cũ (đỉnh bị viền khung che), dán thấp xuống trong khung nhìn thấy
    sky = tuple(int(v) for v in np.asarray(im.crop((1000, 520, 1100, 600))).reshape(-1, 3).mean(0))
    vul = scaled(im, (1160, 215, 1490, 395), s)
    ImageDraw.Draw(out).rectangle((off[0] + 1160 * s, off[1] + 215 * s, off[0] + 1490 * s, off[1] + 395 * s), fill=sky)
    soft_paste(out, vul, (1010, 345), 4)
    return out


def bo_cuc_b():
    im = load("b")
    out = im.copy()
    # diều to hơn 1,1 lần, giữ chỗ đầu rồng
    kite = scaled(im, (860, 318, 1380, 684), 1.1)
    soft_paste(out, kite, (850, 312), 8)
    # tướng + gờ đồi lớn hơn 1,08 lần, nâng lên: chân từ y 730 về ~685 (cắt tới x 800 để không đè râu rồng)
    s = 1.08
    ground = scaled(im, (0, 430, 800, 1024), s)
    soft_paste(out, ground, (-20, 361), 10)
    # dây diều nối lại: nút buộc ở sừng (640, 530 gốc) tới miệng rồng (950, 480 gốc)
    d = ImageDraw.Draw(out)
    a, b = (-20 + 655 * s, 361 + (522 - 430) * s), (850 + (950 - 860) * 1.1, 312 + (482 - 318) * 1.1)
    d.line((a, b), fill=(70, 50, 36), width=9)
    d.line((a, b), fill=(232, 206, 160), width=4)
    return out


def bo_cuc_c():
    im = load("c")
    sky = tuple(int(v) for v in np.median(np.asarray(im.crop((1000, 20, 1250, 140))).reshape(-1, 3), 0))
    out = Image.new("RGB", (W, H), sky)
    out = Image.fromarray((np.asarray(out, np.float32) + np.random.default_rng(3).normal(0, 6, (H, W, 3))).clip(0, 255).astype(np.uint8))
    # biển mây dọc đáy, nằm SAU đảo và tướng (khúc mây trái của concept, không có chóp đảo / cát đổ / sỏi; thu 0,75, lặp đủ ngang)
    clouds = scaled(im, (240, 800, 610, 1024), 0.75)
    for y in (668, 790, 900):
        for x in range(-30 - (y // 7) % 120, W, clouds.width - 30):
            soft_paste(out, clouds, (x, y), 4)
    # đảo lớn + thác cát (thu 0,75), lệch trái cho đám pha lê nằm trước mép xiên; xoá đảo xa nhỏ dính góc mảnh
    src = im.copy()
    ImageDraw.Draw(src).rectangle((1285, 55, 1425, 200), fill=sky)
    isle = scaled(src, (880, 150, 1536, 870), 0.75)
    key_paste(out, isle, (850, 290), sky)
    # trăng nhỏ ở trời giữa tướng và đảo
    moon = scaled(im, (685, 18, 865, 198), 0.55)
    key_paste(out, moon, (690, 348), sky)
    # đảo xa nhỏ trôi trên trời, vài ngôi sao
    far = scaled(im, (1280, 70, 1415, 190), 0.6)
    key_paste(out, far, (640, 500), sky)
    star = scaled(im, (365, 70, 425, 130), 0.8)
    for xy in ((150, 410), (820, 420), (1390, 430)):
        key_paste(out, star, xy, sky)
    # đá kê vừa bật (sau lưng, dưới trái tướng)
    stone = scaled(im, (140, 655, 375, 890), 0.62)
    key_paste(out, stone, (105, 570), sky)
    # tướng thu 0,62 (cao ~300 px), đỉnh ~y 360, chân ~y 680
    hero = scaled(im, (320, 195, 880, 718), 0.62)
    key_paste(out, hero, (238, 352), sky)
    return out


def preview(imgs):
    a = np.asarray(Image.open(MASK).getchannel("A").resize((W, WIN[1] - WIN[0]), Image.LANCZOS), np.float32) / 255
    rows = []
    for im in imgs:
        band = np.asarray(im.crop((0, WIN[0], W, WIN[1])), np.float32) * (0.5 + 0.5 * a)[..., None]
        rows.append(Image.fromarray(band.astype(np.uint8)).resize((1020, 300), Image.LANCZOS))
    sheet = Image.new("RGB", (1020, 310 * len(rows)), (20, 16, 26))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * 310))
    return sheet


def main():
    os.makedirs(OUT, exist_ok=True)
    imgs = []
    for code, fn in (("a", bo_cuc_a), ("b", bo_cuc_b), ("c", bo_cuc_c)):
        im = fn()
        im.save(os.path.join(OUT, f"bo_cuc_{code}.png"))
        imgs.append(im)
    preview(imgs).save(os.path.join(OUT, "xem_bo_cuc.jpg"), quality=88)
    print("ok", OUT)


if __name__ == "__main__":
    main()
