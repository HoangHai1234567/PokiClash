# Mây mềm (người dùng 2026-11-28: "mây đang quá nhiều và outline quá đậm, học mây kiểu này [ảnh mẫu: mây to xám trắng chồng lớp], làm
# nó to hơn, ít mây đi, bỏ outline đậm, mềm mại hơn"). Ảnh mẫu: ref_may_mem.png (cạnh file này).
# Mỗi đám: khối tròn chồng nhau, ruột trắng phẳng, viền xám nhạt mảnh (không nét mực nâu đen), vài nét cong ở khe giữa hai cục mây
# (cung của cục trước chạy tiếp vào trong), mảnh dần ở đuôi. Không bóng, không gradient. Đậm nhạt từng lớp mây (lớp trước xám hơn) do game
# nhân màu Image (ShipVoyage, CloudRing, DayNight giữ màu gốc), nên ảnh chỉ có một tông trắng.
# Ra:
#   Assets/03 Art/Islands/may_mem_1..4.png  : 4 dáng, ngang 1024 (mây vành sảnh / Nhà / Casino, dải mây chuyến tàu)
#   Assets/03 Art/Kit/may_chuyen_trai.png, may_chuyen_phai.png : hai nửa màn mây chuyển scene (CloudCover), cùng kiểu
#   xem_may.png, xem_chuyen.png : tờ soi trên nền biển / giấy
# Chạy: py -3 -I ve_may.py [--xuat]   (không --xuat thì chỉ ghi tờ soi + ảnh vào thư mục ra/ cạnh file này)
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ISL = os.path.join(ROOT, "Assets", "03 Art", "Islands")
KIT = os.path.join(ROOT, "Assets", "03 Art", "Kit")
OUT = os.path.join(HERE, "ra")

SS = 3  # vẽ phóng 3 lần rồi thu về (mép mịn)
FILL = np.array([255, 255, 255], np.float32)
LINE = np.array([212, 217, 226], np.float32)  # viền xám nhạt hơi lạnh (mẫu: viền chỉ sẫm hơn ruột ~12%)
CURL = np.array([220, 224, 232], np.float32)

# 4 dáng: (số cục quanh mép, ngang / cao khối, hạt giống). Cục to ở trên, nhỏ dần xuống đáy như mẫu.
SHAPES = [
    (7, 1.70, 11),
    (6, 1.55, 23),
    (8, 1.85, 37),
    (6, 1.45, 51),
]


def lobes_for(n, aspect, seed, W, H, S):
    """Tâm + bán kính các cục quanh một hình elip; trả (cx, cy, r) theo px ảnh phóng, và elip ruột."""
    rng = np.random.default_rng(seed)
    cx, cy = W / 2, H / 2
    A = S * 0.5 - S * 0.13
    B = A / aspect
    out = []
    base = rng.uniform(0, 2 * math.pi)
    angs = sorted((base + 2 * math.pi * k / n + rng.uniform(-0.22, 0.22)) % (2 * math.pi) for k in range(n))
    for k, a in enumerate(angs):
        up = -math.sin(a)  # 1 ở đỉnh (trục y ảnh hướng xuống)
        r = S * (0.115 + 0.075 * (up + 1) / 2 + rng.uniform(-0.02, 0.025))
        ex, ey = A - r * 0.62, B - r * 0.55
        out.append((cx + ex * math.cos(a), cy - ey * math.sin(a), r))
        # cục nhỏ xen giữa hai cục to (dáng bớt tròn đều, mép có nhịp to nhỏ như ảnh mẫu)
        if rng.random() < 0.55:
            a2 = (a + math.pi / n * rng.uniform(0.8, 1.2)) % (2 * math.pi)
            r2 = S * rng.uniform(0.065, 0.095)
            ex2, ey2 = A - r2 * 0.25, B - r2 * 0.2
            out.append((cx + ex2 * math.cos(a2), cy - ey2 * math.sin(a2), r2))
    # xếp theo góc quanh tâm (khe giữa hai cục kề nhau)
    out.sort(key=lambda c: math.atan2(-(c[1] - cy), c[0] - cx))
    core = (cx, cy, A * 0.86, B * 0.80)
    return out, core


def disc(mask_shape, cx, cy, r):
    yy, xx = np.ogrid[:mask_shape[0], :mask_shape[1]]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r


def circle_hits(c1, c2):
    (x1, y1, r1), (x2, y2, r2) = c1, c2
    d = math.hypot(x2 - x1, y2 - y1)
    if d <= abs(r1 - r2) or d >= r1 + r2 or d == 0:
        return []
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    mx, my = x1 + a * (x2 - x1) / d, y1 + a * (y2 - y1) / d
    return [(mx + h * (y2 - y1) / d, my - h * (x2 - x1) / d), (mx - h * (y2 - y1) / d, my + h * (x2 - x1) / d)]


def stroke_arc(canvas, cx, cy, r, a0, a1, w0, w1):
    """Nét cung mảnh dần: đóng các chấm tròn dọc cung, cỡ từ w0 xuống w1 (px phóng)."""
    H, W = canvas.shape
    n = max(8, int(abs(a1 - a0) * r / (w1 * 0.35)))
    yy, xx = np.ogrid[:H, :W]
    for k in range(n + 1):
        t = k / n
        a = a0 + (a1 - a0) * t
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        rad = (w0 + (w1 - w0) * t ** 1.3) / 2
        x0, x1_ = int(max(0, x - rad - 2)), int(min(W, x + rad + 3))
        y0, y1_ = int(max(0, y - rad - 2)), int(min(H, y + rad + 3))
        if x0 >= x1_ or y0 >= y1_:
            continue
        sub = (xx[:, x0:x1_] - x) ** 2 + (yy[y0:y1_] - y) ** 2 <= rad * rad
        canvas[y0:y1_, x0:x1_] |= sub


def grain(shape, seed, amp=0.012):
    """Vân giấy rất nhẹ (chì sáp mịn) để mây không phẳng kiểu vector số."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (shape[0] // 6 + 2, shape[1] // 6 + 2)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((shape[1], shape[0]), Image.BICUBIC))
    n = ndimage.gaussian_filter(n, 1.2)
    return 1 - amp * np.clip(np.abs(n), 0, 2.5)


def render_cloud(n, aspect, seed, out_w=1024, line_px=6.0):
    """Một đám mây RGBA ngang out_w. line_px: bề dày viền theo px ảnh ra."""
    W0 = out_w * SS
    pad = int(W0 * 0.08)
    W = W0 + 2 * pad
    H = int(W0 / aspect * 1.25 + 2 * pad)
    lobes, (ccx, ccy, ea, eb) = lobes_for(n, aspect, seed, W, H, W0)
    yy, xx = np.ogrid[:H, :W]
    sil = ((xx - ccx) / ea) ** 2 + ((yy - ccy) / eb) ** 2 <= 1
    for (x, y, r) in lobes:
        sil |= disc((H, W), x, y, r)
    sil = ndimage.binary_fill_holes(sil)
    lw = line_px * SS
    # mở hình (co rồi nở 3 lần bề viền): bỏ mảnh lưỡi liềm mỏng khi một cục chỉ nhô ra chút xíu (hai viền sát nhau), khe tròn mềm hơn
    ro = lw * 3
    core_ = ndimage.distance_transform_edt(sil) > ro
    sil = ndimage.distance_transform_edt(~core_) <= ro
    dist = ndimage.distance_transform_edt(sil)
    line = sil & (dist <= lw)
    # nét cong ở khe giữa hai cục kề nhau: cung của cục to hơn chạy tiếp vào trong
    curl = np.zeros((H, W), bool)
    rng = np.random.default_rng(seed + 5)
    m = len(lobes)
    for i in range(m):
        j = (i + 1) % m
        if rng.random() < 0.35:
            continue
        a, b = lobes[i], lobes[j]
        front, back = (a, b) if a[2] >= b[2] else (b, a)
        hits = circle_hits(front, back)
        if not hits:
            continue
        p = max(hits, key=lambda q: math.hypot(q[0] - ccx, q[1] - ccy))  # giao điểm phía ngoài
        px_, py_ = int(round(p[0])), int(round(p[1]))
        if not (0 <= px_ < W and 0 <= py_ < H) or dist[py_, px_] > lw * 2.5:
            continue  # khe bị cục khác lấp: không có khe trên mép, bỏ (nét cong lơ lửng)
        fx, fy, fr = front
        th = math.atan2(p[1] - fy, p[0] - fx)
        # phần cung của cục trước nằm trên mép hướng ra xa tâm khối; đi từ khe theo chiều ngược lại để chui vào trong cục sau
        out_dir = math.atan2(fy - ccy, fx - ccx)
        dlt = (th - out_dir + math.pi) % (2 * math.pi) - math.pi
        sgn = 1 if dlt > 0 else -1
        ext = rng.uniform(0.45, 0.85)
        start = th - sgn * 0.04
        stroke_arc(curl, fx, fy, fr, start, start + sgn * ext, lw * 0.95, lw * 0.35)
    curl &= sil & (dist > lw * 0.5)
    rgb = np.empty((H, W, 3), np.float32)
    rgb[:] = FILL
    g = grain((H, W), seed)
    rgb *= g[..., None]
    rgb[curl] = CURL
    rgb[line] = LINE
    alpha = sil.astype(np.float32)
    img = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(img, "RGBA")
    # thu nhỏ với alpha nhân trước (không viền tối quanh mép)
    pm = np.asarray(im, np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255
    small = Image.fromarray(pm.clip(0, 255).astype(np.uint8), "RGBA").resize((W // SS, H // SS), Image.LANCZOS)
    s = np.asarray(small, np.float32)
    a = s[..., 3:4]
    s[..., :3] = np.where(a > 0, s[..., :3] * 255 / np.maximum(a, 1), 255)
    im = Image.fromarray(s.clip(0, 255).astype(np.uint8), "RGBA")
    im = im.crop(im.getbbox())
    return im


def tone(im, k):
    a = np.asarray(im, np.float32).copy()
    a[..., :3] *= k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def paste(dst, im, x, y, k=1.0, flip=False, w=None):
    if w:
        im = im.resize((int(w), int(w * im.height / im.width)), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if k != 1:
        im = tone(im, k)
    dst.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


def half_cover(clouds, W=1133, H=2688, seed=3):
    """Nửa màn mây chuyển scene (khối liền bên trái, game lật nửa phải): ít đám to chồng lớp như ảnh mẫu. Đám sát mép màn (bên trái)
    xám hơn và nằm trước, đám ở mép trong (giữa màn khi khép) trắng và nằm sau: khép kín thì giữa màn sáng, hai mép xám. Mọi đám nằm
    trọn trong khung ở mép phải (không bị cắt phẳng); mép trái, trên, dưới ra ngoài màn nên được cắt. Không bóng."""
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dark, mid = 0.92, 0.965
    im.alpha_composite(Image.new("RGBA", (int(W * 0.22), H), tuple(int(255 * dark) for _ in range(3)) + (255,)), (0, 0))

    def column(k, wmin, wmax, xfun, step, y0):
        y = y0
        while y < H + 300:
            w = rng.uniform(wmin, wmax)
            c = clouds[int(rng.integers(len(clouds)))]
            h = w * c.height / c.width
            paste(im, c, xfun(w), y, k=k, flip=rng.random() < 0.5, w=w)
            y += h * rng.uniform(step[0], step[1])

    # sau: trắng, sát mép phải (mép trong)
    column(1.0, 860, 1000, lambda w: W - w / 2 - rng.uniform(8, 60), (0.84, 0.98), -300 + rng.uniform(0, 160))
    # giữa
    column(mid, 900, 1060, lambda w: W * 0.36 + rng.uniform(-60, 40), (0.88, 1.02), -80 + rng.uniform(0, 200))
    # trước: xám, sát mép trái (mép màn)
    column(dark, 940, 1100, lambda w: W * 0.02 + rng.uniform(-60, 40), (0.90, 1.05), -360 + rng.uniform(0, 200))
    return im


def comp(dst, im, x, y):
    """Dán im vào dst ở (x, y), cho phép toạ độ âm / tràn khung."""
    x, y = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(im.width, dst.width - x), min(im.height, dst.height - y)
    if sx0 >= sx1 or sy0 >= sy1:
        return
    dst.alpha_composite(im.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))

def sea_bg(w, h):
    tile_p = os.path.join(ROOT, "Assets", "03 Art", "Ship", "tau_bien.png")
    bg = Image.new("RGBA", (w, h), (90, 170, 210, 255))
    if os.path.exists(tile_p):
        t = Image.open(tile_p).convert("RGBA")
        for x in range(0, w, t.width):
            for y in range(0, h, t.height):
                bg.paste(t, (x, y))
    return bg


def main():
    xuat = "--xuat" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    clouds = []
    for i, (n, asp, seed) in enumerate(SHAPES, 1):
        im = render_cloud(n, asp, seed)
        clouds.append(im)
        im.save(os.path.join(OUT, f"may_mem_{i}.png"), optimize=True)
        print("may_mem", i, im.size)
    # tờ soi: 4 dáng trên biển, rồi một khung dải mây xếp lớp (tông 0,86 / 0,93 / 1) cỡ màn 1080 x 1920 thu nửa
    sheet = sea_bg(2200, 1500)
    for i, c in enumerate(clouds):
        paste(sheet, c, 300 + (i % 2) * 1100 + 300, 330 + (i // 2) * 700, w=900)
    sheet.convert("RGB").save(os.path.join(HERE, "xem_may.png"))
    left = half_cover(clouds, seed=3)
    right = half_cover(clouds, seed=8)  # cùng chiều (khối bên trái): CloudCover lật nửa phải bằng scale -1
    left.save(os.path.join(OUT, "may_chuyen_trai.png"), optimize=True)
    right.save(os.path.join(OUT, "may_chuyen_phai.png"), optimize=True)
    # soi màn mây đang khép / khép kín như CloudCover.SetT: mỗi nửa 0,95 x 1,15 màn; trái neo mép trái, phải neo mép phải và lật
    sw, sh = 540, 1170
    ts = [0.45, 0.75, 1.0]
    prev = Image.new("RGBA", (sw * len(ts) + 20 * (len(ts) - 1), sh), (255, 255, 255, 255))
    cw, ch = int(sw * 0.95), int(sh * 1.15)
    L = left.resize((cw, ch), Image.LANCZOS)
    R = right.resize((cw, ch), Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT)
    for col, t in enumerate(ts):
        fr = sea_bg(sw, sh)
        comp(fr, R, sw - cw * t, (sh - ch) / 2)
        comp(fr, L, -cw * (1 - t), (sh - ch) / 2)
        prev.paste(fr, (col * (sw + 20), 0))
    prev.convert("RGB").save(os.path.join(HERE, "xem_chuyen.png"))
    if xuat:
        for i, c in enumerate(clouds, 1):
            c.save(os.path.join(ISL, f"may_mem_{i}.png"), optimize=True)
        left.save(os.path.join(KIT, "may_chuyen_trai.png"), optimize=True)
        right.save(os.path.join(KIT, "may_chuyen_phai.png"), optimize=True)
        print("đã xuất vào Assets")


if __name__ == "__main__":
    main()
