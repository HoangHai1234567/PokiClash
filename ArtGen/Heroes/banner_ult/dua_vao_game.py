# -*- coding: utf-8 -*-
"""Đưa banner chiêu cuối (tai_ve/<dạng>_banner.png, Codex vẽ theo gói build_banner.py) vào game: cắt cửa sổ dải (ảnh 1536x1024 lấy
y 240..784; ảnh cỡ khác thì lấy giữa theo tỉ lệ 1536:544), thu về 960x340, lưu Assets/03 Art/UltBanners/Resources/UltBanners/<dạng>.png.
Game nạp bằng HeroArt.UltBanner (PokiArt.LoadSprite("UltBanners/<dạng>")), UltCutIn phủ lòng dải tuyệt kỹ bằng ảnh này.
Kèm xem_thu.png: dựng thử dải trong game (bình hành, viền giấy + mực, chữ giả) cả phe mình lẫn phe địch, để soi trước khi vào Unity.

    py -3 -I ArtGen/Heroes/banner_ult/dua_vao_game.py [dạng ...]     (không ghi dạng: mọi ảnh trong tai_ve/)
    ảnh khác bản đầu: dạng=tên_file, ví dụ ti_tach_1=ti_tach_1_banner_2
    --xem: chỉ dựng tờ soi (lô > 5 ảnh: xem/trang_<k>.jpg, 12 banner phe mình / trang), không ghi vào Assets
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(PROJ, "Assets", "03 Art", "UltBanners", "Resources", "UltBanners")
SIZE = (960, 340)  # ASTC 8x8 ~83 KB (người dùng chọn 2026-12-01)
WIN = (240, 784)
sys.path.insert(0, HERE)
from build_banner import info  # noqa: E402
INFO = info()


def window(im):
    w, h = im.size
    if (w, h) == (1536, 1024):
        return im.crop((0, WIN[0], w, WIN[1]))
    nh = round(w * (WIN[1] - WIN[0]) / 1536)
    top = (h - nh) // 2
    return im.crop((0, top, w, top + nh))


def font(size):
    for p in (r"C:\Windows\Fonts\seguibl.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def preview(form, art, mine):
    """dải như UltCutIn ở màn 1080 ngang: cao 360, xiên 90, lề 26, viền giấy 12, viền mực 8 (BattleIntro.Border ~8)"""
    W, H, M, LEAN, PAPER, INK = 1080, 360, 26, 90, 12, 8
    can = Image.new("RGB", (W, H + 80), (60, 70, 62))
    ox, oy = 0, 40
    pts = [(M, oy + H), (W - M - LEAN, oy + H), (W - M, oy), (M + LEAN, oy)]
    d = ImageDraw.Draw(can)
    d.polygon([(x + (-PAPER if i in (0, 3) else PAPER), y + (PAPER if i < 2 else -PAPER)) for i, (x, y) in enumerate(pts)], fill=(244, 236, 216))
    d.polygon(pts, fill=(58, 42, 30))
    bw, bh = W - 2 * M, H
    a = art.width / art.height
    sz = (bw, round(bw / a)) if bw / bh > a else (round(bh * a), bh)
    sz = (round(sz[0] * 1.1), round(sz[1] * 1.1))
    im = art.resize(sz, Image.LANCZOS)
    if not mine:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    layer = Image.new("RGB", can.size)
    layer.paste(im, (W // 2 - sz[0] // 2, oy + H // 2 - sz[1] // 2))
    mask = Image.new("L", can.size, 0)
    inner = [(M + INK, oy + H - INK), (W - M - LEAN - INK * 0.6, oy + H - INK), (W - M - INK, oy + INK), (M + LEAN + INK * 0.6, oy + INK)]
    ImageDraw.Draw(mask).polygon(inner, fill=255)
    can.paste(layer, (0, 0), mask)
    # chữ giả: lời dẫn vàng + tên chiêu chữ trắng viền mực, khối 560 x 240 tại +190 (phe mình) / -190 (địch), nghiêng 3°
    d = ImageDraw.Draw(can)
    cx = W // 2 + (190 if mine else -190)
    cy = oy + H // 2
    cap = f"Tuyệt kỹ · {INFO[form][0]}"
    f1, f2 = font(30), font(64)
    tw = d.textlength(cap, font=f1)
    d.rounded_rectangle((cx - tw / 2 - 20, cy - 26 - 56, cx + tw / 2 + 22, cy - 26), 8, fill=(250, 210, 80), outline=(58, 42, 30), width=3)
    d.text((cx, cy - 26 - 28), cap, font=f1, fill=(58, 42, 30), anchor="mm")
    name = INFO[form][1]
    while d.textlength(name, font=f2) > 540 and f2.size > 40:
        f2 = font(f2.size - 4)
    d.text((cx, cy + 16 + 50), name, font=f2, fill="white", anchor="mm", stroke_width=6, stroke_fill=(58, 42, 30))
    return can


PER_PAGE = 12  # tờ soi lô lớn: 12 banner phe mình / trang, 2 cột (xem/trang_<k>.jpg)


def main(args):
    only_view = "--xem" in args  # chỉ dựng tờ soi, không ghi vào Assets
    args = [a for a in args if a != "--xem"]
    jobs = []
    if args:
        for a in args:
            form, _, src = a.partition("=")
            jobs.append((form, (src or form + "_banner") + ".png"))
    else:
        for f in sorted(os.listdir(TAI)):
            if f.endswith("_banner.png"):
                jobs.append((f[:-len("_banner.png")], f))
    if not only_view:
        os.makedirs(OUT, exist_ok=True)
    tiles = []
    for form, src in jobs:
        im = Image.open(os.path.join(TAI, src)).convert("RGB")
        out = window(im).resize(SIZE, Image.LANCZOS)
        if not only_view:
            dst = os.path.join(OUT, form + ".png")
            out.save(dst, optimize=True)
            print(f"{src} {im.size} -> {dst}")
        tile = preview(form, out, True)
        ImageDraw.Draw(tile).text((8, 6), form, font=font(26), fill="white", stroke_width=3, stroke_fill="black")
        tiles.append(tile)
    if not tiles:
        return
    if len(tiles) <= 5:  # lượt nhỏ: cả hai phe, một tờ
        sheet = Image.new("RGB", (2160, 440 * len(jobs)))
        for i, (form, src) in enumerate(jobs):
            out = window(Image.open(os.path.join(TAI, src)).convert("RGB")).resize(SIZE, Image.LANCZOS)
            sheet.paste(preview(form, out, True), (0, 440 * i))
            sheet.paste(preview(form, out, False), (1080, 440 * i))
        sheet.save(os.path.join(HERE, "xem_thu.jpg"), quality=88)
        print("xem thử:", os.path.join(HERE, "xem_thu.jpg"))
        return
    xem = os.path.join(HERE, "xem")
    os.makedirs(xem, exist_ok=True)
    for k in range(0, len(tiles), PER_PAGE):
        page = tiles[k:k + PER_PAGE]
        rows = (len(page) + 1) // 2
        sheet = Image.new("RGB", (2160, 440 * rows), (40, 44, 40))
        for i, t in enumerate(page):
            sheet.paste(t, ((i % 2) * 1080, (i // 2) * 440))
        p = os.path.join(xem, f"trang_{k // PER_PAGE + 1}.jpg")
        sheet.save(p, quality=85)
        print("tờ soi:", p)


if __name__ == "__main__":
    main(sys.argv[1:])
