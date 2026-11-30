# Bỏ suối chảy chéo đồng cỏ của nền Nhà (người dùng 2026-11-30: "bỏ cái suối này đi"): suối là dải vẽ trong ảnh nền, song song trục gy
# (cột gx 16, từ hồ dưới thác ra biển). Lấp bằng chính ảnh nền dời 3 ô theo trục gx: bờ biển, bãi cát và mép hồ dưới thác đều chạy theo
# trục gx nên dải chép sang nối liền, đồng cỏ (hay tuyết của bản Noel) cũng vậy. Dải lấp: đường thẳng khớp theo điểm nước của suối,
# rộng bằng suối + viền mực + 7 px mỗi bên (miệng trên bãi cát thêm 15), từ trong lòng hồ (gy 18,6) ra hẳn ngoài biển (gy 81, chỗ
# shader biển vẽ đè); mép trộn mềm 3 px.
# Hàm bo_suoi(rgb) dùng chung cho ảnh nền gốc (chạy file này) và bản Noel (ArtGen/Seasons/noel/map/tach_map.py).
# py -3 -I bo_suoi.py [--xem]   (ghi đè Assets/03 Art/Home/home_base.png; --xem chỉ ghi ảnh soi ra base/bo_suoi_xem.png). Đã chạy
# 2026-11-30: ảnh gốc hết suối, chạy lại sẽ chép đè đồng cỏ lên đồng cỏ (vô hại nhưng không cần). Sau đó chạy lại sea/make_home_sea.py.
import os, sys
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(ROOT, "Assets", "03 Art", "Home", "home_base.png")

K = 6975 / 2210.0                     # px bản đồ / px nền (lớp kéo the_gioi / ảnh nền)
GT = (3487.5618, 189.36986)           # Home.prefab gridTop (px bản đồ)
COL = 16                              # cột gx của suối (balance.json home.features "stream")
# đường giữa suối đo trên ảnh nền gốc lúc còn suối (stream_line, 2026-11-30): điểm, hướng, nửa rộng (px nền). Ảnh gốc đã lấp thì không
# đo lại được nữa nên ghi cứng; bản Noel (tach_map.py) cũng dùng số này
LINE = (np.array([646.0871, 534.3273]), np.array([0.894434, -0.447201]), 5.9304)


def cell_px(gx, gy):
    return np.array([(GT[0] + (gx - gy) * 48) / K, (GT[1] + (gx + gy) * 24) / K])


def px_cell(x, y):
    u, v = (x * K - GT[0]) / 48.0, (y * K - GT[1]) / 24.0
    return (u + v) / 2, (v - u) / 2


def stream_line(rgb):
    """Đường giữa suối (điểm, hướng đơn vị) và nửa bề rộng (px) theo điểm nước trong hành lang quanh cột suối."""
    R, G, B = (rgb[..., i].astype(int) for i in range(3))
    wat = (B > 170) & (B - R > 45) & (G > 120)
    ys, xs = np.nonzero(wat)
    gx, gy = px_cell(xs.astype(float), ys.astype(float))
    sel = (gx > COL - 2.5) & (gx < COL + 2.5) & (gy > 23) & (gy < 70)
    pts = np.stack([xs[sel], ys[sel]], 1).astype(np.float32)
    vx, vy, x0, y0 = cv2.fitLine(pts, cv2.DIST_L2, 0, 0.01, 0.01).ravel()
    d = np.array([vx, vy]); p0 = np.array([x0, y0])
    nrm = np.array([-d[1], d[0]])
    off = (pts - p0) @ nrm
    half = float(np.percentile(np.abs(off), 99.5))
    return p0, d, half


# đoạn lấp: (gy đầu, gy cuối, số ô dời theo gx, dò). Cửa suối nằm ở góc trái hồ dưới thác, đúng trên cạnh dưới trái của hồ (chạy theo
# gx): đoạn đầu phủ hết khe cửa (tới gy 18,6 trong lòng hồ) và chép cạnh hồ ngay bên phải (dời 2 ô, xa hơn thì cạnh hồ đã cong về góc
# dưới); đồng cỏ dời 3 ô (dời ít hơn thì chỗ chép lấn vào chính dải suối); bãi cát, mép biển không chạy đúng theo gx nên dò độ dời quanh
# 3 ô (±6 px) cho viền đoạn lấp khớp nhất
# số cuối: nới thêm bề rộng (px mỗi bên): miệng suối loe ra trên bãi cát; dời 3 ô (lệch 41 px vuông góc suối) vẫn chép từ ngoài dòng
# suối khi nửa rộng dưới 30 px
SEGS = [(18.6, 21.2, 2.0, False, 0.0), (21.0, 68.5, 3.0, False, 0.0), (68.0, 81.0, 3.0, True, 15.0)]


def bo_suoi(rgb, line=None):
    """rgb: HxWx3 (hoặc 4) uint8 cỡ nền gốc. Trả bản đã lấp suối. line: (p0, d, half) đo trên ảnh gốc (bản Noel dùng lại số đo này)."""
    H, W = rgb.shape[:2]
    p0, d, half = line if line is not None else LINE
    nrm = np.array([-d[1], d[0]])
    hw = half + 7.0
    out = rgb.astype(np.float32)
    for g0, g1, cells, search, extra in SEGS:
        hw = half + 7.0 + extra
        ta, tb = (cell_px(COL, g0) - p0) @ d, (cell_px(COL, g1) - p0) @ d
        poly = np.array([p0 + d * ta + nrm * hw, p0 + d * tb + nrm * hw, p0 + d * tb - nrm * hw, p0 + d * ta - nrm * hw], np.int32)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [poly], 255)
        al = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.5)
        al = np.maximum(al, (m > 0) * 1.0)[..., None]
        sh = cell_px(COL + cells, 40) - cell_px(COL, 40)             # dời theo trục gx (px nền)
        if search:
            ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0)
            ys, xs = np.nonzero(ring)
            base = rgb[ys, xs, :3].astype(np.float32)
            best = None
            for oy in range(-6, 7):
                for ox in range(-6, 7):
                    sx = np.clip(np.round(xs + sh[0] + ox).astype(int), 0, W - 1)
                    sy = np.clip(np.round(ys + sh[1] + oy).astype(int), 0, H - 1)
                    e = float(((rgb[sy, sx, :3].astype(np.float32) - base) ** 2).sum(-1).mean())
                    if best is None or e < best[0]:
                        best = (e, ox, oy)
            sh = sh + np.array([best[1], best[2]])
        M = np.float32([[1, 0, sh[0]], [0, 1, sh[1]]])
        src = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        out = out * (1 - al) + src.astype(np.float32) * al
    # bờ suối loe ra ở cửa hồ nên hai nét mực bờ còn thò ra ngoài dải lấp: mọi điểm tối trong dải cửa (gx 14,5..17,7) nằm ngoài cạnh
    # dưới trái của hồ (cạnh hồ ở gy 18,8..19,2, thẳng theo gx) là nét bờ suối thừa; lấp bằng chính bản vừa lấp dời 3 ô theo gx
    cur = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    x0, y0 = (int(v) for v in cell_px(COL - 2, 18))
    x1, y1 = (int(v) for v in cell_px(COL + 2, 24))
    bx0, by0, bx1, by1 = max(0, min(x0, x1) - 30), max(0, y0 - 30), min(W, max(x0, x1) + 30), min(H, y1 + 30)
    ys, xs = np.mgrid[by0:by1, bx0:bx1]
    gx, gy = px_cell(xs.astype(float), ys.astype(float))
    hsv = cv2.cvtColor(np.ascontiguousarray(cur[by0:by1, bx0:bx1, :3]), cv2.COLOR_RGB2HSV)
    # nét tối, hoặc điểm nhiều màu (bản Noel: viền cỏ xanh của bờ suối còn sót giữa tuyết); ảnh gốc thì cả đồng cỏ đều nhiều màu, chép đè
    # đồng cỏ dời 3 ô cũng vô hại
    v = np.where(hsv[..., 1] > 25, 0, hsv[..., 2])
    sl = ((v < 165) & (gx > COL - 1.5) & (gx < COL + 1.7) & (gy > 19.35) & (gy < 23.5)).astype(np.uint8)
    if sl.any():
        m = np.zeros((H, W), np.uint8)
        m[by0:by1, bx0:bx1] = cv2.dilate(sl, np.ones((5, 5), np.uint8)) * 255
        al = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)
        al = np.maximum(al, (m > 0) * 1.0)[..., None]
        sh = cell_px(COL + 3, 40) - cell_px(COL, 40)
        M = np.float32([[1, 0, sh[0]], [0, 1, sh[1]]])
        src = cv2.warpAffine(cur, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        out = out * (1 - al) + src.astype(np.float32) * al
    if rgb.shape[2] == 4:
        out[..., 3] = rgb[..., 3]
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    im = np.array(Image.open(SRC).convert("RGB"))
    out = bo_suoi(im)
    if "--xem" in sys.argv:
        x0, y0 = cell_px(COL, 10)
        x1, y1 = cell_px(COL, 78)
        box = (int(min(x0, x1)) - 120, int(y0) - 40, int(max(x0, x1)) + 200, int(y1) + 60)
        A, B = Image.fromarray(im).crop(box), Image.fromarray(out).crop(box)
        s = Image.new("RGB", (A.width, A.height * 2 + 10), (30, 30, 30)); s.paste(A, (0, 0)); s.paste(B, (0, A.height + 10))
        s.save(os.path.join(HERE, "bo_suoi_xem.png"))
        print("soi:", os.path.join(HERE, "bo_suoi_xem.png"))
    else:
        Image.fromarray(out).save(SRC, optimize=True)
        print("đã ghi", SRC)
