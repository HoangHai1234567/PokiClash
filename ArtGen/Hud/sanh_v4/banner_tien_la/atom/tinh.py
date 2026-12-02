# -*- coding: utf-8 -*-
"""Ảnh tĩnh cho ô chọn (export/cuoi_bo_tinh.png 1020x300) dựng từ .atomik đã nén (bản nhập ngược) ở lúc cảnh sạch, và đếm viền
hồng sen sót qua mọi khung intro + loop (15 khung/giây).

    py -3 -I tinh.py [t_loop=12.75]
"""
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xem  # noqa: E402


def main():
    t = float(sys.argv[1]) if len(sys.argv) > 1 else 12.75
    im = xem.frames("loop", 30, 2304, 678, t, t + 1 / 30, proj=xem.KIEM)[0]
    im.resize((1020, 300), Image.LANCZOS).save(os.path.join(HERE, "export", "cuoi_bo_tinh.png"), optimize=True)
    print("ảnh tĩnh loop t =", t)
    worst = 0
    for anim in ("intro", "loop"):
        for k, f in enumerate(xem.frames(anim, 15, 1152, 339, proj=xem.KIEM)):
            a = np.asarray(f).astype(int)
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            m = (r > 200) & (b > 200) & (g < 60) & (np.abs(r - b) < 45)  # hồng sen nền (255, 0, 255), không lẫn màu đầu bọ (206, 84, 196)
            n = int(m.sum())
            if n > worst:
                worst = n
                at = (anim, k / 15)
    print("điểm hồng sen nhiều nhất trong một khung:", worst, at if worst else "")


if __name__ == "__main__":
    main()
