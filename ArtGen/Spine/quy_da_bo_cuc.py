# -*- coding: utf-8 -*-
"""Sơ đồ bố cục của QUỶ ĐÁ (mã làm việc quy_da): tướng khởi đầu MỚI của đảo Thổ, thay hình Thạch Giáp ở suất ải 1 (id `thach_nhan`,
giữ id, thẻ, chỉ số). Người dùng 2026-11-29: concept cáo hổ phách "chưa ổn, có thể đổi sang 1 dạng quỷ đá, làm bằng đất đá (tách chân tay
ra kiểu spirit)".

Tự dựng rig bằng AtomSpine từ một ảnh concept (không dùng rig quái): đầu tảng đá + thân đá nhỏ, HAI NẮM ĐẤM và HAI BÀN CHÂN BAY RỜI (không
có cánh tay, cẳng chân), khe trống rõ giữa các mảnh để cắt và rig. Sơ đồ chỉ cho GPT chỗ đặt, cỡ, khe hở; khối xám trung tính, không áp màu.

    py -3 -I ArtGen/Spine/quy_da_bo_cuc.py   → inbox/quy_da_1/mau/bo_cuc.png
"""
import os
import sys

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "inbox", "quy_da_1", "mau")
W, H, S = 1536, 1024, 2
NEN = (58, 224, 58)       # #3AE03A: ba hướng thiết kế không dùng màu này
NET = (60, 48, 40)
# (tên, kiểu, hộp x0 y0 x1 y1, màu) vẽ từ sau ra trước
KHOI = [
    ("nam_xa", "e", (372, 520, 552, 676), (150, 150, 150)),     # nắm đấm xa: bên trái người xem, sau thân
    ("chan_xa", "e", (585, 820, 735, 900), (150, 150, 150)),    # bàn chân xa
    ("than", "e", (610, 560, 900, 780), (175, 175, 175)),       # thân đá nhỏ
    ("sung_xa", "p", [(700, 262), (742, 160), (790, 250)], (120, 120, 120)),
    ("sung_gan", "p", [(880, 250), (948, 150), (968, 262)], (120, 120, 120)),
    ("dau", "e", (600, 220, 1010, 600), (200, 200, 200)),       # đầu tảng đá lớn, mặt ở nửa phải
    ("chan_gan", "e", (775, 828, 945, 914), (185, 185, 185)),   # bàn chân gần
    ("nam_gan", "e", (950, 570, 1160, 748), (185, 185, 185)),   # nắm đấm gần: bên phải, trước, thấp
]


def main():
    img = Image.new("RGB", (W * S, H * S), NEN)
    d = ImageDraw.Draw(img)
    for ten, kieu, hop, mau in KHOI:
        if kieu == "e":
            d.ellipse([v * S for v in hop], fill=mau, outline=NET, width=3 * S)
        else:
            d.polygon([(x * S, y * S) for x, y in hop], fill=mau, outline=NET, width=3 * S)
    # dấu mặt nhìn sang phải (chỉ để GPT đọc hướng mặt)
    for cx in (850, 945):
        d.ellipse([(cx - 22) * S, 380 * S, (cx + 22) * S, 430 * S], fill=(90, 90, 90))
    out = img.resize((W, H), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "bo_cuc.png")
    out.save(p)
    print(p)


if __name__ == "__main__":
    main()
