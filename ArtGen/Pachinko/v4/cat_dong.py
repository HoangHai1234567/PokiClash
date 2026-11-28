# Cắt tờ phần động cảnh cầu tàu (tai_ve/hai_trinh/hai_au.png, Magnific GPT 2.6 1k, lưới 4 x 3) cho MachinePier:
#   hàng 1: hải âu bay (cánh lên, ngang, xuống) + lướt  -> pk_hai_au_bay_1..3, pk_hai_au_luot  (canh theo chóp mỏ, chung khung)
#   hàng 2: đứng, mổ, kêu, ngủ                           -> pk_hai_au_dung, _mo, _keu, _ngu       (canh theo đáy chân, chung khung)
#   hàng 3: lông vũ, thuyền buồm, mây nhỏ, mây dài        -> pk_long_vu, pk_thuyen, pk_may_1, pk_may_2
# Khung chung để đổi ảnh từng khung không làm thân nhảy. Ra Assets/03 Art/Pachinko/, ghi số đo v4/refs/dong_do.json.
# Chạy: py -3 -I ArtGen/Pachinko/v4/cat_dong.py
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PK, "..", ".."))
SRC = os.path.join(PK, "tai_ve", "hai_trinh", "hai_au.png")
ART = os.path.join(ROOT, "Assets", "03 Art", "Pachinko")
MAXS = 176  # hiện khoảng 60–90 px: lưu sẵn nhỏ (ảnh không mipmap)


def clean(a):
    a = a.copy()
    a[:, :, 3][a[:, :, 3] >= 250] = 255
    core = (a[:, :, 3] > 128).astype(np.uint8)
    a[:, :, 3][~(cv2.dilate(core, np.ones((9, 9), np.uint8)) > 0)] = 0
    return a


def cells(a, cols, rows):
    """mỗi mảnh liền trên cả tờ thuộc về ô chứa tâm của nó (hình lấn qua mép ô, như cánh hải âu lướt, vẫn đủ; vụn không lẫn sang ô
    bên); trả mỗi ô một ảnh cắt quanh các mảnh của ô đó"""
    h, w = a.shape[:2]
    m = (a[:, :, 3] > 8).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    owner = {}
    for i in range(1, n):
        if st[i][cv2.CC_STAT_AREA] < 40:
            continue
        c = min(cols - 1, int(cen[i][0] / (w / cols)))
        r = min(rows - 1, int(cen[i][1] / (h / rows)))
        owner.setdefault(r * cols + c, []).append(i)
    out = []
    for k in range(cols * rows):
        ids = owner.get(k, [])
        keep = np.isin(lab, ids)
        ys, xs = np.where(keep)
        x0, y0, x1, y1 = max(0, xs.min() - 8), max(0, ys.min() - 8), min(w, xs.max() + 9), min(h, ys.max() + 9)
        cell = a[y0:y1, x0:x1].copy()
        cell[:, :, 3][~keep[y0:y1, x0:x1]] = 0
        out.append(cell)
    return out


def bbox(a):
    ys, xs = np.where(a[:, :, 3] > 8)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def orange(a):
    r, g, b, al = [a[:, :, i].astype(int) for i in range(4)]
    return (r > 200) & (g > 110) & (g < 200) & (b < 90) & (al > 200)


def beak_tip(a):
    """chóp mỏ: điểm cam xa nhất bên phải trong nửa trên hình (chân cam nằm nửa dưới)"""
    x0, y0, x1, y1 = bbox(a)
    m = orange(a)
    m[int(y0 + (y1 - y0) * 0.62):, :] = False
    ys, xs = np.where(m)
    i = int(np.argmax(xs))
    return float(xs[i]), float(ys[i])


def feet_base(a):
    """đáy chân: giữa vùng cam thấp nhất; không có chân (ngủ) thì giữa đáy hình"""
    x0, y0, x1, y1 = bbox(a)
    m = orange(a)
    m[:int(y0 + (y1 - y0) * 0.6), :] = False
    ys, xs = np.where(m)
    if len(xs) > 30:
        return float(xs.mean()), float(ys.max())
    return (x0 + x1) / 2, float(y1 - 6)


def group(frames, anchor):
    """đặt các khung lên một khung chung sao cho điểm neo trùng nhau; trả ảnh và điểm neo (tỉ lệ khung)"""
    pts = [anchor(f) for f in frames]
    boxes = [bbox(f) for f in frames]
    left = max(p[0] - b[0] for p, b in zip(pts, boxes)) + 6
    right = max(b[2] - p[0] for p, b in zip(pts, boxes)) + 6
    up = max(p[1] - b[1] for p, b in zip(pts, boxes)) + 6
    down = max(b[3] - p[1] for p, b in zip(pts, boxes)) + 6
    W, H = int(round(left + right)), int(round(up + down))
    outs = []
    for f, p in zip(frames, pts):
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        c.alpha_composite(Image.fromarray(f, "RGBA"), (int(round(left - p[0])), int(round(up - p[1]))))
        outs.append(c)
    return outs, [round(left / W, 4), round(up / H, 4)], [W, H]


def fit(im, side=MAXS):
    s = min(1.0, side / max(im.size))
    return im if s >= 1 else im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)


def main():
    a = clean(np.array(Image.open(SRC).convert("RGBA")))
    cs = cells(a, 4, 3)
    do = {}
    fly, anc, size = group(cs[0:4], beak_tip)
    for im, n in zip(fly, ["pk_hai_au_bay_1", "pk_hai_au_bay_2", "pk_hai_au_bay_3", "pk_hai_au_luot"]):
        fit(im).save(os.path.join(ART, n + ".png"))
    do["bay"] = {"size": size, "beak": anc}
    stand, anc2, size2 = group(cs[4:8], feet_base)
    for im, n in zip(stand, ["pk_hai_au_dung", "pk_hai_au_mo", "pk_hai_au_keu", "pk_hai_au_ngu"]):
        fit(im).save(os.path.join(ART, n + ".png"))
    do["dung"] = {"size": size2, "feet": anc2}
    for f, n in zip(cs[8:12], ["pk_long_vu", "pk_thuyen", "pk_may_1", "pk_may_2"]):
        x0, y0, x1, y1 = bbox(f)
        im = Image.fromarray(f[max(0, y0 - 4):y1 + 4, max(0, x0 - 4):x1 + 4], "RGBA")
        fit(im, 256 if n.startswith("pk_may") else MAXS).save(os.path.join(ART, n + ".png"))
        do[n] = list(im.size)
    os.makedirs(os.path.join(HERE, "refs"), exist_ok=True)
    with open(os.path.join(HERE, "refs", "dong_do.json"), "w", encoding="utf-8") as fo:
        json.dump(do, fo, ensure_ascii=False, indent=1)
    print("phần động:", do)


if __name__ == "__main__":
    main()
