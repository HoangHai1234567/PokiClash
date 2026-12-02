# -*- coding: utf-8 -*-
"""Chuẩn bị mảnh cho rig AtomSpine banner động "Thiết Tinh trộm ngọc" (`trom_ngoc`). Chép cách làm từ ../../atom/chuan_bi.py (bản mẫu
Lướt sóng), đổi theo cảnh hang rồng.

- tách nền hồng sen (cat_v4.key_magenta), căn từng lớp theo concept (cat_luot_song.align), cắt cửa sổ banner y 266..718
  (1536 x 452), thu về 1152 x 339 (x 0,75);
- mảnh: hang (nền, nguyên cửa sổ), rong (con rồng liền một lưới, gồm cả đuôi trên cửa sổ), mat_ti / mat_nua (miếng mắt trái của rồng hé /
  mở nửa, lấy từ hai lớp biến thể, căn theo lớp rồng), vang (đống vàng), than (thân tướng, có tay chân), tay (tay phải cầm ngọc, vẽ trước
  viên ngọc), 9 tinh thể (vương miện 3, cánh 2, ngọc lam 2, đuôi tím 2), ngoc (hồng ngọc), mí mắt tướng 3 khung lật, hạt (tờ fx 3 x 3);
- ghi images/<tên>.png + manh.json (trái / trên trong cửa sổ, cỡ, các điểm mốc theo toạ độ rig) cho rig.py;
- tờ so concept / ghép mảnh: xem_chuan_bi.jpg.

    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/atom/chuan_bi.py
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
BAN = os.path.dirname(HERE)  # banner_bo_cap
V4 = os.path.dirname(BAN)  # sanh_v4
TAI = os.path.join(BAN, "tai_ve")
IMG = os.path.join(HERE, "images")
sys.path.insert(0, V4)
from cat_v4 import key_magenta  # noqa: E402
from cat_luot_song import align, shift  # noqa: E402

WIN = (266, 718)
K = 0.75
SIZE = (round(1536 * K), round((WIN[1] - WIN[0]) * K))  # 1152 x 339
OY = round(WIN[0] * K)  # 200: hàng mép trên cửa sổ trong ảnh toàn cảnh đã thu (1152 x 768)
# Tướng to lên cho ngang các banner khác (người dùng 2026-12-02, sau bản đầu): phóng 1,15 lần quanh giữa đáy thân, dời trái 35 px,
# hạ xuống để đỉnh vương miện nằm dưới viền khung (lỗ khung game thấy y 41..299 px rig, đo trên mat_xien.png); vương miện lún thêm
# sau đầu 34 px (cả tướng cao hơn dải thấy được: nửa dưới thân chìm dưới mép khung, mặt + tay cầm ngọc vẫn trong dải)
HERO_S = 1.15
HERO_DX = -35
CROWN_LOWER = 40
CROWN_TIP = 292  # đỉnh vương miện ở dáng gốc (px rig); dải thấy được trong khung tới 299
# nền hang: phần lộ chỉ ở hai bên (giữa luôn bị thân rồng che, đo bằng runtime): tách hai mảnh cho atlas gọn
HANG_CUT = ((0, 470), (840, 1152))


def latest(stem):
    """ảnh mới nhất của một lớp (lop_vang.png, lop_vang_2.png ...)"""
    c = [f for f in os.listdir(TAI) if f == stem + ".png" or (f.startswith(stem + "_") and f[len(stem) + 1:-4].isdigit())]
    c.sort(key=lambda f: os.path.getmtime(os.path.join(TAI, f)))
    return os.path.join(TAI, c[-1])


def window(img):
    c = img.crop((0, WIN[0], img.width, WIN[1]))
    if c.mode == "RGBA":
        return c.convert("RGBa").resize(SIZE, Image.LANCZOS).convert("RGBA")
    return c.resize(SIZE, Image.LANCZOS)


def full(img):
    return img.convert("RGBa").resize((SIZE[0], round(1024 * K)), Image.LANCZOS).convert("RGBA")


def rows(img, y0, y1):
    a = np.asarray(img).copy()
    a[: max(0, OY + y0)] = 0
    a[max(0, OY + y1):] = 0
    return Image.fromarray(a, "RGBA")


def comps(alpha, thr=40):
    lab, n = ndimage.label(alpha > thr)
    out = []
    for i in range(1, n + 1):
        m = lab == i
        ys, xs = np.nonzero(m)
        out.append({"i": i, "n": int(m.sum()), "x0": int(xs.min()), "x1": int(xs.max()), "y0": int(ys.min()), "y1": int(ys.max()),
                    "cx": float(xs.mean()), "cy": float(ys.mean())})
    return lab, out


def mask_img(img, m, grow=2):
    mm = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(grow * 2 + 1))
    a = np.asarray(img).copy()
    a[..., 3] = (a[..., 3].astype(np.float32) * (np.asarray(mm) / 255.0)).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def save_piece(name, img, info, pad=2, oy=0):
    """img: ảnh toàn cảnh (oy = OY) hoặc ảnh cửa sổ (oy = 0); toạ độ ghi theo cửa sổ (top âm = trên mép cửa sổ)"""
    bb = img.getbbox()
    if not bb:
        print("rỗng", name)
        return
    l, t, r, b = bb
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(img.width, r + pad), min(img.height, b + pad)
    img.crop((l, t, r, b)).save(os.path.join(IMG, name + ".png"), optimize=True)
    info[name] = {"left": l, "top": t - oy, "w": r - l, "h": b - t}
    print(f"{name:12s} at={l},{t - oy} {r - l}x{b - t}")


def xform(img, S, P, T):
    """phóng S quanh P rồi dời T (ảnh toàn cảnh thu x0,75, toạ độ ảnh: y xuống); thu / phóng theo alpha nhân sẵn"""
    a = 1 / S
    c = P[0] - (P[0] + T[0]) / S
    f_ = P[1] - (P[1] + T[1]) / S
    return img.convert("RGBa").transform(img.size, Image.AFFINE, (a, 0, c, 0, a, f_), resample=Image.BICUBIC).convert("RGBA")


def rig_xy(px, py_full):
    """toạ độ ảnh toàn cảnh 1536 x 1024 -> toạ độ rig (gốc dưới trái cửa sổ, y lên)"""
    return round(px * K, 1), round((WIN[1] - py_full) * K, 1)


def align_to(layer, ref, box, rad=24):
    """độ dời (dx, dy) để lớp RGBA khớp lớp tham chiếu RGBA trong hộp box (ảnh 1536 x 1024): sai số màu trên điểm có hình của cả hai"""
    x0, y0, x1, y1 = box
    L = np.asarray(layer).astype(np.float32)
    R = np.asarray(ref).astype(np.float32)
    ys, xs = np.nonzero(L[y0:y1, x0:x1, 3] > 200)
    ys, xs = ys + y0, xs + x0
    best = None
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            y2, x2 = ys + dy, xs + dx
            ok = (R[y2, x2, 3] > 200)
            if ok.mean() < 0.85:
                continue
            e = np.abs(R[y2[ok], x2[ok], :3] - L[ys[ok], xs[ok], :3]).mean()
            if best is None or e < best[0]:
                best = (e, dx, dy)
    return best[1], best[2], round(float(best[0]), 1)


# ---------------------------------------------------------------- mí mắt tướng
def eye_lids(info):
    """mí mắt tướng để chớp: mỗi mắt 3 khung (khép 42 %, 78 %, khép hẳn). Lòng mắt vàng hổ phách viền xanh than; mí là mảng màu thân
    (vân chì mượn chỗ thân trơn) phủ lòng mắt từ mép trên xuống, mép dưới có nét xanh than dày bằng viền mắt, cong theo đáy mắt; khép hẳn
    phủ cả viền, còn một vạch cong ở đúng đường đáy viền mắt. Ghi điểm giữa + góc mép trên (xương mí) và vòng đỉnh lưới quanh mắt"""
    i = info["than"]
    im = np.asarray(Image.open(os.path.join(IMG, "than.png"))).astype(np.int32)
    a = im[..., 3]
    rgb = im[..., :3]
    r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    amber = (a > 200) & (r_ > 190) & (g_ > 110) & (g_ < 215) & (b_ < 120) & (r_ - b_ > 110)
    amber = ndimage.binary_opening(amber, iterations=1)
    lab0, n0 = ndimage.label(amber)
    sizes = ndimage.sum(amber, lab0, range(1, n0 + 1))
    lum = rgb.mean(axis=2)
    navy0 = (a > 150) & (lum < 110) & (b_ > r_ + 10)
    eyes = []
    for k in np.argsort(-sizes)[:2]:
        am = lab0 == k + 1
        # lòng mắt = phần trong vòng viền (lấp cả chấm sáng trắng chạm viền), bỏ chính viền
        rz = ndimage.binary_dilation(am, iterations=9) & navy0
        # bao lồi của viền + lòng (mắt bầu dục lồi): lấp cả chấm sáng trắng làm đứt viền
        from scipy.spatial import ConvexHull
        yy0, xx0 = np.nonzero(rz | am)
        P = np.stack([xx0, yy0], 1)
        hv = P[ConvexHull(P).vertices]
        hm = Image.new("L", (a.shape[1], a.shape[0]), 0)
        ImageDraw.Draw(hm).polygon([tuple(map(float, q)) for q in hv], fill=255)
        filled = np.asarray(hm) > 0
        m = filled & ~rz & ~(ndimage.distance_transform_edt(filled) < 2.5)
        lab1, n1 = ndimage.label(m)
        if n1 > 1:
            sz1 = ndimage.sum(m, lab1, range(1, n1 + 1))
            m = lab1 == (np.argmax(sz1) + 1)
        ys, xs = np.nonzero(m)
        eyes.append((xs.mean(), m))
    eyes.sort(key=lambda e: e[0])
    # màu thân: kem sáng, lấy trung vị vùng kem lớn
    cream = (a == 255) & (r_ > 215) & (g_ > 200) & (b_ > 150) & (r_ - b_ < 80)
    med = np.median(rgb[cream], axis=0)
    plain = cream & (np.abs(rgb - med).sum(axis=2) < 45)
    # nét viền mắt: điểm tối xanh than quanh lòng mắt
    navy_all = (a > 150) & (lum < 110) & (b_ > r_ + 10)
    info["mi"] = {}
    ink_ws, inks = [], []
    for _, Wm in eyes:
        ring = ndimage.binary_dilation(Wm, iterations=9) & ~Wm & navy_all
        dt = ndimage.distance_transform_edt(ring)
        ink_ws.append(float(np.percentile(dt[ring], 92)) * 2)
        inks.append(np.median(rgb[ring], axis=0))
    INK_W = round(float(np.mean(ink_ws)), 1)
    INK = tuple(int(v) for v in np.mean(inks, axis=0))
    print("viền mắt", INK_W, "px, màu", INK, "; màu thân", med)
    info["mi_ink"] = {"w": INK_W, "rgb": INK}
    H_, W_ = a.shape
    YY, XX = np.mgrid[0:H_, 0:W_]
    for name, (_, Wm) in zip(("mi_trai", "mi_phai"), eyes):
        ys, xs = np.nonzero(ndimage.binary_dilation(Wm, iterations=1))
        best = None
        for dx in range(-160, 161, 4):
            for dy in range(-60, 61, 4):
                y2, x2 = ys + dy, xs + dx
                ok = (y2 >= 0) & (y2 < H_) & (x2 >= 0) & (x2 < W_)
                if ok.mean() < 1:
                    continue
                sc = plain[y2, x2].mean() - 0.002 * (abs(dx) + abs(dy)) / 10
                if best is None or sc > best[0]:
                    best = (sc, dx, dy)
        _, dx, dy = best
        # khung dọc: mỗi cột x của lòng mắt có mép trên ytop(x), mép dưới ybot(x) (mắt bầu dục đứng, mí sụp thẳng xuống, mép mí cong
        # theo hai mép: y = ytop + f (ybot - ytop))
        wy_, wx_ = np.nonzero(Wm)
        x0e, x1e = wx_.min(), wx_.max()
        ytop = np.array([wy_[wx_ == c].min() for c in range(x0e, x1e + 1)], float)
        ybot = np.array([wy_[wx_ == c].max() for c in range(x0e, x1e + 1)], float)
        k5 = np.ones(5) / 5
        ytop = np.convolve(np.pad(ytop, 2, mode="edge"), k5, mode="valid")
        ybot = np.convolve(np.pad(ybot, 2, mode="edge"), k5, mode="valid")
        dist_in = ndimage.distance_transform_edt(~Wm)
        rim = (dist_in <= INK_W + 1.5) & ~Wm & navy_all
        # lông mày: nét xanh than ngoài vòng viền (cách lòng mắt quá bề dày viền); giữ nguyên (không phủ)
        # lông mày đè lên mép trên mắt: nét lông mày dày hơn viền mắt -> mở hình thái bằng đĩa đường kính > viền mắt (viền biến mất,
        # lông mày còn), dựng lại nét bằng nở cùng đĩa, giao điểm xanh than; giữ cả viền mờ 1 px
        rr = int(round(INK_W / 2))
        disk = (np.hypot(*np.mgrid[-rr:rr + 1, -rr:rr + 1]) <= rr + 0.2)
        op = ndimage.binary_opening(navy_all & (YY < wy_.mean() + 4), structure=disk)
        brow_keep = ndimage.binary_dilation(op, structure=disk) & navy_all
        brow_keep = ndimage.binary_dilation(brow_keep, iterations=1) & (lum < 200) & (b_ >= r_ - 25)
        eye_all = ndimage.binary_fill_holes(Wm | rim)
        XI = np.clip(XX - x0e, 0, len(ytop) - 1)

        def borrow(mask):
            out_ = np.zeros_like(im)
            ys2, xs2 = np.nonzero(mask)
            sy2 = np.clip(ys2 + dy, 0, H_ - 1)
            sx2 = np.clip(xs2 + dx, 0, W_ - 1)
            out_[ys2, xs2, :3] = rgb[sy2, sx2]
            bad2 = ~plain[sy2, sx2]
            out_[ys2[bad2], xs2[bad2], :3] = med
            out_[ys2, xs2, 3] = 255
            return out_

        def stroke(arr, f, clip):
            """nét mí xanh than dày INK_W dọc đường y = ytop + f (ybot - ytop); f = 'day': vạch cong ở đáy viền (bỏ hai đầu dốc)"""
            SS = 4
            cv = Image.new("L", (W_ * SS, H_ * SS), 0)
            dr = ImageDraw.Draw(cv)
            pts = []
            span = ybot - ytop
            for q in range(len(ytop)):
                if f == "day":
                    if span[q] < 0.5 * span.max():
                        continue
                    y_ = ybot[q] + INK_W * 0.45
                else:
                    y_ = ytop[q] + f * span[q]
                pts.append(((x0e + q + 0.5) * SS, (y_ + 0.5) * SS))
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
        span_img = (ybot - ytop)[XI]
        inside_cols = (XX >= x0e) & (XX <= x1e)
        for tag, f_ in (("1", 0.42), ("2", 0.78)):
            lidm = Wm & inside_cols & (YY <= ytop[XI] + f_ * span_img + INK_W * 0.5)
            lidm = ndimage.binary_dilation(lidm, iterations=1) & Wm
            arr = borrow(lidm).astype(np.float32)
            arr = stroke(arr, f_, Wm | rim)
            frames[tag] = arr
        # khép hẳn: phủ đặc lòng mắt + viền (không phủ lông mày), mép ngoài trộn mềm 1,5 px, còn vạch cong ở đáy mắt
        inner = ndimage.distance_transform_edt(a > 100) > 7.5
        solid = (dist_in <= INK_W + 1.6) & inner & ~brow_keep
        solid = solid | (eye_all & ~brow_keep)
        grow = ndimage.binary_dilation(solid, iterations=2) & inner & ~brow_keep
        arr = borrow(grow).astype(np.float32)
        soft = np.asarray(Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32)
        soft = np.maximum(soft, solid * 255.0) * grow
        arr[..., 3] = soft
        arr = stroke(arr, "day", solid)
        frames["3"] = arr
        for tag, arr in frames.items():
            out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
            bb = out.getbbox()
            out = out.crop(bb)
            nm = f"{name}_{tag}"
            out.save(os.path.join(IMG, nm + ".png"), optimize=True)
            info[nm] = {"left": bb[0] + i["left"], "top": bb[1] + i["top"], "w": bb[2] - bb[0], "h": bb[3] - bb[1]}
        md = ndimage.binary_dilation(eye_all, iterations=6)
        yy, xx = np.nonzero(md)
        pts = np.stack([xx, yy], 1).astype(float)
        from scipy.spatial import ConvexHull
        hull = pts[ConvexHull(pts).vertices]
        ring = hull_ring(hull, i, 12)
        ey, ex = np.nonzero(eye_all)
        info["mi"][name] = {"cx": round(float(ex.mean() + i["left"]), 1), "cy": round(float(339 - (ey.mean() + i["top"])), 1),
                            "src": [dx, dy], "plain": round(float(best[0]), 3), "ring": ring}
        print(name, {k: v for k, v in info["mi"][name].items() if k != "ring"})


def hull_ring(hull, i, n):
    per = np.concatenate([hull, hull[:1]])
    seglen = np.hypot(*(per[1:] - per[:-1]).T)
    cum = np.concatenate([[0], np.cumsum(seglen)])
    ring = []
    for q in range(n):
        d = cum[-1] * q / n
        j = np.searchsorted(cum, d, side="right") - 1
        u = (d - cum[j]) / max(seglen[j], 1e-6)
        px, py = per[j] + (per[j + 1] - per[j]) * u
        ring.append([round(float(px + i["left"]), 1), round(float(339 - (py + i["top"])), 1)])
    return ring


# ---------------------------------------------------------------- hạt (tờ fx 3 x 3)
FX_CELLS = ["doi_1", "doi_2", "xu", "xu_nghieng", "lap_lanh", "manh", "khoi", "mo_hoi", "ngoc_vun"]
FX_W = {"doi_1": 70, "doi_2": 70, "xu": 40, "xu_nghieng": 40, "lap_lanh": 64, "manh": 34, "khoi": 92, "mo_hoi": 30, "ngoc_vun": 26}


def fx_sheet(info):
    sh = key_magenta(Image.open(latest("lop_fx")).convert("RGB").resize((1536, 1024)))
    cw, ch = 512, 1024 / 3
    for k, nm in enumerate(FX_CELLS):
        c, r = k % 3, k // 3
        cell = sh.crop((int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)))
        a = np.asarray(cell)[..., 3]
        lab, cs = comps(a)
        cs = [q for q in cs if q["n"] > 200]
        m = np.zeros(a.shape, bool)
        for q in cs:
            m |= lab == q["i"]
        cell = mask_img(cell, m)
        bb = cell.getbbox()
        cell = cell.crop(bb)
        w0, h0 = cell.size
        s = min(1.0, FX_W[nm] / w0)  # thu sẵn về bề ngang hiện lớn nhất (px rig)
        out = cell.convert("RGBa").resize((max(1, round(w0 * s)), max(1, round(h0 * s))), Image.LANCZOS).convert("RGBA")
        out.save(os.path.join(IMG, f"fx_{nm}.png"), optimize=True)
        info[f"fx_{nm}"] = {"w": out.width, "h": out.height}
        print(f"fx_{nm}", out.size)


# ---------------------------------------------------------------- chính
def main():
    os.makedirs(IMG, exist_ok=True)
    if os.path.exists(os.path.join(IMG, ".da_che")):
        os.remove(os.path.join(IMG, ".da_che"))  # ảnh mới, chưa che phần khuất (xuat.py che)
    concept = Image.open(os.path.join(TAI, "concept_bo_cap_c.png")).convert("RGBA")
    info = {"window": list(SIZE), "scale": K, "win_y": list(WIN)}
    src = {}
    lay = {}
    for k in ("rong", "vang", "tuong", "tinh_the", "ngoc"):
        p = latest(f"lop_{k}")
        src[k] = os.path.basename(p)
        im = key_magenta(Image.open(p).convert("RGB").resize((1536, 1024)))
        dx, dy, e0, e1 = align(im, concept)
        print(k, src[k], "dời", (dx, dy), "sai số", e0, "->", e1)
        lay[k] = shift(im, dx, dy)
    info["src"] = src

    # hang: nguyên cửa sổ
    hang = Image.open(latest("lop_hang")).convert("RGB").resize((1536, 1024))
    hang_w = window(hang).convert("RGBA")
    for nm, (x0, x1) in zip(("hang_trai", "hang_phai"), HANG_CUT):
        hang_w.crop((x0, 0, x1, SIZE[1])).save(os.path.join(IMG, nm + ".png"), optimize=True)
        info[nm] = {"left": x0, "top": 0, "w": x1 - x0, "h": SIZE[1]}

    # rồng: liền một mảnh (cả đuôi trên cửa sổ, thân dưới tới dưới mép cửa sổ 40 px)
    rong_full = full(lay["rong"])
    save_piece("rong", rows(rong_full, -OY, SIZE[1] + 40), info, oy=OY)

    # miếng mắt trái của rồng: hé (ti) / mở nửa (nua), căn theo lớp rồng ở vùng đầu
    eye_patch(lay["rong"], info)

    # đống vàng: phần trong cửa sổ + 50 px dưới
    save_piece("vang", rows(full(lay["vang"]), -40, SIZE[1] + 50), info, oy=OY)

    # thân tướng: khối lớn nhất; tay phải (mẩu nhô ra ngoài viền thân ở bên phải) tách thành mảnh 'tay' vẽ trước viên ngọc
    th0 = full(lay["tuong"])
    tt0 = full(lay["tinh_the"])
    ng0 = full(lay["ngoc"])
    ys_, xs_ = np.nonzero(np.asarray(th0)[..., 3] > 128)
    P = (float((xs_.min() + xs_.max()) / 2), float(ys_.max()))  # giữa đáy thân
    tt_try = xform(tt0, HERO_S, P, (HERO_DX, 0))
    a_try = np.asarray(tt_try)[..., 3]
    lab_t, cs_t = comps(a_try)
    top_c = min((c for c in cs_t if c["n"] > 2000), key=lambda c: c["y0"])  # khối vương miện = khối lớn cao nhất
    m_try = lab_t == top_c["i"]
    tip_row = min(np.nonzero(np.asarray(pc)[..., 3] > 128)[0].min() for pc in split_crown(mask_img(tt_try, m_try), m_try))
    tip_y = SIZE[1] - (tip_row - OY)
    dy = int(round(tip_y - CROWN_LOWER - CROWN_TIP))
    print("tướng: phóng", HERO_S, "dời", (HERO_DX, -dy), "đỉnh vương miện", tip_y, "->", tip_y - dy - CROWN_LOWER)
    info["hero_xform"] = {"S": HERO_S, "P": [round(P[0], 1), round(SIZE[1] - (P[1] - OY), 1)], "dx": HERO_DX, "dy": -dy,
                          "crown_lower": CROWN_LOWER}
    th = xform(th0, HERO_S, P, (HERO_DX, dy))
    a = np.asarray(th)[..., 3]
    lab, cs = comps(a)
    cs.sort(key=lambda c: -c["n"])
    body = lab == cs[0]["i"]
    for c in cs[1:]:
        if c["n"] > 30:
            body |= lab == c["i"]
    save_piece("than", mask_img(th, body), info, oy=OY)
    hand_piece(th, body, info)
    eye_lids(info)

    # tinh thể: mỗi khối liền một mảnh, đặt tên theo chỗ
    crystals(xform(tt0, HERO_S, P, (HERO_DX, dy)), info, crown_dy=CROWN_LOWER)

    # hồng ngọc
    ng = xform(ng0, HERO_S, P, (HERO_DX, dy))
    lab, cs = comps(np.asarray(ng)[..., 3])
    cs.sort(key=lambda c: -c["n"])
    save_piece("ngoc", mask_img(ng, lab == cs[0]["i"]), info, oy=OY)
    m = lab == cs[0]["i"]
    ys, xs = np.nonzero(m)
    j = ys.argmax()
    info["ngoc_day"] = [round(float(xs[j]), 1), round(float(SIZE[1] - (ys[j] - OY)), 1)]
    info["ngoc_tam"] = [round(float(xs.mean()), 1), round(float(SIZE[1] - (ys.mean() - OY)), 1)]
    info["ngoc_dinh"] = [round(float(xs[ys.argmin()]), 1), round(float(SIZE[1] - (ys.min() - OY)), 1)]

    fx_sheet(info)

    with open(os.path.join(HERE, "manh.json"), "w", encoding="utf-8") as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)

    # tờ so: trên concept, dưới ghép mảnh (thứ tự vẽ như rig)
    comp = hang_w.copy()  # tờ so dùng nền hang nguyên cửa sổ

    def put(name):
        i_ = info[name]
        comp.alpha_composite(Image.open(os.path.join(IMG, name + ".png")).convert("RGBA"), (i_["left"], i_["top"])) \
            if i_["top"] >= 0 else comp.alpha_composite(
                Image.open(os.path.join(IMG, name + ".png")).convert("RGBA").crop((0, -i_["top"], i_["w"], i_["h"])), (i_["left"], 0))

    for nm in ["rong", "vang"] + BACK_CRYSTALS + ["than", "ngoc", "tay"]:
        if nm in info:
            put(nm)
    ref = window(concept).convert("RGB")
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 2 + 8), (0, 0, 0))
    sheet.paste(ref, (0, 0))
    sheet.paste(comp.convert("RGB"), (0, SIZE[1] + 8))
    sheet.save(os.path.join(HERE, "xem_chuan_bi.jpg"), quality=88)
    print("ghi", os.path.join(HERE, "manh.json"))


BACK_CRYSTALS = ["c_phai", "x_phai", "v1", "v3", "v2", "c_trai", "x_trai", "duoi"]


CROWN_TILT = 0  # độ: thử xoè hai tinh thể bên ra ngoài thì hở khe xanh + lộ chân bị che: giữ nguyên dáng (0)


def hull_mask(pts, shape):
    from scipy.spatial import ConvexHull
    if len(pts) < 3:
        return np.zeros(shape, bool)
    hv = pts[ConvexHull(pts).vertices]
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(map(float, q)) for q in hv], fill=255)
    return np.asarray(im) > 0


def split_crown(img, M):
    """3 tinh thể vương miện chạm viền nhau -> 3 mảnh. Mỗi tinh thể là hình LỒI: chia điểm ảnh theo tâm gần nhất (k-means), lấy bao
    lồi từng cụm, bỏ phần chồng nhau, lấy lại bao lồi phần riêng, lặp; mảnh = mặt nạ trong bao lồi nở 2 px (nét viền chung thuộc cả
    hai mảnh). Tinh thể trái / phải xoay ra ngoài CROWN_TILT độ quanh chân (phía đầu)."""
    from scipy.cluster.vq import kmeans2
    ys, xs = np.nonzero(M)
    pts = np.stack([xs, ys], 1).astype(float)
    init = np.array([[xs.min() + 0.2 * (xs.max() - xs.min()), ys.mean()], [xs.mean(), ys.mean()],
                     [xs.max() - 0.2 * (xs.max() - xs.min()), ys.mean()]])
    sel = pts[np.random.default_rng(2).choice(len(pts), size=min(8000, len(pts)), replace=False)]
    cent, _ = kmeans2(sel, init, minit="matrix", seed=1)
    d = ((pts[:, None, :] - cent[None, :, :]) ** 2).sum(axis=2)
    lab = d.argmin(axis=1)
    H = [hull_mask(pts[lab == k], M.shape) for k in range(3)]
    for _ in range(4):
        E = []
        for k in range(3):
            others = np.zeros(M.shape, bool)
            for j in range(3):
                if j != k:
                    others |= H[j]
            E.append(M & H[k] & ~others)
        H = [hull_mask(np.stack(np.nonzero(E[k])[::-1], 1).astype(float), M.shape) for k in range(3)]
    order = np.argsort([np.nonzero(h)[1].mean() for h in H])
    out = []
    A = np.asarray(img)
    for idx, k in enumerate(order):
        mk = M & ndimage.binary_dilation(H[k], iterations=2)
        piece = A.copy()
        piece[..., 3] = (piece[..., 3] * mk).astype(np.uint8)
        pim = Image.fromarray(piece, "RGBA")
        yk, xk = np.nonzero(mk)
        if idx != 1 and CROWN_TILT:
            # chân = điểm thấp nhất phía trong (gần giữa đầu)
            cx_all = xs.mean()
            low = yk.max()
            base = (float(xk[yk > low - 12].mean()), float(low))
            ang = CROWN_TILT if idx == 0 else -CROWN_TILT  # trái: ngược chiều kim (ảnh y xuống: dương = ngược chiều)
            pim = pim.convert("RGBa").rotate(ang, resample=Image.BICUBIC, center=base).convert("RGBA")
        out.append(pim)
    return out


def crystals(tt, info, crown_dy=0):
    """tên theo chỗ (toạ độ ảnh toàn cảnh thu x0,75). Ba tinh thể vương miện chạm viền nhau (không tách sạch được theo nét mực):
    giữ liền một mảnh 'vuong_mien' (lưới, 3 xương: mỗi tinh thể rung trễ riêng); hai mảnh đuôi tím cũng liền ('duoi'). Cánh = 2 khối to
    ngang tầm mắt, ngọc lam = 2 khối nhỏ màu lam nhạt"""
    a = np.asarray(tt)
    lab, cs = comps(a[..., 3])
    cs = [c for c in cs if c["n"] > 120]
    for c in cs:
        m = lab == c["i"]
        rgb = a[..., :3][m & (a[..., 3] > 200)].astype(int)
        lum = rgb.mean(axis=1)
        fill = rgb[lum > 120]
        c["col"] = np.median(fill, axis=0) if len(fill) else np.array([0, 0, 0])
        c["wy"] = SIZE[1] - (c["cy"] - OY)
    print("tinh thể:", [(round(c["cx"]), round(c["wy"]), c["n"], [int(v) for v in c["col"]]) for c in cs])
    purple = [c for c in cs if c["col"][0] > c["col"][1] + 10 and c["col"][2] > c["col"][1]]
    rest = [c for c in cs if c not in purple]
    aqua = [c for c in rest if c["col"][1] > 195 and c["col"][2] - c["col"][1] < 40]
    rest = [c for c in rest if c not in aqua]
    rest.sort(key=lambda c: -c["wy"])
    crown = [c for c in rest if c["wy"] > rest[0]["wy"] - 60]
    wings = sorted([c for c in rest if c not in crown], key=lambda c: -c["n"])[:2]
    wings.sort(key=lambda c: c["cx"])
    groups = {"vuong_mien": crown, "duoi": purple}
    for nm, c in zip(("c_trai", "c_phai"), wings):
        groups[nm] = [c]
    for nm, c in zip(("x_trai", "x_phai"), sorted(aqua, key=lambda c: c["cx"])):
        groups[nm] = [c]
    used = sum(groups.values(), [])
    left = [c for c in cs if c not in used]
    if left:
        print("tinh thể chưa đặt tên:", [(round(c["cx"]), round(c["wy"])) for c in left])
    info["tinh"] = {}
    for nm, lst in groups.items():
        m = np.zeros(lab.shape, bool)
        for c in lst:
            m |= lab == c["i"]
        piece = mask_img(tt, m)
        if nm == "vuong_mien":
            info["vm"] = []
            for k, pc in enumerate(split_crown(piece, m)):
                if crown_dy:
                    pc = shift(pc, 0, crown_dy)
                save_piece(f"v{k + 1}", pc, info, oy=OY)
                mk = np.asarray(pc)[..., 3] > 60
                yk, xk = np.nonzero(mk)
                top = yk.argmin()
                info["vm"].append({"tam": [round(float(xk.mean()), 1), round(float(SIZE[1] - (yk.mean() - OY)), 1)],
                                   "dinh": [round(float(xk[top]), 1), round(float(SIZE[1] - (yk[top] - OY)), 1)]})
            print("vương miện 3 mảnh", info["vm"])
            continue
        save_piece(nm, piece, info, oy=OY)
        ys, xs = np.nonzero(m)
        info["tinh"][nm] = [round(float(xs.mean()), 1), round(float(SIZE[1] - (ys.mean() - OY)), 1)]
        if False:
            # tâm 3 tinh thể (k-means trên toạ độ điểm ảnh) + đỉnh nhọn từng cái: đặt 3 xương
            from scipy.cluster.vq import kmeans2
            pts = np.stack([xs, ys], 1).astype(float)
            sel = pts[np.random.default_rng(2).choice(len(pts), size=min(6000, len(pts)), replace=False)]
            cent, labk = kmeans2(sel, np.array([[xs.min() + 0.2 * (xs.max() - xs.min()), ys.mean()],
                                                 [xs.mean(), ys.mean()],
                                                 [xs.max() - 0.2 * (xs.max() - xs.min()), ys.mean()]]), minit="matrix", seed=1)
            order = np.argsort(cent[:, 0])
            info["vuong_mien_tam"] = []
            for k in order:
                q = sel[labk == k]
                top = q[q[:, 1].argmin()]
                info["vuong_mien_tam"].append({"tam": [round(float(cent[k, 0]), 1), round(float(SIZE[1] - (cent[k, 1] - OY)), 1)],
                                              "dinh": [round(float(top[0]), 1), round(float(SIZE[1] - (top[1] - OY)), 1)]})
            print("vương miện", info["vuong_mien_tam"])


def hand_piece(th, body, info):
    """tay phải: phần mask thân nằm ngoài lõi thân (mở hình thái bán kính lớn bỏ mẩu tay chân), khối gần tay phải (bên phải, trên giữa
    thân); nở 2 px để giữ viền thân chỗ tay dính vào"""
    core = ndimage.binary_opening(body, structure=np.ones((3, 3)), iterations=24)
    core = ndimage.binary_fill_holes(core)
    nub = body & ~ndimage.binary_dilation(core, iterations=1)
    lab, cs = comps((nub * 255).astype(np.uint8), thr=100)
    ys, xs = np.nonzero(body)
    cy_mid = ys.mean()
    cand = [c for c in cs if c["n"] > 60 and c["cx"] > xs.mean() + 40 and c["cy"] < cy_mid + 10]
    if not cand:
        print("không thấy tay phải")
        return
    c = max(cand, key=lambda c: c["n"])
    m = ndimage.binary_dilation(lab == c["i"], iterations=2) & body
    save_piece("tay", mask_img(th, m, grow=1), info, oy=OY)
    hy, hx = np.nonzero(m)
    info["tay_tam"] = [round(float(hx.mean()), 1), round(float(SIZE[1] - (hy.mean() - OY)), 1)]
    # vòng đỉnh quanh tay (để đỉnh lưới thân trong vòng bám cứng xương tay)
    md = ndimage.binary_dilation(lab == c["i"], iterations=8)
    yy, xx = np.nonzero(md)
    pts = np.stack([xx, yy - OY], 1).astype(float)
    from scipy.spatial import ConvexHull
    hull = pts[ConvexHull(pts).vertices]
    info["tay_ring"] = hull_ring(hull, {"left": 0, "top": 0}, 10)
    print("tay", info["tay_tam"])


def eye_patch(rong, info):
    """mắt trái (gần tướng) của rồng: lấy vùng mắt vàng ở lớp biến thể, căn theo lớp rồng ở vùng đầu, miếng có mép mềm phủ cả vạch mắt
    nhắm của lớp gốc"""
    R = np.asarray(rong)
    # vạch mắt nhắm trái của lớp gốc: điểm tối trong vùng mắt trái
    out = {}
    boxes = {}
    for tag in ("ti", "nua"):
        p = latest(f"lop_rong_mat_{tag}")
        im = key_magenta(Image.open(p).convert("RGB").resize((1536, 1024)))
        dx, dy, e = align_to(im, rong, (820, 280, 1440, 720))
        im = shift(im, dx, dy)
        A = np.asarray(im).astype(int)
        r_, g_, b_ = A[..., 0], A[..., 1], A[..., 2]
        yel = (A[..., 3] > 200) & (r_ > 190) & (g_ > 150) & (b_ < 110)
        yel[:, :900] = False
        yel[:, 1110:] = False
        yel[:380] = False
        yel[600:] = False
        ys, xs = np.nonzero(yel)
        print("mắt rồng", tag, os.path.basename(p), "dời", (dx, dy), "sai số", e, "vàng", len(xs),
              (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None)
        out[tag] = im
        boxes[tag] = (xs.min(), ys.min(), xs.max(), ys.max())
    # hộp chung: hợp hai vùng vàng + vạch mắt nhắm của lớp gốc (điểm tối quanh đó), nới 22 px ngang, 18 px dọc
    x0 = min(b[0] for b in boxes.values())
    y0 = min(b[1] for b in boxes.values())
    x1 = max(b[2] for b in boxes.values())
    y1 = max(b[3] for b in boxes.values())
    dark = (R[..., 3] > 200) & (R[..., :3].mean(axis=2) < 90)
    sub = dark[y0 - 30:y1 + 30, x0 - 40:x1 + 40]
    ys, xs = np.nonzero(sub)
    if len(xs):
        x0, x1 = min(x0, x0 - 40 + xs.min()), max(x1, x0 - 40 + xs.max())
        y0, y1 = min(y0, y0 - 30 + ys.min()), max(y1, y0 - 30 + ys.max())
    x0, y0, x1, y1 = x0 - 22, y0 - 18, x1 + 22, y1 + 18
    info["mat_rong_box"] = [int(x0), int(y0), int(x1), int(y1)]
    H, W = R.shape[:2]
    # miếng chỉ gồm chính con mắt (lòng vàng + nét mí sát mắt) + vạch mắt nhắm của lớp gốc, nở 3 px, mép mềm; không lấy mảng da quanh
    # mắt (vân chì lớp biến thể khác lớp gốc, lộ thành vệt sáng); màu xanh trong miếng chỉnh theo lớp gốc
    Rl = R[..., :3].astype(int).mean(axis=2)
    yel_all = np.zeros((H, W), bool)
    yels = {}
    for tag, im in out.items():
        A = np.asarray(im).astype(int)
        r_, g_, b_ = A[..., 0], A[..., 1], A[..., 2]
        yel = (A[..., 3] > 200) & (r_ > 190) & (g_ > 150) & (b_ < 110)
        box = np.zeros_like(yel)
        box[y0:y1, x0:x1] = True
        yel &= box
        yel = ndimage.binary_closing(yel, iterations=2)
        yels[tag] = yel
        yel_all |= yel
    base_arc = (R[..., 3] > 200) & (Rl < 95) & ndimage.binary_dilation(yel_all, iterations=12)
    for tag, im in out.items():
        A = np.asarray(im).copy()
        Al = A[..., :3].astype(int).mean(axis=2)
        var_dark = (A[..., 3] > 200) & (Al < 95) & ndimage.binary_dilation(yels[tag], iterations=7)
        M = ndimage.binary_dilation(yels[tag] | var_dark | base_arc, iterations=3)
        soft = np.asarray(Image.fromarray((M * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255.0
        soft = np.maximum(soft, ndimage.binary_erosion(M, iterations=1) * 1.0)
        Ai = A.astype(int)
        gr_v = (Ai[..., 1] > Ai[..., 0] + 30) & (Ai[..., 1] > Ai[..., 2] + 15) & (Al > 100)
        Ri = R.astype(int)
        gr_b = (Ri[..., 1] > Ri[..., 0] + 30) & (Ri[..., 1] > Ri[..., 2] + 15) & (Rl > 100)
        ring = ndimage.binary_dilation(M, iterations=10) & ~ndimage.binary_dilation(M, iterations=2) & gr_v & gr_b
        delta = np.median(Ri[ring][:, :3], axis=0) - np.median(Ai[ring][:, :3], axis=0)
        sel = M & gr_v
        for c_ in range(3):
            ch = A[..., c_].astype(int)
            ch[sel] = np.clip(ch[sel] + delta[c_], 0, 255)
            A[..., c_] = ch.astype(np.uint8)
        A[..., 3] = (A[..., 3] * soft * (R[..., 3] > 0)).astype(np.uint8)
        print("miếng mắt", tag, "chỉnh màu", delta)
        save_piece(f"mat_{tag}", rows(full(Image.fromarray(A, "RGBA")), -OY, SIZE[1]), info, oy=OY)
    cx, cy = rig_xy((x0 + x1) / 2, (y0 + y1) / 2)
    info["mat_rong"] = [cx, cy]
    rx, ry = (x1 - x0) / 2 * K + 10, (y1 - y0) / 2 * K + 10
    info["mat_rong_ring"] = [[round(cx + rx * math.cos(2 * math.pi * q / 12), 1), round(cy + ry * math.sin(2 * math.pi * q / 12), 1)]
                             for q in range(12)]


if __name__ == "__main__":
    main()
