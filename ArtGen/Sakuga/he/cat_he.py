# -*- coding: utf-8 -*-
"""Cắt tranh thanh tải 4 hệ còn lại (người dùng 2026-11-30: "thanh loading này có thể làm tiếp cho 4 hệ còn lại") thành sprite Unity,
cùng cách với bản Thủy (ArtGen/Sakuga/song/cat_song.py, gọi lại các hàm của nó):
  - viền, nền kem, mặt nạ lòng: DÙNG CHUNG của bản Thủy (Baked/Sakuga/LuotSong/thanh_vien|nen|long), nên mọi hệ cùng một khung thanh;
  - lòng thanh (thanh_nuoc): khung 5 (thanh đầy) của dải khung chính của hệ, căn khít theo khung viền thanh Thủy (dò mép mực trên, dưới,
    trái, phải rồi kéo về đúng chỗ), vá chỗ ván của tướng đè lên mép trên;
  - mép trước 6 khung (gen/song.png), bùng nổ cuối thanh 6 khung (gen/no.png), 6 dáng (gen/dang.png): như cat_song, bộ dò nét mực chặt
    hơn (mực nâu rất sẫm; đỏ dung nham, xanh lá đậm, nâu đất không phải mực).
Nguồn: ArtGen/Sakuga/he/<hệ>/khung_chinh/strip_1.png + gen/*.png (Magnific, project PokiWar, GPT 2.6 1k high; prompt cạnh đó, viet_prompt.py).
Ra: Assets/03 Art/Baked/Sakuga/Luot<Hệ>/*.png + he/<hệ>/meta.json (SakugaKitMenu đọc khi gắn prefab) + he/<hệ>/xem/ghep_thu.png.
    py -3 -I ArtGen/Sakuga/he/cat_he.py [hoa moc kim tho]
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SONG = os.path.join(ROOT, "ArtGen", "Sakuga", "song")
sys.path.insert(0, SONG)
import cat_song as cs  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
T = cs.T
HE = {"hoa": "LuotHoa", "moc": "LuotMoc", "kim": "LuotKim", "tho": "LuotTho"}
# màu hạt toé của lớp hiệu ứng (giọt, bọt, bụi) theo chất liệu từng hệ
FX = {
    "hoa": dict(drop=(255, 150, 46), foam=(255, 222, 96), puff=(150, 140, 134)),
    "moc": dict(drop=(132, 200, 84), foam=(226, 245, 150), puff=(206, 232, 160)),
    "kim": dict(drop=(176, 168, 232), foam=(246, 246, 255), puff=(220, 220, 236)),
    "tho": dict(drop=(232, 176, 90), foam=(250, 230, 178), puff=(230, 212, 168)),
}
WIN = (1300, 1530)  # khung 5 của dải (y), như cat_song cắt S[1365:1505, 55:965]
CROP = (1365, 1505, 55, 965)


def ink_strict(a):
    """mực nâu rất sẫm của nét vẽ (≈ 50,30,15); màu sẫm của chất liệu (đỏ, xanh lá, nâu đất, chàm) không tính"""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return ((r + g + b) < 200) & (g <= r + 15) & (b <= r + 25) & ((r - b) < 70) & (a[..., 3] > 100)


def paper(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    return (r > 225) & (g > 220) & (b > 190) & ((mx - mn) < 45)


def bar_box(S):
    """mép mực trên, dưới, trái, phải của thanh khung 5 (toạ độ dải)"""
    y0, y1 = WIN
    W = S[y0:y1, 20:1004]
    ink = ink_strict(W)
    rows = cs.bands(ink[:, 120:820].mean(1), 0.3)
    top, bot = rows[0][0], rows[-1][1]
    mid = ink[(top + bot) // 2 - 12:(top + bot) // 2 + 12]
    cols = np.where(mid.any(0))[0]
    return y0 + top, y0 + bot, 20 + cols.min(), 20 + cols.max()


def water_geo():
    """hình học thanh Thủy như cat_song.cut_bar: khung cắt, mặt nạ lòng, vùng dưới viền, lát cắt, tỉ lệ"""
    S = cs.load("khung_chinh/strip_B.png")
    y0, y1, x0, x1 = CROP
    C = S[y0:y1, x0:x1].copy()
    # vá chỗ ván đè viền trên y như cat_song.cut_bar (không vá thì khối tướng dính vào viền, khung thanh tính sai)
    a, b, sh, f = 745 - 55, 910 - 55, 200, 12
    src = C[0:70, a - sh:b - sh].copy()
    ramp = np.ones(b - a, np.float32)
    ramp[:f] = np.linspace(0, 1, f)
    ramp[-f:] = np.linspace(1, 0, f)
    C[0:70, a:b] = C[0:70, a:b] * (1 - ramp[None, :, None]) + src * ramp[None, :, None]
    C[..., 3] = 255
    ink = ndi.binary_closing(cs.ink_brown(C), iterations=1)
    lab, n = ndi.label(~ink)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    sizes = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    interior = None
    for i in np.argsort(-sizes):
        if (i + 1) not in border:
            interior = lab == (i + 1)
            break
    interior = ndi.binary_fill_holes(interior)
    capsule = ndi.binary_fill_holes(~bg)
    ys, xs = np.where(capsule)
    bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
    pad = 4
    sl = (slice(max(0, by0 - pad), by1 + pad + 1), slice(max(0, bx0 - pad), bx1 + pad + 1))
    s = T / (by1 - by0 + 1)
    under = ndi.binary_dilation(interior, iterations=3) & capsule
    return dict(S=S, sl=sl, s=s, interior=interior[sl], under=under[sl], box=bar_box(S))


def fill_he(he, geo):
    """lòng thanh của hệ: khung 5 dải hệ kéo về khung thanh Thủy, vá ván đè mép trên, lấy màu trong lòng, giãn xuống dưới viền"""
    S = cs.load(os.path.join(HERE, he, "khung_chinh", "strip_1.png"))
    Wt, Wb, Wl, Wr = geo["box"]
    Et, Eb, El, Er = bar_box(S)
    sx, sy = (Wr - Wl) / (Er - El), (Wb - Wt) / (Eb - Et)
    M = np.float32([[sx, 0, Wl - El * sx], [0, sy, Wt - Et * sy]])
    Sa = cv2.warpAffine(S, M, (S.shape[1], S.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    y0, y1, x0, x1 = CROP
    C = Sa[y0:y1, x0:x1].copy()
    C[..., 3] = 255
    tl = Wt - y0  # hàng mép trên trong khung cắt
    Wd = C.shape[1]
    # cột có tướng / ván phía trên mép (chỉ nửa phải: cỏ, lá nhô lên mép ở nửa trái không tính)
    above = ~paper(C[max(0, tl - 45):max(1, tl - 5)])
    col = above.mean(0) > 0.04
    col[: int(Wd * 0.6)] = False
    col = ndi.binary_dilation(col, iterations=14)
    # ván đè sâu nhất ~18 hàng dưới mép trên (đo nét mực ván trong lòng): vá tới tl + 22 rồi hoà dần 8 hàng (vá sâu quá cắt ngang hoa,
    # vân tinh thể)
    ry0, ry1, fv, sh, f = max(0, tl - 4), tl + 22, 8, 200, 12
    vr = np.ones(ry1 + fv - ry0, np.float32)
    vr[-fv:] = np.linspace(1, 0, fv + 1)[1:]
    lab, n = ndi.label(col)
    for i in range(1, n + 1):
        xs = np.where(lab == i)[0]
        a, b = xs.min(), xs.max() + 1
        if a - sh < 0:
            continue
        src = C[ry0:ry1 + fv, a - sh:b - sh].copy()
        w = b - a
        ramp = np.ones(w, np.float32)
        k = min(f, w // 2)
        ramp[:k] = np.linspace(0, 1, k)
        ramp[w - k:] = np.linspace(1, 0, k)
        wgt = (vr[:, None] * ramp[None, :])[..., None]
        C[ry0:ry1 + fv, a:b] = C[ry0:ry1 + fv, a:b] * (1 - wgt) + src * wgt
        print(f"  {he}: vá ván đè mép trên, cột {a}..{b}")
    C = C[geo["sl"]]
    inner = ndi.binary_erosion(geo["interior"], iterations=3)  # lệch căn 1-2 px không lấy phải mực viền của dải hệ
    idx = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    nuoc = C[idx[0], idx[1]].copy()
    nuoc[..., 3] = geo["under"] * 255.0
    out = cs.scale(nuoc, geo["s"])
    cs.save(out, "thanh_nuoc.png")
    return out


def strip_rider_height(he, geo):
    """chiều cao tướng + ván ngồi ở đầu phải khung 5 (phần T), để co 6 dáng đúng cỡ như dải đã duyệt"""
    S = cs.load(os.path.join(HERE, he, "khung_chinh", "strip_1.png"))
    t, b, l, r = bar_box(S)
    reg = S[t - 160:t, l + int((r - l) * 0.62):r + 30]  # trên nét mép trên (ván lún vài px vào mép: cộng 3 px)
    m = ~paper(reg) & (reg[..., 3] > 100)
    m = ndi.binary_opening(m, iterations=1)
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, index=np.arange(1, n + 1))
    big = lab == (1 + int(np.argmax(sizes)))
    ys = np.where(big.any(1))[0]
    return (reg.shape[0] - ys.min() + 3) / (b - t + 1)


def cut_poses_he(he, rider_h):
    """6 dáng (tờ không vẽ hiệu ứng nên giữ mọi mảnh gần thân); cỡ: dáng ngồi vui cao rider_h × T như dải khung chính"""
    A = cs.load("gen/dang.png")
    H, W = A.shape[:2]
    res = []
    for r in range(2):
        for c in range(3):
            C = A[r * H // 2:(r + 1) * H // 2, c * W // 3:(c + 1) * W // 3].copy()
            op = C[..., 3] > 60
            lab, n = ndi.label(op)
            sizes = ndi.sum(op, lab, index=np.arange(1, n + 1))
            body = int(np.argmax(sizes)) + 1
            by, bx = np.where(lab == body)
            bx0, bx1, by0, by1 = bx.min(), bx.max(), by.min(), by.max()
            mw, mh = 0.25 * (bx1 - bx0), 0.25 * (by1 - by0)
            keep = np.zeros(n + 1, bool)
            for j in range(1, n + 1):
                if sizes[j - 1] < 30:
                    continue
                yy, xx = np.where(lab == j)
                if bx0 - mw <= xx.mean() <= bx1 + mw and by0 - mh <= yy.mean() <= by1 + mh:
                    keep[j] = True
            C[..., 3] *= keep[lab]
            ys_, xs_ = np.where(C[..., 3] > 60)
            bottom = ys_.max()
            low = xs_[ys_ >= bottom - 12]
            res.append(dict(img=C, ax=float((low.min() + low.max()) / 2), ay=float(bottom), w=float(bx1 - bx0),
                            h=float(ys_.max() - ys_.min() + 1)))
    s = rider_h * T / res[4]["h"]  # dáng 5 (ngồi vui trên ván) = dáng khung 5 của dải
    print(f"  {he}: dáng cao {rider_h:.2f} T -> tỉ lệ {s:.3f}, ván dài {res[5]['w'] * s / T:.2f} T")
    L = max(r["ax"] for r in res) * s
    R = max(r["img"].shape[1] - r["ax"] for r in res) * s
    U = max(r["ay"] for r in res) * s
    D = max(r["img"].shape[0] - r["ay"] for r in res) * s
    Wc, Hc = int(np.ceil(L + R)), int(np.ceil(U + D))
    outs = []
    for r in res:
        im = cs.scale(r["img"], s)
        c = np.zeros((Hc, Wc, 4), np.float32)
        ox, oy = int(round(L - r["ax"] * s)), int(round(U - r["ay"] * s))
        h, w = min(im.shape[0], Hc - oy), min(im.shape[1], Wc - ox)
        c[oy:oy + h, ox:ox + w] = im[:h, :w]
        outs.append(c)
    op = np.zeros((Hc, Wc), bool)
    for c in outs:
        op |= c[..., 3] > 8
    yy, xx = np.where(op)
    cx0, cx1, cy0, cy1 = max(0, xx.min() - 2), xx.max() + 3, max(0, yy.min() - 2), yy.max() + 3
    outs = [c[cy0:cy1, cx0:cx1] for c in outs]
    for name, c in zip(cs.POSES, outs):
        cs.save(c, f"tt_{name}.png")
    vy = np.where(outs[5][..., 3].max(1) > 60)[0]
    return dict(names=cs.POSES, w=outs[0].shape[1], h=outs[0].shape[0], anchorX=L - cx0, anchorY=U - cy0,
                boardCY=float((vy.min() + vy.max()) / 2))


def one(he, geo, bar_meta, shared):
    d = os.path.join(HERE, he)
    out = os.path.join(ROOT, "Assets", "03 Art", "Baked", "Sakuga", HE[he])
    xem = os.path.join(d, "xem")
    os.makedirs(xem, exist_ok=True)
    print("==", he, "->", out)
    # trỏ các hàm của cat_song vào thư mục hệ
    cs.HERE, cs.OUT = d, out
    names = {"gen/song_B.png": "gen/song.png", "gen/vuong_mien.png": "gen/no.png"}
    cs.load = lambda p, _l=LOAD: _l(os.path.join(d, names.get(p, p)) if not os.path.isabs(p) else p)
    cs.ink_brown = ink_strict
    try:
        nuoc = fill_he(he, geo)
        tops, ins, metas, common = cs.cut_crest()
        top_c, top_L = common(tops)
        op = np.zeros(top_c[0].shape[:2], bool)
        for c in top_c:
            op |= c[..., 3] > 8
        yy, xx = np.where(op)
        cx0, cx1, cy0 = max(0, xx.min() - 2), xx.max() + 3, max(0, yy.min() - 2)
        top_c = [c[cy0:, cx0:cx1] for c in top_c]
        top_L -= cx0
        inner_h = bar_meta["innerB"] - bar_meta["innerT"] + 1
        in_c, in_L = common(ins, height_fix=inner_h)
        op = np.zeros(in_c[0].shape[:2], bool)
        for c in in_c:
            op |= c[..., 3] > 8
        xx = np.where(op.any(0))[0]
        ix0, ix1 = max(0, xx.min() - 2), xx.max() + 3
        in_c = [c[:, ix0:ix1] for c in in_c]
        in_L -= ix0
        cs.feather(top_c, crest_ov=cs.OV * metas[0]["s"])
        for i, c in enumerate(top_c):
            cs.save(c, f"song_tren_{i}.png")
        for i, c in enumerate(in_c):
            cs.save(c, f"song_trong_{i}.png")
        crest = dict(n=len(top_c), top=dict(w=top_c[0].shape[1], h=top_c[0].shape[0], anchorX=top_L),
                     inside=dict(w=in_c[0].shape[1], h=in_c[0].shape[0], anchorX=in_L),
                     faceMin=[m["faceMin"] - m["anchor"] for m in metas],
                     faceMax=[m["faceMax"] - m["anchor"] for m in metas],
                     lip=[[m["lipX"] - m["anchor"], -m["lipY"]] for m in metas],
                     ride=[[m["rideX"] - m["anchor"], -m["rideY"]] for m in metas],
                     overlap=cs.OV * metas[0]["s"])
        splash = cs.cut_splash(inner_h)
        cs.HERE = d
        rider_h = strip_rider_height(he, geo)
        cs.load = lambda p, _l=LOAD: _l(os.path.join(d, p) if not os.path.isabs(p) else p)
        poses = cut_poses_he(he, rider_h)
    finally:
        cs.HERE, cs.OUT, cs.load, cs.ink_brown = SONG, ORIG_OUT, LOAD, INK
    meta = dict(T=T, he=he, dir=HE[he], bar=bar_meta, crest=crest, splash=splash, poses=poses, fx=FX[he])
    with open(os.path.join(d, "meta.json"), "w", encoding="utf-8") as fp:
        json.dump(meta, fp, ensure_ascii=False, indent=1)
    print("  mép trước:", crest["top"], crest["inside"], "| nổ:", splash["n"], "khung | dáng:", poses["w"], "x", poses["h"])
    preview(he, out, xem, bar_meta, crest, poses, shared, nuoc, top_c, in_c, in_L, top_L)


def preview(he, out, xem, bar, crest, poses, shared, nuoc, top_c, in_c, in_L, top_L):
    """tờ soi: 4 mức tiến độ (0,15 / 0,45 / 0,8 / đầy + ngồi vui) như dải khung chính"""
    rows = []
    for p, pose in ((0.15, "ngoi"), (0.45, "cui"), (0.8, "luot"), (1.0, "vui")):
        bg = np.zeros((bar["h"] + 230, bar["w"] + 40, 4), np.float32)
        bg[..., :3] = (236, 226, 205)
        bg[..., 3] = 255
        oy, ox = 200, 20
        fx = bar["innerL"] + p * (bar["innerR"] - bar["innerL"])
        cs_over(bg, shared["nen"], ox, oy)
        nu = nuoc.copy()
        if p < 1:
            nu[:, int(fx + crest["faceMax"][0]):, 3] = 0
        cs_over(bg, nu, ox, oy)
        if p < 1:
            cs_over(bg, in_c[0], ox + fx - in_L, oy + bar["innerT"])
        cs_over(bg, shared["vien"], ox, oy)
        tt = np.array(Image.open(os.path.join(out, f"tt_{pose}.png")).convert("RGBA")).astype(np.float32)
        if p < 1:
            cs_over(bg, top_c[0], ox + fx - top_L, oy + bar["innerT"] + crest["overlap"] - top_c[0].shape[0])
            rd = crest["ride"][0]
            rx, ry = ox + fx + rd[0] + 0.15 * T, oy + bar["innerT"] - rd[1] + 0.16 * T
        else:
            rx, ry = ox + bar["outerR"] - 0.85 * T, oy + bar["outerT"] + 0.04 * T
        cs_over(bg, tt, rx - poses["anchorX"], ry - poses["anchorY"])
        rows.append(bg)
    sheet = np.concatenate(rows, 0)
    cs.save(sheet, "ghep_thu.png", xem)


def cs_over(dst, src, x, y):
    h, w = src.shape[:2]
    x, y = int(round(x)), int(round(y))
    xa, ya = max(0, x), max(0, y)
    xb, yb = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if xb <= xa or yb <= ya:
        return
    s = src[ya - y:yb - y, xa - x:xb - x]
    al = s[..., 3:4] / 255
    dst[ya:yb, xa:xb, :3] = dst[ya:yb, xa:xb, :3] * (1 - al) + s[..., :3] * al


LOAD, INK, ORIG_OUT, SAVE = cs.load, cs.ink_brown, cs.OUT, cs.save
# cat_song.save(a, name, folder=OUT) buộc thư mục mặc định lúc định nghĩa (bản Thủy): đổi sang thư mục hiện hành cs.OUT
cs.save = lambda a, name, folder=None: SAVE(a, name, folder or cs.OUT)


def main(hes):
    geo = water_geo()
    with open(os.path.join(SONG, "song_meta.json"), encoding="utf-8") as fp:
        bar_meta = json.load(fp)["bar"]
    shared = {k: np.array(Image.open(os.path.join(ORIG_OUT, f"thanh_{k}.png")).convert("RGBA")).astype(np.float32) for k in ("nen", "vien")}
    print("thanh Thủy: mép (trên, dưới, trái, phải) =", geo["box"])
    for he in hes:
        one(he, geo, bar_meta, shared)


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if a in HE] or list(HE))
