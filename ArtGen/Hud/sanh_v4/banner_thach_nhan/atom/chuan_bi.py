# -*- coding: utf-8 -*-
"""Chuẩn bị mảnh cho rig AtomSpine banner động "Sọ Thạch phi nước đại" (mã phi_bui). Chép ý từ sanh_v4/atom/chuan_bi.py (bản mẫu
Tí Tách, không sửa file đó).

- tách nền hồng sen, căn lớp theo concept (tai_ve/concept_a.png; các lớp GPT vẽ lại đều khớp 0,0), cửa sổ banner y 284..736
  (1536 x 452) thu x 0,75 -> rig 1152 x 339;
- viền khung che ~50 px trên / dưới cửa sổ (chỗ thấy thật ~ y 333..686 concept): concept để tướng cao kín cả chỗ thấy, tảng đá
  khuất hẳn dưới viền -> cụm tướng + tảng đá thu x HS quanh điểm chân F rồi nâng lên F2 (sọ còn lề trên, chỏm đá lộ dưới chân);
- mảnh: trời (nguyên cửa sổ), bụi lở (khối lớn, lưới) + 2 cụm bụi rời, tảng đá (vẽ tròn đủ: phần dưới mép ảnh dựng bằng nửa trên xoay
  180°), sọ, thân (+ tinh thể lưng, đuôi), 4 chân, khăn, 3 khung mí mắt (nét mí), mây, núi xa (tờ lop_nui), kền kền 3 dáng, hạt Thổ;
- ghi images/<tên>.png (cắt sát) + manh.json (trái / trên trong cửa sổ, cỡ, điểm khớp) cho rig.py; tờ so concept / ghép mảnh:
  xem_chuan_bi.jpg.

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/atom/chuan_bi.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TAI = os.path.join(ROOT, "tai_ve")
IMG = os.path.join(HERE, "images")
sys.path.insert(0, ROOT)
from cong_cu_anh import key_magenta, latest  # noqa: E402

WIN = (284, 736)
K = 0.75
SIZE = (round(1536 * K), round((WIN[1] - WIN[0]) * K))  # 1152 x 339
OY = round(WIN[0] * K)  # 213
HS = 0.82  # cụm tướng + đá thu nhỏ
F = (700.0, 690.0)  # điểm chân trên đỉnh đá (concept)
F2 = (690.0, 645.0)  # chỗ mới của điểm đó (đỉnh sọ cách mép trong viền khung trên ~9 px)
# tảng đá (lượt sửa 2026-12-02: viền dưới khung che gần hết đá): đá nhỏ lại cho tròn rõ, đỉnh hình đá nằm cao hơn bàn chân DA_OFF px
# (sau thân / chân tướng, kiểu nhìn hơi từ trên: chân đứng trên mặt gần của đá) -> chỏm đá lộ ~55 px trên viền dưới
DA_R_RIG = 146.0
DA_OFF = 46.0
DA_X = 500.0
LAYER = {k: latest(TAI, f"lop_{k}") for k in ("troi", "bui", "da", "so", "chan", "nen_xa", "dai_bang", "hat", "nui")}
LAYER["than"] = latest(TAI, "lop_than2")
LAYER["khan"] = latest(TAI, "lop_khan4")  # vạt rộng như áo choàng nhỏ (lượt sửa 2026-12-02)


def rig_pt(x, y, hero=False):
    """điểm concept -> toạ độ rig (gốc dưới trái cửa sổ, y lên)"""
    if hero:
        x, y = F2[0] + HS * (x - F[0]), F2[1] + HS * (y - F[1])
    return round(x * K, 1), round(SIZE[1] - (y - WIN[0]) * K, 1)


def load_key(k):
    return key_magenta(Image.open(LAYER[k]).convert("RGB").resize((1536, 1024), Image.LANCZOS))


def place(img, hero=False):
    """ảnh concept (1536 x H, RGBA) -> (thu cụm tướng nếu hero) -> x 0,75; trả ảnh 1152 x H*0,75"""
    w, h = img.size
    pm = img.convert("RGBa")
    if hero:
        a = 1.0 / HS
        pm = pm.transform((w, h), Image.AFFINE, (a, 0, F[0] - a * F2[0], 0, a, F[1] - a * F2[1]), resample=Image.BICUBIC)
    return pm.resize((round(w * K), round(h * K)), Image.LANCZOS).convert("RGBA")


def save_piece(name, img, info, pad=2, oy=OY, keep=None):
    """img: ảnh toàn cảnh đã thu (hàng oy = mép trên cửa sổ); keep = (y0, y1) hàng giữ theo cửa sổ; toạ độ ghi theo cửa sổ"""
    if keep:
        a = np.asarray(img).copy()
        a[: max(0, oy + keep[0])] = 0
        a[max(0, oy + keep[1]):] = 0
        img = Image.fromarray(a, "RGBA")
    bb = img.getbbox()
    l, t, r, b = bb
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(img.width, r + pad), min(img.height, b + pad)
    img.crop((l, t, r, b)).save(os.path.join(IMG, name + ".png"), optimize=True)
    info[name] = {"left": l, "top": t - oy, "w": r - l, "h": b - t}
    print(f"{name:12s} at={l},{t - oy} {r - l}x{b - t}")
    return info[name]


def comps(alpha, thr=40, min_n=100):
    lab, n = ndimage.label(alpha > thr)
    out = []
    for i in range(1, n + 1):
        m = lab == i
        cnt = int(m.sum())
        if cnt < min_n:
            continue
        ys, xs = np.nonzero(m)
        out.append({"i": i, "n": cnt, "x0": int(xs.min()), "x1": int(xs.max()), "y0": int(ys.min()), "y1": int(ys.max()),
                    "cx": float(xs.mean()), "cy": float(ys.mean())})
    return lab, out


def mask_img(img, m, grow=2):
    mm = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(grow * 2 + 1))
    a = np.asarray(img).copy()
    a[..., 3] = (a[..., 3].astype(np.float32) * (np.asarray(mm) / 255.0)).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


# ------------------------------------------------------------------ tảng đá tròn đủ
def boulder_full(im):
    """nửa trên tảng đá (bị mép dưới ảnh cắt ở y 1023) + chính nó xoay 180° quanh tâm vòng tròn khớp viền -> quả cầu đủ"""
    a = np.asarray(im)[..., 3] > 128
    edge = a & ~ndimage.binary_erosion(a, iterations=1)
    ys, xs = np.nonzero(edge)
    sel = ys < 1010
    xs, ys = xs[sel].astype(float), ys[sel].astype(float)
    A = np.stack([xs, ys, np.ones_like(xs)], 1)
    b = -(xs ** 2 + ys ** 2)
    c = np.linalg.lstsq(A, b, rcond=None)[0]
    cx, cy = -c[0] / 2, -c[1] / 2
    r = math.sqrt(cx * cx + cy * cy - c[2])
    H = int(math.ceil(cy + r + 20))
    big = Image.new("RGBA", (1536, H), (0, 0, 0, 0))
    big.paste(im, (0, 0))
    rot = big.rotate(180, resample=Image.BICUBIC, center=(cx, cy))
    out = rot.copy()
    # nửa trên đè lên, mép cắt (y 1023) trộn mềm 24 px
    w = np.clip((1016 - np.arange(H)) / 24.0, 0, 1)[:, None]
    top = np.asarray(big).astype(np.float32)
    base = np.asarray(out).astype(np.float32)
    ta = top[..., 3:4] / 255.0 * w[..., None]
    mix = base.copy()
    mix[..., :3] = top[..., :3] * ta + base[..., :3] * (1 - ta)
    mix[..., 3] = np.maximum(base[..., 3], top[..., 3] * w)
    # chỉ giữ trong hình tròn (+2 px) cho mép đều
    YY, XX = np.mgrid[0:H, 0:1536]
    inside = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2) <= r + 2.5
    mix[..., 3] *= inside
    print(f"đá: tâm ({cx:.1f}, {cy:.1f}) r {r:.1f}")
    return Image.fromarray(mix.clip(0, 255).astype(np.uint8), "RGBA"), (cx, cy, r)


# ------------------------------------------------------------------ chân: tách 4 chân dính nhau
def split_legs(im):
    """lõi sáng (không phải nét mực) của mỗi chân là một khối; chân = lõi nở ra trùm nét viền. Đặt tên theo chỗ:
    s1 chân sau gần (trái, chĩa ra sau), s2 chân sau xa (nhỏ, cao), t2 chân trước xa (đứng dưới ngực), t1 chân trước gần (với ra trước)"""
    a = np.asarray(im).astype(np.int32)
    lum = a[..., :3].mean(axis=2)
    core = (a[..., 3] > 200) & (lum > 75)
    core = ndimage.binary_opening(core, iterations=1)
    lab, cs = comps(core.astype(np.uint8) * 255, 100, 1200)
    cs.sort(key=lambda c: c["cx"])
    assert len(cs) == 4, [(c["n"], c["x0"], c["x1"]) for c in cs]
    # thứ tự theo x: s1 (531..641), s2 (637..682, cao), t2 (648..733), t1 (761..863)
    by_x = cs
    names = {}
    names["s1"] = by_x[0]
    rest = by_x[1:3]
    rest.sort(key=lambda c: c["y0"])
    names["s2"], names["t2"] = rest[0], rest[1]
    names["t1"] = by_x[3]
    out = {}
    alpha = a[..., 3] > 30
    for k, c in names.items():
        m = lab == c["i"]
        grown = ndimage.binary_dilation(m, iterations=9) & alpha
        out[k] = mask_img(im, grown, 1)
    return out


def leg_axis(img_full, hero=True):
    """trục chân: đầu trên (gốc khớp) và đầu bàn chân, toạ độ concept: PCA; đầu nào gần thân (y nhỏ hơn) là đầu trên"""
    arr = np.asarray(img_full).astype(int)
    a = arr[..., 3] > 128
    ys, xs = np.nonzero(a)
    P = np.stack([xs, ys], 1).astype(float)
    # bàn chân = tâm móng vàng; đầu trên = tâm 15 % điểm xa móng nhất
    claw = a & (arr[..., 0] > 200) & (arr[..., 1] > 160) & (arr[..., 2] < 90)
    cy_, cx_ = np.nonzero(claw)
    foot = np.array([cx_.mean(), cy_.mean()])
    d = np.hypot(P[:, 0] - foot[0], P[:, 1] - foot[1])
    top = P[d >= np.percentile(d, 85)].mean(0)
    # khớp: lùi vào 18 % từ đầu trên
    piv = top + (foot - top) * 0.18
    return piv, foot


# ------------------------------------------------------------------ mí mắt
INK = (60, 28, 6)


def eye_lids(info, sk_full):
    """mắt Sọ Thạch: hốc chữ D (mép trên phẳng xiên xuống phía trước, đáy tròn), viền mực, lòng nâu nhạt + con ngươi nâu sẫm + chấm
    trắng. Mí 3 khung: khép 42 %, 78 % (mảng màu kem của sọ phủ lòng mắt từ mép trên xuống, mép dưới có nét mực dày bằng viền mắt, cong
    theo đáy mắt), khép hẳn (phủ cả mắt + viền, còn một vạch cong ở đáy mắt). Tính trên ảnh mảnh sọ đã thu (images/so.png)."""
    i = info["so"]
    im = np.asarray(Image.open(os.path.join(IMG, "so.png"))).astype(np.int32)
    a = im[..., 3]
    rgb = im[..., :3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = rgb.mean(axis=2)
    white = (r > 235) & (g > 230) & (b > 215)
    skin = (r > 225) & (g > 150) & ~white  # kem + vân cam nhạt của sọ
    nonskin = (a > 150) & ~skin
    # mắt: khối "không phải da" lớn nhất quanh tâm dự kiến (giữa sọ, hơi phải, dưới giữa)
    H_, W_ = a.shape
    lab, n = ndimage.label(nonskin | white)
    best = None
    for k in range(1, n + 1):
        m = lab == k
        cnt = m.sum()
        if cnt < 150:
            continue
        ys, xs = np.nonzero(m)
        bw, bh = xs.max() - xs.min(), ys.max() - ys.min()
        fill = cnt / max(1, (bw + 1) * (bh + 1))
        cy_, cx_ = ys.mean() / H_, xs.mean() / W_
        # mắt: ô gần vuông, đặc (> 0,45), nằm giữa sọ
        if 0.6 < bw / max(1, bh) < 1.9 and fill > 0.45 and 0.3 < cx_ < 0.75 and 0.35 < cy_ < 0.8:
            if best is None or cnt > best[0]:
                best = (cnt, k)
    assert best, "không thấy mắt"
    eye_all = ndimage.binary_fill_holes(lab == best[1])
    # viền: điểm tối gần mép khối mắt
    dist_in = ndimage.distance_transform_edt(eye_all)
    # nét viền mắt: ~5,8 px ở concept (đo trên ảnh lop_so phóng to; con ngươi cũng nâu sẫm nên không đo tự động được) x cỡ mảnh
    INK_W = 5.8 * HS * K
    Om = eye_all & (dist_in <= INK_W + 0.3)
    Wm = eye_all & ~Om
    ys0, xs0 = np.nonzero(eye_all)
    print("mắt: khung", xs0.min(), ys0.min(), xs0.max(), ys0.max(), "nét viền", round(INK_W, 1))
    # da trơn để mượn vân (kem không vân cam): kem sáng
    plain = (a == 255) & (r > 245) & (g > 205) & (b > 150) & ~white
    med = np.median(rgb[plain], axis=0)
    # khung u-v theo mép trên lòng mắt
    wy_, wx_ = np.nonzero(Wm)
    cols = sorted(set(wx_.tolist()))
    tx = np.array(cols, float)
    ty = np.array([wy_[wx_ == c].min() for c in cols], float)
    # mép trên phẳng: khớp thẳng trên phần giữa (bỏ 15 % hai đầu tròn)
    lo, hi = np.percentile(tx, 15), np.percentile(tx, 85)
    selc = (tx >= lo) & (tx <= hi)
    mfit, cfit = np.polyfit(tx[selc], ty[selc], 1)
    xm = tx.mean()
    ym = mfit * xm + cfit
    nrm = math.hypot(1, mfit)
    du = np.array([1, mfit]) / nrm
    dv = np.array([-mfit, 1]) / nrm
    if dv[1] < 0:
        dv = -dv
    uu = (wx_ - xm) * du[0] + (wy_ - ym) * du[1]
    vv = (wx_ - xm) * dv[0] + (wy_ - ym) * dv[1]
    ub = np.round(uu).astype(int)
    u0, u1 = ub.min(), ub.max()
    vbot = np.full(u1 - u0 + 1, np.nan)
    vtop = np.full(u1 - u0 + 1, np.nan)
    for q in range(u0, u1 + 1):
        sel = vv[ub == q]
        if len(sel):
            vbot[q - u0] = sel.max()
            vtop[q - u0] = sel.min()
    ok_ = ~np.isnan(vbot)
    vbot = np.interp(np.arange(len(vbot)), np.nonzero(ok_)[0], vbot[ok_])
    vtop = np.interp(np.arange(len(vtop)), np.nonzero(ok_)[0], vtop[ok_])
    vbot = np.convolve(np.pad(vbot, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    vtop = np.convolve(np.pad(vtop, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    YY, XX = np.mgrid[0:H_, 0:W_]
    UU = (XX - xm) * du[0] + (YY - ym) * du[1]
    VV = (XX - xm) * dv[0] + (YY - ym) * dv[1]
    UI = np.clip(np.round(UU).astype(int) - u0, 0, len(vbot) - 1)

    def borrow(mask):
        """mảng màu kem của sọ (vân chì mượn chỗ kem trơn gần nhất phía trên mắt), chỗ không trơn lấy màu trung vị"""
        out_ = np.zeros_like(im)
        ys2, xs2 = np.nonzero(mask)
        best_ = None
        for dy in range(-90, 1, 3):
            for dx in range(-60, 61, 3):
                y2, x2 = ys2 + dy, xs2 + dx
                okk = (y2 >= 0) & (y2 < H_) & (x2 >= 0) & (x2 < W_)
                if okk.mean() < 1:
                    continue
                sc = plain[y2, x2].mean() - 0.001 * (abs(dx) + abs(dy))
                if best_ is None or sc > best_[0]:
                    best_ = (sc, dx, dy)
        _, dx, dy = best_
        sy2 = np.clip(ys2 + dy, 0, H_ - 1)
        sx2 = np.clip(xs2 + dx, 0, W_ - 1)
        out_[ys2, xs2, :3] = rgb[sy2, sx2]
        bad2 = ~plain[sy2, sx2]
        out_[ys2[bad2], xs2[bad2], :3] = med
        out_[ys2, xs2, 3] = 255
        return out_

    def stroke(arr, f_or_line, clip):
        SS = 4
        cv = Image.new("L", (W_ * SS, H_ * SS), 0)
        dr = ImageDraw.Draw(cv)
        pts = []
        span = vbot - vtop
        vmax = span.max()
        for q in range(len(vbot)):
            if f_or_line == "day" and span[q] < 0.42 * vmax:
                continue
            u_ = q + u0
            v_ = vtop[q] + span[q] * f_or_line if f_or_line != "day" else vbot[q] + INK_W * 0.5
            px_ = xm + u_ * du[0] + v_ * dv[0]
            py_ = ym + u_ * du[1] + v_ * dv[1]
            pts.append(((px_ + 0.5) * SS, (py_ + 0.5) * SS))
        dr.line(pts, fill=255, width=int(round(INK_W * SS)), joint="curve")
        for p_ in (pts[0], pts[-1]):
            r_ = INK_W * SS / 2
            dr.ellipse([p_[0] - r_, p_[1] - r_, p_[0] + r_, p_[1] + r_], fill=255)
        m_ = np.asarray(cv.resize((W_, H_), Image.LANCZOS)).astype(np.float32) / 255.0
        m_ = m_ * ndimage.binary_dilation(clip, iterations=1)
        for c_ in range(3):
            arr[..., c_] = arr[..., c_] * (1 - m_) + INK[c_] * m_
        arr[..., 3] = np.maximum(arr[..., 3], (m_ * 255).astype(arr.dtype))
        return arr

    frames = {}
    span_all = vbot[UI] - vtop[UI]
    for tag, f_ in (("1", 0.42), ("2", 0.78)):
        lidm = Wm & (VV <= vtop[UI] + f_ * span_all + INK_W * 0.5)
        lidm = ndimage.binary_dilation(lidm, iterations=1) & eye_all
        arr = borrow(lidm).astype(np.float32)
        arr = stroke(arr, f_, eye_all)
        frames[tag] = arr
    inner = ndimage.distance_transform_edt(a > 100) > 5
    cov = ndimage.binary_dilation(eye_all, iterations=2) & inner
    arr = borrow(ndimage.binary_dilation(cov, iterations=2) & inner).astype(np.float32)
    soft = np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32)
    soft = np.maximum(soft, cov * 255.0) * (ndimage.binary_dilation(cov, iterations=2) & inner)
    arr[..., 3] = soft
    arr = stroke(arr, "day", cov)
    frames["3"] = arr
    for tag, arr in frames.items():
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
        bb = out.getbbox()
        out = out.crop(bb)
        nm = f"mi_{tag}"
        out.save(os.path.join(IMG, nm + ".png"), optimize=True)
        info[nm] = {"left": bb[0] + i["left"], "top": bb[1] + i["top"], "w": bb[2] - bb[0], "h": bb[3] - bb[1]}
    cx_, cy_ = xs0.mean() + i["left"], ys0.mean() + i["top"]
    info["mat"] = {"x": round(float(cx_), 1), "y": round(float(SIZE[1] - cy_), 1), "ink_w": round(INK_W, 2)}
    print("mí mắt:", info["mat"])


# ------------------------------------------------------------------ tờ hạt / kền kền / núi
FX_PRE = {"da_1": 0.34, "da_2": 0.34, "soi": 0.3, "dat": 0.3, "tt_1": 0.26, "tt_2": 0.26, "bui_kem": 0.5, "bui_tim": 0.5}


def sheet_pieces(path, n, order="grid", cols=4):
    im = key_magenta(Image.open(path).convert("RGB").resize((1536, 1024), Image.LANCZOS))
    lab, cs = comps(np.asarray(im)[..., 3], 40, 400)
    cs.sort(key=lambda c: -c["n"])
    cs = cs[:n]
    if order == "grid":
        cs.sort(key=lambda c: (int(c["cy"] // 512), c["cx"]))
    else:
        cs.sort(key=lambda c: c["cx"])
    out = []
    for c in cs:
        m = lab == c["i"]
        p = mask_img(im, ndimage.binary_dilation(m, iterations=2), 1)
        bb = p.getbbox()
        out.append((p.crop(bb), bb, c))
    return out


def main():
    os.makedirs(IMG, exist_ok=True)
    for f in os.listdir(IMG):
        if f.endswith(".png"):
            os.remove(os.path.join(IMG, f))
    concept = Image.open(os.path.join(TAI, "concept_a.png")).convert("RGBA")
    info = {"window": list(SIZE), "scale": K, "win_y": list(WIN), "hero_scale": HS, "F": F, "F2": F2, "pts": {}}
    P = info["pts"]

    # trời
    sky = Image.open(LAYER["troi"]).convert("RGB").resize((1536, 1024), Image.LANCZOS)
    sky_w = place(sky.convert("RGBA")).crop((0, OY, SIZE[0], OY + SIZE[1]))
    sky_w.save(os.path.join(IMG, "troi.png"), optimize=True)
    info["troi"] = {"left": 0, "top": 0, "w": SIZE[0], "h": SIZE[1]}

    # bụi lở: khối lớn nhất (giữ từ 110 px trên cửa sổ tới 70 px dưới), 2 cụm bụi rời gần cửa sổ
    bui = load_key("bui")
    bw = place(bui)
    lab, cs = comps(np.asarray(bw)[..., 3], 40, 200)
    cs.sort(key=lambda c: -c["n"])
    save_piece("bui", mask_img(bw, lab == cs[0]["i"]), info, keep=(-110, SIZE[1] + 70))
    k = 0
    for c in cs[1:]:
        if c["y1"] - OY > -10 and c["x0"] < 520:  # cụm rời chạm cửa sổ
            k += 1
            save_piece(f"bui_le_{k}", mask_img(bw, lab == c["i"]), info)
    info["n_bui_le"] = k

    # tảng đá: quả cầu đủ, thu về bán kính DA_R_RIG (px rig), tâm dưới điểm chân; đỉnh hình đá cao hơn bàn chân DA_OFF
    da_full, (dcx, dcy, dr) = boulder_full(load_key("da"))
    feet = rig_pt(*F, hero=True)
    cx_r, cy_r = DA_X, feet[1] + DA_OFF - DA_R_RIG
    kb = DA_R_RIG / dr
    box = (int(dcx - dr - 4), int(dcy - dr - 4), int(math.ceil(dcx + dr + 4)), int(math.ceil(dcy + dr + 4)))
    piece = da_full.crop(box).convert("RGBa")
    piece = piece.resize((round(piece.width * kb), round(piece.height * kb)), Image.LANCZOS).convert("RGBA")
    piece.save(os.path.join(IMG, "da.png"), optimize=True)
    left = cx_r - (dcx - box[0]) * kb
    top_w = (SIZE[1] - cy_r) - (dcy - box[1]) * kb
    info["da"] = {"left": round(left), "top": round(top_w), "w": piece.width, "h": piece.height}
    print(f"da           at={round(left)},{round(top_w)} {piece.width}x{piece.height} tâm rig ({cx_r}, {cy_r:.1f}) r {DA_R_RIG}")
    P["da_tam"] = [cx_r, round(cy_r, 1)]
    P["da_r"] = DA_R_RIG
    P["da_off"] = DA_OFF

    # sọ, thân, khăn
    sk = load_key("so")
    sw = place(sk, hero=True)
    save_piece("so", sw, info)
    th = place(load_key("than"), hero=True)
    save_piece("than", th, info)
    kh = place(load_key("khan"), hero=True)
    save_piece("khan", kh, info)
    # 4 chân
    legs = split_legs(load_key("chan"))
    for nm, im_ in legs.items():
        piv, foot = leg_axis(im_)
        save_piece(f"chan_{nm}", place(im_, hero=True), info)
        P[f"chan_{nm}"] = [rig_pt(*piv, hero=True), rig_pt(*foot, hero=True)]
    eye_lids(info, sw)

    # mây (lop_nen_xa: 2 đám trắng) ở cỡ cửa sổ
    nx = load_key("nen_xa")
    lab, cs = comps(np.asarray(nx)[..., 3], 40, 2000)
    clouds = [c for c in cs if c["y1"] < 560]
    clouds.sort(key=lambda c: -c["n"])
    for j, c in enumerate(clouds[:2], 1):
        m = mask_img(nx, lab == c["i"])
        p = place(m.crop(m.getbbox()))
        p.save(os.path.join(IMG, f"may_{j}.png"), optimize=True)
        info[f"may_{j}"] = {"w": p.width, "h": p.height}
    # núi xa: tờ lop_nui (3 núi rời) nếu có, không thì cặp núi dính của lop_nen_xa
    if LAYER["nui"]:
        for j, (p, bb, c) in enumerate(sheet_pieces(LAYER["nui"], 3, order="row"), 1):
            # cỡ: núi lớn của concept cao ~200 px concept -> giữ tỉ lệ tờ (tờ vẽ cỡ ~ concept)
            p = place(p)
            p.save(os.path.join(IMG, f"nui_{j}.png"), optimize=True)
            info[f"nui_{j}"] = {"w": p.width, "h": p.height}
    # kền kền 3 dáng: cùng một hệ số thu, căn theo mỏ vàng
    vul = sheet_pieces(LAYER["dai_bang"], 3, order="row")
    kv = 175 / max(p.width for p, _, _ in vul)
    info["dai_bang"] = {"scale": kv, "frames": []}
    for j, (p, bb, c) in enumerate(vul, 1):
        a = np.asarray(p).astype(int)
        beak = (a[..., 3] > 200) & (a[..., 0] > 220) & (a[..., 1] > 170) & (a[..., 2] < 90)
        ys, xs = np.nonzero(beak)
        bx, by = xs.mean() * kv, ys.mean() * kv
        q = p.convert("RGBa").resize((round(p.width * kv), round(p.height * kv)), Image.LANCZOS).convert("RGBA")
        q.save(os.path.join(IMG, f"fx_dai_bang_{j}.png"), optimize=True)
        # độ dời tâm ảnh so với mỏ (rig: x phải, y lên) để 3 dáng trùng mỏ
        info["dai_bang"]["frames"].append({"w": q.width, "h": q.height, "ox": round(q.width / 2 - bx, 1), "oy": round(by - q.height / 2, 1)})
    # hạt
    names = ["da_1", "da_2", "soi", "dat", "tt_1", "tt_2", "bui_kem", "bui_tim"]
    for nm, (p, bb, c) in zip(names, sheet_pieces(LAYER["hat"], 8, order="grid")):
        k_ = FX_PRE[nm]
        q = p.convert("RGBa").resize((max(1, round(p.width * k_)), max(1, round(p.height * k_))), Image.LANCZOS).convert("RGBA")
        q.save(os.path.join(IMG, f"fx_{nm}.png"), optimize=True)
        info[f"fx_{nm}"] = {"w": q.width, "h": q.height, "pre": k_, "w0": p.width, "h0": p.height}

    with open(os.path.join(HERE, "manh.json"), "w", encoding="utf-8") as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)

    # tờ so: trên concept (cửa sổ), dưới ghép mảnh (trời, bụi, đá, chân xa, thân, chân gần, khăn, sọ)
    comp = sky_w.copy()

    for nm in ["bui"] + [f"bui_le_{j}" for j in range(1, info["n_bui_le"] + 1)] + ["da", "chan_s2", "chan_t2", "chan_s1", "chan_t1",
                                                                                     "than", "khan", "so"]:
        i_ = info[nm]
        img_ = Image.open(os.path.join(IMG, nm + ".png"))
        canvas = Image.new("RGBA", SIZE, (0, 0, 0, 0))
        canvas.alpha_composite(img_.crop((0, max(0, -i_["top"]), i_["w"], min(i_["h"], SIZE[1] - i_["top"]))), (i_["left"], max(0, i_["top"])))
        comp.alpha_composite(canvas)
    ref = place(concept).crop((0, OY, SIZE[0], OY + SIZE[1])).convert("RGB")
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 2 + 8), (0, 0, 0))
    sheet.paste(ref, (0, 0))
    sheet.paste(comp.convert("RGB"), (0, SIZE[1] + 8))
    # vạch chỗ thấy thật (viền khung che ngoài vạch)
    d = ImageDraw.Draw(sheet)
    for yy in (round((333 - WIN[0]) * K), round((686 - WIN[0]) * K)):
        d.line((0, SIZE[1] + 8 + yy, SIZE[0], SIZE[1] + 8 + yy), fill=(255, 255, 0), width=1)
    sheet.save(os.path.join(HERE, "xem_chuan_bi.jpg"), quality=88)
    print("ghi", os.path.join(HERE, "manh.json"))


if __name__ == "__main__":
    main()
