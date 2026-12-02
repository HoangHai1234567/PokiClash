# -*- coding: utf-8 -*-
"""Chuẩn bị mảnh cho rig AtomSpine banner động "Tiểu Quỷ múa rồng" (mua_rong). Chép từ bản mẫu sanh_v4/atom/chuan_bi.py.

- tách nền hồng sen (cat_v4.key_magenta), căn từng lớp theo concept (cat_luot_song.align), cắt cửa sổ y 284..736 (1536 x 452),
  thu về 1152 x 339 (x 0,75; 284 chia hết cho 4 nên hàng mép trên cửa sổ trong ảnh thu là số nguyên);
- mảnh: trời (nguyên cửa sổ), sàn, dây đèn lồng (dời xuống DY_DEN để lồng đèn lọt dưới viền khung), 3 đèn trời (cắt từ lớp
  den_troi), thân rồng, đầu rồng, hàm, râu (tách 2 sợi), thân Tiểu Quỷ, tóc lửa, tay (2 nắm đấm + gậy) và quả cầu lửa (tách bằng
  hình học khỏi lớp quy_tay), mí mắt 3 khung lật cho 2 mắt vàng, 6 hạt Hỏa (tờ fx);
- ghi images/<tên>.png (cắt sát hình) + manh.json (trái / trên trong cửa sổ, cỡ; điểm đo cho rig);
- tờ so concept / ghép mảnh: xem_chuan_bi.jpg.

    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/atom/chuan_bi.py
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
BAN = os.path.dirname(HERE)  # banner_su_tu_lua
V4 = os.path.dirname(BAN)  # sanh_v4
TAI = os.path.join(BAN, "tai_ve")
IMG = os.path.join(HERE, "images")
sys.path.insert(0, V4)
from cat_v4 import key_magenta  # noqa: E402
from cat_luot_song import align, shift  # noqa: E402

WIN = (264, 716)  # dời lên 20 px so với concept: quả cầu lửa + gạc rồng lọt dưới viền trên khung
K = 0.75
SIZE = (round(1536 * K), round((WIN[1] - WIN[0]) * K))  # 1152 x 339
OY = round(WIN[0] * K)  # 198
# rồng (đầu, hàm, râu, mí, thân) dời trong khung: sang trái / xuống để thân vồng lên lọt vùng thấy được bên phải đầu (lượt sửa 2)
RONG_DX, RONG_DY = -40, 14  # px ảnh thu (rig x; hàng ảnh y xuống)
W_CUT_DEFAULT = 980
DY_DEN = 25  # dây đèn lồng dời xuống (px cửa sổ): bản concept nằm dưới viền khung (viền che ~37 px trên cùng)


def latest(stem):
    cands = [f for f in os.listdir(TAI) if f == stem + ".png" or (f.startswith(stem + "_") and f[len(stem) + 1:-4].isdigit())]
    cands.sort(key=lambda f: os.path.getmtime(os.path.join(TAI, f)))
    return os.path.join(TAI, cands[-1])


CHON = {}  # "quy_than": "mr_quy_than_2" ... nếu chọn bản khác bản mới nhất


def src(k):
    return os.path.join(TAI, CHON[k] + ".png") if k in CHON else latest("mr_" + k)


def window(img):
    c = img.crop((0, WIN[0], img.width, WIN[1]))
    if c.mode == "RGBA":
        return c.convert("RGBa").resize(SIZE, Image.LANCZOS).convert("RGBA")
    return c.resize(SIZE, Image.LANCZOS)


def full(img):
    """cả ảnh 1536 x 1024 thu x 0,75 (1152 x 768); cửa sổ là hàng OY .. OY + 339"""
    return img.convert("RGBa").resize((SIZE[0], round(1024 * K)), Image.LANCZOS).convert("RGBA")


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


def save_piece(name, img, info, pad=2, oy=0, dy=0):
    """img: ảnh toàn cảnh (oy = OY) hoặc ảnh cửa sổ (oy = 0); toạ độ ghi theo cửa sổ (top âm = trên mép cửa sổ); dy: dời xuống"""
    bb = img.getbbox()
    if not bb:
        print("rỗng", name)
        return
    l, t, r, b = bb
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(img.width, r + pad), min(img.height, b + pad)
    img.crop((l, t, r, b)).save(os.path.join(IMG, name + ".png"), optimize=True)
    info[name] = {"left": l, "top": t - oy + dy, "w": r - l, "h": b - t}
    print(f"{name:12s} at={l},{t - oy + dy} {r - l}x{b - t}")


BORDER_IN = 28  # viền khung che ~37 px quanh mép (44 px ở khung 1360): phần cách mép < 28 px luôn bị che -> trong suốt


def frame_mask():
    """mặt nạ cửa sổ 1152 x 339 (hàng y xuống): True = có thể lộ (trong hình thang khung, lùi vào BORDER_IN)"""
    Wd, Hd = SIZE
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float64) + 0.5
    Y = Hd - yy
    ok = (xx > BORDER_IN) & (Y > BORDER_IN) & (Y < Hd - BORDER_IN)
    # mép phải xiên từ A (1152, 339) xuống B (852, 0); bên trong: tích chéo (B - A) x (P - A) < 0
    ax, ay, bx, by = 1152.0, 339.0, 852.0, 0.0
    ex, ey = bx - ax, by - ay
    cross = ex * (Y - ay) - ey * (xx - ax)
    return ok & (-cross / math.hypot(ex, ey) > BORDER_IN)


def shift_r(img):
    """dời mảnh rồng (ảnh toàn cảnh đã thu)"""
    return shift(img, RONG_DX, RONG_DY)


def W2R(x, y):
    """toạ độ ảnh toàn cảnh đã thu (1152 x 768) -> rig (gốc dưới trái cửa sổ, y lên)"""
    return round(float(x), 1), round(float(SIZE[1] - (y - OY)), 1)


# ------------------------------------------------------------------ mí mắt (mắt vàng có con ngươi)
INK = (60, 30, 18)


def eye_lids(info, piece="quy_than", names=("mi_trai", "mi_phai"), key="mi"):
    """mí 3 khung (khép 42 %, 78 %, khép hẳn) cho 2 mắt: mảng màu da quanh mắt (vân chì mượn chỗ da trơn) phủ lòng mắt từ mép
    trên xuống, mép dưới có nét mực dày bằng viền mắt; khép hẳn còn một vạch cong ở đáy mắt. Ghi điểm mắt + vòng đỉnh lưới quanh
    mắt. piece = quy_than (2 mắt vàng xếch của Tiểu Quỷ, da đỏ gạch) hoặc rong_dau (2 mắt tròn trắng của rồng, da xanh lá)"""
    i = info[piece]
    im = np.asarray(Image.open(os.path.join(IMG, piece + ".png"))).astype(np.int32)
    a = im[..., 3]
    rgb = im[..., :3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if piece == "rong_dau":
        yellow = (a > 200) & (r > 222) & (g > 222) & (b > 212)  # lòng mắt trắng (mõm kem có b thấp hơn)
    else:
        yellow = (a > 200) & (r > 200) & (g > 160) & (b < 140)
    lab, n = ndimage.label(yellow)
    sizes = ndimage.sum(yellow, lab, range(1, n + 1))
    # mắt: 2 khối vàng lớn nhất ở nửa trên thân (bụng / vân sừng không vàng như lòng mắt)
    cand = []
    for k in np.argsort(-sizes)[:6]:
        ys, xs = np.nonzero(lab == k + 1)
        if sizes[k] < 150:
            continue
        cand.append((xs.mean(), ys.mean(), k + 1, sizes[k]))
    cand = sorted(cand, key=lambda c: -c[3])[:2]
    cand.sort()
    lum = rgb.mean(axis=2)
    # viền mắt: đo bề dày nét mực quanh lòng mắt
    if piece == "rong_dau":
        body_ok = (a == 255) & (g > 150) & (g - r > 40) & (g - b > 60)  # da xanh lá quanh mắt
    else:
        body_ok = (a == 255) & (r > 120) & (r - g > 60) & (r - b > 50) & (g < 120)
    med = np.median(rgb[body_ok], axis=0)
    plain = body_ok & (np.abs(rgb - med).sum(axis=2) < 60)
    info[key] = {}
    H_, W_ = a.shape
    YY, XX = np.mgrid[0:H_, 0:W_]
    for name, (_, _, k, _) in zip(names, cand):
        Y0 = lab == k
        # lòng mắt = vàng + con ngươi (lấp lỗ, đóng khe nối con ngươi với viền)
        Wm = ndimage.binary_fill_holes(ndimage.binary_closing(Y0, iterations=4)) | Y0
        dark = (lum < 110) & (a > 150)
        Om = ndimage.binary_dilation(Wm, iterations=9) & ~Wm & dark
        Om = ndimage.binary_opening(Om, iterations=1)
        # bề dày viền: trung vị khoảng cách lớn nhất của điểm viền tới lòng mắt
        dist = ndimage.distance_transform_edt(~Wm)
        ink_w = float(np.percentile(dist[Om], 90)) if Om.any() else 6.0
        ink_w = min(max(ink_w, 4.0), 9.0)
        Om = ndimage.binary_dilation(Wm, iterations=int(round(ink_w)) + 2) & ~Wm & dark
        eye_all = ndimage.binary_fill_holes(Wm | Om)
        ys, xs = np.nonzero(Wm)
        # tìm chỗ thân trơn để mượn vân chì
        best = None
        for dx in range(-160, 161, 4):
            for dy in range(-80, 81, 4):
                y2, x2 = ys + dy, xs + dx
                ok = (y2 >= 0) & (y2 < H_) & (x2 >= 0) & (x2 < W_)
                if ok.mean() < 1:
                    continue
                sc = plain[y2, x2].mean() - 0.002 * (abs(dx) + abs(dy)) / 10
                if best is None or sc > best[0]:
                    best = (sc, dx, dy)
        _, bdx, bdy = best
        # khung u-v theo mép mày (đường thẳng khớp mép trên lòng mắt)
        cols = sorted(set(xs.tolist()))
        tx = np.array(cols, float)
        ty = np.array([ys[xs == c].min() for c in cols], float)
        mfit, cfit = np.polyfit(tx, ty, 1)
        xm = tx.mean()
        ym = mfit * xm + cfit
        nrm = math.hypot(1, mfit)
        du = np.array([1, mfit]) / nrm
        dv = np.array([-mfit, 1]) / nrm
        uu = (xs - xm) * du[0] + (ys - ym) * du[1]
        vv = (xs - xm) * dv[0] + (ys - ym) * dv[1]
        ub = np.round(uu).astype(int)
        u0, u1 = ub.min(), ub.max()
        vbot = np.full(u1 - u0 + 1, np.nan)
        for q in range(u0, u1 + 1):
            sel = vv[ub == q]
            if len(sel):
                vbot[q - u0] = sel.max()
        okq = ~np.isnan(vbot)
        vbot = np.interp(np.arange(len(vbot)), np.nonzero(okq)[0], vbot[okq])
        vbot = np.convolve(np.pad(vbot, 2, mode="edge"), np.ones(5) / 5, mode="valid")
        UU = (XX - xm) * du[0] + (YY - ym) * du[1]
        VV = (XX - xm) * dv[0] + (YY - ym) * dv[1]
        UI = np.clip(np.round(UU).astype(int) - u0, 0, len(vbot) - 1)

        def borrow(mask):
            out_ = np.zeros_like(im)
            y2, x2 = np.nonzero(mask)
            sy = np.clip(y2 + bdy, 0, H_ - 1)
            sx = np.clip(x2 + bdx, 0, W_ - 1)
            out_[y2, x2, :3] = rgb[sy, sx]
            bad = ~plain[sy, sx]
            out_[y2[bad], x2[bad], :3] = med
            out_[y2, x2, 3] = 255
            return out_

        def stroke(arr, f_or_line, clip):
            SS = 4
            cv = Image.new("L", (W_ * SS, H_ * SS), 0)
            dr = ImageDraw.Draw(cv)
            pts = []
            vmax = vbot.max()
            for q in range(len(vbot)):
                if f_or_line == "day" and vbot[q] < 0.42 * vmax:
                    continue
                u_ = q + u0
                v_ = vbot[q] * f_or_line if f_or_line != "day" else vbot[q] + ink_w * 0.5
                px_ = xm + u_ * du[0] + v_ * dv[0]
                py_ = ym + u_ * du[1] + v_ * dv[1]
                pts.append(((px_ + 0.5) * SS, (py_ + 0.5) * SS))
            wk = ink_w * (1.5 if (piece == "rong_dau" and (f_or_line == "day" or f_or_line == 0.7)) else 1.0)  # mắt rồng nhắm: vạch đậm cho đọc được khi nhỏ
            dr.line(pts, fill=255, width=int(round(wk * SS)), joint="curve")
            for p_ in (pts[0], pts[-1]):
                r_ = wk * SS / 2
                dr.ellipse([p_[0] - r_, p_[1] - r_, p_[0] + r_, p_[1] + r_], fill=255)
            m_ = np.asarray(cv.resize((W_, H_), Image.LANCZOS)).astype(np.float32) / 255.0
            m_ = m_ * ndimage.binary_dilation(clip, iterations=1)
            for c_ in range(3):
                arr[..., c_] = arr[..., c_] * (1 - m_) + INK[c_] * m_
            arr[..., 3] = np.maximum(arr[..., 3], (m_ * 255).astype(arr.dtype))
            return arr

        frames = {}
        for tag, f_ in (("1", 0.42), ("2", 0.78)):
            lidm = Wm & (VV <= f_ * vbot[UI] + ink_w * 0.5)
            lidm = ndimage.binary_dilation(lidm, iterations=1) & (Wm | Om)
            arr = borrow(lidm).astype(np.float32)
            arr = stroke(arr, f_, Wm | Om)
            frames[tag] = arr
        inner = ndimage.distance_transform_edt(a > 100) > 3.0
        dark_near = ndimage.binary_dilation(eye_all, iterations=3) & (lum < 120) & inner
        cov = (ndimage.binary_dilation(eye_all, iterations=3) | dark_near) & inner
        if piece == "rong_dau":  # mắt lồi của rồng: chỉ phủ lòng mắt, giữ nguyên viền mực -> mí khép trên nhãn cầu + vạch mi cong
            cov = ndimage.binary_dilation(Wm, iterations=1) & ~(Om & ~ndimage.binary_dilation(Wm, iterations=1))
        if piece == "rong_dau":
            # mắt lồi của rồng: mí phủ đúng lòng mắt (cả vòng pha sát viền), không lấn nét viền mực -> viền mắt còn nguyên
            cov = ndimage.binary_dilation(Wm, iterations=1) & ~((lum < 120) & ~Wm)  # phủ cả con ngươi, chừa nét viền ngoài
            arr = borrow(cov).astype(np.float32)
            arr[..., 3] = cov * 255.0
            arr = stroke(arr, 0.7, cov)  # vạch mi cong vắt ngang nhãn cầu (mắt nhắm), đậm
        else:
            arr = borrow(ndimage.binary_dilation(cov, iterations=2) & inner).astype(np.float32)
            soft = np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
            soft = np.maximum(soft, cov * 255.0) * (ndimage.binary_dilation(cov, iterations=2) & inner)
            arr[..., 3] = soft
            arr = stroke(arr, "day", cov)
        frames["3"] = arr
        for tag, arr in frames.items():
            out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
            bb = out.getbbox()
            out = out.crop(bb)
            nm = f"{name}_{tag}"
            out.save(os.path.join(IMG, nm + ".png"), optimize=True)
            info[nm] = {"left": bb[0] + i["left"], "top": bb[1] + i["top"], "w": bb[2] - bb[0], "h": bb[3] - bb[1]}
        wx, wy = xm + i["left"], SIZE[1] - (ym + i["top"])
        md = ndimage.binary_dilation(Wm, iterations=int(ink_w) + 5)
        yy, xx = np.nonzero(md)
        from scipy.spatial import ConvexHull
        pts = np.stack([xx, yy], 1).astype(float)
        hull = pts[ConvexHull(pts).vertices]
        per = np.concatenate([hull, hull[:1]])
        seglen = np.hypot(*(per[1:] - per[:-1]).T)
        cum = np.concatenate([[0], np.cumsum(seglen)])
        ring = []
        for q in range(12):
            d = cum[-1] * q / 12
            j = np.searchsorted(cum, d, side="right") - 1
            u = (d - cum[j]) / max(seglen[j], 1e-6)
            px, py = per[j] + (per[j + 1] - per[j]) * u
            ring.append([round(float(px + i["left"]), 1), round(float(SIZE[1] - (py + i["top"])), 1)])
        info[key][name] = {"x": round(float(wx), 1), "y": round(float(wy), 1), "ink": round(ink_w, 1), "src": [bdx, bdy], "ring": ring}
        print(name, {k_: v for k_, v in info[key][name].items() if k_ != "ring"})


# ------------------------------------------------------------------ tờ hạt
FX_CELLS = {"tia": 0, "canh": 1, "than_hong": 2, "khoi": 3, "phao": 4, "sao": 5}
FX_PRE = {"tia": 0.22, "canh": 0.24, "than_hong": 0.16, "khoi": 0.42, "phao": 0.52, "sao": 0.2}


def fx_sheet(info):
    im = key_magenta(Image.open(src("fx")).convert("RGB").resize((1536, 1024)))
    for nm, k in FX_CELLS.items():
        col, row = k % 3, k // 3
        cell = im.crop((col * 512, row * 512, col * 512 + 512, row * 512 + 512))
        a = np.asarray(cell)[..., 3]
        lab, cs = comps(a)
        cs.sort(key=lambda c: -c["n"])
        m = np.zeros(a.shape, bool)
        for c in cs:
            if c["n"] >= max(60, cs[0]["n"] * 0.02):
                m |= lab == c["i"]
        cell = mask_img(cell, m)
        bb = cell.getbbox()
        cell = cell.crop(bb)
        w0, h0 = cell.size
        kk = FX_PRE[nm]
        cell = cell.convert("RGBa").resize((max(1, round(w0 * kk)), max(1, round(h0 * kk))), Image.LANCZOS).convert("RGBA")
        cell.save(os.path.join(IMG, f"fx_{nm}.png"), optimize=True)
        info[f"fx_{nm}"] = {"w": cell.width, "h": cell.height, "pre": cell.width / w0, "w0": w0, "h0": h0}
        print("fx", nm, w0, "x", h0, "->", cell.size)


# ------------------------------------------------------------------ main
def main():
    os.makedirs(IMG, exist_ok=True)
    for f in os.listdir(IMG):
        os.remove(os.path.join(IMG, f))
    concept = Image.open(os.path.join(TAI, "concept_b.png")).convert("RGBA")
    info = {"window": list(SIZE), "scale": K, "win_y": list(WIN), "dy_den": DY_DEN}
    lay = {}
    for k in ("san", "day_den", "den_troi", "rong_than", "rong_dau", "rong_dau_khep", "rong_ham", "rong_rau", "quy_than", "quy_toc",
              "quy_tay"):
        im = key_magenta(Image.open(src(k)).convert("RGB").resize((1536, 1024)))
        if k == "rong_than":  # lượt sửa 2: thân vẽ theo đường mới (không còn khớp concept): không căn
            print(f"{k:10s} {os.path.basename(src(k))} (đường mới, không căn)")
            info.setdefault("doi", {})[k] = [0, 0]
            lay[k] = full(im)
            continue
        dx, dy, e0, e1 = align(im, concept)
        print(f"{k:10s} {os.path.basename(src(k))} dời {dx, dy} sai số {e0} -> {e1}")
        if k == "rong_dau_khep":  # tinh chỉnh theo gạc + bờm của khung đầu há (đo bằng chồng điểm gạc / bờm)
            dx, dy = dx + 5, dy - 3
        info.setdefault("doi", {})[k] = [dx, dy]
        lay[k] = full(shift(im, dx, dy))

    # trời: nguyên cửa sổ (đục)
    sky = Image.open(src("troi")).convert("RGB").resize((1536, 1024))
    sky_w = window(sky).convert("RGBA")
    sky_w.save(os.path.join(HERE, "troi_day_du.png"), optimize=True)  # bản đủ (không che viền) cho ảnh tĩnh
    fm = frame_mask()
    sa = np.asarray(sky_w).copy()
    sa[..., 3] = np.where(fm, sa[..., 3], 0)
    ys_, xs_ = np.nonzero(fm)
    l_, t_, r_, b_ = xs_.min(), ys_.min(), xs_.max() + 1, ys_.max() + 1  # chỉ giữ chữ nhật bao phần có thể lộ (atlas gọn)
    Image.fromarray(sa[t_:b_, l_:r_], "RGBA").save(os.path.join(IMG, "troi.png"), optimize=True)
    info["troi"] = {"left": int(l_), "top": int(t_), "w": int(r_ - l_), "h": int(b_ - t_)}

    # sàn: chỉ phần lộ trong cửa sổ + lề 30 dưới
    a = np.asarray(lay["san"]).copy()
    a[: OY] = 0
    a[OY + SIZE[1]:] = 0
    # sàn giữ đủ trong cửa sổ (ảnh tĩnh / chỗ hiện khác không có khung vẫn đủ lan can); chỉ trời che viền
    save_piece("san", Image.fromarray(a, "RGBA"), info, oy=OY)

    # dây đèn lồng: dời xuống DY_DEN
    # dây đèn lồng: bỏ đoạn phải (2 lồng đèn che thân rồng, phần còn lại ngoài khung); đầu cắt giấu sau thân rồng (dây vẽ sau thân)
    rt0 = np.asarray(shift_r(lay["rong_than"]))[..., 3] > 100
    dd_a = np.asarray(lay["day_den"]).copy()
    al_d = dd_a[..., 3] > 100
    rows_d = np.nonzero(al_d.any(axis=1))[0]
    y_str = int(np.median(rows_d[:max(1, len(rows_d) // 3)])) + DY_DEN  # hàng dây (sau khi dời) trong ảnh toàn cảnh
    cols_b = np.nonzero(rt0[max(0, y_str - 6):y_str + 6].any(axis=0))[0]
    cut_x = int(cols_b.mean()) if len(cols_b) else W_CUT_DEFAULT
    info["day_cut_x"] = cut_x
    dd_a[:, cut_x:] = 0
    lay["day_den"] = Image.fromarray(dd_a, "RGBA")
    save_piece("day_den", lay["day_den"], info, oy=OY, dy=DY_DEN)
    # điểm treo từng lồng đèn: khối liền (bỏ dây) -> tâm trên của mỗi lồng đèn
    dd = np.asarray(lay["day_den"])
    al = dd[..., 3] > 100
    thick = ndimage.binary_opening(al, iterations=4)  # dây mảnh bị mở mất, còn thân lồng đèn
    lab, cs = comps(thick.astype(np.uint8) * 255)
    lan = sorted([c for c in cs if c["n"] > 400], key=lambda c: c["cx"])
    info["den_long"] = [[*W2R(c["cx"], c["y0"] + DY_DEN), *W2R(c["cx"], c["cy"] + DY_DEN)] for c in lan]
    print("lồng đèn treo", len(lan), [round(c["cx"]) for c in lan])

    # đèn trời: chọn 3 chiếc to nhất khác màu
    dt = lay["den_troi"]
    lab, cs = comps(np.asarray(dt)[..., 3])
    cs = sorted([c for c in cs if c["n"] > 300], key=lambda c: -c["n"])
    picked, hues = [], []
    arr = np.asarray(dt).astype(np.int32)
    for c in cs:
        m = lab == c["i"]
        col = np.median(arr[m & (arr[..., 3] > 200)][:, :3], axis=0)
        hue = "hong" if col[0] > col[1] + 30 else ("bac_ha" if col[1] > col[0] else "kem")
        if hue in hues:
            continue
        hues.append(hue)
        picked.append((c, hue))
        if len(picked) == 3:
            break
    info["den_troi"] = {}
    for j, (c, hue) in enumerate(picked):
        m = lab == c["i"]
        piece = mask_img(dt, m)
        bb = piece.getbbox()
        piece.crop(bb).save(os.path.join(IMG, f"den_{j + 1}.png"), optimize=True)
        info[f"den_{j + 1}"] = {"w": bb[2] - bb[0], "h": bb[3] - bb[1], "mau": hue}
        print(f"đèn trời {j + 1}", hue, bb[2] - bb[0], "x", bb[3] - bb[1])

    # rồng
    rt = np.asarray(shift_r(lay["rong_than"])).copy()
    rt[: max(0, OY - 60)] = 0  # quá 60 px trên cửa sổ không bao giờ lộ (mép cắt ở đó, ghim)
    save_piece("rong_than", Image.fromarray(rt, "RGBA"), info, oy=OY)
    for k_ in ("rong_dau", "rong_dau_khep", "rong_ham", "rong_rau"):
        lay[k_] = shift_r(lay[k_])
    save_piece("rong_dau", lay["rong_dau"], info, oy=OY)
    save_piece("rong_dau_khep", lay["rong_dau_khep"], info, oy=OY)
    save_piece("rong_ham", lay["rong_ham"], info, oy=OY)
    # râu: 2 sợi (khối liền lớn nhất -> râu trên / râu dưới theo tâm y)
    rr = lay["rong_rau"]
    lab, cs = comps(np.asarray(rr)[..., 3])
    cs = sorted([c for c in cs if c["n"] > 80], key=lambda c: -c["n"])[:2]
    cs.sort(key=lambda c: c["cy"])
    for nm, c in zip(("rau_tren", "rau_duoi"), cs):
        save_piece(nm, mask_img(rr, lab == c["i"]), info, oy=OY)
        ys, xs = np.nonzero(lab == c["i"])
        # điểm dọc sợi râu từ gốc (gần mõm: x lớn nhất với râu trên? -> lấy theo khoảng cách tới mõm) tới ngọn
        info[nm]["pts_px"] = [[int(x), int(y)] for x, y in zip(xs[:: max(1, len(xs) // 400)], ys[:: max(1, len(ys) // 400)])]

    # Tiểu Quỷ
    save_piece("quy_toc", lay["quy_toc"], info, oy=OY)
    save_piece("quy_than", lay["quy_than"], info, oy=OY)
    # tay + quả cầu lửa: quả cầu = điểm có hình trong vòng tròn quanh tâm quả cầu (đo ở ảnh: khối lửa cam / vàng lớn ở đầu gậy) và
    # lưỡi lửa của nó, trừ thân gậy
    qt = np.asarray(lay["quy_tay"]).astype(np.int32)
    a = qt[..., 3] > 100
    r_, g_, b_ = qt[..., 0], qt[..., 1], qt[..., 2]
    fire = a & (r_ > 200) & (b_ < 90) & ((g_ < 150) | (g_ > 175))  # đỏ cam / vàng tươi (gậy tre vàng sẫm hơn)
    lab, cs = comps(fire.astype(np.uint8) * 255)
    big = max(cs, key=lambda c: c["n"])
    fy, fx = np.nonzero(lab == big["i"])
    info["qua_cau_px"] = [float(fx.mean()), float(fy.mean())]
    np.save(os.path.join(HERE, ".quy_tay_fire.npy"), np.stack([fx, fy]))
    Image.fromarray(qt.astype(np.uint8), "RGBA").save(os.path.join(HERE, ".quy_tay_full.png"))
    split_ball(info, qt)

    eye_lids(info)
    eye_lids(info, "rong_dau", ("mr_trai", "mr_phai"), "mi_rong")
    if any(f.startswith('mr_fx') for f in os.listdir(TAI)):
        fx_sheet(info)

    with open(os.path.join(HERE, "manh.json"), "w", encoding="utf-8") as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)

    # tờ so: trên concept, dưới ghép mảnh (thứ tự vẽ của rig)
    comp = sky_w.copy()
    order = ["rong_than", "day_den", "rong_rau_duoi", "rong_dau", "rong_ham", "rong_rau_tren", "san", "quy_toc", "quy_than", "tay", "ngoc"]
    for nm in order:
        nm2 = nm.replace("rong_rau_", "rau_")
        if nm2 not in info:
            continue
        e = info[nm2]
        piece = Image.open(os.path.join(IMG, nm2 + ".png")).convert("RGBA")
        comp.alpha_composite(piece, (e["left"], e["top"]) if e["top"] >= 0 else (e["left"], 0),
                             (0, 0) if e["top"] >= 0 else (0, -e["top"]))
    ref = window(concept).convert("RGB")
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 2 + 8), (0, 0, 0))
    sheet.paste(ref, (0, 0))
    sheet.paste(comp.convert("RGB"), (0, SIZE[1] + 8))
    sheet.save(os.path.join(HERE, "xem_chuan_bi.jpg"), quality=88)
    print("ghi", os.path.join(HERE, "manh.json"))


def split_ball(info, qt):
    """tách quả cầu lửa khỏi lớp quy_tay: vùng lửa liền khối lớn nhất (đỏ / cam / vàng tươi) nở thêm để lấy nét viền; phần còn
    lại (2 nắm đấm + gậy) là mảnh tay. Đầu gậy nằm dưới quả cầu: giữ trong mảnh tay (bị quả cầu che)"""
    a = qt[..., 3] > 30
    fx, fy = np.load(os.path.join(HERE, ".quy_tay_fire.npy"))
    fire = np.zeros(a.shape, bool)
    fire[fy, fx] = True
    ball = ndimage.binary_fill_holes(ndimage.binary_closing(fire, iterations=3))
    ball = ndimage.binary_dilation(ball, iterations=5) & a  # lấy nét viền nâu quanh lửa
    # gậy tre: màu vàng sẫm / nâu nhạt, không phải lửa -> loại khỏi quả cầu những điểm gậy chạm vào mép quả cầu
    r_, g_, b_ = qt[..., 0], qt[..., 1], qt[..., 2]
    pole = a & (r_ > 170) & (g_ > 120) & (g_ < 200) & (b_ < 120) & (r_ - g_ < 90) & ~fire
    pole = ndimage.binary_opening(pole, iterations=2)
    ball = ball & ~ndimage.binary_dilation(pole & ~ndimage.binary_erosion(ball, iterations=8), iterations=1)
    img = Image.fromarray(qt.astype(np.uint8), "RGBA")
    ball_img = mask_img(img, ball, grow=0)
    # vá khuyết chỗ đầu gậy cắm vào quả cầu (quả cầu nằm SAU gậy; phóng / xoay quả cầu thì chỗ khuyết không được lộ nền)
    ba = np.asarray(ball_img).copy()
    bm = ba[..., 3] > 100
    closed = ndimage.binary_closing(bm, structure=np.ones((3, 3)), iterations=10)
    hole = closed & ~bm
    core = bm & (ba[..., 0] > 230) & (ba[..., 1] > 150) & (ba[..., 2] < 120)
    col = np.median(ba[core][:, :3], axis=0) if core.any() else np.array([250, 190, 60])
    ba[hole, :3] = col.astype(np.uint8)
    ba[hole, 3] = 255
    ball_img = Image.fromarray(ba, "RGBA")
    arm = np.asarray(img).copy()
    arm[..., 3] = np.where(ball, 0, arm[..., 3])
    # bỏ vụn nét viền lửa còn sót trong mảnh tay
    lab, cs = comps(arm[..., 3])
    keep = np.zeros(arm.shape[:2], bool)
    for c in cs:
        if c["n"] > 400:
            keep |= lab == c["i"]
    arm[..., 3] = np.where(ndimage.binary_dilation(keep, iterations=2), arm[..., 3], 0)
    save_piece("ngoc", ball_img, info, oy=OY)
    save_piece("tay", Image.fromarray(arm, "RGBA"), info, oy=OY)
    cx, cy = info["qua_cau_px"]
    info["ngoc_tam"] = W2R(cx, cy)


if __name__ == "__main__":
    main()
