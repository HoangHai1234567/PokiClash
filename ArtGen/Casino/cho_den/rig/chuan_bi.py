# Cắt mảnh để rig lão Quạ của Chợ Đen (2026-12-04, người dùng: "phần vạt áo lỗi... có thể rig xương vào làm animation cho nó").
# Đọc tai_ve/goc_rig.png (1024 x 1536, nền xanh lơ, không viền; luot_1_goc_rig.txt) và tai_ve/mat_mieng.png (tờ 4 x 4: 8 mắt + 8 miệng,
# nền trong suốt; luot_2_mat_mieng.txt), ghi atom/images/*.png + atom/geo.json (chỗ đặt left/top trên khung 1024 x 1536, mốc khớp,
# vành 6 túi) và soi/cat_*.png để soi.
# Mảnh (sau -> trước, lớp sau / lớp trước của DealerRig):
#   ao_lung   lót lưng áo sau thân (dựng bằng mã: vân lót chàm của vạt, tối hơn 15 %, viền vàng ở gấu)
#   co        cổ áo đứng tím sau đầu (lấp chỗ cổ + cà vạt che bằng tím sẫm, kéo xuống dưới vạt 20 px)
#   vat_t / vat_p  hai vạt áo mở (mặt lót, túi, viền vàng, mép tím, vai tím tới bàn tay); lấp chỗ bàn tay che; mép trong kéo vào dưới
#             thân 24 px
#   chan_t / chan_p hai ống chân (kéo lên dưới bụng), giay (hai giày + cổ tất, đứng yên)
#   than      cổ + gi lê + bụng đen (lấp chỗ đầu, cà vạt che)
#   no        cà vạt diềm + trâm đỏ
#   dau       đầu đen, mặt TRỐNG (mắt, mày, răng tô đen lại bằng vân đen của đầu), chỏm đầu kéo lên dưới vành mũ
#   mieng_01..08, mat_01..08  từ tờ mắt / miệng, co theo đầu (bộ số 1 khớp đúng mắt / miệng ảnh gốc)
#   mo        mỏ vàng (vẽ đè lên miệng)
#   mu        mũ (chóp, vành, đai đỏ, ngọc), long = lông vũ (vẽ trên chóp), ngoc = ngọc đai mũ (đè gốc lông)
#   tui_0..5  MẶT TRƯỚC 6 túi (lớp trước: món cắm trong túi nằm giữa vạt và mặt trước túi), ban_tay_t / ban_tay_p (lớp trước)
# Chạy: py -3 -I chuan_bi.py
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TV = os.path.join(HERE, "tai_ve")
ATOM = os.path.join(HERE, "atom")
IMG = os.path.join(ATOM, "images")
SOI = os.path.join(HERE, "soi")
os.makedirs(IMG, exist_ok=True)
os.makedirs(SOI, exist_ok=True)
W, H = 1024, 1536
GROUND = 1460          # đáy giày
rng = np.random.default_rng(7)

src = np.asarray(Image.open(os.path.join(TV, "goc_rig.png")).convert("RGB")).astype(np.float32)
border = np.concatenate([src[:8].reshape(-1, 3), src[-8:].reshape(-1, 3), src[:, :8].reshape(-1, 3), src[:, -8:].reshape(-1, 3)])
BG = np.median(border, 0)
dist = np.sqrt(((src - BG) ** 2).sum(2))
alpha = np.clip((dist - 45) / 40, 0, 1)
# khử viền xanh lơ ở mép mềm: tách màu nền ra khỏi điểm ảnh pha
a3 = np.maximum(alpha, 1e-3)[..., None]
col = np.clip((src - (1 - a3) * BG) / a3, 0, 255)
col[alpha <= 0] = 0
# điểm mép mềm lấy màu điểm đặc gần nhất (hết viền xanh lơ ở mép trong vạt, mép chân)
_solid = alpha >= 0.98
_idx = ndimage.distance_transform_edt(~_solid, return_distances=False, return_indices=True)
_edge = ~_solid
col[_edge] = col[_idx[0][_edge], _idx[1][_edge]]
fg = alpha > 0.5

sm = cv2.medianBlur(src.astype(np.uint8), 5).astype(int)
R, G, B = sm[..., 0], sm[..., 1], sm[..., 2]
MX = np.maximum(np.maximum(R, G), B)
black = (MX < 95) & ~(B > R + 30)
purple = (R > G + 25) & (B > G + 20) & (R + B > 180) & ~((B > R + 60))
red = (R > 120) & (G < 95) & (B < 105) & (R > B + 45) & (R > G + 50)
cream = (R > 185) & (G > 160) & (B > 120) & (R >= B - 10)
gold = (R > 185) & (G > 115) & (B < 120) & (R > B + 80)
navy = (B > R + 35) & (B < 175) & (G < 110) & (MX >= 50)
lblue = (B > 160) & (G > 95) & (B > R + 55)
yy, xx = np.mgrid[0:H, 0:W]


def box(x0, y0, x1, y1):
    return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)


def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def largest(m, k=1, min_size=0):
    lab, n = ndimage.label(m)
    if n == 0:
        return m & False
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    keep = [i + 1 for i in np.argsort(sizes)[::-1][:k] if sizes[i] >= min_size]
    return np.isin(lab, keep)


def comp_at(m, x, y):
    lab, _ = ndimage.label(m)
    v = lab[y, x]
    return lab == v if v else m & False


def below_line(pts):
    """Mặt nạ các điểm nằm DƯỚI đường gấp khúc pts (x tăng dần)."""
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    yl = np.interp(np.arange(W), xs, ys)
    return yy > yl[None, :]


def tex_fill(img, mask, patch):
    """Tô vùng mask bằng vân lấy từ patch (x0, y0, x1, y1) của ảnh gốc, lát gương cho khỏi đường nối."""
    x0, y0, x1, y1 = patch
    p = col[y0:y1, x0:x1]
    p2 = np.concatenate([p, p[:, ::-1]], 1)
    p4 = np.concatenate([p2, p2[::-1]], 0)
    ph, pw = p4.shape[:2]
    ty = (yy + 13) % ph
    tx = (xx + 29) % pw
    img[mask] = p4[ty[mask], tx[mask]]


def nearest_fill(img, src_mask, dst_mask):
    """Tô dst_mask bằng màu điểm src_mask gần nhất (chỉ lấy màu của chính mảnh, không lẫn nền / mảnh bên cạnh)."""
    idx = ndimage.distance_transform_edt(~src_mask, return_distances=False, return_indices=True)
    img[dst_mask] = img[idx[0][dst_mask], idx[1][dst_mask]]


def quilt_fill(img, mask, patch, bs=20):
    """Tô vùng mask bằng các ô vân bs x bs lấy ngẫu nhiên trong patch, chồng nửa ô và hoà theo cửa sổ Hann (không lộ vân lặp)."""
    x0, y0, x1, y1 = patch
    pt = col[y0:y1, x0:x1]
    ph, pw = pt.shape[:2]
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return
    win = np.outer(np.hanning(bs + 2)[1:-1], np.hanning(bs + 2)[1:-1]).astype(np.float32)
    acc = np.zeros((H, W, 3), np.float32)
    wsum = np.zeros((H, W), np.float32)
    for by in range(ys.min() - bs // 2, ys.max() + 1, bs // 2):
        for bx in range(xs.min() - bs // 2, xs.max() + 1, bs // 2):
            ya, xa = max(0, by), max(0, bx)
            yb, xb = min(H, by + bs), min(W, bx + bs)
            if ya >= yb or xa >= xb or not mask[ya:yb, xa:xb].any():
                continue
            ry, rx = rng.integers(0, ph - bs), rng.integers(0, pw - bs)
            blk = pt[ry:ry + bs, rx:rx + bs][ya - by:yb - by, xa - bx:xb - bx]
            wv = win[ya - by:yb - by, xa - bx:xb - bx]
            acc[ya:yb, xa:xb] += blk * wv[..., None]
            wsum[ya:yb, xa:xb] += wv
    ok = mask & (wsum > 1e-4)
    img[ok] = acc[ok] / wsum[ok][:, None]


def inpaint(img, mask, r=7):
    u8 = np.clip(img, 0, 255).astype(np.uint8)
    out = cv2.inpaint(u8, mask.astype(np.uint8) * 255, r, cv2.INPAINT_TELEA)
    img[mask] = out[mask]


P = {}


def save(name, rgb, m, a=None, pad=3):
    """Ghi mảnh: màu rgb trên mặt nạ m (alpha mềm a nếu có), cắt khung + lề pad; nhớ left/top."""
    if a is None:
        a = m.astype(np.float32)
    ys, xs = np.nonzero(a > 0.02)
    x0, y0 = max(0, xs.min() - pad), max(0, ys.min() - pad)
    x1, y1 = min(W, xs.max() + pad + 1), min(H, ys.max() + pad + 1)
    rgba = np.dstack([np.clip(rgb[y0:y1, x0:x1], 0, 255), np.clip(a[y0:y1, x0:x1] * 255, 0, 255)]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(IMG, name + ".png"))
    P[name] = {"left": int(x0), "top": int(y0), "w": int(x1 - x0), "h": int(y1 - y0)}


def soft(m, base=None):
    """Alpha của mảnh: mép ngoài lấy alpha khoá nền gốc, mép cắt (giáp mảnh khác) làm mềm 1 px."""
    blur = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7)
    a = np.minimum(blur, alpha if base is None else base)
    return np.where(m, np.maximum(a, np.minimum(alpha, 1.0) * m), a)


# ---------------- lông vũ, mũ, ngọc ----------------
feather = largest(fg & cream & box(280, 15, 478, 184), 1, 300)
feather = ndimage.binary_closing(feather, disk(4)) & box(280, 15, 478, 190)
feather = ndimage.binary_fill_holes(feather)
purple_any = (R - G > 18) & (B - G > 12)       # cả tím sẫm vành sau (lớp "đen" theo độ sáng)
hat = fg & box(268, 60, 722, 318) & (purple | purple_any | red | gold) & ~feather
hat = largest(hat, 1)
hat = ndimage.binary_fill_holes(ndimage.binary_closing(hat, disk(3))) & ~feather
GEM = (455, 171, 25)
gem = (((xx - GEM[0]) ** 2 + (yy - GEM[1]) ** 2) <= GEM[2] ** 2) & fg & (gold | red | cream)
gem = ndimage.binary_fill_holes(ndimage.binary_closing(gem, disk(2)))
hat = hat | gem          # mũ giữ cả ngọc bên dưới mảnh ngọc

# ---------------- đầu, mỏ, mặt trống ----------------
collar_vis = fg & purple & box(325, 330, 705, 455) & ~hat
collar_vis = largest(collar_vis, 2, 400)
head = fg & box(340, 185, 712, 400) & ~hat & ~feather & ~collar_vis
head = comp_at(ndimage.binary_opening(head, disk(1)), 430, 320)
NECK_CUT = 380
head &= yy < NECK_CUT
head = ndimage.binary_fill_holes(head) & ~(purple_any & (yy > 330))   # vệt tím cổ áo dưới cằm
beak_line = [(0, 309), (500, 309), (520, 304), (560, 296), (600, 287), (630, 280), (712, 268), (W, 268)]
beak = head & (gold | ((R > 190) & (G > 120) & (B < 140))) & below_line(beak_line) & box(498, 255, 712, 372)
beak = largest(ndimage.binary_closing(beak, disk(2)), 1)
beak = ndimage.binary_fill_holes(beak)
face_feat = head & box(378, 198, 655, 365) & ~black & ~beak
face_feat = ndimage.binary_dilation(face_feat, disk(2)) & head & ~beak
head_rgb = col.copy()
BLACK_PATCH = (398, 306, 452, 346)        # vân đen sạch của má trái (trên cổ áo, dưới nếp nhăn)
quilt_fill(head_rgb, face_feat | beak, BLACK_PATCH)
# chỏm đầu dưới vành mũ (ẩn), kéo cổ xuống dưới cổ áo một chút
dome = (((xx - 505) / 132.0) ** 2 + ((yy - 228) / 80.0) ** 2 <= 1) & ~head & ndimage.binary_erosion(hat, disk(4))
quilt_fill(head_rgb, dome, BLACK_PATCH)
head_full = head | dome | beak
head_a = soft(head | beak)
head_a = np.maximum(head_a, dome.astype(np.float32))
save("dau", head_rgb, head_full, head_a)
save("mo", col, beak, soft(beak))

# ---------------- cà vạt ----------------
ascot = fg & box(414, 396, 592, 588) & (cream | red | gold | ((R > 150) & (G > 120) & (B > 110)))
ascot = comp_at(ndimage.binary_closing(ascot, disk(3)), 512, 520)
ascot = ndimage.binary_fill_holes(ascot) & fg
save("no", col, ascot, soft(ascot))

# ---------------- cổ áo: cắt theo VÙNG (dải cổ trừ đầu, cổ đen, cà vạt); phân theo màu hụt mất vệt sáp sáng ----------------
COLLAR_Y1 = 453
neck_black = black & box(460, 355, 560, COLLAR_Y1)
collar = fg & box(322, 328, 708, COLLAR_Y1) & ~hat & ~head & ~feather & ~ascot & ~neck_black
collar = largest(ndimage.binary_opening(collar, disk(1)), 2, 300)
collar_vis = collar
# chỗ cổ đen + cà vạt che và phần kéo xuống dưới vạt (ẩn): tím sẫm
hidden = (box(436, 352, 592, 476) | box(332, COLLAR_Y1 - 4, 700, 478)) & ~collar
co_rgb = col.copy()
tex_fill(co_rgb, hidden, (352, 392, 404, 428))
co_rgb[hidden] = co_rgb[hidden] * 0.8
save("co", co_rgb, collar | hidden, np.maximum(soft(collar), hidden.astype(np.float32)))

# ---------------- ranh vạt / thân theo từng hàng ----------------
body_cls = red | black | cream
bl = np.full(H, -1)
br = np.full(H, -1)
for y in range(440, 1000):
    row = body_cls[y] & fg[y]
    for x in range(372, 520):
        if row[x:x + 5].all():
            bl[y] = x
            break
    for x in range(652, 504, -1):
        if row[x - 4:x + 1].all():
            br[y] = x
            break
ok = (bl > 0) & (br > 0)
ys_ok = np.nonzero(ok)[0]
bl_s = ndimage.median_filter(np.interp(np.arange(H), ys_ok, bl[ys_ok]), 9)
br_s = ndimage.median_filter(np.interp(np.arange(H), ys_ok, br[ys_ok]), 9)
# trên mép gi lê (dưới cà vạt) thân chỉ là cột cổ: vai áo tím sẫm lẫn lớp "đen" làm hàng quét lệch ra
bl_s[:505] = np.maximum(bl_s[:505], 455)
br_s[:505] = np.minimum(br_s[:505], 570)

# ---------------- thân, chân, giày ----------------
BELLY = 952
inside = (xx >= bl_s[yy]) & (xx <= br_s[yy])
than = fg & inside & box(380, 355, 650, BELLY) & ~ascot & ~collar & ~head & ~hat & ~(box(322, 328, 708, COLLAR_Y1) & ~neck_black)
than = largest(ndimage.binary_opening(than, disk(1)), 1)
than = ndimage.binary_fill_holes(than)
than_rgb = col.copy()
neck = box(466, 330, 552, 470) & ~than
tex_fill(than_rgb, neck, (474, 384, 540, 404))
under_ascot = ascot & ~than
inpaint(than_rgb, under_ascot, 9)
than_full = than | neck | under_ascot
save("than", than_rgb, than_full, np.maximum(soft(than), (neck | under_ascot).astype(np.float32)))

legs = fg & black & box(430, 930, 600, 1345)
leg_t = largest(legs & (xx < 512), 1)
leg_p = largest(legs & (xx >= 510), 1)
for name, lm in (("chan_t", leg_t), ("chan_p", leg_p)):
    ys, xs = np.nonzero(lm & box(0, 960, W, 980))
    ext = box(xs.min(), 880, xs.max() + 1, 975) & ~lm
    rgb = col.copy()
    tex_fill(rgb, ext, (xs.min(), 1100, xs.max() + 1, 1180))
    save(name, rgb, lm | ext, np.maximum(soft(lm), ext.astype(np.float32)))

shoes = fg & (yy >= 1316) & box(340, 1316, 690, H)
shoes = comp_at(shoes, 440, 1420) | comp_at(shoes, 590, 1420)   # "2 mảng lớn nhất" từng lấy nhầm góc gấu vạt phải
save("giay", col, shoes, soft(shoes))

# ---------------- bàn tay ----------------
hands = {}
for name, bx in (("ban_tay_t", (58, 372, 218, 498)), ("ban_tay_p", (802, 372, 966, 498))):
    hm = fg & box(*bx) & (cream | ((R > 150) & (G > 130) & (B > 110) & (MX - np.minimum(np.minimum(R, G), B) < 70)))
    hm = largest(ndimage.binary_closing(hm, disk(3)), 1)
    hm = ndimage.binary_fill_holes(hm) & fg
    hands[name] = hm
    save(name, col, hm, soft(hm))

# ---------------- hai vạt áo ----------------
taken = hat | feather | collar_vis | head | beak | ascot | than | leg_t | leg_p | shoes | hands["ban_tay_t"] | hands["ban_tay_p"]
flap = {}
for side, cond, hand in (("vat_t", xx < bl_s[yy], "ban_tay_t"), ("vat_p", xx > br_s[yy], "ban_tay_p")):
    fm = fg & cond & (yy > 380) & (yy < 1400) & ~taken
    fm = largest(ndimage.binary_opening(fm, disk(1)), 1)
    fm = ndimage.binary_fill_holes(fm)
    rgb = col.copy()
    # chỗ bàn tay che (góc trên ngoài): lấp bằng màu xung quanh trong bao lồi vạt + tay
    hull_src = (fm | hands[hand]).astype(np.uint8)
    cnts, _ = cv2.findContours(hull_src, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = np.zeros((H, W), np.uint8)
    cv2.fillPoly(hull, [cv2.convexHull(np.vstack(cnts))], 1)
    cnts, _ = cv2.findContours(fm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = np.zeros((H, W), np.uint8)
    cv2.fillPoly(hull, [cv2.convexHull(np.vstack(cnts))], 1)
    under = hands[hand] & hull.astype(bool) & ~fm          # góc vạt dưới bàn tay (trong bao lồi của riêng vạt)
    # mép trong kéo vào dưới thân 24 px
    if side == "vat_t":
        tuck = (xx >= bl_s[yy]) & (xx < bl_s[yy] + 24) & (yy > 505) & (yy < BELLY)
    else:
        tuck = (xx <= br_s[yy]) & (xx > br_s[yy] - 24) & (yy > 505) & (yy < BELLY)
    tuck &= ~fm
    nearest_fill(rgb, fm, under | tuck)
    full = fm | under | tuck
    flap[side] = (fm, full, rgb)
    save(side, rgb, full, np.maximum(soft(fm), (under | tuck).astype(np.float32)))

# ---------------- mặt trước 6 túi (cắt từ vạt) ----------------
tui_info = []
for side in ("vat_t", "vat_p"):
    fm, full, rgb = flap[side]
    m = lblue & fm
    m = ndimage.binary_opening(m, disk(2))
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    keep = [i + 1 for i in np.argsort(sizes)[::-1][:3]]
    regs = []
    for k in keep:
        reg = ndimage.binary_closing(lab == k, structure=disk(5))
        ys, xs = np.nonzero(reg)
        bx0, bx1 = xs.min(), xs.max()
        tops = {}
        for x in range(bx0, bx1 + 1):
            cidx = np.nonzero(reg[:, x])[0]
            if len(cidx) == 0:
                continue
            y = cidx.max()
            gap = 0
            top = y
            while y > cidx.min() - 1 and gap <= 3:
                if reg[y, x]:
                    top = y
                    gap = 0
                else:
                    gap += 1
                y -= 1
            tops[x] = (top, cidx.max())
        mid = [tops[x][0] for x in tops if bx0 + 0.1 * (bx1 - bx0) <= x <= bx1 - 0.1 * (bx1 - bx0)]
        lim = min(mid) - 10
        front = np.zeros_like(reg)
        for x, (t, b2) in tops.items():
            front[max(t, lim): b2 + 1, x] = True
        front = ndimage.binary_dilation(front, disk(3)) & fm
        ys, xs = np.nonzero(front)
        regs.append((ys.min(), front))
    regs.sort(key=lambda r: r[0])
    for front in [r[1] for r in regs]:
        i = len(tui_info)
        save(f"tui_{i}", rgb, front, soft(front, base=np.ones_like(alpha)))
        ys, xs = np.nonzero(front)
        cx = int((xs.min() + xs.max()) // 2)
        rim = int(np.nonzero(front[:, cx])[0].min())
        tui_info.append({"x0": int(xs.min()), "x1": int(xs.max()), "y0": int(ys.min()), "y1": int(ys.max()), "cx": cx, "rim": rim})
        print(f"túi {i}: x {xs.min()}–{xs.max()} y {ys.min()}–{ys.max()} vành giữa {rim}")

# ---------------- lót lưng áo (dựng bằng mã) ----------------
LUNG_TOP, LUNG_HEM = 452, 1358
# trải từ mép trong vạt trái tới mép trong vạt phải (lấn dưới mỗi vạt 40 px: vạt đung đưa không hở); mép trong đo trên mặt nạ vạt nhìn thấy
def inner_edge(fm, y, left):
    xs = np.nonzero(fm[y])[0]
    xs = xs[(xs < 512) if left else (xs > 512)]
    return (xs.max() if left else xs.min()) if len(xs) else (400 if left else 624)


fl, fr = flap["vat_t"][0], flap["vat_p"][0]
pts_l = [(inner_edge(fl, y, True) - 40, y) for y in range(LUNG_TOP + 20, LUNG_HEM - 20, 40)]
pts_r = [(inner_edge(fr, y, False) + 40, y) for y in range(LUNG_TOP + 20, LUNG_HEM - 20, 40)]
poly = np.array([(pts_l[0][0], LUNG_TOP), (pts_r[0][0], LUNG_TOP)] + pts_r + [(pts_r[-1][0], LUNG_HEM - 8), (512, LUNG_HEM + 2),
                 (pts_l[-1][0], LUNG_HEM - 8)] + pts_l[::-1], np.int32)
lung = np.zeros((H, W), np.uint8)
cv2.fillPoly(lung, [poly], 1)
lung = lung.astype(bool)
lung_rgb = np.zeros_like(col)
LINING_PATCH = (300, 1026, 380, 1066)
quilt_fill(lung_rgb, lung, LINING_PATCH, bs=24)
lung_rgb[lung] *= 0.82
hem = lung & ~ndimage.binary_erosion(lung, disk(9)) & (yy > LUNG_HEM - 40)
tex_fill(lung_rgb, hem, (180, 1338, 240, 1350))
save("ao_lung", lung_rgb, lung, cv2.GaussianBlur(lung.astype(np.float32), (0, 0), 0.7))

# ---------------- mắt / miệng ----------------
mm = np.asarray(Image.open(os.path.join(TV, "mat_mieng.png")).convert("RGBA")).astype(np.float32)
mal = np.clip((mm[..., 3] - 90) / 110, 0, 1)
CW, CH = 256, 384


def cell(r, c):
    a = mal[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW]
    rgb = mm[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW, :3]
    ys, xs = np.nonzero(a > 0.05)
    return rgb, a, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)


# bộ số 1 khớp ảnh gốc: mắt theo khung vàng của hai mắt, miệng theo khung răng (đo trên ảnh gốc)
base_eye = head & (gold | ((R > 200) & (G > 140) & (B < 120))) & ~beak & box(440, 200, 626, 312) & ~below_line(beak_line)
ys, xs = np.nonzero(base_eye)
EYE_BOX = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
base_teeth = head & cream & box(440, 290, 610, 365)
ys, xs = np.nonzero(base_teeth)
TEETH_BOX = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
print("khung mắt gốc", EYE_BOX, "khung răng gốc", TEETH_BOX)
rgb1, a1, _ = cell(0, 0)
yel = (a1 > 0.5) & (rgb1[..., 0] > 200) & (rgb1[..., 1] > 140) & (rgb1[..., 2] < 120)
ys, xs = np.nonzero(yel)
s_eye = (EYE_BOX[2] - EYE_BOX[0]) / (xs.max() + 1 - xs.min())
eye_anchor = (xs.min(), ys.min())
rgbm, am, _ = cell(2, 0)
wt = (am > 0.5) & (rgbm[..., 0] > 200) & (rgbm[..., 1] > 190) & (rgbm[..., 2] > 170)
ys, xs = np.nonzero(wt)
s_mouth = (TEETH_BOX[2] - TEETH_BOX[0]) / (xs.max() + 1 - xs.min())
mouth_anchor = (xs.min(), ys.min())
print(f"tỉ lệ mắt {s_eye:.3f}, miệng {s_mouth:.3f}")
FACE = {}
REF = {}
for kind, rows, s, anc, base in (("mat", (0, 1), s_eye, eye_anchor, EYE_BOX), ("mieng", (2, 3), s_mouth, mouth_anchor, TEETH_BOX)):
    k = 0
    for r in rows:
        for c in range(4):
            k += 1
            rgb, a, bb = cell(r, c)
            x0, y0, x1, y1 = bb
            cx0, cy0 = x0, y0                   # khung sát nét
            x0, y0 = max(0, x0 - 3), max(0, y0 - 3)
            x1, y1 = min(CW, x1 + 3), min(CH, y1 + 3)
            crop = np.dstack([rgb[y0:y1, x0:x1], a[y0:y1, x0:x1] * 255]).clip(0, 255).astype(np.uint8)
            im = Image.fromarray(crop, "RGBA")
            nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
            im = im.resize((nw, nh), Image.LANCZOS)
            name = f"{kind}_{k:02d}"
            im.save(os.path.join(IMG, name + ".png"))
            left = base[0] + (x0 - anc[0]) * s
            top = base[1] + (y0 - anc[1]) * s
            if kind == "mieng":
                tight_l = base[0] + (cx0 - anc[0]) * s       # góc trái trên khung sát nét theo neo của ô
                tight_t = base[1] + (cy0 - anc[1]) * s
                if k == 1:
                    REF["l"], REF["t"] = tight_l, tight_t
                else:
                    tw, th = (bb[2] - bb[0]) * s, (bb[3] - bb[1]) * s
                    if k in (5, 8):
                        want_l, want_t = REF["l"] - 4, REF["t"] + 24
                    elif k == 6:
                        want_l, want_t = REF["l"] + 34 - tw / 2, REF["t"] + 38 - th / 2
                    else:
                        want_l, want_t = REF["l"], REF["t"]
                    left += want_l - tight_l
                    top += want_t - tight_t
            P[name] = {"left": int(round(left)), "top": int(round(top)), "w": nw, "h": nh}
            FACE[name] = P[name]

# mũ, lông vũ, ngọc (ghi trước geo.json)
save("mu", col, hat, soft(hat))
save("long", col, feather, soft(feather))
save("ngoc", col, gem, soft(gem))

# mắt nhắm (05) và nheo cười (06): nét mí đen chìm trên mặt đen -> tô màu oải hương như lông mày
for name in ("mat_05", "mat_06"):
    pth = os.path.join(IMG, name + ".png")
    im = np.asarray(Image.open(pth).convert("RGBA")).astype(np.float32)
    mxc = im[..., :3].max(2)
    k = np.clip((140 - mxc) / 80, 0, 1) * (im[..., 3] > 20)
    lav = np.array([196, 176, 222], np.float32)
    im[..., :3] = im[..., :3] * (1 - k[..., None]) + lav * k[..., None]
    Image.fromarray(im.clip(0, 255).astype(np.uint8), "RGBA").save(pth)

# ---------------- mốc khớp (px ảnh gốc) ----------------
J = {
    "move": (512, GROUND), "hip": (512, 905), "bung": (512, 800), "nguc": (512, 560), "neck": (512, 410), "head": (505, 330),
    "mu": (488, 205), "long1": (452, 168), "long2": (392, 104), "long_tip": (318, 40), "mat": (540, 262), "mieng": (520, 330),
    "mo": (560, 305), "no": (512, 448), "co": (512, 430),
    "vai_t": (432, 458), "tay_t": (138, 440), "vai_p": (592, 458), "tay_p": (884, 442),
    "chan_t": (476, 930), "chan_p": (538, 930), "giay": (512, 1400),
}
# chuỗi vạt: gốc mỗi đốt ở khe giữa hai túi (túi nằm trọn trong một đốt), đốt cuối là gấu
for side, xc in (("t", 250), ("p", 772)):
    J[f"vat_{side}1"] = (xc, 470)
    J[f"vat_{side}2"] = (xc, 780)
    J[f"vat_{side}3"] = (xc, 1040)
    J[f"vat_{side}4"] = (xc, 1300)
    J[f"vat_{side}_end"] = (xc, 1372)
geo = {"canvas": [W, H], "ground": GROUND, "parts": P, "J": J, "tui": tui_info, "bl": [float(v) for v in bl_s], "br": [float(v) for v in br_s]}
json.dump(geo, open(os.path.join(ATOM, "geo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- ảnh soi: ghép lại theo thứ tự lớp ----------------
ORDER = ["ao_lung", "co", "vat_t", "vat_p", "chan_t", "chan_p", "giay", "than", "no", "dau", "mieng_01", "mat_01", "mo", "mu",
         "long", "ngoc", "tui_0", "tui_1", "tui_2", "tui_3", "tui_4", "tui_5", "ban_tay_t", "ban_tay_p"]


def compose(order, bgc=(58, 208, 255)):
    canvas = Image.new("RGBA", (W, H), bgc + (255,))
    for n in order:
        p = P[n]
        canvas.alpha_composite(Image.open(os.path.join(IMG, n + ".png")), (p["left"], p["top"]))
    return canvas


compose(ORDER).convert("RGB").save(os.path.join(SOI, "cat_ghep.png"))
compose(ORDER, (255, 0, 255)).convert("RGB").save(os.path.join(SOI, "cat_ghep_hong.png"))
# từng mảnh rời trên nền hồng (soi vùng lấp)
for grp, names in (("than", ["ao_lung", "co", "than", "chan_t", "chan_p", "giay", "no"]), ("dau", ["dau", "mo", "mu", "long", "ngoc"]),
                   ("vat", ["vat_t", "vat_p"]), ("truoc", ["tui_0", "tui_1", "tui_2", "tui_3", "tui_4", "tui_5", "ban_tay_t", "ban_tay_p"])):
    compose(names, (255, 0, 255)).convert("RGB").save(os.path.join(SOI, f"cat_{grp}.png"))
# mặt: 8 mắt x 8 miệng trên đầu trống
sheet = Image.new("RGB", (4 * 360, 4 * 300), (58, 208, 255))
for i in range(8):
    o = compose(["dau", f"mieng_{i + 1:02d}", f"mat_{i + 1:02d}", "mo", "mu"])
    sheet.paste(o.crop((330, 120, 720, 420)).convert("RGB").resize((360, 277)), ((i % 4) * 360, (i // 4) * 300))
sheet.save(os.path.join(SOI, "cat_mat.png"))
print("xong", len(P), "mảnh")
