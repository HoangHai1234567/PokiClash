# -*- coding: utf-8 -*-
"""Chuẩn bị mảnh cho rig AtomSpine banner động "Cầu Gai cưỡi bọ" (cuoi_bo). Chép ý từ ../../atom/chuan_bi.py (bản mẫu Tí Tách).

- tách nền hồng sen (cat_v4.key_magenta), căn từng lớp theo concept (cat_luot_song.align: dò dời ±64 px);
- dựng lại bố cục cho khung game (khung che ~12 % trên / dưới): tướng phóng HERO_S quanh chân, bọ chồm lên BO_ROT độ quanh chỗ
  ngồi (đầu bọ, mắt bọ, sừng lọt vào phần thấy được), cánh màng nâng lên, dây cương nắn lại nối nắm đấm với vòng buộc sừng;
- mặt trời, mây tách khỏi ảnh trời thành mảnh riêng (mây trôi, mặt trời đặt lại sau sừng), chỗ cũ vá bằng vân trời;
- miệng Cầu Gai tách 4 mảnh: lòng miệng (đỏ tía, phủ cả lỗ miệng), dải răng trên / dưới (nối dài phía khuất sau mép miệng để
  trượt vào khép miệng không lộ lỗ), thân có lỗ miệng (mép miệng thuộc thân);
- mí mắt bọ 3 khung lật (khép 42 %, 78 %, khép hẳn), mép mí có nét mực;
- hạt Mộc: cắt từ tờ lop_hat (lá thu, cánh hoa, bụi), thu sẵn về cỡ hiện lớn nhất;
- cắt cửa sổ y WIN (1536 x 452) thu x 0,75 -> 1152 x 339; ghi images/<tên>.png (cắt sát) + manh.json (trái / trên theo cửa
  sổ, cỡ, các điểm khớp); tờ so concept / ghép mảnh trong khung game: xem_chuan_bi.jpg.

    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/atom/chuan_bi.py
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
BAN = os.path.dirname(HERE)
V4 = os.path.dirname(BAN)
PROJ = os.path.normpath(os.path.join(V4, "..", "..", ".."))
TAI = os.path.join(BAN, "tai_ve")
IMG = os.path.join(HERE, "images")
sys.path.insert(0, V4)
from cat_v4 import key_magenta  # noqa: E402
from cat_luot_song import align, shift  # noqa: E402

CONCEPT = os.path.join(TAI, "concept_a4.png")
WIN = (231, 683)  # cửa sổ banner trong khung concept (1536 x 452, 3,4:1); lượt 3: tướng 1,05 + bọ chồm 15° để đầu, hàm, chân trước bọ lọt vào phần thấy được; vương miện vẫn sát dưới viền trên
K = 0.75
SIZE = (round(1536 * K), round((WIN[1] - WIN[0]) * K))  # 1152 x 339
OY = round(WIN[0] * K)
FULL = (SIZE[0], round(1024 * K))

# dựng lại bố cục (toạ độ concept 1536 x 1024)
HERO_S = 1.05          # tướng to hơn concept (người dùng: to ngang các banner khác)
FEET = (600, 592)      # chân tướng trên mai bọ: tâm phóng
BO_ROT = 15.0          # bọ chồm lên (độ, ngược kim đồng hồ): đầu, mắt, sừng vào phần thấy được
SEAT = (600, 585)      # chỗ ngồi: tâm xoay của bọ (tướng không bị nhấc theo)
BO_DY = -10            # lượt 2: cửa sổ dời lên 16 px cho vương miện; bọ nâng lên 14 px (tướng giữ chỗ, chân lún sâu hơn vào
                       # mai) để mặt, hàm bọ không khuất sau viền dưới
HEAD_ROT = -11.0       # lượt 3: đầu bọ cúi lại 11° quanh cổ (bọ chồm 15° làm đỉnh sừng chạm viền trên)
CANH_ROT = -52.0       # cánh màng nâng lên quanh gốc cánh (âm = xuôi kim đồng hồ: ngọn cánh trỏ trái nâng lên), trước khi xoay bọ
CANH_GOC = (392, 640)
CO_DY = -90            # đồi cỏ nâng lên cho thấy mặt đất sau bọ
SUN_TO = (1205, 372)   # mặt trời đặt lại (tâm), sau đỉnh sừng
INK = (64, 30, 14)


def kq(name):
    """ảnh lớp mới nhất (lop_<tên>.png, lop_<tên>_2.png ...)"""
    stem = f"lop_{name}"
    c = [f for f in os.listdir(TAI) if f == stem + ".png" or (f.startswith(stem + "_") and f[len(stem) + 1:-4].isdigit())]
    c.sort(key=lambda f: os.path.getmtime(os.path.join(TAI, f)))
    return os.path.join(TAI, c[-1])


# ---------------------------------------------------------------- biến hình (ảnh RGBA 1536 x 1024, alpha nhân sẵn khi lấy mẫu)
def warp(img, inv):
    """inv = (a, b, c, d, e, f): điểm ra (x, y) lấy mẫu ở (a x + b y + c, d x + e y + f)"""
    p = img.convert("RGBa").transform(img.size, Image.AFFINE, inv, resample=Image.BICUBIC)
    return p.convert("RGBA")


def inv_scale(s, P):
    return (1 / s, 0, P[0] - P[0] / s, 0, 1 / s, P[1] - P[1] / s)


def fwd_scale(s, P, q):
    return (P[0] + s * (q[0] - P[0]), P[1] + s * (q[1] - P[1]))


def inv_rot(deg, C):
    """xoay ngược kim đồng hồ (nhìn trên màn, y xuống) deg độ quanh C"""
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    # in = C + R^T (out - C), R = [[c, s], [-s, c]]
    return (c, -s, C[0] - c * C[0] + s * C[1], s, c, C[1] - s * C[0] - c * C[1])


def fwd_rot(deg, C, q):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    dx, dy = q[0] - C[0], q[1] - C[1]
    return (C[0] + c * dx + s * dy, C[1] - s * dx + c * dy)


def inv_sim(p0, p1, q0, q1):
    """biến đổi đồng dạng đưa p0 -> q0, p1 -> q1 (trả hệ số lấy mẫu ngược)"""
    zp = complex(p1[0] - p0[0], p1[1] - p0[1])
    zq = complex(q1[0] - q0[0], q1[1] - q0[1])
    u = zp / zq  # in = p0 + u (out - q0)
    a, b = u.real, u.imag
    return (a, -b, p0[0] - a * q0[0] + b * q0[1], b, a, p0[1] - b * q0[0] - a * q0[1])


def head_pt(q):
    return fwd_rot(HEAD_ROT, P_NECK, q)


def hero_pt(q):
    return fwd_scale(HERO_S, FEET, q)


def bo_pt(q):
    x, y = fwd_rot(BO_ROT, SEAT, q)
    return (x, y + BO_DY)


# ---------------------------------------------------------------- tiện
def full(img):
    """ảnh 1536 x 1024 -> 1152 x 768 (x 0,75); cửa sổ là hàng OY .. OY + 339"""
    return img.convert("RGBa").resize(FULL, Image.LANCZOS).convert("RGBA")


def window(img):
    c = img.crop((0, WIN[0], img.width, WIN[1]))
    if c.mode == "RGBA":
        return c.convert("RGBa").resize(SIZE, Image.LANCZOS).convert("RGBA")
    return c.resize(SIZE, Image.LANCZOS)


def to_rig(q):
    """toạ độ concept -> toạ độ rig (gốc dưới trái cửa sổ, y lên)"""
    return (round(q[0] * K, 1), round(SIZE[1] - (q[1] - WIN[0]) * K, 1))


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


def save_piece(name, img, info, pad=2, oy=OY):
    """img: ảnh toàn cảnh đã thu (1152 x 768); toạ độ ghi theo cửa sổ (top âm = trên mép cửa sổ)"""
    bb = img.getbbox()
    if not bb:
        print("rỗng", name)
        return
    l, t, r, b = bb
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(img.width, r + pad), min(img.height, b + pad)
    img.crop((l, t, r, b)).save(os.path.join(IMG, name + ".png"), optimize=True)
    info[name] = {"left": l, "top": t - oy, "w": r - l, "h": b - t}
    print(f"{name:14s} at={l},{t - oy} {r - l}x{b - t}")


def load_layer(name, concept, ref=None, do_align=True):
    im = key_magenta(Image.open(kq(name)).convert("RGB").resize((1536, 1024)))
    if not do_align:
        print(f"{name:12s} {os.path.basename(kq(name))} giữ nguyên chỗ (toạ độ ghi trong prompt)")
        return im
    dx, dy, e0, e1 = align(im, ref if ref is not None else concept)
    print(f"{name:12s} {os.path.basename(kq(name))} dời {dx:+d},{dy:+d} sai số {e0} -> {e1}")
    return shift(im, dx, dy)


# ---------------------------------------------------------------- trời, mặt trời, mây
SUN_BOX = (1205, 372, 1405, 572)     # hộp quanh mặt trời trên ảnh trời (tâm 1304, 471; r 84)
CLOUD_BOX = (1150, 60, 1530, 245)


def sky_pieces(sky, info):
    """trời cam (đục) bỏ mặt trời + mây (vá vân trời), mặt trời / mây thành mảnh riêng (cỡ x K)"""
    a = np.asarray(sky.convert("RGB")).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skym = (r > 215) & (g > 60) & (g < 150) & (b < 70)
    skymed = np.median(a[skym], axis=0)
    out = a.copy()
    pieces = {}
    for name, (x0, y0, x1, y1) in (("mat_troi", SUN_BOX), ("may", CLOUD_BOX)):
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
        pieces[name] = (im, (x0 + bb[0], y0 + bb[1]))
        # vá: lấp bằng vân trời dời sang trái 420 px, mép trộn mềm
        mm = np.zeros(skym.shape, bool)
        mm[y0:y1, x0:x1] = ndimage.binary_dilation(m, iterations=5)
        soft = np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))) / 255.0
        src = np.roll(a, 420, axis=1)
        for c in range(3):
            out[..., c] = (out[..., c] * (1 - soft) + src[..., c] * soft).astype(np.int32)
    plate = Image.fromarray(out.astype(np.uint8), "RGB")
    for name, (im, (l, t)) in pieces.items():
        w, h = round(im.width * K), round(im.height * K)
        small = im.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")
        small.save(os.path.join(IMG, name + ".png"), optimize=True)
        info[name] = {"w": w, "h": h}
    # mặt trời: tâm mới (rig)
    info["mat_troi"]["at"] = to_rig(SUN_TO)
    info["may"]["src"] = [pieces["may"][1][0], pieces["may"][1][1]]
    return plate, pieces


# ---------------------------------------------------------------- hạt: tờ lop_hat 4 x 3 ô
HAT_NAMES = [["la_cam", "la_do", "la_vang", "la_nghieng"], ["canh_1", "canh_2", "canh_3", "canh_4"],
             ["bui_1", "bui_2", "bui_3", "bui_4"]]
HAT_PRE = {"la": 0.42, "canh": 0.34, "bui": 0.6}  # thu sẵn về cỡ hiện lớn nhất (x ảnh gốc 1536)


def hat_pieces(info):
    im = key_magenta(Image.open(kq("hat")).convert("RGB").resize((1536, 1024)))
    info["hat"] = {}
    for r_, row in enumerate(HAT_NAMES):
        for c_, name in enumerate(row):
            cell = im.crop((c_ * 384, round(r_ * 1024 / 3), (c_ + 1) * 384, round((r_ + 1) * 1024 / 3)))
            bb = cell.getbbox()
            cell = cell.crop(bb)
            pre = HAT_PRE[name.split("_")[0]]
            w, h = max(1, round(cell.width * pre)), max(1, round(cell.height * pre))
            cell = cell.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")
            cell.save(os.path.join(IMG, f"fx_{name}.png"), optimize=True)
            info["hat"][name] = {"w": w, "h": h, "pre": pre}


# ---------------------------------------------------------------- miệng Cầu Gai: lòng, răng trên, răng dưới, thân có lỗ
EXT = 46  # răng nối dài phía khuất sau mép miệng (px concept): trượt vào tới ngần này không lộ lỗ


def borrow_tex(rgb, src_mask, dst_mask):
    """tô dst_mask bằng vân của điểm src_mask gần nhất (giữ vân chì)"""
    idx = ndimage.distance_transform_edt(~src_mask, return_distances=False, return_indices=True)
    out = rgb.copy()
    out[dst_mask] = rgb[idx[0][dst_mask], idx[1][dst_mask]]
    return out


def tile_tex(rgb, src_mask, dst_mask):
    """tô dst_mask bằng một mảng vân lấy từ chỗ src_mask liền nhất (hình chữ nhật lớn nhất trong src co 3 px), lát gương: vân chì
    giữ được, không thành sọc như chép điểm gần nhất"""
    core = ndimage.binary_erosion(src_mask, iterations=3)
    best = None
    for h in (16, 13, 10, 8, 6):
        ys = np.nonzero(core.any(axis=1))[0]
        for y in range(ys.min(), ys.max() - h + 2):
            run = core[y:y + h].all(axis=0)
            if not run.any():
                continue
            # đoạn liền dài nhất
            d = np.diff(np.concatenate([[0], run.astype(int), [0]]))
            st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
            k = np.argmax(en - st)
            area = (en[k] - st[k]) * h
            if best is None or area > best[0]:
                best = (area, y, st[k], h, en[k] - st[k])
        if best and best[4] >= 24:
            break
    _, y0, x0, h, w = best
    patch = rgb[y0:y0 + h, x0:x0 + w]
    big = np.concatenate([patch, patch[::-1]], axis=0)
    big = np.concatenate([big, big[:, ::-1]], axis=1)
    H_, W_ = dst_mask.shape
    yy, xx = np.nonzero(dst_mask)
    out = rgb.copy()
    out[yy, xx] = big[yy % big.shape[0], xx % big.shape[1]]
    return out


def mouth_split(body):
    """body: thân tướng RGBA 1536 x 1024 (đã biến hình). Trả dict ảnh RGBA cùng cỡ + số đo miệng"""
    a = np.asarray(body).astype(np.int32)
    rgb, al = a[..., :3], a[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    solid = al > 200
    crim = solid & (r > 110) & (g < 80) & (b > 35) & (r - g > 80) & (r - b > 30)
    lab, n = ndimage.label(crim)
    sz = ndimage.sum(crim, lab, range(1, n + 1))
    crim = lab == (np.argmax(sz) + 1)
    crim = ndimage.binary_fill_holes(crim)
    cream = solid & (r > 205) & (g > 175) & (b < 200) & (r - b > 40)
    near = ndimage.binary_dilation(crim, iterations=60)
    lab, n = ndimage.label(cream & near)
    teeth = np.zeros_like(crim)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() > 400 and (ndimage.binary_dilation(m, iterations=10) & crim).any():
            teeth |= m
    hole = ndimage.binary_fill_holes(ndimage.binary_closing(crim | teeth, iterations=5))
    hole = ndimage.binary_opening(hole, iterations=2)
    H, W = hole.shape
    ys, xs = np.nonzero(hole)
    cy_mid = (ys.min() + ys.max()) / 2
    # mỗi cột: phần trên điểm đỏ đầu tiên = răng trên, dưới điểm đỏ cuối = răng dưới
    up = np.zeros_like(hole)
    lo = np.zeros_like(hole)
    YY = np.arange(H)[:, None]
    rows = np.arange(H)
    for x in range(xs.min(), xs.max() + 1):
        col = hole[:, x]
        if not col.any():
            continue
        cc = np.nonzero(crim[:, x])[0]
        if len(cc):
            t, bt = cc.min(), cc.max()
        else:
            t = bt = cy_mid
        up[:, x] = col & (rows < t)
        lo[:, x] = col & (rows > bt)
    # nối dài phía khuất: vùng lỗ nở EXT px, phía trên (răng trên) / dưới (răng dưới), trong bề ngang lỗ
    big = ndimage.binary_dilation(hole, iterations=EXT)
    xr = np.zeros_like(hole)
    xr[:, xs.min():xs.max() + 1] = True
    ext_up = big & ~hole & xr & (YY < cy_mid)
    ext_lo = big & ~hole & xr & (YY > cy_mid)
    res = {}
    rim_in = hole & ~ndimage.binary_erosion(hole, iterations=3)  # 3 px sát mép lỗ: nhuốm mực viền, thay bằng vân sạch
    for name, m, ext in (("rang_tren", up, ext_up), ("rang_duoi", lo, ext_lo)):
        ext = ext | (m & rim_in & ~ndimage.binary_dilation(crim, iterations=6))
        m = m & ~ext
        rr = tile_tex(rgb, m & cream, ext)
        o = np.zeros((H, W, 4), np.uint8)
        o[..., :3] = np.where((m | ext)[..., None], rr, 0)
        o[..., 3] = np.where(m, al, np.where(ext, 255, 0))
        res[name] = Image.fromarray(o, "RGBA")
    # lòng miệng: đỏ tía phủ cả lỗ (nở 4 px vào dưới mép)
    inner = ndimage.binary_dilation(hole, iterations=4)
    rr = tile_tex(rgb, crim, inner & ~crim)
    o = np.zeros((H, W, 4), np.uint8)
    o[..., :3] = np.where(inner[..., None], rr, 0)
    o[..., 3] = np.where(inner, 255, 0)
    res["long_mieng"] = Image.fromarray(o, "RGBA")
    # thân có lỗ: bỏ phần trong lỗ (co 1 px cho mép nét giữ khử răng cưa)
    cut = ndimage.binary_erosion(hole, iterations=1)
    o = a.copy().astype(np.uint8)
    o[..., 3] = np.where(cut, 0, o[..., 3])
    res["than"] = Image.fromarray(o, "RGBA")
    c_ys, c_xs = np.nonzero(crim)
    cx = int(c_xs.mean())
    gaps = [np.ptp(np.nonzero(crim[:, x])[0]) for x in range(cx - 20, cx + 20) if crim[:, x].any()]
    meas = {"hole": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
            "crim_c": [float(c_xs.mean()), float(c_ys.mean())], "gap": float(np.median(gaps)), "mask": hole}
    return res, meas


# ---------------------------------------------------------------- ngực bọ (dưới đầu): nối gốc chân trước xa vào thân
NGUC = ((868, 715), (82, 38))  # tâm (toạ độ concept gốc, trước khi xoay bọ), bán trục (px rig): từ ngực thân bọ tới gốc chân xa dưới hàm


def chest_piece(bo_full, info):
    """mảng ngực tím (vân mượn từ thân bọ, viền mực) nằm dưới đầu bọ, sau hai chân trước: đầu hất lên thì lộ ra ngực, gốc chân xa
    vẫn dính thân (không mọc từ dưới hàm, không lơ lửng)"""
    a = np.asarray(bo_full).astype(np.int32)
    H_, W_ = a.shape[:2]
    rgb = a[..., :3]
    lum = rgb.mean(axis=2)
    violet = (a[..., 3] > 250) & (lum > 70) & (rgb[..., 2] > rgb[..., 1] + 40)
    (cx, py_c), (rx, ry) = NGUC[0], NGUC[1]
    cx, py_c = bo_pt((cx, py_c))
    cx, py_c = cx * K, py_c * K  # ảnh toàn cảnh đã thu x K
    yy, xx = np.mgrid[0:H_, 0:W_]
    m = ((xx - cx) / rx) ** 2 + ((yy - py_c) / ry) ** 2 <= 1
    tex = tile_tex(rgb, ndimage.binary_erosion(violet, iterations=3), m)
    ring = m & ~ndimage.binary_erosion(m, iterations=4)
    ink = np.median(rgb[(a[..., 3] > 250) & (lum < 70)], axis=0)
    o = np.zeros((H_, W_, 4), np.uint8)
    o[..., :3] = np.where(m[..., None], tex, 0)
    o[ring, :3] = ink
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
    o[..., 3] = np.where(m, np.maximum(soft, 200), 0)
    save_piece("nguc", Image.fromarray(o, "RGBA"), info)


# ---------------------------------------------------------------- miệng ngậm: lật 2–3 khung lúc khép hẳn
def closed_mouth(tt_open, hole, concept, info):
    """lop_tuong_ngam (thân tướng, miệng cắn khít) -> căn theo lớp thân miệng há, biến hình như tướng, lấy phần trong lỗ miệng
    (nở 3 px vào dưới mép miệng của thân)"""
    if not any(f.startswith("lop_tuong_ngam") for f in os.listdir(TAI)):
        print("chưa có lop_tuong_ngam")
        return False
    im = key_magenta(Image.open(kq("tuong_ngam")).convert("RGB").resize((1536, 1024)))
    ref = key_magenta(Image.open(kq("tuong_than")).convert("RGB").resize((1536, 1024)))
    dx, dy, e0, e1 = align(im, ref.convert("RGBA"))
    print(f"tuong_ngam   {os.path.basename(kq('tuong_ngam'))} dời {dx:+d},{dy:+d} sai số {e0} -> {e1}")
    im = warp(shift(im, dx, dy), inv_scale(HERO_S, FEET))
    keep = ndimage.binary_dilation(hole, iterations=3)
    soft = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))) / 255.0
    a = np.asarray(im).copy()
    a[..., 3] = (a[..., 3] * soft).astype(np.uint8)
    save_piece("mieng_ngam", full(Image.fromarray(a, "RGBA")), info)
    return True


# ---------------------------------------------------------------- mí mắt bọ: 3 khung lật
def eye_lids(head_full, info):
    """head_full: đầu bọ RGBA cỡ rig toàn cảnh (1152 x 768, đã xoay). Mắt = vùng sáng (lòng trắng kem) lớn nhất. Mí = mảng màu
    đầu (vân mượn chỗ đầu trơn) phủ từ mép trên mắt xuống, mép dưới có nét mực; khép hẳn: phủ cả mắt, còn vạch cong ở đáy mắt"""
    im = np.asarray(head_full).astype(np.int32)
    a = im[..., 3]
    rgb = im[..., :3]
    mn = rgb.min(axis=2)
    white = (a > 200) & (mn > 150) & (rgb[..., 0] > 200)
    lab, n = ndimage.label(white)
    sz = ndimage.sum(white, lab, range(1, n + 1))
    k = np.argmax(sz) + 1
    eye = ndimage.binary_fill_holes(ndimage.binary_closing(lab == k, iterations=4))
    lum = rgb.mean(axis=2)
    ring = ndimage.binary_dilation(eye, iterations=7) & ~eye & (lum < 110) & (a > 150)
    eye_all = ndimage.binary_fill_holes(eye | ring)
    ys, xs = np.nonzero(eye)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    head_ok = (a == 255) & (lum > 70) & (lum < 200) & ~ndimage.binary_dilation(eye_all, iterations=3)
    med = np.median(rgb[head_ok], axis=0)
    plain = head_ok & (np.abs(rgb - med).sum(axis=2) < 60)
    H_, W_ = a.shape
    bot = np.full(W_, -1.0)
    top = np.full(W_, -1.0)
    for x in range(x0, x1 + 1):
        c = np.nonzero(eye[:, x])[0]
        if len(c):
            bot[x], top[x] = c.max(), c.min()
    widths = [np.nonzero(ring[:, x])[0].size for x in range(x0 + 3, x1 - 3) if ring[:, x].any()]
    ink_w = max(3.0, float(np.median(widths)) / 2) if widths else 4.0
    INKC = np.median(rgb[ring], axis=0) if ring.any() else np.array(INK)
    best = None
    em = ndimage.binary_dilation(eye_all, iterations=2)
    eys, exs = np.nonzero(em)
    for dx in range(-120, 121, 4):
        for dy in range(-80, 81, 4):
            y2, x2 = eys + dy, exs + dx
            ok = (y2 >= 0) & (y2 < H_) & (x2 >= 0) & (x2 < W_)
            if ok.mean() < 1:
                continue
            sc = plain[y2, x2].mean()
            if best is None or sc > best[0]:
                best = (sc, dx, dy)
    _, ddx, ddy = best

    def borrow(mask):
        o = np.zeros_like(im)
        yy, xx = np.nonzero(mask)
        sy, sx = np.clip(yy + ddy, 0, H_ - 1), np.clip(xx + ddx, 0, W_ - 1)
        o[yy, xx, :3] = rgb[sy, sx]
        bad = ~plain[sy, sx]
        o[yy[bad], xx[bad], :3] = med
        o[yy, xx, 3] = 255
        return o

    def stroke(arr, frac, clip, day=False):
        SS = 4
        cv = Image.new("L", (W_ * SS, H_ * SS), 0)
        dr = ImageDraw.Draw(cv)
        pts = []
        for x in range(x0, x1 + 1):
            if bot[x] < 0:
                continue
            if day:
                if bot[x] - top[x] < 0.45 * (y1 - y0):
                    continue
                yv = bot[x] + ink_w * 0.3
            else:
                yv = top[x] + (bot[x] - top[x]) * frac
            pts.append(((x + 0.5) * SS, (yv + 0.5) * SS))
        dr.line(pts, fill=255, width=int(round(ink_w * SS)), joint="curve")
        for p in (pts[0], pts[-1]):
            rr_ = ink_w * SS / 2
            dr.ellipse([p[0] - rr_, p[1] - rr_, p[0] + rr_, p[1] + rr_], fill=255)
        m_ = np.asarray(cv.resize((W_, H_), Image.LANCZOS)).astype(np.float32) / 255.0
        m_ = m_ * ndimage.binary_dilation(clip, iterations=1)
        for c in range(3):
            arr[..., c] = arr[..., c] * (1 - m_) + INKC[c] * m_
        arr[..., 3] = np.maximum(arr[..., 3], (m_ * 255).astype(arr.dtype))
        return arr

    frames = {}
    for tag, f_ in (("1", 0.42), ("2", 0.78)):
        lim = np.zeros_like(eye)
        for x in range(x0, x1 + 1):
            if bot[x] < 0:
                continue
            lim[:, x] = eye[:, x] & (np.arange(H_) <= top[x] + (bot[x] - top[x]) * f_ + ink_w * 0.5)
        lim = ndimage.binary_dilation(lim, iterations=1) & eye_all
        arr = borrow(lim).astype(np.float32)
        frames[tag] = stroke(arr, f_, eye_all)
    cov = ndimage.binary_dilation(eye_all, iterations=2) & (a > 200)
    arr = borrow(ndimage.binary_dilation(cov, iterations=1) & (a > 200)).astype(np.float32)
    soft = np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
    arr[..., 3] = np.maximum(soft, cov * 255.0) * ndimage.binary_dilation(cov, iterations=1)
    frames["3"] = stroke(arr, 1, cov, day=True)
    for tag, arr in frames.items():
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
        save_piece(f"mi_bo_{tag}", out, info)
    info["mat_bo"] = {"x": round(float((x0 + x1) / 2), 1), "y": round(float(SIZE[1] - ((y0 + y1) / 2 - OY)), 1),
                      "ink_w": round(ink_w, 1)}
    print("mắt bọ", info["mat_bo"])


# ---------------------------------------------------------------- điểm khớp (toạ độ concept, trước biến hình)
P_ARM_L = ((503, 478), (405, 432))   # tay giơ (trái màn): vai, nắm đấm
P_ARM_R = ((713, 507), (776, 514))   # tay nắm cương: vai, nắm đấm
P_LASSO = ((405, 432), (300, 366))   # thòng lọng: chỗ nắm, tâm vòng
P_REIN = ((770, 512), (1010, 517))   # dây cương: chỗ nắm, tâm vòng buộc (trên ảnh lớp dây)
P_RING_ON = (1046, 503)              # chỗ vòng buộc ôm sừng trên ảnh lớp đầu bọ (trục sừng ở hàng đó)
P_NECK = (790, 655)                  # khớp đầu bọ
P_HORN = (1062, 392)                 # đỉnh sừng
P_BODY = (560, 690)                  # tâm thân bọ (tâm chồm nhún)
P_CROWN = (572, 380)                 # gốc vương miện cánh hoa


def split_two(img, cut=None):
    """tách ảnh RGBA thành các khối liền lớn (sắp theo x tâm); cut(x, y) -> True = sang khối phải (khi hai khối dính nhau)"""
    a = np.asarray(img)[..., 3]
    lab, cs = comps(a)
    cs = [c for c in cs if c["n"] > 300]
    if len(cs) >= 2:
        cs.sort(key=lambda c: c["cx"])
        return [mask_img(img, lab == c["i"]) for c in cs], cs
    m = a > 40
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    right = cut(xx, yy) & m
    return [mask_img(img, m & ~right, grow=1), mask_img(img, right, grow=1)], None


def far_end(img, toward):
    """điểm có hình xa nhất theo hướng toward (vector) -> (x, y)"""
    a = np.asarray(img)[..., 3] > 100
    ys, xs = np.nonzero(a)
    d = xs * toward[0] + ys * toward[1]
    k = np.argmax(d)
    return float(xs[k]), float(ys[k])


def rows_keep(img, y0, y1):
    """giữ hàng y0..y1 (toạ độ concept) của ảnh 1536 x 1024"""
    a = np.asarray(img).copy()
    a[:max(0, y0)] = 0
    a[max(0, y1):] = 0
    return Image.fromarray(a, "RGBA")


def main():
    os.makedirs(IMG, exist_ok=True)
    for f in os.listdir(IMG):
        os.remove(os.path.join(IMG, f))
    concept = Image.open(CONCEPT).convert("RGBA")
    info = {"window": list(SIZE), "scale": K, "win_y": list(WIN), "pts": {}}
    pts = info["pts"]

    # ---- trời, mặt trời, mây
    sky = Image.open(kq("troi")).convert("RGB").resize((1536, 1024))
    plate, _ = sky_pieces(sky, info)
    window(plate).convert("RGBA").save(os.path.join(IMG, "troi.png"), optimize=True)
    info["troi"] = {"left": 0, "top": 0, "w": SIZE[0], "h": SIZE[1]}

    # ---- cỏ: nâng lên CO_DY, giữ tới 60 px dưới cửa sổ
    co = shift(load_layer("co", concept), 0, CO_DY)
    co = rows_keep(co, 0, WIN[1] + 80)
    save_piece("co", full(co), info)

    # ---- bọ: xoay chồm lên quanh chỗ ngồi
    R = inv_rot(BO_ROT, SEAT)

    def bo_tf(img):
        return shift(warp(img, R), 0, BO_DY)

    bo_than = bo_tf(load_layer("bo_than", concept))
    bo_dau = bo_tf(warp(load_layer("bo_dau", concept), inv_rot(HEAD_ROT, P_NECK)))
    canh = bo_tf(warp(load_layer("bo_canh", concept), inv_rot(CANH_ROT, CANH_GOC)))
    legs_src = "bo_chan2" if any(f.startswith("lop_bo_chan2") for f in os.listdir(TAI)) else "bo_chan"
    chan = bo_tf(load_layer(legs_src, concept, do_align=legs_src == "bo_chan"))
    save_piece("bo_than", full(bo_than), info)
    save_piece("bo_dau", full(bo_dau), info)
    # hai cánh màng chồng nhau (cánh dưới vẽ đè cánh trên): giữ chung một mảnh, rung chung một xương
    save_piece("canh", full(canh), info)
    pts["canh"] = [to_rig(bo_pt(CANH_GOC)), to_rig(far_end(canh, (-1, -0.3)))]

    def leg_cut(xx, yy):
        # lượt 1: chân xa mọc sau móng chân gần: bên phải đường (972,716)-(1004,765) và y < 765, hoặc x > 1010
        A, B = bo_pt((972, 716)), bo_pt((1004, 765))
        side = (B[0] - A[0]) * (yy - A[1]) - (B[1] - A[1]) * (xx - A[0])
        return ((side < 0) & (yy < bo_pt((1004, 765))[1])) | (xx > bo_pt((1010, 740))[0])

    legs, _ = split_two(chan, leg_cut)
    for k, (nm, im) in enumerate(zip(("chan_gan", "chan_xa"), legs[:2])):
        save_piece(nm, full(im), info)
        hip = far_end(im, (-1, -0.15))
        claw = far_end(im, (1, 0.6))
        pts[nm] = [to_rig(hip), to_rig(claw)]
    pts["bo_than"] = to_rig(bo_pt(P_BODY))
    pts["seat"] = to_rig(SEAT)
    pts["neck"] = to_rig(bo_pt(P_NECK))
    pts["horn"] = to_rig(bo_pt(head_pt(P_HORN)))
    pts["ring"] = to_rig(bo_pt(head_pt(P_RING_ON)))
    eye_lids(full(bo_dau), info)
    chest_piece(full(bo_than), info)

    # ---- tướng: phóng HERO_S quanh chân
    S_ = inv_scale(HERO_S, FEET)
    tt = warp(load_layer("tuong_than", concept), S_)
    parts, meas = mouth_split(tt)
    info["co_ngam"] = closed_mouth(tt, meas.pop("mask"), concept, info)
    for nm in ("long_mieng", "rang_tren", "rang_duoi"):
        save_piece(nm, full(parts[nm]), info)
    save_piece("tuong_than", full(parts["than"]), info)
    pts["mieng"] = to_rig(meas["crim_c"])
    info["mieng"] = {"gap": round(meas["gap"] * K, 1), "ext": round(EXT * K, 1)}
    hoa = warp(load_layer("tuong_hoa", concept), S_)
    save_piece("hoa", full(hoa), info)
    hb = np.nonzero(np.asarray(hoa)[..., 3] > 100)
    pts["hoa"] = [to_rig(hero_pt(P_CROWN)), to_rig((float(hb[1].min()), float(hb[0][hb[1].argmin()]))),
                  to_rig((float(hb[1][hb[0].argmin()]), float(hb[0].min()))), to_rig((float(hb[1].max()), float(hb[0][hb[1].argmax()])))]
    tay = warp(load_layer("tuong_tay", concept), S_)
    arms, _ = split_two(tay)
    for nm, im, (sh, fi) in zip(("tay_trai", "tay_phai"), arms[:2], (P_ARM_L, P_ARM_R)):
        save_piece(nm, full(im), info)
        pts[nm] = [to_rig(hero_pt(sh)), to_rig(hero_pt(fi))]
    pts["feet"] = to_rig(FEET)
    pts["dinh"] = to_rig(hero_pt((600, 380)))
    pts["than_top"] = to_rig(hero_pt((600, 365)))

    # ---- dây: thòng lọng theo tướng; dây cương nắn lại nối nắm đấm (tướng) với vòng sừng (bọ)
    day = load_layer("day", concept)
    vines, _ = split_two(day)
    lasso = warp(vines[0], S_)
    save_piece("thong_long", full(lasso), info)
    pts["thong_long"] = [to_rig(hero_pt(P_LASSO[0])), to_rig(hero_pt(P_LASSO[1]))]
    q0, q1 = hero_pt(P_REIN[0]), bo_pt(head_pt(P_RING_ON))
    rein = warp(vines[1], inv_sim(P_REIN[0], P_REIN[1], q0, q1))
    save_piece("cuong", full(rein), info)
    pts["cuong"] = [to_rig(q0), to_rig(q1)]

    # ---- hạt
    hat_pieces(info)

    with open(os.path.join(HERE, "manh.json"), "w", encoding="utf-8") as fp:
        json.dump(info, fp, ensure_ascii=False, indent=1)
    print("ghi manh.json")

    # ---- tờ so: concept (cửa sổ cũ y 286..738) / ghép mảnh (cửa sổ mới) / ghép mảnh trong khung game
    order = ["co", "canh", "bo_than", "nguc", "chan_xa", "chan_gan", "bo_dau", "cuong", "thong_long", "hoa", "long_mieng",
             "rang_tren", "rang_duoi", "tuong_than", "tay_trai", "tay_phai"]
    comp = Image.open(os.path.join(IMG, "troi.png")).convert("RGBA")
    sun = Image.open(os.path.join(IMG, "mat_troi.png")).convert("RGBA")
    sx, sy = info["mat_troi"]["at"]
    comp.alpha_composite(sun, (round(sx - sun.width / 2), round(SIZE[1] - sy - sun.height / 2)))
    cl = Image.open(os.path.join(IMG, "may.png")).convert("RGBA")
    comp.alpha_composite(cl, (640, 4))
    for nm in order:
        i = info[nm]
        im = Image.open(os.path.join(IMG, nm + ".png")).convert("RGBA")
        lay = Image.new("RGBA", SIZE, (0, 0, 0, 0))
        lay.alpha_composite(im, (max(0, i["left"]), max(0, i["top"])), (max(0, -i["left"]), max(0, -i["top"])))
        comp.alpha_composite(lay)
    ref = concept.crop((0, 286, 1536, 738)).resize(SIZE, Image.LANCZOS).convert("RGB")
    khung = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4", "khung_xien.png")
    mat = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4", "mat_xien.png")
    framed = Image.new("RGBA", SIZE, (30, 30, 30, 255))
    framed.paste(comp, (0, 0), Image.open(mat).convert("RGBA").resize(SIZE).getchannel("A"))
    framed.alpha_composite(Image.open(khung).convert("RGBA").resize(SIZE))
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 3 + 16), (0, 0, 0))
    sheet.paste(ref, (0, 0))
    sheet.paste(comp.convert("RGB"), (0, SIZE[1] + 8))
    sheet.paste(framed.convert("RGB"), (0, SIZE[1] * 2 + 16))
    sheet.save(os.path.join(HERE, "xem_chuan_bi.jpg"), quality=88)
    print("tờ so: xem_chuan_bi.jpg (concept / ghép mảnh / trong khung game)")


if __name__ == "__main__":
    main()
