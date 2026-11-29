# -*- coding: utf-8 -*-
"""QUỶ ĐÁ (tướng khởi đầu Thổ mới, suất `thach_nhan`): tách nền xanh concept và cắt mảnh theo mảng rời để rig AtomSpine.

    py -3 -I ArtGen/Spine/quy_da/quy_da_cat.py 1    → quy_da_1/images/*.png + quy_da_1/parts.json + kiem_cat_1.png
    py -3 -I ArtGen/Spine/quy_da/quy_da_cat.py 2    → quy_da_2/... (dạng 2, thêm 2 giáp vai bay vai_xa / vai_gan)

Concept (nền #3AE03A, không viền; người dùng chọn 2026-11-29): dạng 1 inbox/quy_da_1/tai_ve/L2_A.png (sa thạch), dạng 2
inbox/quy_da_2/tai_ve/L1_B.png (giáp vai bay). Tay chân bay rời kiểu spirit nên mỗi mảnh là một mảng liền, không bị che: không cần vẽ bù.
Tách nền: độ "xanh trội" g - max(r, b) → alpha mềm 2 ngưỡng; điểm mép tách ngược màu F = (C - (1-α)·nền) / α rồi kẹp g ≤ max(r, b)+4.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SPINE = os.path.dirname(HERE)
FORM = sys.argv[1] if len(sys.argv) > 1 else "1"
SRC = os.path.join(SPINE, "inbox", *({"1": ("quy_da_1", "tai_ve", "L2_A.png"), "2": ("quy_da_2", "tai_ve", "L1_B.png")}[FORM]))
PRJ = os.path.join(HERE, f"quy_da_{FORM}")
IMG = os.path.join(PRJ, "images")
T_LO, T_HI = 28, 70      # g - max(r,b): ≤ T_LO giữ hẳn, ≥ T_HI nền hẳn
PAD = 6
BIG = 8000               # mảng lớn hơn = bộ phận chính; nhỏ hơn = đá vụn


def main():
    a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dom = g - np.maximum(r, b)
    al = np.clip((T_HI - dom) / (T_HI - T_LO), 0, 1)
    BG = np.array([58, 224, 58], np.float32)
    ae = np.clip(al, 0.08, 1)[..., None]
    F = np.clip((a - (1 - ae) * BG) / ae, 0, 255)
    F = np.where((al < 1)[..., None], F, a)
    r2, g2, b2 = F[..., 0], F[..., 1], F[..., 2]
    lim = np.maximum(r2, b2) + 4
    g2 = np.where(g2 > lim, lim, g2)
    rgb = np.stack([r2, g2, b2], -1)
    al[al < 0.04] = 0
    m = (al > 0.5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((5, 5), np.uint8)), 8)
    H, W = m.shape
    info = []
    for i in range(1, n):
        if st[i, 4] <= 300:
            continue
        x, y, w, h = st[i, :4]
        info.append(dict(i=i, area=int(st[i, 4]), bbox=[int(x), int(y), int(x + w), int(y + h)], cx=float(cen[i][0]), cy=float(cen[i][1])))
    info.sort(key=lambda p: -p["area"])
    big = [p for p in info if p["area"] > BIG]
    small = [p for p in info if p["area"] <= BIG]
    names = {}
    head = big[0]
    names[head["i"]] = "dau"
    rest = big[1:]
    feet = sorted([p for p in rest if p["cy"] > 0.78 * H], key=lambda p: p["cx"])
    names[feet[0]["i"]] = "chan_xa"
    names[feet[1]["i"]] = "chan_gan"
    rest = [p for p in rest if p not in feet]
    if FORM == "2":            # hai giáp vai: hai mảng trên cùng (ngoài đầu)
        vai = sorted(sorted(rest, key=lambda p: p["cy"])[:2], key=lambda p: p["cx"])
        names[vai[0]["i"]] = "vai_xa"
        names[vai[1]["i"]] = "vai_gan"
        rest = [p for p in rest if p not in vai]
    mid = sorted(rest, key=lambda p: p["cx"])
    assert len(mid) == 3, [p["area"] for p in mid]
    names[mid[0]["i"]] = "nam_xa"
    names[mid[1]["i"]] = "than"
    names[mid[2]["i"]] = "nam_gan"
    for k, p in enumerate(sorted(small, key=lambda p: p["cx"])):
        names[p["i"]] = f"da{k + 1}"
    os.makedirs(IMG, exist_ok=True)
    parts = []
    kiem = Image.new("RGBA", (W, H), (60, 60, 70, 255))
    for p in info:
        nm = names[p["i"]]
        x0, y0, x1, y1 = p["bbox"]
        x0, y0, x1, y1 = max(0, x0 - PAD), max(0, y0 - PAD), min(W, x1 + PAD), min(H, y1 + PAD)
        own = (lab[y0:y1, x0:x1] == p["i"])
        alp = (al[y0:y1, x0:x1] * own * 255).astype(np.uint8)
        im = Image.fromarray(np.dstack([rgb[y0:y1, x0:x1].astype(np.uint8), alp]), "RGBA")
        im.save(os.path.join(IMG, nm + ".png"))
        kiem.alpha_composite(im, (x0, y0))
        parts.append(dict(name=nm, at=[x0, y0], size=[x1 - x0, y1 - y0], bbox=p["bbox"], c=[round(p["cx"], 1), round(p["cy"], 1)]))
        print(f"{nm:8s} at {x0},{y0} size {x1 - x0}x{y1 - y0}")
    fb = max(p["bbox"][3] for p in info if names[p["i"]].startswith("chan"))
    fx = (feet[0]["cx"] + feet[1]["cx"]) / 2
    out = dict(src=os.path.relpath(SRC, SPINE).replace("\\", "/"), canvas=[W, H], origin=[round(fx), fb + 4], parts=parts)
    json.dump(out, open(os.path.join(PRJ, "parts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kiem.convert("RGB").save(os.path.join(HERE, f"kiem_cat_{FORM}.png"))
    print("gốc", out["origin"])


if __name__ == "__main__":
    main()
