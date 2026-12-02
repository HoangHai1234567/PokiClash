# -*- coding: utf-8 -*-
"""Hàm ảnh dùng chung cho banner "Sọ Thạch phi nước đại" (chép từ sanh_v4/cat_v4.py key_magenta và sanh_v4/cat_luot_song.py
align / shift; không sửa file bản mẫu).
"""
import os

import numpy as np
from PIL import Image, ImageFilter


def latest(folder, stem):
    """ảnh mới nhất của một lớp (lop_so.png, lop_so_2.png ...)"""
    cands = [f for f in os.listdir(folder) if f == stem + ".png" or (f.startswith(stem + "_") and f[len(stem) + 1:-4].isdigit())]
    cands.sort(key=lambda f: os.path.getmtime(os.path.join(folder, f)))
    return os.path.join(folder, cands[-1]) if cands else None


def key_magenta(im):
    """RGBA: nền hồng sen trong suốt, viền mép nét mực gỡ hồng"""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.sqrt((r - 255) ** 2 + g ** 2 + (b - 255) ** 2)
    bg = d < 90
    m = Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    band = (np.asarray(m) > 0) & ~bg
    alpha = np.ones(r.shape, np.float32)
    alpha[bg] = 0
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


def align(layer, concept, rng_px=32):
    """độ dời (dx, dy) để lớp (RGBA) khớp concept: tìm ở nửa cỡ, ±2*rng_px px bước 2, sai số màu trung bình trên điểm có hình"""
    L = np.asarray(layer.resize((768, 512)), dtype=np.float32)
    C = np.asarray(concept.resize((768, 512)).convert("RGB"), dtype=np.float32)
    a = L[..., 3] > 200
    ys, xs = np.nonzero(a)
    sel = np.random.default_rng(1).choice(len(ys), size=min(20000, len(ys)), replace=False)
    ys, xs = ys[sel], xs[sel]
    rgb = L[ys, xs, :3]
    best = None
    for dy in range(-rng_px, rng_px + 1):
        for dx in range(-rng_px, rng_px + 1):
            y2, x2 = ys + dy, xs + dx
            ok = (y2 >= 0) & (y2 < 512) & (x2 >= 0) & (x2 < 768)
            if ok.sum() < len(ys) * 0.8:
                continue
            e = np.abs(C[y2[ok], x2[ok]] - rgb[ok]).mean()
            if best is None or e < best[0]:
                best = (e, dx * 2, dy * 2)
    e0 = np.abs(C[ys, xs] - rgb).mean()
    return best[1], best[2], round(float(e0), 1), round(float(best[0]), 1)


def shift(img, dx, dy):
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(img, (max(0, dx), max(0, dy)), (max(0, -dx), max(0, -dy)))
    return out
