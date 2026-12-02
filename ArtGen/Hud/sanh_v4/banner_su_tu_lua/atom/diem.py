# -*- coding: utf-8 -*-
"""Đo điểm đặt xương từ các mảnh (images/*.png + manh.json) -> diem.json; dựng tờ soi xem_diem.jpg (mảnh ghép + xương).

    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/atom/diem.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "images")
INFO = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))
W, H = 1152, 339


def load(name):
    e = INFO[name]
    a = np.asarray(Image.open(os.path.join(IMG, name + ".png")).convert("RGBA")).astype(int)
    return a, e


def to_rig(e, px, py):
    """điểm ảnh mảnh -> rig"""
    return float(e["left"] + px), float(H - (e["top"] + py))


def centerline(name, xs_rig):
    """tâm theo cột của mảnh ở các x (rig) cho trước"""
    a, e = load(name)
    m = a[..., 3] > 100
    out = []
    for X in xs_rig:
        c = int(round(X - e["left"]))
        c = min(max(c, 0), m.shape[1] - 1)
        ys = np.nonzero(m[:, max(0, c - 2):c + 3].any(axis=1))[0]
        out.append((X, H - (e["top"] + (ys.min() + ys.max()) / 2)))
    return out


def ends(mask):
    """hai đầu xa nhất của một sợi (khung xương thô = điểm có hình)"""
    ys, xs = np.nonzero(mask)
    pts = np.stack([xs, ys], 1).astype(float)
    sel = pts[np.random.default_rng(0).choice(len(pts), size=min(1500, len(pts)), replace=False)]
    d = ((sel[:, None, :] - sel[None, :, :]) ** 2).sum(axis=2)
    i, j = np.unravel_index(d.argmax(), d.shape)
    return sel[i], sel[j], pts


def along(pts, p0, p1, n):
    """n+1 điểm dọc sợi từ p0 tới p1: chia theo hình chiếu lên p0->p1, lấy trung bình điểm có hình trong mỗi khúc"""
    v = p1 - p0
    L2 = v @ v
    t = ((pts - p0) @ v) / L2
    out = [p0]
    for k in range(1, n):
        lo, hi = (k - 0.5) / n, (k + 0.5) / n
        s = pts[(t >= lo) & (t < hi)]
        out.append(s.mean(axis=0) if len(s) else p0 + v * k / n)
    out.append(p1)
    return out


def main():
    P = {}
    # ---- rồng: thân từ mép phải tới cổ
    # thân rồng (đường mới): từ mép cắt trên (gốc, ghim) dọc thân tới cổ, chia theo khoảng cách trắc địa trong hình
    a, e = load("rong_than")
    m = a[..., 3] > 100
    m = ndimage.binary_opening(m, iterations=2)
    lab_, n_ = ndimage.label(m)
    m = lab_ == (np.argmax(ndimage.sum(m, lab_, range(1, n_ + 1))) + 1)
    r0 = np.nonzero(m.any(axis=1))[0].min()
    from collections import deque
    dist = np.full(m.shape, -1, np.int32)
    q = deque()
    for y_, x_ in zip(*np.nonzero(m[r0:r0 + 3])):
        dist[y_ + r0, x_] = 0
        q.append((y_ + r0, x_))
    while q:
        y_, x_ = q.popleft()
        for dy_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy_, xx_ = y_ + dy_, x_ + dx_
            if 0 <= yy_ < m.shape[0] and 0 <= xx_ < m.shape[1] and m[yy_, xx_] and dist[yy_, xx_] < 0:
                dist[yy_, xx_] = dist[y_, x_] + 1
                q.append((yy_, xx_))
    dmax = dist.max()
    pts = []
    for k in range(6):
        lo, hi = max(0, k / 5 * dmax - 6), k / 5 * dmax + 6
        if k == 0:
            lo, hi = 0, 8
        if k == 5:
            lo, hi = dmax - 46, dmax - 30  # cổ: lùi vào trong đầu cổ
        ys_, xs_ = np.nonzero((dist >= lo) & (dist <= hi))
        pts.append(to_rig(e, xs_.mean(), ys_.mean()))
    P["rong_chain"] = [[round(x, 1), round(y, 1)] for x, y in pts]
    P["rong_cut_y"] = round(H - (e["top"] + r0), 1)
    # ---- đầu rồng
    a, e = load("rong_dau")
    al = a[..., 3] > 100
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    teal = al & (b > 120) & (g > 150) & (r < 140) & (b > r + 40)
    white = al & (r > 225) & (g > 225) & (b > 215)
    lab, n = ndimage.label(white)
    sz = ndimage.sum(white, lab, range(1, n + 1))
    eyes = [ndimage.center_of_mass(lab == k + 1) for k in np.argsort(-sz)[:2]]
    ey = np.mean([q[0] for q in eyes])
    ex = np.mean([q[1] for q in eyes])
    P["mat_rong_x"] = round(to_rig(e, ex, ey)[0], 1)
    ty_, tx_ = np.nonzero(teal)
    mane_c = to_rig(e, tx_.mean(), ty_.mean())
    # mõm: điểm trái nhất của đầu quanh hàng mắt
    rows = slice(int(ey - 10), int(ey + 60))
    cols = np.nonzero(al[rows].any(axis=0))[0]
    snout = to_rig(e, cols.min(), ey + 25)
    root = (mane_c[0] - 20, mane_c[1] + 25)
    P["dau_r"] = [[round(root[0], 1), round(root[1], 1)], [round(snout[0], 1), round(snout[1], 1)]]
    # bờm: điểm trên và dưới của vùng xanh ngọc (nửa sau)
    sel = tx_ > np.percentile(tx_, 45)
    up = ty_[sel] < np.median(ty_[sel])
    b1 = to_rig(e, tx_[sel][~up].mean(), ty_[sel][~up].mean())
    b2 = to_rig(e, tx_[sel][up].mean(), ty_[sel][up].mean())
    P["bom"] = [[round(b1[0], 1), round(b1[1], 1)], [round(b2[0], 1), round(b2[1], 1)]]
    # ---- hàm: bản lề = đầu phải, chóp = đầu trái
    a, e = load("rong_ham")
    al = a[..., 3] > 100
    ys, xs_ = np.nonzero(al)
    right = xs_ > np.percentile(xs_, 92)
    left = xs_ < np.percentile(xs_, 6)
    hinge = to_rig(e, xs_[right].mean(), ys[right].mean())
    tip = to_rig(e, xs_[left].mean(), ys[left].mean())
    P["ham"] = [[round(hinge[0], 1), round(hinge[1], 1)], [round(tip[0], 1), round(tip[1], 1)]]
    # ---- râu: gốc = đầu gần mõm
    sx, sy = snout
    for nm, nb in (("rau_tren", 2), ("rau_duoi", 3)):
        a, e = load(nm)
        p0, p1, pts = ends(a[..., 3] > 100)
        r0, r1 = to_rig(e, *p0), to_rig(e, *p1)
        d0 = math.hypot(r0[0] - (sx + 40), r0[1] - sy)
        d1 = math.hypot(r1[0] - (sx + 40), r1[1] - sy)
        if d1 < d0:
            p0, p1 = p1, p0
        q = along(pts, p0, p1, nb)
        P[nm] = [[round(v, 1) for v in to_rig(e, *pp)] for pp in q]
    # ---- dây đèn lồng: xương ở giữa từng cặp lồng đèn, trên dây
    lan = INFO["den_long"]
    xs_l = [c[0] for c in lan]
    a, e = load("day_den")
    al = a[..., 3] > 100
    dl = []
    for k in range(0, len(xs_l) - 1, 2):
        X = (xs_l[k] + xs_l[k + 1]) / 2
        c = int(round(X - e["left"]))
        ys = np.nonzero(al[:, c])[0]
        dl.append([round(X, 1), round(H - (e["top"] + ys.min() + 2), 1)])
    P["dl"] = dl
    P["day_y"] = round(float(np.mean([d[1] for d in dl])), 1)
    # ---- Tiểu Quỷ
    a, e = load("quy_than")
    al = a[..., 3] > 100
    ys, xs_ = np.nonzero(al)
    cx = float(xs_.mean())
    bot = to_rig(e, cx, ys.max())
    top = to_rig(e, cx, ys.min())
    # đỉnh đầu (không tính sừng): hàng trên cùng ở giữa thân
    col = al[:, int(cx) - 3:int(cx) + 4].any(axis=1)
    head_top = to_rig(e, cx, np.nonzero(col)[0].min())
    P["quy"] = [round(bot[0], 1), round(bot[1] + 2, 1)]
    hgt = head_top[1] - bot[1]
    P["than"] = [[round(bot[0], 1), round(bot[1] + 6, 1)], [round(bot[0], 1), round(bot[1] + hgt * 0.45, 1)],
                 [round(head_top[0], 1), round(head_top[1], 1)]]
    mi = INFO["mi"]
    P["mat"] = [round((mi["mi_trai"]["x"] + mi["mi_phai"]["x"]) / 2, 1), round((mi["mi_trai"]["y"] + mi["mi_phai"]["y"]) / 2, 1)]
    # tóc: đỉnh = điểm cao nhất; gốc = giữa tóc ngang đỉnh đầu
    a, e = load("quy_toc")
    al = a[..., 3] > 100
    ys, xs_ = np.nonzero(al)
    tip = to_rig(e, xs_[ys.argmin()], ys.min())
    base_y = H - head_top[1] - e["top"] + 10  # hàng ảnh tóc ngang dưới đỉnh đầu 10 px
    row = np.nonzero(al[int(base_y)])[0]
    base = to_rig(e, row.mean(), base_y)
    q = along(np.stack([xs_, ys], 1).astype(float), np.array([row.mean(), base_y]), np.array([xs_[ys.argmin()], ys.min()]), 3)
    P["toc"] = [[round(v, 1) for v in to_rig(e, *pp)] for pp in q]
    # lưỡi lửa phải: điểm phải nhất ở nửa trên tóc
    upper = ys < np.percentile(ys, 70)
    j = np.argmax(xs_[upper])
    rp = to_rig(e, xs_[upper][j], ys[upper][j])
    P["toc_p"] = [[round(base[0] + 30, 1), round(base[1] + 10, 1)], [round(rp[0], 1), round(rp[1], 1)]]
    # tay: 2 nắm đấm (khối nâu sẫm lớn nhất) -> trục xoay ở giữa; quả cầu
    a, e = load("tay")
    al = a[..., 3] > 100
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dark = al & (r < 150) & (g < 110) & (b < 90)
    nc0 = INFO["ngoc_tam"]
    YY, XX = np.mgrid[0:al.shape[0], 0:al.shape[1]]
    far = np.hypot(e["left"] + XX - nc0[0], H - (e["top"] + YY) - nc0[1]) > 110  # bỏ nét viền quả cầu lửa
    dark = ndimage.binary_opening(dark & far, iterations=4)  # bỏ nét viền mảnh (viền gậy nối 2 nắm)
    dark = ndimage.binary_closing(dark, iterations=4)
    lab, n = ndimage.label(dark)
    sz = ndimage.sum(dark, lab, range(1, n + 1))
    fists = sorted([ndimage.center_of_mass(lab == k + 1) for k in np.argsort(-sz)[:2]], key=lambda q: q[1])
    f1 = to_rig(e, fists[0][1], fists[0][0])
    f2 = to_rig(e, fists[1][1], fists[1][0])
    P["nam"] = [[round(f1[0], 1), round(f1[1], 1)], [round(f2[0], 1), round(f2[1], 1)]]
    piv = ((f1[0] + f2[0]) / 2, (f1[1] + f2[1]) / 2)
    nc = INFO["ngoc_tam"]
    P["tay"] = [[round(piv[0], 1), round(piv[1], 1)], [round(nc[0], 1), round(nc[1], 1)]]
    # lửa quả cầu: điểm xa tâm nhất phía trên trái (ngược hướng gậy)
    a, e = load("ngoc")
    al = a[..., 3] > 100
    ys, xs_ = np.nonzero(al)
    R = np.stack([e["left"] + xs_, H - (e["top"] + ys)], 1)
    d = R - np.array(nc)
    score = -d[:, 0] + 0.3 * d[:, 1]
    tipf = R[score.argmax()]
    mid = (np.array(nc) + tipf) / 2
    P["lua"] = [[round(nc[0] - 6, 1), round(nc[1] + 4, 1)], [round(mid[0], 1), round(mid[1], 1)], [round(tipf[0], 1), round(tipf[1], 1)]]
    with open(os.path.join(HERE, "diem.json"), "w", encoding="utf-8") as fp:
        json.dump(P, fp, ensure_ascii=False, indent=1, default=float)
    for k, v in P.items():
        print(k, v)
    # tờ soi
    comp = Image.new("RGBA", (W, H), (40, 40, 40, 255))
    comp.alpha_composite(Image.open(os.path.join(IMG, "troi.png")).convert("RGBA"), (INFO["troi"]["left"], INFO["troi"]["top"]))
    for nm in ["day_den", "rong_than", "rong_dau", "rong_ham", "rau_tren", "rau_duoi", "san", "quy_toc", "quy_than", "tay", "ngoc"]:
        ee = INFO[nm]
        pc = Image.open(os.path.join(IMG, nm + ".png")).convert("RGBA")
        canvas = Image.new("RGBA", (W, H + 400), (0, 0, 0, 0))
        canvas.alpha_composite(pc, (ee["left"], ee["top"] + 200))
        comp.alpha_composite(canvas.crop((0, 200, W, 200 + H)))
    S = 2
    big = comp.resize((W * S, H * S))
    d = ImageDraw.Draw(big)

    def pt(p):
        return p[0] * S, (H - p[1]) * S

    def line(ps, col):
        d.line([pt(p) for p in ps], fill=col, width=3)
        for p in ps:
            x, y = pt(p)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=col, width=2)

    line(P["rong_chain"], (255, 255, 0))
    line(P["dau_r"], (0, 255, 255))
    line(P["ham"], (255, 128, 0))
    line(P["rau_tren"], (255, 255, 255))
    line(P["rau_duoi"], (255, 255, 255))
    for p in P["bom"] + P["dl"] + [P["mat"], P["quy"]]:
        line([p], (0, 255, 0))
    line(P["than"], (255, 0, 0))
    line(P["toc"], (255, 255, 0))
    line(P["toc_p"], (255, 200, 0))
    line(P["tay"], (0, 200, 255))
    line(P["lua"], (255, 0, 255))
    line(P["nam"], (0, 255, 0))
    big.convert("RGB").save(os.path.join(HERE, "xem_diem.jpg"), quality=85)


if __name__ == "__main__":
    main()
