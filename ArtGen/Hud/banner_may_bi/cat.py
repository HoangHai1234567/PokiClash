# -*- coding: utf-8 -*-
"""Cắt 3 banner mốc Máy Bi: cửa sổ y 272..752 (hoặc WINS) của ảnh 1536x1024 (tai_ve/banner_<mã>.png, hoặc bản chọn trong CHON) -> 960x300 ->
Assets/03 Art/PlayerBanners/Resources/PlayerBanners/<mã>.png. Kèm tờ soi xem_cat.jpg (dải tối đáy như game in tên).

    py -3 -I ArtGen/Hud/banner_may_bi/cat.py [--ghi]      (không --ghi: chỉ dựng tờ soi)
"""
import os
import sys

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(PROJ, "Assets", "03 Art", "PlayerBanners", "Resources", "PlayerBanners")
WIN = (272, 752)
CODES = ["may_bi", "mua_bi", "dem_casino"]
CHON = {}  # mã -> tên file trong tai_ve khi chọn bản khác bản đầu
# dải riêng từng ảnh (Magnific vẽ tháp cao gần hết ảnh 3:2): Tháp Máy Bi lấy mái vòm + cờ + hải đăng, Đêm Casino lấy trăng + pháo hoa + cả tháp
WINS = {"may_bi": (40, 520), "dem_casino": (110, 590)}


def cut(code):
    src = os.path.join(TAI, CHON.get(code, f"banner_{code}.png"))
    im = Image.open(src).convert("RGB")
    if im.size != (1536, 1024):
        im = im.resize((1536, 1024), Image.LANCZOS)
    y0, y1 = WINS.get(code, WIN)
    return im.crop((0, y0, 1536, y1)).resize((960, 300), Image.LANCZOS)


def main(write):
    tiles = []
    for code in CODES:
        b = cut(code)
        if write:
            b.save(os.path.join(OUT, f"{code}.png"))
            print("ghi", os.path.join(OUT, f"{code}.png"))
        t = b.convert("RGBA")
        d = ImageDraw.Draw(t, "RGBA")
        d.rectangle([0, 300 - 62, 960, 300], fill=(20, 14, 10, 150))  # dải tên như sảnh
        d.text((14, 300 - 48), code, fill=(255, 255, 255, 255))
        tiles.append(t.convert("RGB"))
    sheet = Image.new("RGB", (960, len(tiles) * 310), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, (0, i * 310))
    sheet.save(os.path.join(HERE, "xem_cat.jpg"), quality=90)
    print(os.path.join(HERE, "xem_cat.jpg"))


if __name__ == "__main__":
    main("--ghi" in sys.argv)
