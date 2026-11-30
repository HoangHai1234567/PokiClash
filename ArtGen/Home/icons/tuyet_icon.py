# -*- coding: utf-8 -*-
"""Icon ô tuyết cho khay Lát ô (người dùng 2026-11-30: "làm ô cỏ riêng và ô tuyết riêng"), dựng từ icon ô cỏ đã gen (tờ C):
đổi điểm cỏ xanh sang tuyết trắng ngả xanh xám theo độ sáng gốc (giữ vân chì), rồi lấp hoa và búi cỏ bằng tuyết quanh đó; nét mực, thành
đất nâu giữ nguyên. Ô cỏ dùng thẳng icon_home_tile_grass; nút Xoá dùng icon thùng rác (icon_cd_thung_rac).

    py -3 -I ArtGen/Home/icons/tuyet_icon.py [thư mục ra]   (mặc định Assets/03 Art/Home/icons/icon_home_tile_tuyet.png)
Sau đó Unity "PokiClash/Dựng lại danh mục ảnh" -> App.Art.Icon("home_tile_tuyet").
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "Home", "icons"))
SNOW_DARK = np.array([200, 214, 232], np.float32)
SNOW_LIGHT = np.array([250, 252, 255], np.float32)


def main(out_dir):
    im = np.array(Image.open(os.path.join(ICONS, "icon_home_tile_grass.png")).convert("RGBA"))
    rgb = np.ascontiguousarray(im[..., :3])
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
    green = (h >= 25) & (h <= 90) & (s > 0.25)
    # mặt cỏ: vùng xanh liền lớn nhất (bỏ thành đất), lấp lỗ (hoa, búi cỏ nằm trong)
    n, lab, st, _ = cv2.connectedComponentsWithStats((green & (im[..., 3] > 0)).astype(np.uint8), 8)
    top = lab == (1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])))
    ff = np.pad(top.astype(np.uint8), 1)
    cv2.floodFill(ff, None, (0, 0), 2)
    face = ff[1:-1, 1:-1] != 2
    # đổi điểm cỏ xanh sang tuyết theo độ sáng (giữ vân chì)
    w = np.clip((v - 0.45) / 0.3, 0, 1) * np.clip(s / 0.25, 0, 1) * green * face
    vv = v[green & face & (w > 0.9)]
    lo, hi = (np.percentile(vv, 5), np.percentile(vv, 95)) if vv.size > 20 else (0.6, 0.95)
    t = np.clip((v - lo) / max(1e-3, hi - lo), 0, 1)[..., None]
    snow = SNOW_DARK + (SNOW_LIGHT - SNOW_DARK) * t
    conv = np.clip(rgb.astype(np.float32) * (1 - w[..., None]) + snow * w[..., None], 0, 255).astype(np.uint8)
    # rồi lấp hoa (cánh trắng, nhụy vàng, viền mực của hoa) và búi cỏ sẫm trên mặt cỏ bằng tuyết quanh đó: mặt tuyết sạch
    flower = face & ~green & ((v > 0.75) | ((h >= 15) & (h < 25) & (s > 0.4)))
    tuft = face & (h >= 25) & (h <= 90) & (v < 0.6)
    mask = cv2.dilate((flower | tuft).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    mask &= cv2.erode(face.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0   # không lấn ra viền mực mép mặt
    # lấp bằng mảng tuyết sạch gần đó (giữ vân chì), mỗi cụm chọn chỗ chép khớp viền nhất; còn sót thì inpaint
    out = conv.astype(np.float32)
    inner = cv2.erode(face.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    pending = mask.copy()  # cụm chưa lấp (cụm đã lấp thành tuyết sạch, chép được)
    H, W = mask.shape
    nm, lm, sm, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    left = np.zeros_like(mask)
    for i in range(1, nm):
        x, y, w0, h0, _ = sm[i]
        m = lm == i
        ring = (cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~m
        ys, xs = np.nonzero(m)
        ry, rx = np.nonzero(ring)
        best = None
        busy = cv2.dilate(pending.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        for dy in range(-48, 49, 3):
            for dx in range(-90, 91, 3):
                if abs(dx) < w0 and abs(dy) < h0:
                    continue
                sy, sx = ys + dy, xs + dx
                if sy.min() < 0 or sx.min() < 0 or sy.max() >= H or sx.max() >= W:
                    continue
                if not inner[sy, sx].all() or busy[sy, sx].any():
                    continue
                qy, qx = np.clip(ry + dy, 0, H - 1), np.clip(rx + dx, 0, W - 1)
                e = float(((out[qy, qx] - out[ry, rx]) ** 2).mean())
                if best is None or e < best[0]:
                    best = (e, dx, dy)
        if best is None:
            left |= m
            continue
        M = np.float32([[1, 0, best[1]], [0, 1, best[2]]])
        src = cv2.warpAffine(np.clip(out, 0, 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        al = np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0), m)[..., None]
        out = out * (1 - al) + src.astype(np.float32) * al
        pending &= ~m
    if left.any():
        out = cv2.inpaint(np.clip(out, 0, 255).astype(np.uint8), left.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA).astype(np.float32)
    flower = mask
    res = np.dstack([np.clip(out, 0, 255).astype(np.uint8), im[..., 3]])
    path = os.path.join(out_dir, "icon_home_tile_tuyet.png")
    Image.fromarray(res).save(path, optimize=True)
    print("ghi", path, "hoa", int(flower.sum()), "điểm, tuyết", int((w > 0.5).sum()), "điểm")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ICONS)
