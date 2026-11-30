# -*- coding: utf-8 -*-
"""Đảo Đấu Trường: nước, phần động, đèn đêm cho màn đảo (người dùng 2026-11-30: "phần đảo đấu trường chưa có shader nước và nhìn
hơi tĩnh, nhớ làm cả ngày/đêm như các đảo khác").

    py -3 -I ArtGen/Arena/dao_dong/lam_dong.py [--xem] [--gif]

Đọc ảnh đảo một lớp Assets/03 Art/Arena/arena_dao.png (2048 x 1365, nước trong suốt; xu_ly.py dao()), không sửa ảnh đó. Ra:
- Baked/Shore/arena_bo.png: mặt nạ sóng gần bờ như sảnh / Casino (make_shore.build; khung ảnh đảo nới PAD mỗi bên);
- Baked/Arena/arena_lac.png (1024 x 512, ảnh dữ liệu tuyến tính, không nén): mặt nạ lắc cho shader PokiClash/UIIslandSway trên ảnh đảo:
  R = cờ bay (sóng chạy từ cột ra đuôi, lệch dọc), G = cây dừa (lắc ngang chậm + lá rung), B = vật treo / lò xo (băng rôn tường, đuôi
  nơ bục, dải cờ, biển quầy, người rơm: lắc ngang quanh điểm treo / chân), A = pha (cờ: hạt + vị trí dọc cờ; vật khác: hạt). Trọng số
  đã gồm dốc từ điểm ghim (cột cờ, gốc dừa, móc treo) và dải mờ quanh vật (vật kéo theo nền sát nó, không rách);
- Arena/dao/arena_lua_<i>.png: bốn ngọn đuốc cắt rời (vẽ trên lớp nhuộm đêm, shader PokiClash/UIIslandFlame lập loè), arena_va_<i>.png:
  miếng vá nền dưới ngọn lửa (lửa lập loè không lộ ngọn lửa tĩnh của ảnh gốc);
- Arena/dao/arena_e_cua.png: lòng cửa vòm + lòng cổng đấu trường sáng ấm về đêm (UIIslandEmit như đèn đêm Casino);
- Arena/dao/arena_dong.json: khung (px ảnh đảo, gốc trên trái) của đuốc, miếng vá, ảnh tự sáng, tâm vùng sáng đuốc; khoá "arena" cho
  IslandAnim (hải âu, sóng, lấp lánh, thuyền, gió).
--xem: ảnh soát mặt nạ vào ArtGen/Arena/dao_dong/xem/; --gif: GIF mô phỏng shader lắc + lửa (cùng công thức với shader).
Menu Unity "PokiClash/Prefab/Đảo Đấu Trường/Đảo: nước, phần động, đèn đêm" (Editor/ArenaIsleMenu.cs) gắn vào Screens/Arena.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art")
SRC = os.path.join(ART, "Arena", "arena_dao.png")
OUT = os.path.join(ART, "Arena", "dao")
BAKED = os.path.join(ART, "Baked", "Arena")  # ảnh dữ liệu (ArtPostprocessor không ép Sprite + ASTC trong Baked/)
XEM = os.path.join(HERE, "xem")
sys.path.insert(0, os.path.join(ROOT, "ArtGen", "Islands", "bo_song"))
import make_shore  # noqa: E402

MASK_W, MASK_H = 1024, 512
# biên độ (px ảnh đảo) ứng với trọng số 1: phải khớp ArenaIsleMenu (vật liệu arena_lac.mat)
AMP_FLAG, AMP_PALM, AMP_HANG = 6.0, 4.2, 4.0
SPD_FLAG, SPD_PALM, SPD_HANG = 3.2, 1.25, 2.1
WAVES_FLAG = 1.6

# ---------------- vật lắc (toạ độ px ảnh 2048 x 1365, gốc trên trái) ----------------
# cờ trên vành đấu trường: (mép phải cột, khung phần vải đo bằng màu)
FLAGS = [
    (741, (743, 147, 832, 210)),   # xanh dương
    (877, (877, 97, 977, 167)),    # đỏ
    (1028, (1027, 95, 1120, 146)), # trắng
    (1166, (1166, 100, 1262, 172)),# xanh lá
    (1299, (1303, 153, 1391, 208)),# vàng
]
# cây dừa: (khung tán + thân, y gốc thân, biên độ, dải mờ)
PALMS = [
    ((556, 8, 726, 168), 162, 0.85, 10),     # trên trái đấu trường (tán chờm mép đảo: nhẹ tay)
    ((1330, 20, 1500, 172), 168, 0.8, 10),   # trên phải
    ((96, 266, 254, 442), 437, 1.0, 12),    # trái
    ((1822, 318, 1990, 492), 487, 0.9, 11),  # phải
    ((1812, 618, 1968, 752), 745, 0.85, 11), # phải dưới
    ((1206, 896, 1368, 1062), 1057, 1.0, 12),  # dưới, cạnh bến
]
# băng rôn đỏ treo tường đấu trường: khung (cả thanh vàng trên cùng); điểm treo = mép dưới thanh vàng
BANNERS = [(648, 603, 692, 752), (756, 663, 804, 802), (1223, 663, 1272, 802), (1330, 603, 1377, 747)]
# đuôi nơ đỏ hai bên cổng bục vinh quang
RIBBONS = [(1476, 262, 1538, 356), (1742, 262, 1802, 356)]
# dải cờ tam giác giữa hai cọc (khung nằm trong hai cọc)
BUNTING = [
    (556, 198, 664, 262), (164, 592, 274, 642), (1410, 244, 1466, 294), (1478, 526, 1572, 596), (1832, 544, 1950, 612),
    (130, 803, 190, 866), (706, 960, 796, 1022), (1484, 702, 1574, 772), (1860, 786, 1916, 834),
]
SIGN = (526, 782, 654, 920)  # biển tròn kiếm chéo treo trước quầy đổi xu
DUMMIES = [((1494, 768, 1590, 914), 911), ((1610, 796, 1706, 946), 944), ((1726, 828, 1822, 970), 967)]  # người rơm sân tập (lò xo)
# đuốc: tâm phỏng chừng (tìm ngọn lửa sáng quanh đây)
TORCHES = [(255, 430), (520, 410), (886, 727), (1135, 730)]
# đấu trường (cửa vòm vòng ngoài) và cổng
COLOSSEUM = (590, 500, 1440, 880)
GATE_IN = (962, 700, 1068, 846)  # lòng cổng trong vành vàng (đo ở xem/g_gate), đỉnh vòm bầu dục từ y GATE_ARCH_Y lên tới y0
GATE_ARCH_Y = 748


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def fill_holes(m):
    return ndimage.binary_fill_holes(m)


def load():
    im = Image.open(SRC).convert("RGBA")
    a = np.array(im)
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(np.int32)
    return im, a, hsv


class Field:
    """trọng số R/G/B và pha A cỡ ảnh đầy đủ; mỗi vật ghi vào vùng (vật + dải mờ) nơi trọng số của nó lớn hơn cái đang có"""

    def __init__(self, h, w):
        self.w = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)
        self.own = np.zeros((h, w), bool)  # có vật phủ (để lấp pha ra nền)
        self.objs = []

    def add(self, ch, mask, ramp, phase, amp, band, name):
        d = ndimage.distance_transform_edt(~mask)
        fall = 1 - smoothstep(0, band, d)
        wgt = amp * ramp * fall
        sel = (wgt > 1e-3) & (wgt > self.w.max(-1))
        self.w[sel] = 0
        self.w[..., ch][sel] = wgt[sel]
        ph = phase if np.ndim(phase) else np.full(mask.shape, phase, np.float32)
        self.a[sel] = ph[sel]
        self.own |= sel
        ys, xs = np.nonzero(mask)
        self.objs.append((name, ch, int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), int(mask.sum())))

    def export(self):
        h, w = self.a.shape
        # pha ra nền: lấy pha vật gần nhất (lấy mẫu song tuyến ở mép dải không kéo pha về 0)
        if self.own.any():
            _, (iy, ix) = ndimage.distance_transform_edt(~self.own, return_indices=True)
            a = self.a[iy, ix]
        else:
            a = self.a
        rgba = np.dstack([self.w, a]).astype(np.float32)
        small = cv2.resize(rgba, (MASK_W, MASK_H), interpolation=cv2.INTER_AREA)
        return Image.fromarray((np.clip(small, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def box_mask(shape, b):
    m = np.zeros(shape, bool)
    x0, y0, x1, y1 = b
    m[y0:y1, x0:x1] = True
    return m


def largest(m, near=None):
    lab, n = ndimage.label(m)
    if n == 0:
        return m
    if near is not None:
        x, y = near
        if lab[y, x]:
            return lab == lab[y, x]
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


def build_sway(a, hsv):
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    alpha = a[..., 3] > 16
    h, w = alpha.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    grass = (H >= 26) & (H <= 42) & (V > 150) & (S > 50)
    ink = V < 95
    f = Field(h, w)

    # cờ bay: phần vải = mọi thứ không phải cỏ trong khung vải (phải cột), khối chứa tâm vải
    for i, (pole, (x0, y0, x1, y1)) in enumerate(FLAGS):
        reg = box_mask(alpha.shape, (pole + 1, y0 - 9, x1 + 9, y1 + 9))
        cand = reg & alpha & ~grass
        cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        m = fill_holes(largest(cand, ((x0 + x1) // 2, (y0 + y1) // 2)))
        along = np.clip((xx - pole) / max(1, x1 - pole), 0, 1)
        ramp = 0.5 * along + 0.5 * along * along * (3 - 2 * along)
        seed = (i * 0.37) % 1
        f.add(0, m, ramp, 0.25 * seed + 0.75 * along, 1.0, 11, "co_%d" % i)

    # cây dừa: tán lá xanh + dừa + thân nâu + nét mực, khối lớn nhất trong khung; dốc từ gốc thân lên ngọn
    for i, ((x0, y0, x1, y1), base, amp, band) in enumerate(PALMS):
        reg = box_mask(alpha.shape, (x0, y0, x1, y1)) & alpha
        leaf = (H >= 37) & (H <= 62) & (S > 150) & (V > 70)
        nut = (H >= 12) & (H <= 32) & (S > 150) & (V > 150)
        trunk = (H >= 4) & (H <= 24) & (S > 90) & (V > 80) & (V < 245)
        cand = reg & (leaf | nut | trunk | ink)
        cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
        crown = reg & leaf
        cy, cx = ndimage.center_of_mass(largest(crown))
        # bỏ nét mảnh dính vào tán (mép lối đi, viền cỏ): mở 7 px rồi lấy lại nét mực sát khối
        core = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)) > 0
        core = fill_holes(largest(core, (int(cx), int(cy))))
        m = fill_holes(core | (ndimage.binary_dilation(core, iterations=4) & cand))
        ys = np.nonzero(m)[0]
        top = ys.min()
        ramp = np.clip((base - yy) / max(1, base - top), 0, 1) ** 1.4
        f.add(1, m, ramp, (i * 0.29 + 0.11) % 1, amp, band, "dua_%d" % i)

    red = ((H <= 9) | (H >= 168)) & (S > 90) & (V > 90)
    gold = (H >= 12) & (H <= 32) & (S > 120) & (V > 140)
    # băng rôn tường: vải đỏ + viền vàng + mực dưới thanh vàng; dốc từ điểm treo xuống đuôi, sóng nhẹ chạy xuống
    for i, (x0, y0, x1, y1) in enumerate(BANNERS):
        reg = box_mask(alpha.shape, (x0, y0, x1, y1)) & alpha
        rr = reg & red
        ys = np.nonzero(rr)[0]
        top = ys.min()
        cand = reg & (red | gold | ink) & (yy > top + 3)
        cy, cx = ndimage.center_of_mass(largest(rr))
        m = fill_holes(largest(cand, (int(cx), int(cy))))
        bot = np.nonzero(m)[0].max()
        ramp = np.clip((yy - top) / max(1, bot - top), 0, 1) ** 1.2
        f.add(2, m, ramp, (i * 0.31 + 0.05) % 1 + 0.18 * ramp, 0.5, 6, "bang_ron_%d" % i)

    for i, (x0, y0, x1, y1) in enumerate(RIBBONS):
        reg = box_mask(alpha.shape, (x0, y0, x1, y1)) & alpha
        rr = reg & red
        cand = reg & (red | ink)
        cy, cx = ndimage.center_of_mass(largest(rr))
        m = fill_holes(largest(cand, (int(cx), int(cy))))
        m &= ndimage.binary_dilation(rr, iterations=5)
        ys = np.nonzero(m)[0]
        top, bot = ys.min(), ys.max()
        ramp = np.clip((yy - top) / max(1, bot - top), 0, 1) ** 1.3
        f.add(2, m, ramp, 0.42 + 0.5 * i + 0.15 * ramp, 0.7, 6, "duoi_no_%d" % i)

    # dải cờ tam giác: mỗi lá một khối màu (bỏ cỏ, cát), nới 2 px lấy nét mực; dốc từ đỉnh lá xuống mũi; pha chạy dọc dây
    sand = (H >= 15) & (H <= 25) & (S < 150) & (V > 195)
    nb = 0
    for j, (x0, y0, x1, y1) in enumerate(BUNTING):
        reg = box_mask(alpha.shape, (x0, y0, x1, y1)) & alpha
        col = reg & (S > 85) & (V > 110) & ~grass & ~sand
        lab, n = ndimage.label(col)
        for k in range(1, n + 1):
            c = lab == k
            area = int(c.sum())
            if area < 25 or area > 900:
                continue
            ys, xs = np.nonzero(c)
            if xs.min() <= x0 or xs.max() >= x1 - 1:
                continue  # chạm mép khung: núm cọc, không phải lá cờ
            m = fill_holes(ndimage.binary_dilation(c, iterations=2) & (reg & (col | ink)))
            ys = np.nonzero(m)[0]
            top, bot = ys.min(), ys.max()
            ramp = np.clip((yy - top) / max(1, bot - top), 0, 1)
            ph = (j * 0.23) % 1 * 0.6 + 0.35 * (xs.mean() - x0) / max(1, x1 - x0)
            f.add(2, m, ramp, ph, 0.6, 4, "dai_co_%d_%d" % (j, k))
            nb += 1

    # biển tròn treo trước quầy: đĩa vàng lớn nhất + vành mực; móc treo trên đỉnh đĩa
    reg = box_mask(alpha.shape, SIGN) & alpha
    disk = largest(reg & (H >= 12) & (H <= 32) & (S > 150) & (V > 150))
    m = fill_holes(ndimage.binary_dilation(disk, iterations=5) & reg & (disk | ink | (S < 70)))
    m = fill_holes(m | disk)
    ys = np.nonzero(m)[0]
    pivot, bot = ys.min() - 14, ys.max()
    ramp = np.clip((yy - pivot) / max(1, bot - pivot), 0, 1)
    f.add(2, m, ramp, 0.77, 0.8, 6, "bien_quay")

    # người rơm sân tập: rơm + cọc + mực, khối chứa tâm; lắc quanh chân như gắn lò xo
    straw = (H >= 10) & (H <= 27) & (S > 140) & (V > 90)
    for i, ((x0, y0, x1, y1), base) in enumerate(DUMMIES):
        reg = box_mask(alpha.shape, (x0, y0, x1, y1)) & alpha
        cand = reg & (straw | ink) & (yy < base)
        cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        m = fill_holes(largest(cand, ((x0 + x1) // 2, (y0 + y1) // 2 - 10)))
        top = np.nonzero(m)[0].min()
        ramp = np.clip((base - yy) / max(1, base - top), 0, 1) ** 1.5
        f.add(2, m, ramp, (0.13 + i * 0.41) % 1, 0.65, 6, "nguoi_rom_%d" % i)

    print(f"  lắc: {len(f.objs)} vật (cờ {len(FLAGS)}, dừa {len(PALMS)}, băng rôn {len(BANNERS)}, nơ {len(RIBBONS)}, lá dải cờ {nb}, biển, "
          f"người rơm {len(DUMMIES)})")
    return f


def build_flames(a, hsv):
    """ngọn đuốc: khối sáng cam vàng quanh tâm + vành mực / lửa sát nó; ảnh cắt rời + miếng vá nền (inpaint)"""
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    rgb = np.ascontiguousarray(a[..., :3])
    out = []
    for i, (cx, cy) in enumerate(TORCHES):
        reg = box_mask(V.shape, (cx - 60, cy - 70, cx + 60, cy + 60))
        hot = reg & (H <= 34) & (S > 150) & (V > 200)
        core = fill_holes(largest(hot))
        ring = ndimage.binary_dilation(core, iterations=7) & ~core
        keep = ring & ((V < 150) | ((H <= 34) & (S > 120)))
        m = fill_holes(cv2.morphologyEx((core | keep).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0)
        m = largest(m)
        ys, xs = np.nonzero(m)
        pad = 10
        x0, y0, x1, y1 = xs.min() - pad, ys.min() - pad, xs.max() + 1 + pad, ys.max() + 1 + pad
        # ngọn lửa cắt rời, mép mềm 1 px
        soft = cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0.7)
        fl = a.copy()
        fl[..., 3] = (np.minimum(a[..., 3] / 255.0, np.maximum(soft, m)) * 255).astype(np.uint8)
        fl[~ndimage.binary_dilation(m, iterations=1)] = 0
        crop = fl[y0:y1, x0:x1]
        # miếng vá: inpaint vùng lửa nới 3 px, phủ vùng nới 5 px (mép mềm)
        hole = ndimage.binary_dilation(m, iterations=3)
        fix = cv2.inpaint(rgb, hole.astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
        cover = cv2.GaussianBlur(ndimage.binary_dilation(m, iterations=5).astype(np.float32), (5, 5), 1.2)
        cover = np.maximum(cover, hole)
        va = np.dstack([fix, (cover * 255).astype(np.uint8)])
        va[..., 3] = np.minimum(va[..., 3], a[..., 3])
        bot = int(ys.max())
        mx = float(xs.mean())
        # tâm lửa (trọng tâm phần sáng nhất) cho vùng sáng đêm
        hy, hx = ndimage.center_of_mass(core)
        out.append(dict(i=i, box=(int(x0), int(y0), int(x1), int(y1)), crop=crop, va=va[y0:y1, x0:x1].copy(), mask=m,
                        cx=float(hx), cy=float(hy), foot=bot, mx=mx, h=int(ys.max() - ys.min() + 1)))
    return out


def build_windows(a, hsv):
    """lòng cửa vòm vòng ngoài đấu trường + lòng cổng: vùng xám nâu tối giữa tường sáng; tô màu đèn ấm giữ vân chì"""
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    x0, y0, x1, y1 = COLOSSEUM
    reg = box_mask(V.shape, COLOSSEUM) & (a[..., 3] > 16)
    dark = reg & (H >= 3) & (H <= 22) & (S >= 45) & (V >= 70) & (V <= 190)
    dark = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    lab, n = ndimage.label(dark)
    keep = np.zeros_like(dark)
    arches = 0
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        c = lab[sl] == k
        area = int(c.sum())
        hh, ww = c.shape
        if area < 220 or area > 5000:
            continue
        fillr = area / float(hh * ww)
        if fillr < 0.45 or hh < ww * 0.75 or ww < 10:
            continue  # cửa vòm: khối đặc, cao hơn rộng
        # cả lòng cửa (phần tối + bậu sáng hơn phía dưới): loang trong vùng không phải nét mực, bị vành mực của cửa chặn;
        # loang tràn (vành hở) thì lấy bao lồi phần tối
        comp = np.zeros_like(dark)
        comp[sl] = c
        y0c, x0c = max(0, sl[0].start - 14), max(0, sl[1].start - 14)
        y1c, x1c = sl[0].stop + 14, sl[1].stop + 14
        sub_ok = (V[y0c:y1c, x0c:x1c] > 105) & reg[y0c:y1c, x0c:x1c]
        flab, _ = ndimage.label(sub_ok)
        ids = np.unique(flab[comp[y0c:y1c, x0c:x1c] & sub_ok])
        ids = ids[ids > 0]
        fl = np.isin(flab, ids)
        touches = fl[0].any() or fl[-1].any() or fl[:, 0].any() or fl[:, -1].any()
        if not touches and fl.sum() <= 2.4 * area:
            keep[y0c:y1c, x0c:x1c] |= fl
        else:
            hull = cv2.convexHull(np.argwhere(c)[:, ::-1].astype(np.int32))
            hm = np.zeros(c.shape, np.uint8)
            cv2.fillConvexPoly(hm, hull, 1)
            keep[sl] |= (hm > 0) & (V[sl] > 105)
        arches += 1
    # cổng: cả lòng cổng trong vành vàng (phần tối giữa song + nền đá trong hầm), trừ song vàng và nét mực; đỉnh vòm bầu dục
    gx0, gy0, gx1, gy1 = GATE_IN
    yy, xx = np.mgrid[0:V.shape[0], 0:V.shape[1]]
    gcx, gtop = (gx0 + gx1) / 2.0, GATE_ARCH_Y
    inside = box_mask(V.shape, GATE_IN) & ((yy >= gtop) | (((xx - gcx) / ((gx1 - gx0) / 2.0)) ** 2 + ((yy - gtop) / (gtop - gy0)) ** 2 <= 1))
    gold_bar = (H >= 12) & (H <= 34) & (S > 110) & (V > 130)
    gate = inside & ~gold_bar & (V > 70)
    gate = cv2.morphologyEx(gate.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
    keep |= gate
    m = keep.copy()
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    lum = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    vals = lum[m]
    lo, hi = np.percentile(vals, 5), np.percentile(vals, 95)
    t = np.clip((lum - lo) / max(1e-3, hi - lo), 0, 1)
    warm_lo = np.array([235, 150, 62], np.float32)   # cam ấm (vân tối)
    warm_hi = np.array([255, 214, 120], np.float32)  # vàng đèn (vân sáng)
    col = warm_lo[None, None] * (1 - t[..., None]) + warm_hi[None, None] * t[..., None]
    alpha = cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0.6)
    img = np.dstack([col, alpha * 255]).astype(np.uint8)
    img[alpha < 0.02] = 0
    ys, xs = np.nonzero(m)
    bx = (int(xs.min()) - 2, int(ys.min()) - 2, int(xs.max()) + 3, int(ys.max()) + 3)
    print(f"  cửa sáng: {arches} cửa vòm + cổng, khung {bx}")
    return img[bx[1]:bx[3], bx[0]:bx[2]].copy(), bx, m


def build_shore():
    W, H = 2048, 1365
    P, S = make_shore.PAD, make_shore.S
    canvas = np.zeros((int(round((H + 2 * P) * S)), int(round((W + 2 * P) * S))), np.float32)
    make_shore.paste_alpha(canvas, SRC, P, P, W, H)
    mask, land = make_shore.build(canvas, 400, largest=True)
    path = os.path.join(ART, "Baked", "Shore", "arena_bo.png")
    mask.save(path)
    print(f"  sóng bờ: {os.path.relpath(path, ROOT)} {mask.size}, đất {land.mean() * 100:.1f}%")
    if "--xem" in sys.argv:
        make_shore.preview("arena_bo", mask, land)
        src = os.path.join(make_shore.HERE, "preview_arena_bo.png")
        os.replace(src, os.path.join(XEM, "song_bo.png"))


def anim_items():
    """khoá "arena" cho IslandAnim (toạ độ tỉ lệ khung ảnh đảo, y từ trên; y > 1 là biển dưới đảo, vẫn trong màn)"""
    W, H = 2048.0, 1365.0
    it = []
    # biển dưới đảo và hai góc trên: sóng trôi, lấp lánh
    for x, y in [(0.08, 1.02), (0.30, 1.12), (0.55, 1.22), (0.88, 1.06), (0.16, 1.30), (0.70, 1.36), (0.95, 0.80), (0.03, 0.62),
                 (0.42, 1.42), (0.06, 0.12), (0.93, 0.05)]:
        it.append({"k": "wave", "x": x, "y": y, "s": 0.034})
    for x, y in [(0.22, 1.06), (0.47, 1.16), (0.82, 1.20), (0.12, 1.20), (0.62, 1.30), (0.97, 0.92), (0.10, 0.06)]:
        it.append({"k": "sparkle", "x": x, "y": y, "s": 0.011})
    # lấp lánh trên cúp, đống xu ở quầy, bảng vàng
    for x, y, s in [(1652 / W, 300 / H, 0.013), (1622 / W, 350 / H, 0.009), (318 / W, 896 / H, 0.011), (366 / W, 918 / H, 0.009),
                    (376 / W, 205 / H, 0.01)]:
        it.append({"k": "sparkle", "x": round(x, 4), "y": round(y, 4), "s": s})
    # gió cuộn qua bãi cỏ (cùng chiều cờ bay)
    for x, y in [(0.36, 0.86), (0.80, 0.28), (0.12, 0.45)]:
        it.append({"k": "wind", "x": x, "y": y, "s": 0.022})
    # hải âu lượn, thuyền đánh cá dập dềnh ngoài khơi trái (tránh đường tàu về nam ở x ~ 0,74)
    it.append({"k": "glide", "a": "land_thuy_chim_1", "x": 0.26, "y": 1.12, "s": 0.03, "v": 2.4})
    it.append({"k": "glide", "a": "land_thuy_chim_1", "x": 0.90, "y": 0.10, "s": 0.026, "v": 2.0})
    it.append({"k": "glide", "a": "land_thuy_chim_1", "x": 0.52, "y": 1.30, "s": 0.024, "v": 2.6})
    it.append({"k": "boat", "a": "land_thuy_thuyen", "x": 0.16, "y": 1.20, "s": 0.075})
    return it


# ---------------- mô phỏng shader (cùng công thức với UIIslandSway / UIIslandFlame) ----------------

def sample_mask(mask_img, w, h):
    m = np.asarray(mask_img).astype(np.float32) / 255
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)


def sway_offsets(m, t, uvy):
    R, G, B, A = m[..., 0], m[..., 1], m[..., 2], m[..., 3]
    ph = A * 6.2832
    fy = np.sin(t * SPD_FLAG - ph * WAVES_FLAG)
    pw = np.sin(t * SPD_PALM + ph) + 0.35 * np.sin(t * SPD_PALM * 2.3 + ph * 2.0)
    flut = np.sin(t * 7.0 + uvy * 90.0 + ph * 3.0)
    hw = np.sin(t * SPD_HANG + ph)
    dx = G * AMP_PALM * (pw + 0.18 * flut) + B * AMP_HANG * hw
    dy = R * AMP_FLAG * fy - G * AMP_PALM * 0.15 * np.abs(pw)
    return dx, dy  # px, y lên


def hash21(x, y):
    return np.modf(np.sin(x * 127.1 + y * 311.7) * 43758.5453)[0] % 1.0


def vnoise(x, y):
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = hash21(ix, iy), hash21(ix + 1, iy)
    c, d = hash21(ix, iy + 1), hash21(ix + 1, iy + 1)
    return (a * (1 - ux) + b * ux) * (1 - uy) + (c * (1 - ux) + d * ux) * uy


FL_FPS, FL_BASE, FL_AMPX, FL_STRETCH = 10.0, 0.28, 3.5, 0.13


def flame_frame(crop, t, seed):
    """UIIslandFlame: nhảy khung FL_FPS, dưới FL_BASE đứng yên, trên lắc ngang theo nhiễu + nghiêng + co giãn dọc"""
    h, w = crop.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (xx + 0.5) / w, 1 - (yy + 0.5) / h  # v lên
    tq = np.floor(t * FL_FPS + seed * 7) / FL_FPS
    wgt = smoothstep(FL_BASE, 1.0, v)
    n1 = vnoise(v * 5 - tq * 4, seed * 13 + 0 * v)
    n2 = vnoise(tq * 2.7 + 0 * v, seed * 31 + 5)
    lean = np.sin(tq * 2.3 + seed * 6.3)
    du = ((n1 - 0.5) * FL_AMPX + lean * 0.45 * FL_AMPX * wgt) * wgt / w
    vs = FL_BASE + (v - FL_BASE) * (1 - FL_STRETCH * (n2 - 0.4))
    vv = np.where(v > FL_BASE, vs, v)
    su, sv = u - du, vv
    mx, my = su * w - 0.5, (1 - sv) * h - 0.5
    return cv2.remap(crop, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def over(dst, src, x0, y0):
    h, w = src.shape[:2]
    d = dst[y0:y0 + h, x0:x0 + w].astype(np.float32)
    s = src.astype(np.float32)
    sa = s[..., 3:4] / 255
    d[..., :3] = s[..., :3] * sa + d[..., :3] * (1 - sa)
    d[..., 3:4] = np.maximum(d[..., 3:4], s[..., 3:4])
    dst[y0:y0 + h, x0:x0 + w] = d.astype(np.uint8)


def make_gif(a, mask_img, flames, path, region, scale, frames=36, fps=12):
    h, w = a.shape[:2]
    m = sample_mask(mask_img, w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    uvy = 1 - (yy + 0.5) / h
    base = a.copy()
    for fl in flames:
        x0, y0, x1, y1 = fl["box"]
        over(base, fl["va"], x0, y0)
    x0, y0, x1, y1 = region
    sub = (slice(y0, y1), slice(x0, x1))
    out = []
    for k in range(frames):
        t = k / fps
        dx, dy = sway_offsets(m[sub], t, uvy[sub])
        mx = xx[sub] - dx
        my = yy[sub] + dy
        fr = cv2.remap(base, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        full = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        full[:] = (8, 222, 251, 255)
        over(full, fr, 0, 0)
        for fl in flames:
            fx0, fy0, fx1, fy1 = fl["box"]
            if fx1 < x0 or fx0 > x1 or fy1 < y0 or fy0 > y1:
                continue
            ff = flame_frame(fl["crop"], t, fl["i"] * 0.618 % 1)
            cx0, cy0 = max(fx0, x0), max(fy0, y0)
            cx1, cy1 = min(fx1, x1), min(fy1, y1)
            over(full, ff[cy0 - fy0:cy1 - fy0, cx0 - fx0:cx1 - fx0], cx0 - x0, cy0 - y0)
        im = Image.fromarray(full[..., :3])
        if scale != 1:
            im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.LANCZOS)
        out.append(im.convert("P", palette=Image.ADAPTIVE, colors=255))
    out[0].save(path, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0)
    print("  ->", os.path.relpath(path, ROOT))


HALO_W, HALO_A = 4.4, 0.30  # bề ngang ô vùng sáng đuốc (lần chiều cao ngọn lửa), độ sáng vùng sáng (UITorch._HaloA)


def night_preview(a, flames, win, wbox, path):
    """đêm phỏng chừng (không gian Linear như game): cảnh nhân DayCycle NightTint, biển SeaNight; cửa sáng UIIslandEmit (Boost 0,45);
    vùng sáng hai bậc của UITorch (đèn); lửa vẽ trên lớp nhuộm"""
    def lin(c):
        return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

    def srgb(c):
        c = np.clip(c, 0, 1)
        return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

    h, w = a.shape[:2]
    base = a.copy()
    for fl in flames:
        x0, y0, x1, y1 = fl["box"]
        over(base, fl["va"], x0, y0)
    al = base[..., 3:4] / 255.0
    sea = lin(np.array([8, 222, 251]) / 255.0) * np.array([0.56, 0.62, 0.84])
    img = lin(base[..., :3] / 255.0) * al + sea * (1 - al)
    img = img * np.array([0.66, 0.72, 0.93])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for fl in flames:
        W = HALO_W * fl["h"]
        R = 0.26 * W
        d = np.hypot(xx - fl["cx"], yy - fl["cy"])
        ring = ((d < R).astype(np.float32) + (d < 0.58 * R)) * HALO_A
        img += ring[..., None] * lin(np.array([1.0, 0.70, 0.32]))
    x0, y0, x1, y1 = wbox
    e = win.astype(np.float32) / 255
    ea = e[..., 3:4]
    erg = lin(e[..., :3]) * 1.45
    img[y0:y1, x0:x1] = erg * ea + img[y0:y1, x0:x1] * (1 - ea)
    out = (srgb(img) * 255).astype(np.uint8)
    out = np.dstack([out, np.full((h, w), 255, np.uint8)])
    for fl in flames:
        x0, y0, x1, y1 = fl["box"]
        over(out, fl["crop"], x0, y0)
    Image.fromarray(out[..., :3]).save(path, quality=88)
    print("  ->", os.path.relpath(path, ROOT))


def save(im, name, folder=None):
    folder = folder or OUT
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, name)
    im.save(p, optimize=True)
    print("  ->", os.path.relpath(p, ROOT), im.size)


def main():
    os.makedirs(XEM, exist_ok=True)
    im, a, hsv = load()
    h, w = a.shape[:2]
    print("Ảnh đảo", (w, h))
    build_shore()
    f = build_sway(a, hsv)
    mask_img = f.export()
    save(mask_img, "arena_lac.png", BAKED)
    flames = build_flames(a, hsv)
    for fl in flames:
        save(Image.fromarray(fl["crop"], "RGBA"), "arena_lua_%d.png" % fl["i"])
        save(Image.fromarray(fl["va"], "RGBA"), "arena_va_%d.png" % fl["i"])
    win, wbox, wmask = build_windows(a, hsv)
    save(Image.fromarray(win, "RGBA"), "arena_e_cua.png")
    data = {
        "w": w, "h": h,
        "amp": [AMP_FLAG, AMP_PALM, AMP_HANG], "speed": [SPD_FLAG, SPD_PALM, SPD_HANG], "waves": WAVES_FLAG,
        "flame": {"fps": FL_FPS, "base": FL_BASE, "ampx": FL_AMPX, "stretch": FL_STRETCH},
        "flames": [{"i": fl["i"], "x0": fl["box"][0], "y0": fl["box"][1], "x1": fl["box"][2], "y1": fl["box"][3],
                    "cx": round(fl["cx"], 1), "cy": round(fl["cy"], 1), "hgt": fl["h"]} for fl in flames],
        "emit": [{"name": "arena_e_cua", "x0": wbox[0], "y0": wbox[1], "x1": wbox[2], "y1": wbox[3]}],
        "arena": {"items": anim_items()},
        "objs": [{"name": o[0], "ch": "RGB"[o[1]], "box": list(o[2:6]), "px": o[6]} for o in f.objs],
    }
    p = os.path.join(OUT, "arena_dong.json")
    with open(p, "w", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, indent=1)
    print("  ->", os.path.relpath(p, ROOT))

    if "--xem" in sys.argv:
        # soát mặt nạ: R đỏ, G xanh lá, B xanh dương phủ lên ảnh; khung đuốc vàng; cửa sáng cam
        m = sample_mask(mask_img, w, h)
        bg = np.zeros((h, w, 3), np.float32)
        bg[:] = (8, 222, 251)
        al = a[..., 3:4] / 255.0
        img = a[..., :3] * al + bg * (1 - al)
        img = img * 0.55 + 255 * 0.45 * np.dstack([m[..., 0], m[..., 1], m[..., 2]]) * 1.6
        win_full = np.zeros((h, w), bool)
        win_full[wmask] = True
        img[win_full] = img[win_full] * 0.4 + np.array([255, 150, 40]) * 0.6
        img = np.clip(img, 0, 255).astype(np.uint8)
        for fl in flames:
            x0, y0, x1, y1 = fl["box"]
            cv2.rectangle(img, (x0, y0), (x1, y1), (255, 230, 0), 2)
        Image.fromarray(img).save(os.path.join(XEM, "mat_na.jpg"), quality=88)
        print("  ->", os.path.relpath(os.path.join(XEM, "mat_na.jpg"), ROOT))
        night_preview(a, flames, win, wbox, os.path.join(XEM, "dem.jpg"))
    if "--gif" in sys.argv:
        make_gif(a, mask_img, flames, os.path.join(XEM, "lac_co.gif"), (700, 60, 1420, 300), 1)
        make_gif(a, mask_img, flames, os.path.join(XEM, "lac_dao.gif"), (0, 0, w, h), 0.42, frames=48)
        make_gif(a, mask_img, flames, os.path.join(XEM, "lac_trai.gif"), (90, 250, 700, 680), 1)
        make_gif(a, mask_img, flames, os.path.join(XEM, "lac_san_tap.gif"), (1180, 620, 1990, 1070), 0.8)


if __name__ == "__main__":
    main()
