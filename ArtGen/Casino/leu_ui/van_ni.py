# Vân sáp lát được (256 x 256, xám sáng quanh 0,92) cắt từ mặt nỉ bàn Vòng Xoay (Leu/rl_ban.png), cho ô bảng cược tô màu (Image Tiled,
# màu nhân với vân) mà vẫn có nét sáp như ảnh vẽ tay. Ra Assets/03 Art/Casino/Leu/rl_van.png.
# py -3 -I van_ni.py
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
LEU = os.path.abspath(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "Casino", "Leu"))
N = 256

src = np.asarray(Image.open(os.path.join(LEU, "rl_ban.png")).convert("RGB"), dtype=np.float32) / 255.0
# vùng nỉ trơn giữa bàn (không có khay, mép bàn)
a = src[700:700 + N, 444:444 + N]
lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
d = (lum - lum.mean()) / max(1e-6, lum.std())
# nối lát từng chiều: trộn với bản dời nửa ô theo chiều đó, trọng số thấp ở mép của bản gốc (chỗ nối của bản dời nằm giữa, trọng số 0)
t = np.sin(np.pi * (np.arange(N) + 0.5) / N) ** 2
h = d * t[None, :] + np.roll(d, N // 2, 1) * (1 - t[None, :])
m = h * t[:, None] + np.roll(h, N // 2, 0) * (1 - t[:, None])
m = (m - m.mean()) / max(1e-6, m.std())
v = np.clip(0.92 + 0.055 * m, 0.0, 1.0)
img = (np.stack([v, v, v, np.ones_like(v)], -1) * 255).astype(np.uint8)
out = os.path.join(LEU, "rl_van.png")
Image.fromarray(img, "RGBA").save(out)
print(out, img.shape)
