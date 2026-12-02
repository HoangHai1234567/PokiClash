# -*- coding: utf-8 -*-
"""Chuẩn bị mảnh cho rig AtomSpine banner động "Lướt sóng".

- tách nền hồng sen (cat_v4.key_magenta), căn từng lớp theo concept (cat_luot_song.align), cắt cửa sổ banner y 316..768
  (1536 x 452), thu về 1152 x 339 (x 0,75);
- tách mảnh: trời (nguyên cửa sổ), sóng, thân Tí Tách (bỏ 2 bong bóng + giọt rời), 2 bong bóng, giọt rời, ván, quạt nước toé
  (chỉ khối liền lớn, bỏ giọt rời: giọt do hạt bắn);
- ghi images/<tên>.png (cắt sát hình) + manh.json (trái / trên trong cửa sổ, cỡ) để dung_rig.py đặt part.add đúng chỗ;
- tờ so concept / ghép mảnh: xem_chuan_bi.jpg.

    py -3 -I ArtGen/Hud/sanh_v4/atom/chuan_bi.py
"""
import json
import os
import sys

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
V4 = os.path.dirname(HERE)
TAI = os.path.join(V4, "tai_ve")
IMG = os.path.join(HERE, "images")
FXDIR = os.path.normpath(os.path.join(V4, "..", "..", "..", "Assets", "03 Art", "PlayerBanners", "Resources", "PlayerBanners", "fx"))
sys.path.insert(0, V4)
from cat_v4 import key_magenta  # noqa: E402
from cat_luot_song import align, shift  # noqa: E402

WIN = (316, 768)
INK_W = 6.2  # bề dày nét viền mắt đo trên ảnh thân (px cửa sổ)
INK = (72, 28, 4)  # màu mực viền mắt (trung vị lõi nét)
K = 0.75
SIZE = (round(1536 * K), round((WIN[1] - WIN[0]) * K))  # 1152 x 339


OY = round(WIN[0] * K)  # 237: hàng của mép trên cửa sổ trong ảnh toàn cảnh đã thu


def window(img):
    """cắt cửa sổ + thu nhỏ, RGBA thu theo alpha nhân sẵn (không loang viền)"""
    c = img.crop((0, WIN[0], img.width, WIN[1]))
    if c.mode == "RGBA":
        return c.convert("RGBa").resize(SIZE, Image.LANCZOS).convert("RGBA")
    return c.resize(SIZE, Image.LANCZOS)


def full(img):
    """cả ảnh 1536 x 1024 thu x 0,75 (1152 x 768); cửa sổ là hàng OY .. OY + 339"""
    return img.convert("RGBa").resize((SIZE[0], round(1024 * K)), Image.LANCZOS).convert("RGBA")


def rows(img, y0, y1):
    """giữ hàng y0..y1 (toạ độ cửa sổ, được âm / quá 339) của ảnh toàn cảnh; trả ảnh cùng cỡ ảnh toàn cảnh"""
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
    """giữ phần điểm ảnh thuộc mặt nạ m (nở thêm grow px để giữ viền mờ)"""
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


def eye_lids(info):
    """mí mắt để chớp: mỗi mắt 3 khung (khép 42 %, 78 %, khép hẳn). Mí là mảng màu thân (vân chì mượn chỗ thân trơn) phủ
    lòng trắng từ mép mày xuống, mép dưới có nét mực dày bằng viền mắt, cong theo đáy mắt; khép hẳn thì phủ cả viền, còn
    một vạch cong ở đúng đường đáy viền mắt. Ghi kèm điểm giữa + góc mép mày (xương mí) và vòng đỉnh lưới quanh mắt"""
    i = info["than"]
    im = np.asarray(Image.open(os.path.join(IMG, "than.png"))).astype(np.int32)
    a = im[..., 3]
    rgb = im[..., :3]
    mn = rgb.min(axis=2)
    white = (a > 200) & (mn > 205)
    lab, n = ndimage.label(white)
    sizes = ndimage.sum(white, lab, range(1, n + 1))
    eyes = []
    for k in np.argsort(-sizes)[:2]:
        ys, xs = np.nonzero(lab == k + 1)
        eyes.append((xs.mean(), k + 1))
    eyes.sort()
    body_ok = (a == 255) & (mn < 190) & (rgb.max(axis=2) > 150)
    med = np.median(rgb[body_ok], axis=0)
    plain = body_ok & (np.abs(rgb - med).sum(axis=2) < 70)
    info["mi"] = {}
    for name, (_, k) in zip(("mi_trai", "mi_phai"), eyes):
        m = lab == k
        m = ndimage.binary_dilation(m, iterations=1)
        ys, xs = np.nonzero(m)
        best = None
        for dx in range(-220, 120, 4):
            for dy in range(-70, 71, 4):
                y2, x2 = ys + dy, xs + dx
                ok = (y2 >= 0) & (y2 < a.shape[0]) & (x2 >= 0) & (x2 < a.shape[1])
                if ok.mean() < 1:
                    continue
                sc = plain[y2, x2].mean() - 0.002 * (abs(dx) + abs(dy)) / 10
                if best is None or sc > best[0]:
                    best = (sc, dx, dy)
        _, dx, dy = best
        # khung u-v theo mép mày: u dọc mép mày, v vuông góc hướng xuống (toạ độ ảnh, y xuống)
        Wm = lab == k
        wy_, wx_ = np.nonzero(Wm)
        cols = sorted(set(wx_.tolist()))
        tx = np.array(cols, float)
        ty = np.array([wy_[wx_ == c].min() for c in cols], float)
        mfit, cfit = np.polyfit(tx, ty, 1)
        xm = tx.mean()
        ym = mfit * xm + cfit
        nrm = math.hypot(1, mfit)
        du = np.array([1, mfit]) / nrm
        dv = np.array([-mfit, 1]) / nrm
        uu = (wx_ - xm) * du[0] + (wy_ - ym) * du[1]
        vv = (wx_ - xm) * dv[0] + (wy_ - ym) * dv[1]
        ub = np.round(uu).astype(int)
        u0, u1 = ub.min(), ub.max()
        vbot = np.full(u1 - u0 + 1, np.nan)
        for q in range(u0, u1 + 1):
            sel = vv[ub == q]
            if len(sel):
                vbot[q - u0] = sel.max()
        ok_ = ~np.isnan(vbot)
        vbot = np.interp(np.arange(len(vbot)), np.nonzero(ok_)[0], vbot[ok_])
        vbot = np.convolve(np.pad(vbot, 2, mode="edge"), np.ones(5) / 5, mode="valid")
        # viền mắt (mực) quanh lòng trắng
        lum = rgb.mean(axis=2)
        Om = ndimage.binary_dilation(Wm, iterations=int(INK_W) + 3) & ~Wm & (lum < 120) & (a > 150)
        Om = ndimage.binary_closing(Om | Wm, iterations=1) & ~Wm
        eye_all = ndimage.binary_fill_holes(Wm | Om)
        H_, W_ = a.shape
        YY, XX = np.mgrid[0:H_, 0:W_]
        UU = (XX - xm) * du[0] + (YY - ym) * du[1]
        VV = (XX - xm) * dv[0] + (YY - ym) * dv[1]
        UI = np.clip(np.round(UU).astype(int) - u0, 0, len(vbot) - 1)

        def borrow(mask):
            """mảng màu thân (vân chì mượn chỗ thân trơn) phủ mask"""
            out_ = np.zeros_like(im)
            ys2, xs2 = np.nonzero(mask)
            sy2 = np.clip(ys2 + dy, 0, H_ - 1)
            sx2 = np.clip(xs2 + dx, 0, W_ - 1)
            out_[ys2, xs2, :3] = rgb[sy2, sx2]
            bad2 = ~plain[sy2, sx2]
            out_[ys2[bad2], xs2[bad2], :3] = med
            out_[ys2, xs2, 3] = 255
            return out_

        def stroke(arr, f_or_line, clip):
            """nét mí màu mực, dày INK_W, dọc đường v = f * vbot(u) (hoặc đường đáy viền khi f = 'day': chỉ đoạn đáy,
            bỏ hai đầu dốc lên góc mắt cho thành vạch cong thoải)"""
            SS = 4
            cv = Image.new("L", (W_ * SS, H_ * SS), 0)
            dr = ImageDraw.Draw(cv)
            pts = []
            vmax = vbot.max()
            for q in range(len(vbot)):
                if f_or_line == "day" and vbot[q] < 0.42 * vmax:
                    continue
                u_ = q + u0
                v_ = vbot[q] * f_or_line if f_or_line != "day" else vbot[q] + INK_W * 0.5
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
        for tag, f_ in (("1", 0.42), ("2", 0.78)):
            lidm = Wm & (VV <= f_ * vbot[UI] + INK_W * 0.5)
            lidm = ndimage.binary_dilation(lidm, iterations=1) & (Wm | Om)
            arr = borrow(lidm).astype(np.float32)
            arr = stroke(arr, f_, Wm | Om)
            frames[tag] = arr
        # khép hẳn: phủ cả mắt + viền (không lấn viền ngoài của thân), mép phủ trộn mềm, còn một vạch cong ở đáy mắt
        inner = ndimage.distance_transform_edt(a > 100) > 7.5
        dark_near = ndimage.binary_dilation(eye_all, iterations=4) & (lum < 150) & inner  # vụn viền mắt ở góc
        cov = (ndimage.binary_dilation(eye_all, iterations=2) | dark_near) & inner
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
        ys, xs = np.nonzero(ndimage.binary_dilation(Wm, iterations=1))
        wx, wy = xm + i["left"], 339 - (ym + i["top"])
        ang = float(np.degrees(np.arctan2(-mfit, 1)))
        # vòng đỉnh lưới quanh mắt (ngoài viền mắt ~9 px): trong vòng bám cứng xương mat để mí khớp mắt mọi dáng
        md = ndimage.binary_dilation(lab == k, iterations=9)
        yy, xx = np.nonzero(md)
        pts = np.stack([xx, yy], 1).astype(float)
        from scipy.spatial import ConvexHull
        hull = pts[ConvexHull(pts).vertices]
        per = np.concatenate([hull, hull[:1]])
        seglen = np.hypot(*(per[1:] - per[:-1]).T)
        cum = np.concatenate([[0], np.cumsum(seglen)])
        ring = []
        nring = 12
        for q in range(nring):
            d = cum[-1] * q / nring
            j = np.searchsorted(cum, d, side="right") - 1
            u = (d - cum[j]) / max(seglen[j], 1e-6)
            px, py = per[j] + (per[j + 1] - per[j]) * u
            ring.append([round(float(px + i["left"]), 1), round(float(339 - (py + i["top"])), 1)])
        info["mi"][name] = {"x": round(float(wx), 1), "y": round(float(wy), 1), "rot": round(ang, 1), "src": [dx, dy],
                            "plain": round(float(best[0]), 3), "ring": ring}
        print(name, info["mi"][name])


FX_PRE = {"giot": 0.4, "bot": 0.45, "toe": 0.8, "lap_lanh": 0.4, "hai_au_1": 0.55, "hai_au_2": 0.55}


def clouds(sky, info):
    """mây kem viền mực trên nền trời xanh: lấy vùng trong viền (không phải màu trời, lấp lỗ), mép mềm theo độ khác màu
    trời; lưu images/may_<k>.png ở cỡ cửa sổ (x 0,75). Trả ảnh trời đã vá chỗ mây 2 (mẩu thò vào mép trên cửa sổ) bằng vân
    trời mượn bên phải"""
    a = np.asarray(sky).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skym = (b > 190) & (r < 170) & (b - r > 60)
    skymed = np.median(a[skym], axis=0)
    out = a.copy()
    info["may"] = {}
    for k, (x0, y0, x1, y1) in enumerate([(525, 0, 860, 145), (0, 215, 250, 352)], 1):
        sub = ~skym[y0:y1, x0:x1]
        sub = ndimage.binary_opening(sub, iterations=1)
        lab, n = ndimage.label(sub)
        sz = ndimage.sum(sub, lab, range(1, n + 1))
        m = ndimage.binary_fill_holes(lab == (np.argmax(sz) + 1))
        ring = ndimage.binary_dilation(m, iterations=2) & ~m
        rgb = a[y0:y1, x0:x1, :3]
        d = np.sqrt(((rgb - skymed) ** 2).sum(axis=2))
        alpha = np.where(m, 255, np.where(ring, np.clip(d / 140 * 255, 0, 255), 0)).astype(np.uint8)
        im = Image.fromarray(np.dstack([rgb.astype(np.uint8), alpha]), "RGBA")
        bb = im.getbbox()
        im = im.crop(bb)
        w, h = round(im.width * K), round(im.height * K)
        im = im.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")
        im.save(os.path.join(IMG, f"may_{k}.png"), optimize=True)
        info["may"][f"may_{k}"] = {"w": w, "h": h, "src_bbox": [x0 + bb[0], y0 + bb[1], x0 + bb[2], y0 + bb[3]]}
        print(f"may_{k}", w, "x", h, "nguồn", info["may"][f"may_{k}"]["src_bbox"])
        if k == 2:
            # vá: mây 2 (cả viền + 3 px) lấp bằng vân trời dời sang phải 330 px, mép trộn mềm
            mm = np.zeros(skym.shape, bool)
            mm[y0:y1, x0:x1] = ndimage.binary_dilation(m, iterations=4)
            soft = np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))) / 255.0
            src = np.roll(a, -330, axis=1)
            for c in range(3):
                out[..., c] = (out[..., c] * (1 - soft) + src[..., c] * soft).astype(np.int32)
    return Image.fromarray(out.astype(np.uint8), "RGB")


def main():
    os.makedirs(IMG, exist_ok=True)
    concept = Image.open(os.path.join(TAI, "concept_dong_a.png")).convert("RGBA")
    sky = Image.open(os.path.join(TAI, "luot_bau_troi.png")).convert("RGB").resize((1536, 1024))
    lay = {}
    for k in ("song", "than", "van", "toe"):
        im = key_magenta(Image.open(os.path.join(TAI, f"luot_{k}.png")).convert("RGB").resize((1536, 1024)))
        dx, dy, e0, e1 = align(im, concept)
        print(k, "dời", (dx, dy), "sai số", e0, "->", e1)
        lay[k] = full(shift(im, dx, dy))
    info = {"window": list(SIZE), "scale": K, "win_y": list(WIN)}

    # trời: tách 2 đám mây thành mảnh riêng (mây trôi), xoá mẩu mây thò vào mép trên cửa sổ khỏi nền trời
    sky = clouds(sky, info)
    sky_w = window(sky).convert("RGBA")
    sky_w.save(os.path.join(IMG, "troi.png"), optimize=True)
    info["troi"] = {"left": 0, "top": 0, "w": SIZE[0], "h": SIZE[1]}

    # sóng: lấy cả phần trên cửa sổ (tới mép trên ảnh gốc) + lề 60 dưới để dâng / cuộn không lộ mép cắt (mép phải là mép
    # ảnh gốc: ghim)
    # bỏ dải nước đáy bên trái (x < 415, luôn nằm dưới cửa sổ / sau ván + quạt toé) cho ảnh gọn
    sg = np.asarray(rows(lay["song"], -OY, SIZE[1] + 60)).copy()
    sg[:, :415] = 0
    save_piece("song", Image.fromarray(sg, "RGBA"), info, oy=OY)

    # thân: khối lớn nhất = thân; 2 khối tròn trên đầu = bong bóng; khối nhỏ bên trái = giọt rời
    th = lay["than"]
    lab, cs = comps(np.asarray(th)[..., 3])
    cs.sort(key=lambda c: -c["n"])
    body = cs[0]
    rest = [c for c in cs[1:] if c["n"] > 30]
    bubbles = sorted([c for c in rest if c["cy"] < body["y0"] + 10], key=lambda c: c["cx"])
    blobs = [c for c in rest if c not in bubbles]
    print("thân", body, "bong bóng", [(round(c["cx"]), round(c["cy"]), c["n"]) for c in bubbles], "giọt rời",
          [(round(c["cx"]), round(c["cy"]), c["n"]) for c in blobs])
    save_piece("than", mask_img(th, lab == body["i"]), info, oy=OY)
    for j, c in enumerate(sorted(bubbles, key=lambda c: -c["n"])):
        save_piece(f"bong_{j + 1}", mask_img(th, lab == c["i"]), info, oy=OY)
    if blobs:
        m = np.zeros(lab.shape, bool)
        for c in blobs:
            m |= lab == c["i"]
        save_piece("giot_roi", mask_img(th, m), info, oy=OY)

    eye_lids(info)

    # ván: vẽ đủ (phần dưới nằm ngoài cửa sổ, để nhún lên không lộ mép cắt)
    save_piece("van", lay["van"], info, oy=OY)

    # quạt toé: khối liền lớn nhất, đủ cả phần dưới cửa sổ (bỏ giọt rời: giọt do hạt bắn)
    to = lay["toe"]
    lab, cs = comps(np.asarray(to)[..., 3])
    cs.sort(key=lambda c: -c["n"])
    print("toé khối", [(c["n"], c["x0"], c["x1"], c["y0"] - OY, c["y1"] - OY) for c in cs[:6]])
    save_piece("toe_quat", mask_img(to, lab == cs[0]["i"]), info, oy=OY)
    keep = [c for c in cs[1:] if c["n"] > 30]
    info["toe_giot"] = [{"cx": round(c["cx"], 1), "cy": round(c["cy"] - OY, 1), "n": c["n"]} for c in keep]

    # hạt fx (nền trong): thu sẵn về cỡ hiện lớn nhất (ảnh gốc 150-200 px, hiện chỉ 40-200 px cửa sổ) cho atlas gọn
    for f, k in FX_PRE.items():
        im = Image.open(os.path.join(FXDIR, f + ".png")).convert("RGBA")
        w0, h0 = im.size
        im = im.convert("RGBa").resize((max(1, round(w0 * k)), max(1, round(h0 * k))), Image.LANCZOS).convert("RGBA")
        im.save(os.path.join(IMG, f"fx_{f}.png"), optimize=True)
        info[f"fx_{f}"] = {"w": im.width, "h": im.height, "pre": im.width / w0, "w0": w0, "h0": h0}

    with open(os.path.join(HERE, "manh.json"), "w", encoding="utf-8") as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)

    # tờ so
    comp = sky_w.copy()
    for k in ("song", "toe", "van", "than"):
        comp.alpha_composite(lay[k].crop((0, OY, SIZE[0], OY + SIZE[1])))
    ref = window(concept).convert("RGB")
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 2 + 8), (0, 0, 0))
    sheet.paste(ref, (0, 0))
    sheet.paste(comp.convert("RGB"), (0, SIZE[1] + 8))
    sheet.save(os.path.join(HERE, "xem_chuan_bi.jpg"), quality=88)
    print("ghi", os.path.join(HERE, "manh.json"))


if __name__ == "__main__":
    main()
