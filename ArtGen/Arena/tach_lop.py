# -*- coding: utf-8 -*-
"""Lớp động của sân đấu Đảo Đấu Trường, bản 2 (người dùng 2026-11-30: "gen lại phần đấu trường và khán giả đi, thêm cả khán giả phần sau,
bạn cắt ảnh kiểu bị lỗi"): nền gen lại với khán đài TRỐNG, khán giả là ảnh gen riêng xếp lên từng hàng ghế (không cắt từ nền nữa).

    py -3 -I ArtGen/Arena/tach_lop.py [--xem]

Vào (ArtGen/Arena/gen/, Magnific GPT 2.6, project PokiWar):
- san_trong_v2.png: nền 752 x 1344, khán đài trống (trái, phải, dãy vòm phía sau), ban công bình luận bên trái cổng, bậc đá trống ở đáy.
- khan_gia_v1.png: 8 dải khán giả ngồi (nền trong suốt, đáy thẳng).
- hang_dau_v1.png: dải bóng hàng đầu nhìn từ sau (nền trong suốt).
- dan_tran_v1.png: người dẫn trận (gà trống MC, kiểu hoạt hình ống cao su như Lão Mực), 4 tư thế: đứng, hô loa, chỉ, reo.
Ra (Assets/03 Art/Arena/):
- arena_san.jpg (nền 1146 x 2048) + arena_san.json (khung bảng điểm, cổng, sàn, rào, ban công, chân người dẫn trận);
- arena_san_dong.jpg: nền dùng trong game, lòng vòm cổng vá trống song; lop/arena_cong_mat_na.png, lop/arena_cong_song.png;
- lop/arena_truoc.png: lớp trước khán giả xa (cờ treo, nguyệt quế, quả cầu cột, khung bảng), để khán giả ngồi SAU cờ;
- lop/arena_kg_atlas.png: mọi đoạn khán giả (mỗi hàng ghế cắt thành đoạn 2–4 người ở chỗ trũng giữa các đầu), đáy uốn theo mép ghế;
- lop/arena_kg_truoc_<i>.png: hàng đầu (bóng tím than ở đáy) cắt cột;
- lop/arena_mc_<i>.png: 4 tư thế người dẫn trận, cùng khung (đổi tư thế không nhảy chỗ);
- lop/arena_lop.json: khung từng lớp, đoạn khán giả (ô atlas + khung đặt), người dẫn trận.
Khán giả nhún bằng co giãn từ mép dưới (ArenaCrowd): không hở chân như khi dời lên xuống.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art", "Arena")
OUT = os.path.join(ART, "lop")
GEN = os.path.join(HERE, "gen")
XEM = os.path.join(HERE, "xem")
os.makedirs(OUT, exist_ok=True)

src0 = Image.open(os.path.join(GEN, "san_trong_v2.png")).convert("RGB")
H = 2048
W = round(src0.width * H / src0.height)
src = src0.resize((W, H), Image.LANCZOS)
SRC = np.asarray(src)
A = SRC.astype(np.int32)
R, G, B = A[..., 0], A[..., 1], A[..., 2]
LUM = (R * 299 + G * 587 + B * 114) // 1000
MX, MN = A.max(-1), A.min(-1)
SAT = (MX - MN) / np.maximum(MX, 1)


def disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


info = {}
fix = SRC.copy()

# ---------- khung đo (px ảnh 1146 x 2048, đo trên san_trong_v2.png) ----------
BOXES = {
    "bang": [372, 415, 755, 650],    # lòng bảng điểm trống
    "cong": [440, 757, 713, 1041],   # lòng vòm cổng
    "san": [0, 1062, 1146, 1600],    # sàn cát
    "rao": [0, 1540, 1146, 1810],    # rào đá cờ hệ
    "ban_cong": [16, 746, 253, 985], # ban công bình luận (mái, lan can, sàn)
}
MC_FOOT = [140, 952]                 # chỗ chân người dẫn trận: mép sàn ban công

# ---------- cổng sắt ----------
GX0, GY0, GX1, GY1 = 425, 740, 730, 1058
dark = np.zeros((H, W), bool)
dark[GY0:GY1, GX0:GX1] = LUM[GY0:GY1, GX0:GX1] < 95
core = ndimage.binary_erosion(dark, disk(3))
lab, n = ndimage.label(core)
inner = np.zeros((H, W), bool)
for k, (cy, cx) in enumerate(ndimage.center_of_mass(core, lab, range(1, n + 1)), 1):
    if 765 <= cy <= 1040 and 445 <= cx <= 708 and (lab == k).sum() > 80:
        inner |= lab == k
assert inner.any(), "không thấy lòng vòm tối"
inner = ndimage.binary_dilation(inner, disk(3)) & dark
py_, px_ = np.where(inner)
hull = ConvexHull(np.c_[px_, py_])
hm = Image.new("L", (W, H), 0)
ImageDraw.Draw(hm).polygon([(float(px_[v]), float(py_[v])) for v in hull.vertices], fill=255)
opening = ndimage.binary_dilation(np.asarray(hm) > 0, disk(1))
bars = opening & (LUM >= 95)
bars_all = bars.copy()
lab, n = ndimage.label(bars)
if n > 1:
    sizes = ndimage.sum(bars, lab, range(1, n + 1))
    bars = np.isin(lab, [j + 1 for j, s in enumerate(sizes) if s > 300])
bars_soft = ndimage.binary_dilation(bars, disk(2)) & opening
ys, xs = np.where(opening)
ox0, ox1, oy0, oy1 = xs.min() - 2, xs.max() + 3, ys.min() - 2, ys.max() + 3
m = np.zeros((oy1 - oy0, ox1 - ox0, 4), np.uint8)
m[..., :3] = 255
m[..., 3] = opening[oy0:oy1, ox0:ox1] * 255
Image.fromarray(m, "RGBA").save(os.path.join(OUT, "arena_cong_mat_na.png"), optimize=True)
info["arena_cong_mat_na"] = [int(ox0), int(oy0), int(ox1), int(oy1)]
al = np.clip((LUM[oy0:oy1, ox0:ox1] - 70) / 30.0, 0, 1)
ring = ndimage.binary_dilation(bars, disk(3))
al = np.maximum(al, ring[oy0:oy1, ox0:ox1] * 1.0) * (bars_soft | ring)[oy0:oy1, ox0:ox1]
song = np.dstack([SRC[oy0:oy1, ox0:ox1], (np.clip(al, 0, 1) * 255).astype(np.uint8)])
Image.fromarray(song, "RGBA").save(os.path.join(OUT, "arena_cong_song.png"), optimize=True)
info["arena_cong_song"] = info["arena_cong_mat_na"]
# vá lòng vòm: 60% màu tối mịn + 40% vân chì của ô tối gần nhất
hole = ndimage.binary_dilation(bars_all, disk(4)) & opening
keepm = opening & ~hole
idx = ndimage.distance_transform_edt(~keepm, return_distances=False, return_indices=True)
near = fix[idx[0], idx[1]].astype(np.float32)
kf = keepm.astype(np.float32)
for c in range(3):
    ch = fix[..., c].astype(np.float32)
    smooth = ndimage.gaussian_filter(ch * kf, 9) / np.maximum(ndimage.gaussian_filter(kf, 9), 1e-3)
    out = smooth * 0.6 + near[..., c] * 0.4
    ch[opening] = out[opening]
    fix[..., c] = np.clip(ch, 0, 255).astype(np.uint8)

# ---------- lớp trước khán giả xa: cờ treo, nguyệt quế, quả cầu cột, khung bảng ----------
zone = np.zeros((H, W), bool)
zone[230:560, :] = True
# trời: mảng xanh nhạt LỚN liền khối (ô vòm, bầu trời); chấm sáng trên thân cờ xanh không tính
sky = ndimage.binary_opening((B > R + 25) & (B > G) & (LUM > 150), disk(2))
lab, n = ndimage.label(sky)
if n:
    ssz = ndimage.sum(sky, lab, range(1, n + 1))
    sky = np.isin(lab, [i + 1 for i, s in enumerate(ssz) if s > 1500])
sat = (SAT > 0.55) & (LUM > 70) & ~sky
white = (SAT < 0.2) & (LUM > 165)
fgm = (sat | white) & zone
bx0, by0, bx1, by1 = BOXES["bang"]
fgm[by0 + 12:by1 - 12, bx0 + 12:bx1 - 12] = False   # lòng bảng (đã nằm trong nền, khán giả không tới)
fgm = ndimage.binary_opening(fgm, disk(2))
lab, n = ndimage.label(fgm)
sizes = ndimage.sum(fgm, lab, range(1, n + 1))
fgm = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 600])
# lấp kín thân cờ (vân chì để lại chấm nhạt, lỗ thông ra mép qua nét mực): đóng rộng, lấp lỗ, rồi nới gồm viền mực
fgm = ndimage.binary_fill_holes(ndimage.binary_closing(fgm, disk(7)))
fgm = ndimage.binary_dilation(fgm, disk(4))
fgm = ndimage.binary_fill_holes(fgm) & zone & ~sky

# công trình hai bên (cột bảng điểm, gờ, khối cổng): khán giả không bao giờ vẽ đè lên. Mỗi hàng ghế kéo vào trong cột rồi XOÁ phần
# khán giả nằm trong công trình, mép khán giả trùng viền đá nên trông như ngồi khuất sau cột (không có vết cắt thẳng giữa khoảng ghế).
# Viền cột = nét mực dọc liền (>= 75% của 31 hàng); chỉ dò ở thân cột bảng điểm (y 330..617) và khối cổng (y 640..1045); vành chân
# cột (617..640) và đầu cột (trên 330) dùng số đo tay
vrun = ndimage.uniform_filter((LUM < 95).astype(np.float32), size=(31, 1))
EDGE_L, EDGE_R = {}, {}
for (ya, yb_, ls, rs) in ((330, 617, (270, 312), (860, 818)), (640, 1046, (240, 276), (905, 868))):
    for yy in range(ya, yb_):
        xl = next((x for x in range(ls[0], ls[1]) if vrun[yy, x] > 0.75), None)
        xr = next((x for x in range(rs[0], rs[1], -1) if vrun[yy, x] > 0.75), None)
        if xl is not None:
            EDGE_L[yy] = xl
        if xr is not None:
            EDGE_R[yy] = xr


def struct_l(y):
    """x nhỏ nhất của công trình bên trái ở hàng y (khán giả bên trái phải nằm bên trái x này)"""
    if y < 617:
        return EDGE_L.get(y, 285)   # thân cột bảng điểm
    if y < 640:
        return 272                  # vành chân cột
    return EDGE_L.get(y, 258)       # khối cổng


def struct_r(y):
    """x lớn nhất của công trình bên phải ở hàng y"""
    if y < 617:
        return EDGE_R.get(y, 845)
    if y < 640:
        return 876
    return EDGE_R.get(y, 886)


ys, xs = np.where(fgm)
fx0, fx1, fy0, fy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
a = ndimage.gaussian_filter(fgm[fy0:fy1, fx0:fx1].astype(np.float32), 0.8)
Image.fromarray(np.dstack([SRC[fy0:fy1, fx0:fx1], (np.clip(a, 0, 1) * 255).astype(np.uint8)]), "RGBA").save(
    os.path.join(OUT, "arena_truoc.png"), optimize=True)
info["arena_truoc"] = [int(fx0), int(fy0), int(fx1), int(fy1)]

nen = Image.fromarray(fix, "RGB")
src.save(os.path.join(ART, "arena_san.jpg"), quality=92)
nen.save(os.path.join(ART, "arena_san_dong.jpg"), quality=92)
bottom = np.asarray(src.crop((0, H - 40, W, H))).reshape(-1, 3).mean(axis=0)
san_json = {"size": [W, H], "bottom_color": "#%02x%02x%02x" % tuple(int(c) for c in bottom)}
san_json.update(BOXES)
san_json["mc_chan"] = MC_FOOT
json.dump(san_json, open(os.path.join(ART, "arena_san.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- dải khán giả ----------
kg = np.asarray(Image.open(os.path.join(GEN, "khan_gia_v1.png")).convert("RGBA"))
ka = kg[..., 3] > 40
rows_on = ka.any(axis=1)
strips = []
y = 0
while y < kg.shape[0]:
    if rows_on[y]:
        y0 = y
        while y < kg.shape[0] and rows_on[y]:
            y += 1
        if y - y0 > 40:
            cols = np.where(ka[y0:y].any(axis=0))[0]
            strips.append(kg[y0:y, cols.min():cols.max() + 1].copy())
    y += 1
print("  dải khán giả:", len(strips), [s.shape[:2] for s in strips])


def scaled(i, h):
    """dải i thu về cao h (giữ đáy)"""
    s = strips[i % len(strips)]
    im = Image.fromarray(s, "RGBA")
    w = max(1, round(im.width * h / im.height))
    return np.asarray(im.resize((w, h), Image.LANCZOS))


# hàng ghế: (tên, x0, x1, (xa, ya), (xb, yb) mép trước của ghế, cao người); y nội suy theo x. Dãy vòm sau: đường cong
ROWS = [
    ("trai_1", 0, 285, (15, 346), (160, 361), 70), ("trai_2", 0, 285, (15, 412), (160, 435), 72),
    ("trai_3", 0, 285, (15, 485), (160, 502), 72), ("trai_4", 0, 258, (15, 545), (160, 562), 70),
    ("trai_5", 0, 258, (15, 603), (160, 624), 72), ("trai_6", 0, 258, (15, 683), (160, 688), 74),
    ("phai_1", 845, W, (1130, 344), (990, 373), 70), ("phai_2", 845, W, (1130, 409), (990, 434), 72),
    ("phai_3", 845, W, (1130, 482), (990, 501), 72), ("phai_4", 886, W, (1130, 545), (990, 562), 70),
    ("phai_5", 886, W, (1130, 614), (990, 625), 72), ("phai_6", 886, W, (1130, 684), (990, 689), 74),
    ("phai_7", 886, W, (1130, 751), (990, 752), 76), ("phai_8", 886, W, (1130, 832), (990, 829), 80),
    ("phai_9", 886, W, (1130, 917), (990, 898), 84), ("phai_10", 886, W, (1130, 1001), (990, 990), 86),
]
GALLERY = ("sau", 0, W, 50)   # dãy vòm phía sau: mép dưới y = 276 + 52 (1 - ((x - 573) / 573)^2)


def line_y(row, x):
    if row[0] == "sau":
        return 276 + 52 * (1 - ((x - W / 2) / (W / 2)) ** 2)
    (xa, ya), (xb, yb) = row[3], row[4]
    return ya + (yb - ya) * (x - xa) / (xb - xa)


def compose(row, k):
    """dựng cả hàng: nối dải (lật xen kẽ cho khỏi lặp), uốn đáy theo mép ghế; trả ảnh RGBA + đỉnh y của ảnh"""
    x0, x1 = row[1], row[2]
    h = row[-1]
    wlen = x1 - x0
    parts, tot, j = [], 0, 0
    while tot < wlen + 40:
        p = scaled(k + j * 3, h)
        if j % 2:
            p = p[:, ::-1]
        parts.append(p)
        tot += p.shape[1]
        j += 1
    rowimg = np.concatenate(parts, axis=1)
    off = (k * 37) % max(1, rowimg.shape[1] - wlen)
    rowimg = rowimg[:, off:off + wlen]
    ys_ = np.array([line_y(row, x0 + i) for i in range(wlen)])
    top = int(np.floor(ys_.min())) - h
    canvas = np.zeros((int(np.ceil(ys_.max())) - top + 1, wlen, 4), np.uint8)
    for i in range(wlen):
        yb = int(round(ys_[i])) - top
        canvas[yb - h + 1:yb + 1, i] = rowimg[:, i]
    return canvas, top


def cuts_of(img, lo=90, hi=200):
    """cắt ở chỗ trũng nhất giữa các đầu (đỉnh hình thấp nhất), mỗi đoạn lo..hi px"""
    al = img[..., 3] > 60
    topc = np.array([np.argmax(al[:, x]) if al[:, x].any() else img.shape[0] for x in range(img.shape[1])], float)
    sm = ndimage.uniform_filter1d(topc, 7)
    cuts, last = [0], 0
    x = lo
    while x < img.shape[1] - lo // 2:
        win = sm[x:min(img.shape[1], last + hi)]
        if len(win) == 0:
            break
        c = x + int(np.argmax(win))
        cuts.append(c)
        last = c
        x = c + lo
    cuts.append(img.shape[1])
    return sorted(set(cuts))


segments = []   # (ảnh RGBA, khung đặt [x0, y0, x1, y1], hàng)
for k, row in enumerate(ROWS + [GALLERY]):
    # đầu hàng sát cột: luồn vào dưới dải mép cột (lớp trước) 6 px, theo viền cột đo ở chân hàng
    # kéo đầu hàng vào trong công trình, rồi xoá phần khán giả nằm trong đó (giữ lại viền mực của đá)
    if row[0].startswith("trai"):
        row = (row[0], row[1], 318) + row[3:]
    elif row[0].startswith("phai"):
        row = (row[0], 815) + row[2:]
    img, top = compose(row, k)
    if row[0].startswith(("trai", "phai")):
        for r_ in range(img.shape[0]):
            yy = top + r_
            if row[0].startswith("trai"):
                c0 = struct_l(yy) - 1 - row[1]
                if c0 < img.shape[1]:
                    img[r_, max(0, c0):, 3] = 0
            else:
                c1 = struct_r(yy) + 2 - row[1]
                if c1 > 0:
                    img[r_, :min(img.shape[1], c1), 3] = 0
    cs = cuts_of(img)
    for a_, b_ in zip(cs[:-1], cs[1:]):
        seg = img[:, a_:b_]
        rows_any = np.where((seg[..., 3] > 10).any(axis=1))[0]
        if len(rows_any) == 0:
            continue
        sy0, sy1 = rows_any.min(), rows_any.max() + 1
        segments.append((seg[sy0:sy1], [int(row[1] + a_), int(top + sy0), int(row[1] + b_), int(top + sy1)], row[0]))
print("  đoạn khán giả:", len(segments))

# xếp atlas: kệ ngang, rộng 2048
AW = 2048
x = y = shelf = 0
place = []
for seg, box, rname in segments:
    h_, w_ = seg.shape[:2]
    if x + w_ + 2 > AW:
        x, y = 0, y + shelf + 2
        shelf = 0
    place.append((x, y))
    x += w_ + 2
    shelf = max(shelf, h_)
AH = 1
while AH < y + shelf:
    AH *= 2
atlas = np.zeros((AH, AW, 4), np.uint8)
crowd = []
for (seg, box, rname), (px, py) in zip(segments, place):
    h_, w_ = seg.shape[:2]
    atlas[py:py + h_, px:px + w_] = seg
    far = rname.startswith("sau") or rname.endswith(("_1", "_2", "_3"))
    crowd.append({"atlas": [int(px), int(py), int(w_), int(h_)], "box": box, "row": rname, "amp": 0.05 if far else 0.07})
Image.fromarray(atlas, "RGBA").save(os.path.join(OUT, "arena_kg_atlas.png"), optimize=True)
print("  atlas", AW, "x", AH)

# ---------- hàng đầu (đáy) ----------
hd = Image.open(os.path.join(GEN, "hang_dau_v1.png")).convert("RGBA")
hh = round(hd.height * W / hd.width)
hd = np.asarray(hd.resize((W, hh), Image.LANCZOS)).copy()
hd[..., 3] = np.where(hd[..., 3] > 128, 255, 0).astype(np.uint8)   # mép sắc (bỏ quầng mờ)
hd_top = H - hh
al = hd[..., 3] > 0
topc = np.array([np.argmax(al[:, x]) if al[:, x].any() else hh for x in range(W)], float)
sm = ndimage.uniform_filter1d(topc, 9)
cuts = [0]
for xx in range(170, W - 140):
    if sm[xx] >= sm[xx - 70:xx + 71].max() - 0.5 and xx - cuts[-1] >= 170:
        cuts.append(xx)
cuts.append(W)
front = []
for i, (a_, b_) in enumerate(zip(cuts[:-1], cuts[1:])):
    seg = hd[:, a_:b_]
    rows_any = np.where((seg[..., 3] > 0).any(axis=1))[0]
    sy0 = rows_any.min()
    name = "arena_kg_truoc_%d" % i
    Image.fromarray(seg[sy0:], "RGBA").save(os.path.join(OUT, name + ".png"), optimize=True)
    info[name] = [int(a_), int(hd_top + sy0), int(b_), H]
    front.append(name)
print("  hàng đầu:", cuts)

# ---------- người dẫn trận: 4 tư thế, cùng khung ----------
mc = np.asarray(Image.open(os.path.join(GEN, "dan_tran_v1.png")).convert("RGBA"))
ma = mc[..., 3] > 100
lab, n = ndimage.label(ma)
sizes = ndimage.sum(ma, lab, range(1, n + 1))
big = sorted([i + 1 for i, s in enumerate(sizes) if s > 3000], key=lambda i: np.where(lab == i)[1].mean())
assert len(big) == 4, "cần 4 tư thế, thấy %d" % len(big)
soft = mc[..., 3] > 0
# mỗi tư thế: khối lớn của nó + mảnh nhỏ gần đó (mép mềm), căn theo giữa thân (dải 40–70% chiều cao) để đổi tư thế thân đứng yên
rows_any = np.where(ma.any(axis=1))[0]
my0, my1 = rows_any.min(), rows_any.max() + 1
own = []
for i in big:
    m_ = ndimage.binary_dilation(lab == i, iterations=3) & soft
    ys_, xs_ = np.where(m_)
    band = (ys_ > my0 + 0.4 * (my1 - my0)) & (ys_ < my0 + 0.7 * (my1 - my0))
    cx = int(xs_[band].mean())
    own.append((m_, cx, xs_.min(), xs_.max()))
half = max(max(cx - x0_, x1_ - cx) for _, cx, x0_, x1_ in own) + 6
cw = 2 * half
poses = []
for k, (m_, cx, _, _) in enumerate(own):
    crop = np.zeros((my1 - my0, cw, 4), np.uint8)
    sub = mc[my0:my1].copy()
    sub[..., 3] = np.where(m_[my0:my1], sub[..., 3], 0)
    xa_, xb_ = max(0, cx - half), min(mc.shape[1], cx + half)
    crop[:, xa_ - (cx - half):xa_ - (cx - half) + (xb_ - xa_)] = sub[:, xa_:xb_]
    name = "arena_mc_%d" % k
    Image.fromarray(crop, "RGBA").save(os.path.join(OUT, name + ".png"), optimize=True)
    poses.append(name)
# chân của tư thế đứng (tư thế 0): đáy hình, giữa hai giày
p0 = np.asarray(Image.open(os.path.join(OUT, "arena_mc_0.png")))[..., 3] > 40
foot_y = int(np.where(p0.any(axis=1))[0].max())
foot_x = int(np.where(p0[foot_y - 30:foot_y].any(axis=0))[0].mean())
top_y = int(np.where(p0.any(axis=1))[0].min())
mc_info = {"poses": poses, "size": [int(cw), int(my1 - my0)], "foot": [foot_x, foot_y], "stand": foot_y - top_y, "place": MC_FOOT}

json.dump({"size": [W, H], "pieces": info, "crowd": crowd, "front": front, "mc": mc_info},
          open(os.path.join(OUT, "arena_lop.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("  ->", os.path.relpath(OUT, ROOT))

if "--xem" in sys.argv:
    os.makedirs(XEM, exist_ok=True)
    pv = nen.convert("RGBA")
    at = Image.fromarray(atlas, "RGBA")
    for c in crowd:
        ax, ay, aw, ah = c["atlas"]
        pv.alpha_composite(at.crop((ax, ay, ax + aw, ay + ah)), (c["box"][0], c["box"][1]))
    x0, y0, x1, y1 = info["arena_truoc"]
    pv.alpha_composite(Image.open(os.path.join(OUT, "arena_truoc.png")), (x0, y0))
    x0, y0, x1, y1 = info["arena_cong_song"]
    pv.alpha_composite(Image.open(os.path.join(OUT, "arena_cong_song.png")), (x0, y0))
    for name in front:
        x0, y0, x1, y1 = info[name]
        pv.alpha_composite(Image.open(os.path.join(OUT, name + ".png")), (x0, y0))
    mcim = Image.open(os.path.join(OUT, "arena_mc_0.png"))
    sc = 330 / mcim.height
    mcim = mcim.resize((round(mcim.width * sc), round(mcim.height * sc)), Image.LANCZOS)
    pv.alpha_composite(mcim, (int(MC_FOOT[0] - foot_x * sc), int(MC_FOOT[1] - foot_y * sc)))
    pv.convert("RGB").save(os.path.join(XEM, "lop2_xem.jpg"), quality=90)
    pv.convert("RGB").crop((0, 150, W, 1100)).save(os.path.join(XEM, "lop2_xem_tren.jpg"), quality=90)
