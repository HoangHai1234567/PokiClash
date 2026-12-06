# -*- coding: utf-8 -*-
"""NẮN THẲNG khung UI vẽ tay (người dùng 2026-12-06: "làm 1 bản nữa nét thẳng đẹp bình thường để tôi so sánh", rồi chọn "cách 2": mọi khung UI).
Mỗi sprite khung (bản vẽ tay, mép run) -> <tên>_thang.png cùng thư mục, cùng cỡ, cùng chỗ cắt 9 phần; game đổi giữa hai bản bằng
FrameSkin (UI/Kit/FrameSkin.cs) theo công tắc "Viền ô nét thẳng" ở Sổ tay. Cách nắn:
  1. khớp một hình chuẩn vào mép ngoài: chữ nhật bo góc (mép mỗi cạnh = trung vị dọc giữa cạnh, bán kính đo theo đường chéo góc),
     viên thuốc, hoặc elip (tròn);
  2. lớp viền (từ mép ngoài vào tới hết nét mực trong cùng, D_in) lấy theo TRUNG VỊ của từng cạnh theo độ sâu, vẽ lại đều theo
     khoảng cách tới hình chuẩn (vẽ to 4 lần rồi thu nhỏ cho mượt); góc trộn hai cạnh kề theo góc;
  3. ruột (sâu hơn D_in) giữ nguyên ảnh gốc (vân sáp, hoa văn, dải tối, chuyển màu); dải sát viền (rộng m, chỗ mép mực run lấn vào)
     lấy đối xứng gương từ phía trong cho liền vân.
Sprite mã hoá kênh sk_* (shader UIInkBoil: R tô, G mực, B vùng sáp, A phủ) nắn y như ảnh màu: mực = G > 0,5. Tên bản thẳng giữ tiền tố
sk_ để game vẫn nhận là ảnh mã hoá (Sketch.IsEncoded).
    py -3 -I ArtGen/UIKit/nan_thang.py                 # nắn cả danh sách DS
    py -3 -I ArtGen/UIKit/nan_thang.py vien nut_gia    # chỉ vài tên
    py -3 -I ArtGen/UIKit/nan_thang.py --xem           # thêm tờ so sánh ArtGen/UIKit/out/nan_thang_xem.png
    py -3 -I ArtGen/UIKit/nan_thang.py --thu --xem     # thử: ảnh ra ArtGen/UIKit/out/thu, không ghi vào Assets
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
ART = os.path.join(PROJ, "Assets", "03 Art")
SS = 4  # vẽ to

# (đường dẫn trong 03 Art, kiểu hình, tuỳ chọn): kiểu "rr" chữ nhật bo góc, "pill" viên thuốc, "oval" elip
DS = [
    ("Shop/v3/vien.png", "pill", {}),
    ("Shop/v3/nut_gia.png", "rr", {"dins": {1: 25}}),
    ("Shop/v3/nut_gia_an.png", "rr", {"dins": {1: 25}}),
    ("Shop/v3/to_toi.png", "rr", {}),
    ("Shop/v3/o_nen.png", "rr", {"band": True}),
    ("Shop/v3/o_tron.png", "rr", {}),
    ("Shop/v3/o_tron_nut.png", "rr", {"band": True}),
    ("Shop/v3/o_mon.png", "rr", {"band": True}),
    ("Shop/v3/muc_bang.png", "rr", {}),
    ("Shop/v3/muc_chon.png", "rr", {}),
    ("Shop/v3/vien_o_chuoi.png", "rr", {}),
    # dải sáp đen đáy chạm viền: không phải mực lạc; mép trái / phải dừng vòng viền ở lõi mực (trung vị giữa cạnh là nền sáng, xuống đáy thành vạch sáng)
    ("Shop/v3/the_nen.png", "rr", {"no_clear": True, "dins": {2: 7.3, 3: 8.5}}),
    ("Shop/v3/o_san_nen.png", "rr", {}),
    # dải đáy ô có chữ: cắt theo lòng ô bản thẳng (nen_bo_thang: lùi 25, góc 64 - 25)
    ("Shop/v3/o_san_day.png", "band_rr", {"box": (25, 25, 295, 295), "r": 39}),
    ("Shop/v3/vien_cot.png", "line_v", {}),
    # dải giá trị đuôi én: trên, phải, dưới, nửa dưới mép trái (đi lên tới khấc), nửa trên mép trái (khấc lên góc trên trái)
    ("Shop/v3/nhan_gia_tri.png", "poly", {"edges": [("top", 0.15, 0.9), ("right", 0.25, 0.75), ("bottom", 0.15, 0.9),
                                                    ("left", 0.58, 0.9), ("left", 0.1, 0.42)], "T": 20, "limit": 9}),
    # nửa phải thẻ: cạnh trên, phải, dưới, cạnh trái xiên; góc bo nhẹ
    ("Shop/v3/the_phai.png", "poly", {"edges": [("top", 0.62, 0.95), ("right", 0.2, 0.8), ("bottom", 0.55, 0.95),
                                                ("left", 0.2, 0.8)], "r": 8, "ss": 2, "T": 30, "mask": True}),
    ("Baked/Sketch/sk_PanelThin.png", "rr", {}),
    ("Baked/Sketch/sk_Pill.png", "pill", {}),
    ("Baked/Sketch/sk_Panel.png", "rr", {}),
    ("Baked/Sketch/sk_PanelFlat.png", "rr", {}),
    ("Baked/Sketch/sk_Button.png", "rr", {}),
    ("Baked/Sketch/sk_ButtonPressed.png", "rr", {}),
    ("Baked/Sketch/sk_CardFrame.png", "rr", {}),
    ("Baked/Sketch/sk_BarTrack.png", "rr", {}),
    ("Baked/Sketch/sk_BarFill.png", "rr", {}),
    ("Baked/Sketch/sk_BarFillTron.png", "rr", {}),
    ("Baked/Sketch/sk_Stick.png", "pill", {"flat": True}),
    ("Baked/Sketch/sk_Round.png", "oval", {}),
    ("Baked/Sketch/sk_RoundPressed.png", "oval", {}),
    ("Baked/Sketch/sk_Dot.png", "oval", {}),
    ("Baked/Sketch/sk_InkDot.png", "oval", {}),
]


def load(path):
    im = Image.open(path).convert("RGBA")
    return np.asarray(im).astype(np.float64) / 255.0


def premul(a):
    p = a.copy()
    p[..., :3] *= p[..., 3:4]
    return p


def unpremul(p):
    a = p.copy()
    al = a[..., 3:4]
    a[..., :3] = np.where(al > 1e-4, a[..., :3] / np.maximum(al, 1e-4), 0)
    return np.clip(a, 0, 1)


def bilinear(img, x, y):
    """img HxWxC, x,y mảng toạ độ tâm điểm ảnh (0 = tâm điểm đầu); ngoài ảnh = 0."""
    H, W = img.shape[:2]
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]
    out = np.zeros(x.shape + (img.shape[2],))
    for dy, wy in ((0, 1 - fy), (1, fy)):
        for dx, wx in ((0, 1 - fx), (1, fx)):
            xi, yi = x0 + dx, y0 + dy
            ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
            v = np.zeros(x.shape + (img.shape[2],))
            v[ok] = img[yi[ok], xi[ok]]
            out += v * wx * wy
    return out


def nearest(img, x, y):
    """điểm ảnh chứa toạ độ mép (x, y); ngoài ảnh = 0."""
    H, W = img.shape[:2]
    xi = np.floor(x).astype(int)
    yi = np.floor(y).astype(int)
    ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
    out = np.zeros(x.shape + (img.shape[2],))
    out[ok] = img[yi[ok], xi[ok]]
    return out


def clean_outside(ts, prof):
    """ngoài hình chuẩn là trong suốt (mép run lấn ra ngoài không được để lại vệt mờ)."""
    prof = prof.copy()
    prof[ts < 0] = 0
    return prof


# ---------- hình chuẩn ----------

def fit_box(alpha, rx=None, ry=None):
    """mép ngoài 4 cạnh (toạ độ mép, đơn vị điểm ảnh, 0 = mép trái ảnh): trung vị vị trí điểm phủ đầu tiên dọc phần thẳng của mỗi cạnh.
    rx / ry: đoạn đo trên cạnh ngang / dọc (cặp phân số); mặc định 40–60 %."""
    H, W = alpha.shape
    al = alpha > 0.5

    def edge(lines, rev):
        v = []
        for ln in lines:
            idx = np.nonzero(ln[::-1] if rev else ln)[0]
            if len(idx):
                v.append(idx[0])
        return float(np.median(v)) if v else 0.0

    rx = rx or (0.4, 0.6)
    ry = ry or (0.4, 0.6)
    xs = range(int(W * rx[0]), max(int(W * rx[1]), int(W * rx[0]) + 1))
    ys = range(int(H * ry[0]), max(int(H * ry[1]), int(H * ry[0]) + 1))
    top = edge([al[:, x] for x in xs], False)
    bot = H - edge([al[:, x] for x in xs], True)
    lef = edge([al[y, :] for y in ys], False)
    rig = W - edge([al[y, :] for y in ys], True)
    return lef, top, rig, bot


def fit_rr(alpha, pill):
    """chữ nhật bo góc: đo thô ở giữa cạnh, ước bán kính, rồi đo lại trên cả phần thẳng của cạnh (bỏ góc)."""
    H, W = alpha.shape
    box = fit_box(alpha)
    x0, y0, x1, y1 = box
    r = min(x1 - x0, y1 - y0) / 2 if pill else fit_radius(alpha, box)

    def span(a, b, n):
        lo, hi = (a + r + 2) / n, (b - r - 2) / n
        return (lo, hi) if hi - lo > 6 / n else (0.45, 0.55)

    box = fit_box(alpha, span(x0, x1, W), span(y0, y1, H))
    x0, y0, x1, y1 = box
    r = min(x1 - x0, y1 - y0) / 2 if pill else fit_radius(alpha, box)
    return box, r


def fit_radius(alpha, box):
    x0, y0, x1, y1 = box
    al = alpha > 0.5
    H, W = alpha.shape
    ks = []
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1 - 1, y0, -1, 1), (x0, y1 - 1, 1, -1), (x1 - 1, y1 - 1, -1, -1)):
        for k in range(0, int(min(x1 - x0, y1 - y0) / 2)):
            xi, yi = int(round(cx + sx * k)), int(round(cy + sy * k))
            if 0 <= xi < W and 0 <= yi < H and al[yi, xi]:
                ks.append(k)
                break
    k = float(np.median(ks)) if ks else 0.0
    r = (k + 0.5) / (1 - 1 / math.sqrt(2))
    return min(r, (x1 - x0) / 2, (y1 - y0) / 2)


def geom_rr(box, r, X, Y):
    """độ sâu vào trong (dương = trong hình) tới chữ nhật bo góc, pháp tuyến hướng vào, cạnh (0 trên, 1 dưới, 2 trái, 3 phải) và trọng
    số cạnh ngang (trên/dưới) để trộn góc. X, Y toạ độ tâm điểm ảnh."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    px, py = X - cx, Y - cy
    qx, qy = np.abs(px) - (hx - r), np.abs(py) - (hy - r)
    ox, oy = np.maximum(qx, 0), np.maximum(qy, 0)
    outside = np.sqrt(ox * ox + oy * oy) + np.minimum(np.maximum(qx, qy), 0) - r
    depth = -outside
    corner = (qx > 0) & (qy > 0)
    ln = np.sqrt(ox * ox + oy * oy) + 1e-9
    # pháp tuyến hướng vào: ở góc theo bán kính, ở cạnh theo trục
    nx = np.where(corner, -ox / ln * np.sign(px), np.where(qx > qy, -np.sign(px), 0.0))
    ny = np.where(corner, -oy / ln * np.sign(py), np.where(qx > qy, 0.0, -np.sign(py)))
    wh = np.where(corner, np.arctan2(oy, ox) / (math.pi / 2), np.where(qx > qy, 0.0, 1.0))  # 1 = cạnh trên/dưới
    vside = np.where(py < 0, 0, 1)
    hside = np.where(px < 0, 2, 3)
    return depth, nx, ny, wh, vside, hside


def geom_oval(c, ab, X, Y):
    cx, cy = c
    a, b = ab
    dx, dy = (X - cx) / a, (Y - cy) / b
    rho = np.sqrt(dx * dx + dy * dy) + 1e-9
    reff = (a + b) / 2
    depth = (1 - rho) * reff
    nx = -dx / rho
    ny = -dy / rho
    return depth, nx, ny


def fit_oval(alpha):
    H, W = alpha.shape
    ys, xs = np.nonzero(alpha > 0.5)
    cx, cy = (alpha * np.arange(W)[None, :]).sum() / alpha.sum() + 0.5, (alpha * np.arange(H)[:, None]).sum() / alpha.sum() + 0.5
    w = xs.max() - xs.min() + 1
    h = ys.max() - ys.min() + 1
    area = alpha.sum()
    k = math.sqrt(area / (math.pi * (w / 2) * (h / 2)))  # bbox phình vì run: co về đúng diện tích
    return (cx, cy), (w / 2 * k, h / 2 * k)


# ---------- lớp viền theo độ sâu ----------

STEP = 0.25


def side_profile(P, box, side, T):
    """trung vị (premultiplied RGBA) theo độ sâu t = -2..T (bước STEP) dọc giữa một cạnh."""
    x0, y0, x1, y1 = box
    ts = np.arange(-2, T + 1e-6, STEP)
    if side in (0, 1):
        along = np.arange(x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75, 0.5)
        if side == 0:
            Y = y0 + ts[:, None]
        else:
            Y = y1 - ts[:, None]
        X = along[None, :] + 0 * Y
        Yg = Y + 0 * X
    else:
        along = np.arange(y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.75, 0.5)
        if side == 2:
            X = x0 + ts[:, None]
        else:
            X = x1 - ts[:, None]
        Yg = along[None, :] + 0 * X
        X = X + 0 * Yg
    S = nearest(P, X, Yg)  # điểm ảnh chứa điểm đo (lấy gần nhất cho nét sắc; khử răng cưa nhờ vẽ to)
    return ts, clean_outside(ts, np.median(S, axis=1))


def oval_profile(P, c, ab, T):
    ts = np.arange(-2, T + 1e-6, STEP)
    ang = np.linspace(0, 2 * math.pi, 360, endpoint=False)
    a, b = ab
    reff = (a + b) / 2
    rho = 1 - ts / reff
    X = c[0] + np.cos(ang)[None, :] * a * rho[:, None]
    Y = c[1] + np.sin(ang)[None, :] * b * rho[:, None]
    S = nearest(P, X, Y)
    return ts, clean_outside(ts, np.median(S, axis=1))


def is_ink(prof, encoded, interior_lum):
    rgb = prof[:, :3] / np.maximum(prof[:, 3:4], 1e-4)
    if encoded:
        return (rgb[:, 1] > 0.5) & (prof[:, 3] > 0.5)
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    return (prof[:, 3] > 0.6) & (lum < min(0.43, interior_lum * 0.6))


def inner_depth(ts, prof, encoded, interior_lum, limit):
    """độ sâu hết nét mực trong cùng (trong giới hạn limit). Mực còn kéo dài qua limit (dải tối của ruột chạm viền, như dải đáy o_nen)
    thì trả None: cạnh đó lấy theo các cạnh khác."""
    ink_all = is_ink(prof, encoded, interior_lum)
    ink = ink_all & (ts <= limit)
    if ink.any():
        at = np.searchsorted(ts, limit)
        if at < len(ts) and ink_all[min(at, len(ts) - 1)] and ink_all[max(at - 1, 0)]:
            return None
        last = ts[np.nonzero(ink)[0].max()]
        return last + 1.0
    full = np.nonzero((prof[:, 3] > 0.97) & (ts >= 0))[0]
    return (ts[full[0]] if len(full) else 2.0) + 1.0


def lookup(ts, prof, d):
    """giá trị lớp viền ở độ sâu d (mảng), nội suy tuyến tính."""
    i = np.clip((d - ts[0]) / STEP, 0, len(ts) - 1.001)
    i0 = np.floor(i).astype(int)
    f = (i - i0)[..., None]
    return prof[i0] * (1 - f) + prof[i0 + 1] * f


def interior_lum_of(A, encoded):
    H, W = A.shape[:2]
    c = A[int(H * 0.35):int(H * 0.65), int(W * 0.35):int(W * 0.65)]
    c = c[c[..., 3] > 0.9]
    if not len(c):
        return 1.0
    if encoded:
        return float(np.median(c[:, 0]))
    return float(np.median(c[:, :3] @ np.array([0.299, 0.587, 0.114])))


def wobble_of(alpha, box):
    """biên độ run ước theo độ lệch mép ngoài quanh trung vị (điểm ảnh)."""
    H, W = alpha.shape
    al = alpha > 0.5
    x0, y0, x1, y1 = box
    dev = []
    for x in range(int(x0 + (x1 - x0) * 0.25), int(x0 + (x1 - x0) * 0.75)):
        idx = np.nonzero(al[:, x])[0]
        if len(idx):
            dev += [abs(idx[0] - y0), abs((idx[-1] + 1) - y1)]
    for y in range(int(y0 + (y1 - y0) * 0.25), int(y0 + (y1 - y0) * 0.75)):
        idx = np.nonzero(al[y, :])[0]
        if len(idx):
            dev += [abs(idx[0] - x0), abs((idx[-1] + 1) - x1)]
    return float(np.percentile(dev, 95)) if dev else 1.0


def ink_clear(inner, d1, din, m, encoded, ilum, A, opt):
    """mực lạc trong ruột sát viền (chỗ góc vẽ tay phình sâu hơn góc chuẩn, bị lấy gương vào): thay bằng màu ruột trung vị.
    Chỉ xét dải [D_in, D_in + 4m]; ảnh có dải tối đáy (band) thì band_fix tô lại sau."""
    H, W = A.shape[:2]
    if opt.get("no_clear"):  # ảnh có mảng tối thật sát mép (the_phai: dải sáp đen đáy), không phải mực lạc
        return inner
    a = inner[..., 3:4]
    rgb = inner[..., :3] / np.maximum(a, 1e-4)
    if encoded:
        ink = rgb[..., 1] > 0.25
    else:
        ink = (rgb @ np.array([0.299, 0.587, 0.114])) < min(0.43, ilum * 0.6)
    near = (d1 >= din - 0.5) & (d1 < din + 4 * m)
    bad = (ink & near & (a[..., 0] > 0.3))
    if not bad.any():
        return inner
    c = A[int(H * 0.3):int(H * 0.7), int(W * 0.3):int(W * 0.7)].reshape(-1, 4)
    c = c[c[:, 3] > 0.9]
    if not len(c):
        return inner
    med = np.median(c, axis=0)
    med[:3] *= med[3]
    out = inner.copy()
    out[bad] = med
    return out


def band_fix(A, P, inner, Y1, mask, encoded, ilum):
    """dải tối đáy ô (o_nen, o_mon...): mép trên của dải là đường ngang thẳng ở trung vị, dưới mép tô màu trung vị của dải."""
    H, W = A.shape[:2]
    rgb = A[..., :3]
    dark = (A[..., 1] > 0.5) if encoded else ((rgb @ np.array([0.299, 0.587, 0.114])) < min(0.3, ilum * 0.5))
    dark &= A[..., 3] > 0.9
    ys = []
    for x in range(int(W * 0.3), int(W * 0.7)):
        col = dark[H // 2:, x]
        run = np.convolve(col.astype(int), np.ones(5, int), "valid") == 5
        idx = np.nonzero(run)[0]
        if len(idx):
            ys.append(H // 2 + idx[0])
    if not ys:
        return inner
    yb = float(np.median(ys))
    z = max(3.0, float(np.percentile(ys, 95) - np.percentile(ys, 5)) + 2)  # biên độ run của mép dải
    region = P[int(yb) + 4:int(H * 0.97), int(W * 0.3):int(W * 0.7)].reshape(-1, 4)
    region = region[region[:, 3] > 0.95]
    if not len(region):
        return inner
    col = np.median(region, axis=0)
    # phủ cả phần chuyển tiếp mực -> ruột (mask: sâu hơn D_in - 1,25) để không còn vạch sáng giữa nét mực và dải; giữ độ phủ của ảnh
    # trên mép dải trong khoảng run (yb - z .. yb): lấy gương ảnh gốc qua đường yb - z để xoá phần dải gốc nhô lên
    X1 = np.mgrid[0:H, 0:W][1] + 0.5
    zone = (Y1 >= yb - z) & (Y1 < yb) & mask
    if zone.any():
        ysrc = 2 * (yb - z) - Y1
        refl = bilinear(P, X1 - 0.5, ysrc - 0.5)
        inner = np.where(zone[..., None], refl * (inner[..., 3:4] / np.maximum(refl[..., 3:4], 1e-4)), inner)
    cov = np.clip(Y1 - yb + 0.5, 0, 1)[..., None] * mask[..., None]
    a = inner[..., 3:4]
    return inner * (1 - cov) + col[None, None, :] * (a / max(col[3], 1e-4)) * cov



# ---------- đa giác (dải giá trị đuôi én, nửa thẻ cạnh xiên) ----------

def boundary_pts(al, side, lo, hi):
    """điểm mép ngoài: side left/right quét theo hàng (y trong [lo, hi] phần chiều cao), top/bottom quét theo cột."""
    H, W = al.shape
    pts = []
    if side in ("left", "right"):
        for y in range(int(H * lo), int(H * hi)):
            idx = np.nonzero(al[y])[0]
            if len(idx):
                pts.append(((idx[0] if side == "left" else idx[-1] + 1), y + 0.5))
    else:
        for x in range(int(W * lo), int(W * hi)):
            idx = np.nonzero(al[:, x])[0]
            if len(idx):
                pts.append((x + 0.5, (idx[0] if side == "top" else idx[-1] + 1)))
    return np.array(pts, float)


def fit_line(pts, side):
    """đường thẳng khớp điểm mép (bỏ điểm lệch xa rồi khớp lại); trả (điểm, hướng đơn vị)."""
    u, v = (pts[:, 1], pts[:, 0]) if side in ("left", "right") else (pts[:, 0], pts[:, 1])
    for _ in range(2):
        a, b = np.polyfit(u, v, 1)
        res = np.abs(v - (a * u + b))
        keep = res <= max(1.0, 2.5 * np.median(res))
        u, v = u[keep], v[keep]
    a, b = np.polyfit(u, v, 1)
    if side in ("left", "right"):  # x = a y + b
        p0, d = np.array([b, 0.0]), np.array([a, 1.0])
    else:  # y = a x + b
        p0, d = np.array([0.0, b]), np.array([1.0, a])
    return p0, d / np.linalg.norm(d)


def intersect(l1, l2):
    (p, d), (q, e) = l1, l2
    M = np.array([[d[0], -e[0]], [d[1], -e[1]]])
    t = np.linalg.solve(M, q - p)
    return p + d * t[0]


def poly_sdf(V, X, Y):
    """độ sâu vào trong (dương trong) tới đa giác V (n x 2), chỉ số cạnh gần nhất."""
    n = len(V)
    best = np.full(X.shape, np.inf)
    idx = np.zeros(X.shape, int)
    inside = np.zeros(X.shape, bool)
    for i in range(n):
        a, b = V[i], V[(i + 1) % n]
        ab = b - a
        t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / (ab @ ab), 0, 1)
        dx, dy = X - (a[0] + t * ab[0]), Y - (a[1] + t * ab[1])
        dist = np.sqrt(dx * dx + dy * dy)
        closer = dist < best
        best = np.where(closer, dist, best)
        idx = np.where(closer, i, idx)
        cond = ((a[1] > Y) != (b[1] > Y))
        xint = a[0] + (Y - a[1]) * ab[0] / np.where(ab[1] == 0, 1e-9, ab[1])
        inside ^= cond & (X < xint)
    return np.where(inside, best, -best), idx


def offset_poly(V, r):
    """đa giác lồi co vào r (dời từng cạnh vào trong r rồi giao lại); hướng theo chiều kim đồng hồ trên ảnh (y xuống)."""
    n = len(V)
    lines = []
    for i in range(n):
        a, b = V[i], V[(i + 1) % n]
        d = (b - a) / np.linalg.norm(b - a)
        nin = np.array([-d[1], d[0]])  # pháp tuyến trong khi đi theo chiều kim đồng hồ (y xuống)
        lines.append((a + nin * r, d))
    return np.array([intersect(lines[i - 1], lines[i]) for i in range(n)])


def straighten_poly(A, P, encoded, ilum, opt):
    H, W = A.shape[:2]
    al = A[..., 3] > 0.5
    lines = [fit_line(boundary_pts(al, sd, lo, hi), sd) for sd, lo, hi in opt["edges"]]
    n = len(lines)
    V = np.array([intersect(lines[i - 1], lines[i]) for i in range(n)])  # đỉnh i = giao cạnh i-1 và cạnh i
    r = opt.get("r", 0.0)
    Vr = offset_poly(V, r) if r > 0 else V
    ss = opt.get("ss", SS)
    Y1, X1 = np.mgrid[0:H, 0:W] + 0.5
    Ys, Xs = (np.mgrid[0:H * ss, 0:W * ss] + 0.5) / ss
    # lớp viền mỗi cạnh: trung vị dọc 30–70 % cạnh, theo pháp tuyến trong
    T = opt.get("T", 40.0)
    ts = np.arange(-2, T + 1e-6, STEP)
    profs, dins = [], []
    limit = opt.get("limit", 14.0)
    for i in range(n):
        a, b = V[i], V[(i + 1) % n]
        d = (b - a) / np.linalg.norm(b - a)
        nin = np.array([-d[1], d[0]])
        u = np.linspace(0.3, 0.7, 60)
        base = a[None, :] + (b - a)[None, :] * u[:, None]
        pts = base[None, :, :] + nin[None, None, :] * ts[:, None, None]
        S = nearest(P, pts[..., 0], pts[..., 1])
        pr = clean_outside(ts, np.median(S, axis=1))
        profs.append(pr)
        dins.append(inner_depth(ts, pr, encoded, ilum, limit))
    known = [v for v in dins if v is not None] or [3.0]
    dins = [float(np.median(known)) if v is None else v for v in dins]
    for k, v in opt.get("dins", {}).items():
        dins[k] = v
    def render(X, Y):
        dep, ei = poly_sdf(Vr, X, Y)
        dep = dep + r
        return dep, ei
    d_s, e_s = render(Xs, Ys)
    din_s = np.array(dins)[e_s]
    ring = np.zeros(d_s.shape + (4,))
    for i in range(n):
        sel = (e_s == i)[..., None]
        ring += np.where(sel, lookup(ts, profs[i], np.minimum(d_s, din_s)), 0)
    inside_s = (d_s >= din_s).astype(float)[..., None]
    ring = (ring * (1 - inside_s)).reshape(H, ss, W, ss, 4).mean(axis=(1, 3))
    cov = (1 - inside_s).reshape(H, ss, W, ss, 1).mean(axis=(1, 3))
    d1, e1 = render(X1, Y1)
    din = np.array(dins)[e1]
    if opt.get("mask"):  # không có viền mực (the_phai: mảng màu chồng lên thẻ): ruột lấy từ trong, mép = độ phủ của đa giác thẳng
        cov_in = 1 - cov
        N = []
        for i in range(n):
            a_, b_ = V[i], V[(i + 1) % n]
            dd = (b_ - a_) / np.linalg.norm(b_ - a_)
            N.append((-dd[1], dd[0]))
        N = np.array(N)
        m = opt.get("m", 6.0)
        sh = np.maximum(0, m - d1)
        inner = bilinear(P, X1 + N[e1, 0] * sh - 0.5, Y1 + N[e1, 1] * sh - 0.5)
        return inner * cov_in, f"poly-mask V={np.round(V, 1).tolist()} r={r}"
    # pháp tuyến trong theo cạnh gần nhất
    N = []
    for i in range(n):
        a, b = V[i], V[(i + 1) % n]
        dd = (b - a) / np.linalg.norm(b - a)
        N.append((-dd[1], dd[0]))
    N = np.array(N)
    nx, ny = N[e1, 0], N[e1, 1]
    m = opt.get("m", 4.0)
    src = np.where(d1 < din + m, 2 * (din + m) - d1, d1)
    sh = src - d1
    inner = bilinear(P, X1 + nx * sh - 0.5, Y1 + ny * sh - 0.5)
    inner = ink_clear(inner, d1, din, m, encoded, ilum, A, opt)
    out = ring + (1 - cov) * inner
    return out, f"poly V={np.round(V, 1).tolist()} r={r} D_in={[round(float(v), 1) for v in dins]}"


def straighten_line_v(A, P):
    """vạch dọc (vien_cot): mỗi cột lấy trung vị theo hàng (bỏ hai đầu), mọi hàng như nhau; giữ hai đầu như cũ theo độ phủ trung vị."""
    H, W = A.shape[:2]
    mid = np.median(P[int(H * 0.15):int(H * 0.85)], axis=0)
    return np.broadcast_to(mid[None, :, :], P.shape).copy(), "line_v"


def straighten_band_rr(A, P, opt):
    """dải đáy ô (o_san_day): hình = lòng ô bản thẳng (nen_bo_thang: chữ nhật bo góc box, bán kính r), màu mỗi hàng = trung vị hàng."""
    H, W = A.shape[:2]
    box, r = opt["box"], opt["r"]
    rows = np.median(P[:, int(W * 0.3):int(W * 0.7)], axis=1)  # H x 4
    Ys, Xs = (np.mgrid[0:H * SS, 0:W * SS] + 0.5) / SS
    d_s = geom_rr(box, r, Xs, Ys)[0]
    mask = np.clip(d_s * SS + 0.5, 0, 1).reshape(H, SS, W, SS).mean(axis=(1, 3))
    out = rows[:, None, :] * mask[..., None]
    return out, f"band_rr box={box} r={r}"


def straighten(path, kind, opt):
    A = load(path)
    H, W = A.shape[:2]
    encoded = os.path.basename(path).startswith("sk_")
    P = premul(A)
    alpha = A[..., 3]
    ilum = interior_lum_of(A, encoded)
    # toạ độ tâm điểm ảnh (1x) và lưới vẽ to
    Y1, X1 = np.mgrid[0:H, 0:W] + 0.5
    if kind == "poly":
        out, info = straighten_poly(A, P, encoded, ilum, opt)
        return unpremul(out), info
    if kind == "line_v":
        out, info = straighten_line_v(A, P)
        return unpremul(out), info
    if kind == "band_rr":
        out, info = straighten_band_rr(A, P, opt)
        return unpremul(out), info
    Ys, Xs = (np.mgrid[0:H * SS, 0:W * SS] + 0.5) / SS
    if kind == "oval":
        c, ab = fit_oval(alpha)
        reff = (ab[0] + ab[1]) / 2
        T = reff * 0.9
        ts, prof = oval_profile(P, c, ab, T)
        din = opt.get("din", inner_depth(ts, prof, encoded, ilum, reff * 0.45) or 3.0)
        m = opt.get("m", max(3.0, wobble_of(alpha, (c[0] - ab[0], c[1] - ab[1], c[0] + ab[0], c[1] + ab[1]))))
        d_s, _, _ = geom_oval(c, ab, Xs, Ys)
        ring = lookup(ts, prof, np.minimum(d_s, din))
        inside_s = (d_s >= din).astype(float)[..., None]
        d1, nx, ny = geom_oval(c, ab, X1, Y1)
        info = f"oval c=({c[0]:.1f},{c[1]:.1f}) r=({ab[0]:.1f},{ab[1]:.1f})"
        profs = {"tròn": prof}
    else:
        box, r = fit_rr(alpha, kind == "pill")
        x0, y0, x1, y1 = box
        r = opt.get("r", r)
        T = min(x1 - x0, y1 - y0) / 2
        profs = {}
        dins = {}
        limit = opt.get("limit", max(12.0, 0.12 * min(x1 - x0, y1 - y0)))
        for s in range(4):
            ts, pr = side_profile(P, box, s, T)
            profs[s] = pr
            dins[s] = inner_depth(ts, pr, encoded, ilum, limit)
        known = [v for v in dins.values() if v is not None] or [3.0]
        for s in range(4):
            if dins[s] is None:
                dins[s] = float(np.median(known))
        if "din" in opt:
            dins = {s: opt["din"] for s in range(4)}
        for k, v in opt.get("dins", {}).items():  # độ sâu viền riêng một cạnh (gờ nổi dưới nút: mực + mặt gờ + vạch sáng)
            dins[k] = v
        m = opt.get("m", max(3.0, wobble_of(alpha, box)))

        def weights(wh, vs, hs):
            return [np.where(s < 2, wh, 1 - wh) * (np.where(s < 2, vs == s, hs == s)) for s in range(4)]

        d_s, _, _, wh, vs, hs = geom_rr(box, r, Xs, Ys)
        ws = weights(wh, vs, hs)
        din_s = sum(ws[s] * dins[s] for s in range(4))
        dd = np.minimum(d_s, din_s)
        ring = np.zeros(d_s.shape + (4,))
        for s in range(4):
            ring += lookup(ts, profs[s], dd) * ws[s][..., None]
        inside_s = (d_s >= din_s).astype(float)[..., None]
        d1, nx, ny, wh1, vs1, hs1 = geom_rr(box, r, X1, Y1)
        ws1 = weights(wh1, vs1, hs1)
        din = sum(ws1[s] * dins[s] for s in range(4))
        info = f"rr box=({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f}) r={r:.1f} D_in={ {k: round(float(v), 1) for k, v in dins.items()} }"
    # lớp viền vẽ to rồi thu nhỏ (premultiplied), kèm độ phủ của vùng viền
    ring = ring * (1 - inside_s)
    cov = 1 - inside_s
    ring = ring.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
    cov = cov.reshape(H, SS, W, SS, 1).mean(axis=(1, 3))
    # ruột: ảnh gốc, dải [din, din + m] lấy gương từ phía trong
    m0 = m
    if kind != "oval":
        # góc vẽ tay hay phình sâu hơn góc chuẩn: ở vùng góc lấy gương sâu hơn
        x0, y0, x1, y1 = box
        qx = np.abs(X1 - (x0 + x1) / 2) - ((x1 - x0) / 2 - r)
        qy = np.abs(Y1 - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
        m = m * (1 + 2 * ((qx > 0) & (qy > 0)))
    src_depth = np.where(d1 < din + m, 2 * (din + m) - d1, d1)
    shift = (src_depth - d1)[..., None]
    sx = X1 + nx * shift[..., 0]
    sy = Y1 + ny * shift[..., 0]
    inner = bilinear(P, sx - 0.5, sy - 0.5)
    inner = ink_clear(inner, d1, din, m, encoded, ilum, A, opt)
    if opt.get("flat"):  # ruột một màu (sprite nhỏ như sk_Stick: ruột quá hẹp để lấy gương)
        c = A[int(H * 0.35):int(H * 0.65), int(W * 0.3):int(W * 0.7)].reshape(-1, 4)
        c = c[(c[:, 3] > 0.9) & ((c[:, 1] < 0.25) if encoded else True)]
        if len(c):
            med = np.median(c, axis=0)
            med[:3] *= med[3]
            inner = np.broadcast_to(med, inner.shape).copy()
    out = ring + (1 - cov) * inner
    if opt.get("band"):
        out = band_fix(A, P, out, Y1, d1 >= din - 1.25, encoded, ilum)
    return unpremul(out), f"{info} m={m0:.1f}"


def save(arr, path):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(path)


THU = "--thu" in sys.argv  # thử: ghi ra ArtGen/UIKit/out/thu (ngoài Assets, Unity không nhập)


def out_path(rel):
    base, ext = os.path.splitext(rel)
    if THU:
        d = os.path.join(HERE, "out", "thu")
        os.makedirs(d, exist_ok=True)
        return os.path.join(d, os.path.basename(base) + "_thang" + ext)
    return os.path.join(ART, base + "_thang" + ext)


def decode_view(a, encoded):
    """ảnh xem: sprite mã hoá kênh thì giải mã với màu tô xanh, mực nâu như shader."""
    if not encoded:
        return a
    fill = np.array([0.55, 0.75, 0.95])
    ink = np.array([0.17, 0.13, 0.09])
    rgb = fill[None, None, :] * a[..., :1]
    rgb = rgb * (1 - a[..., 1:2]) + ink[None, None, :] * a[..., 1:2]
    return np.concatenate([rgb, a[..., 3:4]], axis=-1)


def sheet(items, path):
    cell = 260
    rows = []
    for rel, old, new in items:
        enc = os.path.basename(rel).startswith("sk_")
        row = Image.new("RGBA", (cell * 2 + 30, cell + 22), (214, 228, 240, 255))
        for i, a in enumerate((old, new)):
            v = decode_view(a, enc)
            im = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8), "RGBA")
            k = min((cell - 10) / im.width, (cell - 10) / im.height)
            im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST if k > 2 else Image.LANCZOS)
            row.alpha_composite(im, (10 + i * (cell + 10), 4))
        ImageDraw.Draw(row).text((10, cell + 6), rel, fill=(30, 30, 50, 255))
        rows.append(row)
    cols = 3
    W = (cell * 2 + 30) * cols
    Hh = (cell + 22) * ((len(rows) + cols - 1) // cols)
    out = Image.new("RGBA", (W, Hh), (255, 255, 255, 255))
    for i, r in enumerate(rows):
        out.alpha_composite(r, ((i % cols) * (cell * 2 + 30), (i // cols) * (cell + 22)))
    out.save(path)


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    todo = [d for d in DS if not names or os.path.splitext(os.path.basename(d[0]))[0] in names]
    items = []
    for rel, kind, opt in todo:
        src = os.path.join(ART, rel)
        new, info = straighten(src, kind, opt)
        save(new, out_path(rel))
        items.append((rel, load(src), new))
        print(f"{rel}: {info}")
    if "--xem" in sys.argv:
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        sheet(items, os.path.join(HERE, "out", "nan_thang_xem.png"))
        print("xem:", os.path.join(HERE, "out", "nan_thang_xem.png"))
