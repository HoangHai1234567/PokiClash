# Huy hiệu chip bậc của Hầm đấu (người dùng 2026-12-04: "thiết kế lại các ô tròn này, không để màu, gen 1 icon nào đó"):
# ảnh gen tai_ve/icon_chip.png (luot_1_icon_chip.txt, Magnific GPT 2.6, nền trong suốt) -> cắt sát, vuông, 128 px
# -> Assets/03 Art/Casino/HamDau/chip_huy_hieu.png (hiện 62 px, bậc đang chọn ~81 px; không đặt tên hd_ kẻo luật nhập ảnh phủ màn).
# In ra tâm lòng giấy (tỉ lệ theo cạnh ảnh) để CasinoUgMenu đặt số bậc.
# Chạy: py -3 -I dua_vao_unity.py [--assets]   (mặc định ghi ra ra_unity/)
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSETS = os.path.join(ROOT, "Assets", "03 Art", "Casino", "HamDau")
OUT = ASSETS if "--assets" in sys.argv else os.path.join(HERE, "ra_unity")
os.makedirs(OUT, exist_ok=True)
SIZE = 128

im = Image.open(os.path.join(HERE, "tai_ve", "icon_chip.png")).convert("RGBA")
a = np.asarray(im)
ys, xs = np.where(a[..., 3] > 8)
x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
side = max(x1 - x0, y1 - y0) + 8
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
box = (round(cx - side / 2), round(cy - side / 2), round(cx - side / 2) + side, round(cy - side / 2) + side)
sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
sq.alpha_composite(im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))),
                   (max(0, -box[0]), max(0, -box[1])))
out = sq.resize((SIZE, SIZE), Image.LANCZOS)
out.save(os.path.join(OUT, "chip_huy_hieu.png"))
# lòng giấy kem: điểm sáng ấm gần tâm
s = np.asarray(sq).astype(int)
cream = (s[..., 0] > 200) & (s[..., 1] > 180) & (s[..., 2] > 130) & (s[..., 2] < 225) & (s[..., 3] > 200)
yy, xx = np.where(cream)
mid = (np.hypot(xx - side / 2, yy - side / 2) < side * 0.3)
print(f"cắt {box} -> {SIZE}px; lòng giấy tâm ({xx[mid].mean() / side:.3f}, {yy[mid].mean() / side:.3f}),"
      f" rộng {(xx[mid].max() - xx[mid].min()) / side:.3f} cạnh")
