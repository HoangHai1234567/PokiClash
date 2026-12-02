# -*- coding: utf-8 -*-
"""Cắt ảnh Codex của UI sảnh bản 4 (build_v4.py) vào game:
- tờ icon tai_ve/to_icon_<a..d>.png (lưới 3 x 2 ô 512, nền hồng sen #FF00FF): tách nền (mọi điểm gần hồng sen, kể cả lỗ kín như lòng
  phao; dải 3 px quanh nền tính độ trong theo mức pha hồng và gỡ màu hồng khỏi điểm viền), cắt sát hình, cạnh dài 360 ->
  Assets/03 Art/Icons/v4_<tên>.png (thư mục Icons/ có mipmap, ArtImporter);
- banner tai_ve/banner_<mã>.png: cửa sổ y 272..752 của ảnh 1536x1024 -> 960 x 300 ->
  Assets/03 Art/PlayerBanners/Resources/PlayerBanners/<mã>.png (PokiArt.LoadSprite("PlayerBanners/<mã>"));
- nền hồ sơ tai_ve/ho_so_nen.png -> Assets/03 Art/Hud/ho_so_nen.png.
Tên file khác bản đầu (to_icon_a_2.png ...): ghi ở CHON bên dưới.

    py -3 -I ArtGen/Hud/sanh_v4/cat_v4.py [--xem]      (--xem: chỉ dựng tờ soi xem_icon.png, không ghi Assets)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
ICONS = os.path.join(PROJ, "Assets", "03 Art", "Icons")
BANNERS = os.path.join(PROJ, "Assets", "03 Art", "PlayerBanners", "Resources", "PlayerBanners")
HUD = os.path.join(PROJ, "Assets", "03 Art", "Hud")
sys.path.insert(0, HERE)
from build_v4 import SHEETS, BANNERS as BANNER_DEFS, WIN  # noqa: E402

CHON = {}  # "to_icon_a": "to_icon_a_2" ... nếu chọn bản khác
# icon lẻ (một hình một ảnh vuông, nền hồng sen): tên icon -> file trong tai_ve (sao cấp đầu thanh EXP, 2026-12-02)
SINGLES = {"sao_cap": "sao_cap"}
LONG = 360
BANNER_SIZE = (960, 300)


def key_magenta(im):
    """RGBA: nền hồng sen trong suốt, viền mép nét mực gỡ hồng"""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.sqrt((r - 255) ** 2 + g ** 2 + (b - 255) ** 2)
    bg = d < 90
    # dải viền: 3 px quanh nền
    m = Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    band = (np.asarray(m) > 0) & ~bg
    alpha = np.ones(r.shape, np.float32)
    alpha[bg] = 0
    # mức pha hồng sen ở dải viền: hồng sen có min(R,B) - G = 255
    mix = np.clip((np.minimum(r, b) - g) / 255.0, 0, 1)
    av = np.clip(1 - mix, 0, 1)
    alpha[band] = av[band]
    out = a.copy()
    M = np.array([255, 0, 255], np.float32)
    sel = band & (alpha > 0.02)
    for c in range(3):
        ch = out[..., c]
        ch[sel] = np.clip((a[..., c][sel] - (1 - alpha[sel]) * M[c]) / alpha[sel], 0, 255)
    alpha[alpha < 0.04] = 0
    rgba = np.dstack([out, alpha * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def cut_icons(write):
    pieces = []
    for code, items in SHEETS.items():
        stem = CHON.get(f"to_icon_{code}", f"to_icon_{code}")
        src = os.path.join(TAI, stem + ".png")
        if not os.path.exists(src):
            print("thiếu", src)
            continue
        im = Image.open(src).convert("RGB")
        if im.size != (1536, 1024):
            im = im.resize((1536, 1024), Image.LANCZOS)
        keyed = key_magenta(im)
        for k, (name, _) in enumerate(items):
            col, row = k % 3, k // 3
            cell = keyed.crop((col * 512, row * 512, col * 512 + 512, row * 512 + 512))
            bbox = cell.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
            if not bbox:
                print("ô trống:", code, name)
                continue
            piece = cell.crop(bbox)
            s = LONG / max(piece.size)
            piece = piece.resize((max(1, round(piece.width * s)), max(1, round(piece.height * s))), Image.LANCZOS)
            pieces.append((name, piece))
            if write:
                os.makedirs(ICONS, exist_ok=True)
                piece.save(os.path.join(ICONS, f"v4_{name}.png"))
    for name, stem in SINGLES.items():
        src = os.path.join(TAI, CHON.get(stem, stem) + ".png")
        if not os.path.exists(src):
            print("thiếu", src)
            continue
        keyed = key_magenta(Image.open(src).convert("RGB"))
        piece = keyed.crop(keyed.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
        s = 300 / max(piece.size)
        piece = piece.resize((round(piece.width * s), round(piece.height * s)), Image.LANCZOS)
        pieces.append((name, piece))
        if write:
            piece.save(os.path.join(ICONS, f"v4_{name}.png"))
    # tờ soi: icon trên ô màu
    cols = 6
    rows = (len(pieces) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * 200, rows * 200), (70, 90, 160, 255))
    hues = [(90, 170, 230), (160, 110, 210), (110, 190, 120), (240, 180, 70), (230, 110, 110), (90, 200, 200)]
    for i, (name, p) in enumerate(pieces):
        x, y = (i % cols) * 200, (i // cols) * 200
        tile = Image.new("RGBA", (180, 180), hues[i % len(hues)] + (255,))
        q = p.copy()
        q.thumbnail((150, 150), Image.LANCZOS)
        tile.alpha_composite(q, ((180 - q.width) // 2, (180 - q.height) // 2))
        sheet.alpha_composite(tile, (x + 10, y + 10))
    sheet.convert("RGB").save(os.path.join(HERE, "xem_icon.png"))
    print(len(pieces), "icon", "(đã ghi Assets)" if write else "(chỉ tờ soi)")


def cut_banners(write):
    if not write:
        return
    os.makedirs(BANNERS, exist_ok=True)
    y0, y1 = WIN
    for code in BANNER_DEFS:
        stem = CHON.get(f"banner_{code}", f"banner_{code}")
        src = os.path.join(TAI, stem + ".png")
        if not os.path.exists(src):
            print("thiếu", src)
            continue
        im = Image.open(src).convert("RGB")
        w, h = im.size
        win = im.crop((0, round(y0 * h / 1024), w, round(y1 * h / 1024))).resize(BANNER_SIZE, Image.LANCZOS)
        win.save(os.path.join(BANNERS, code + ".png"), optimize=True)
        print("banner", code)
    src = os.path.join(TAI, CHON.get("ho_so_nen", "ho_so_nen") + ".png")
    if os.path.exists(src):
        os.makedirs(HUD, exist_ok=True)
        Image.open(src).convert("RGB").save(os.path.join(HUD, "ho_so_nen.png"), optimize=True)
        print("nền hồ sơ")


if __name__ == "__main__":
    write = "--xem" not in sys.argv
    cut_icons(write)
    cut_banners(write)
