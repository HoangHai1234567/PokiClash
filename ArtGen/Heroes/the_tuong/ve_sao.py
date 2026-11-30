# -*- coding: utf-8 -*-
"""Sao của thẻ màn Tướng (HeroTile): ruột trắng (game nhân màu bậc qua Image.color), nét mực nâu MẢNH ~3,5% cạnh ảnh. Sprite kit sk_Star
có nét mực ~9% cạnh ảnh: phóng lên ~100 px trên thẻ (người dùng 2026-11-30 muốn sao to) thì nét dày ~9 px, bị chê "line ngoài dày quá".
Ảnh thường (không mã hoá kênh như sk_*) nên Theme.SetSprite dùng vật liệu Plain: màu Image nhân cả ảnh (ruột thành màu bậc, mực vẫn sẫm).

    py -3 -I ArtGen/Heroes/the_tuong/ve_sao.py   -> Assets/03 Art/HeroCards/Resources/HeroCards/_sao.png (128 x 128)
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(PROJ, "Assets", "03 Art", "HeroCards", "Resources", "HeroCards", "_sao.png")
N, SS = 128, 8                 # cạnh ảnh, phóng khi vẽ
INK = (58, 42, 30, 255)        # mực nâu sẫm của game (#3A2A1E)
INK_W = 0.035                  # bề dày nét mực theo cạnh ảnh
R_OUT, R_IN = 0.48, 0.27       # bán kính đỉnh / hõm (sao mập, tròn đầy như sk_Star)


def star_points(cx, cy, ro, ri, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        r = ro if i % 2 == 0 else ri
        a = rot + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def main():
    S = N * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = S / 2, S / 2 + S * 0.03  # hơi lệch xuống: sao nhìn cân hơn
    w = INK_W * S
    # đỉnh bo tròn: vẽ sao nhỏ hơn rồi viền mực dày khớp tròn bao ra ngoài (bán kính đỉnh trừ nửa nét)
    pts = star_points(cx, cy, R_OUT * S - w / 2, R_IN * S - w / 2)
    d.polygon(pts, fill=(255, 255, 255, 255))
    d.line(pts + [pts[0]], fill=INK, width=int(round(w)), joint="curve")
    for x, y in pts:  # nối tròn ở mọi đỉnh (joint="curve" của PIL bo chưa đều ở góc nhọn)
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=INK)
    out = img.resize((N, N), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT)
    print("ghi", OUT)


if __name__ == "__main__":
    main()
