# -*- coding: utf-8 -*-
"""QUỶ ĐÁ dạng 1: vẽ vết NỨT SÁNG cho clip tiến hóa (đá nứt → vỡ vỏ → dạng 2 hiện ra) → quy_da_1/images/nut_<mảnh>.png.

    py -3 -I ArtGen/Spine/quy_da/quy_da_nut.py

Mỗi ảnh cùng cỡ, cùng chỗ với mảnh gốc (đặt bằng part.add cùng `at`), vết nứt gãy khúc rẽ nhánh, tô PHẲNG hai màu (viền cam đất sẫm, lõi
kem vàng), không quầng, không chuyển màu; cắt theo bóng mảnh co vào 9 px. Slot nứt ẩn sẵn (màu slot alpha 0), chỉ clip evolve bật.
"""
import json
import math
import os
import random
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "quy_da_1", "images")
VIEN, LOI = (178, 74, 30, 255), (255, 238, 168, 255)
CFG = {"dau": (4, 7), "than": (3, 5), "nam_gan": (2, 5), "nam_xa": (2, 4)}   # số vết, số bước mỗi vết


def crack(d, mask, rnd, steps):
    ys, xs = np.nonzero(mask)
    k = rnd.randrange(len(xs))
    p = (float(xs[k]), float(ys[k]))
    ang = rnd.uniform(0, 2 * math.pi)
    lines = []
    def walk(p, ang, n, w):
        pts = [p]
        for _ in range(n):
            ang += rnd.choice((-1, 1)) * rnd.uniform(0.35, 0.9)
            st = rnd.uniform(24, 38)
            q = (pts[-1][0] + st * math.cos(ang), pts[-1][1] + st * math.sin(ang))
            qi = (int(q[0]), int(q[1]))
            if not (0 <= qi[1] < mask.shape[0] and 0 <= qi[0] < mask.shape[1]) or not mask[qi[1], qi[0]]:
                break
            pts.append(q)
            if rnd.random() < 0.12 and n > 3:
                lines.append((walk(q, ang + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1), n // 2, w * 0.7), w * 0.7))
        return pts
    lines.append((walk(p, ang, steps, 1.0), 1.0))
    lines.append((walk(p, ang + math.pi, steps // 2, 0.85), 0.85))
    for pts, w in lines:
        if len(pts) > 1:
            d.line(pts, fill=VIEN, width=max(6, int(19 * w)), joint="curve")
    for pts, w in lines:
        if len(pts) > 1:
            d.line(pts, fill=LOI, width=max(3, int(10 * w)), joint="curve")


def main():
    rnd = random.Random(29)
    for nm, (n, steps) in CFG.items():
        base = Image.open(os.path.join(IMG, nm + ".png")).convert("RGBA")
        a = np.asarray(base)[..., 3]
        mask = cv2.erode((a > 128).astype(np.uint8), np.ones((19, 19), np.uint8)) > 0
        if nm == "dau":            # chừa mặt (mắt, miệng): nứt không chạy qua mặt
            hh, ww = mask.shape
            yy, xx = np.mgrid[0:hh, 0:ww]
            mask &= ((xx - 0.62 * ww) / (0.27 * ww)) ** 2 + ((yy - 0.68 * hh) / (0.22 * hh)) ** 2 > 1
        im = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for _ in range(n):
            crack(d, mask, rnd, steps)
        arr = np.asarray(im).copy()
        clip = cv2.erode((a > 128).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
        arr[..., 3] = np.where(clip, arr[..., 3], 0)
        Image.fromarray(arr, "RGBA").save(os.path.join(IMG, f"nut_{nm}.png"))
        print(f"nut_{nm}.png {base.size}")


if __name__ == "__main__":
    main()
