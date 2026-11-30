# Hình ô lát của Nhà, vẽ bằng code theo nét game (tô chì gạch, nét mực rung), học cách Clash of Critters làm ô đường, ô nước:
# nền ô + "môi" chờm theo từng mép + mảnh góc lồi + tuýp góc lõm + vách bờ của ô nước. Code (HomeScene.RenderTiles) ghép theo ô hàng
# xóm nên các ô luôn liền.
# Thứ bậc chờm: nền đảo ("grass") > ô tuyết > ô cỏ > đường đá > cát > đất > nước. Mép giữa hai loại do loại thấp hơn vẽ môi của loại cao
# hơn chờm vào mình. Ô cỏ ("co"), ô tuyết ("tuyet") thêm 2026-11-30 (người dùng: "làm ô cỏ riêng và ô tuyết riêng"): khác nền đảo,
# không đổi theo mùa (mùa Noel SeasonSkin chỉ đổi lip_grass_*, cor_grass_*, cvx_grass_* sang tuyết).
# Ghép khớp (người dùng 2026-11-30: "sao các ô tuyết không match nhau"): hình học tính trên mặt đất (ô lát là hình vuông [0,1]², góc
# 90°) rồi chiếu sang ảnh, nên mọi góc như nhau:
# - nền ô vẽ lặp tuần hoàn theo lưới (mỗi nét chì vẽ cả ở 8 ô quanh rồi cắt theo thoi): hai ô cùng loại liền vân, không lộ vệt mép;
# - môi: nét mực cách mép D0 ở hai đầu và chạy tới đúng đường mép kề, giữa là các vỏ sò; hai ô thẳng hàng nối liền nét;
# - góc lồi (hai mép kề cùng một loại chờm vào): mảnh cvx bo tròn, che đoạn hai nét môi chạy quá nhau ở góc;
# - góc lõm (ô chéo là loại cao hơn, hai ô kề không phải loại đó): tuýp cor là cung 1/4 bán kính D0 quanh đỉnh, nối tiếp tuyến với nét
#   môi của hai ô kề;
# - ô tuyết: vân lấy từ tuyết nền Noel (snow_tex), cả môi và góc của nó;
# - phía ngoài mép: môi đục thêm O_OPA px (phủ chỗ nền ô phình) rồi mờ dần O_FEA px, không lộ đường thẳng mép ô.
# Mọi ảnh cùng khung 224 x 128: chân thoi ô lát (2 x 2 ô lưới = 192 x 96 px ở zoom 1) đặt giữa, góc trên ở (112, 16).
# Ra Assets/03 Art/Home/tiles/: fill_<loại>.png, lip_<loại>_<mép>.png (mép 0..3 = +tx, +ty, -tx, -ty), cor_<loại>_<góc>.png,
# cvx_<loại>_<góc>.png (góc 0..3 = (+tx,+ty) dưới, (-tx,+ty) trái, (-tx,-ty) trên, (+tx,-ty) phải), bank_<mép>.png (mép 2, 3 của ô
# nước). Chạy: py -3 -I make_tiles.py. Đổi xong: chạy lại ArtGen/Seasons/noel/map/tuyet_o_lat.py (bản tuyết của viền nền) rồi cắm cờ
# Temp/home_tiles.flag (HomeTilesMenu nạp ảnh mới vào prefab).
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("POKI_PROJ") or os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "Assets", "03 Art", "Home", "tiles")
SS = 4  # vẽ phóng 4 lần rồi thu nhỏ cho nét mượt
W, H = 224, 128
TOP, RIGHT, BOT, LEFT = (112, 16), (208, 64), (112, 112), (16, 64)
INK = (64, 44, 32, 255)

# ---------- toạ độ mặt đất: u theo +tx, v theo +ty, ô lát = [0,1]² ----------
GX, GY = 96.0, 48.0  # một đơn vị đất: +tx = (96, 48) px, +ty = (-96, 48) px
PERP = 2 * GX * GY / math.hypot(GX, GY)  # px vuông góc mép ứng với một đơn vị đất theo pháp tuyến (85,9)


def G(u, v):
    return (TOP[0] + (u - v) * GX, TOP[1] + (u + v) * GY)


def GP(p):
    x, y = G(p[0], p[1])
    return (x * SS, y * SS)


def gpx(px):
    """px vuông góc mép → đơn vị đất"""
    return px / PERP


# u, v của từng điểm ảnh phóng SS
_yy, _xx = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32)
_a = ((_xx + 0.5) / SS - TOP[0]) / GX
_b = ((_yy + 0.5) / SS - TOP[1]) / GY
GU, GV = (_a + _b) / 2, (_b - _a) / 2

# mép e: đầu, cuối, pháp tuyến vào trong; góc q nằm giữa mép q (hết ở đỉnh) và mép q+1 (bắt đầu ở đỉnh)
EDGE_G = {0: ((1, 0), (1, 1), (-1, 0)), 1: ((1, 1), (0, 1), (0, -1)), 2: ((0, 1), (0, 0), (1, 0)), 3: ((0, 0), (1, 0), (0, 1))}
CORNER_G = {0: (1, 1), 1: (0, 1), 2: (0, 0), 3: (1, 0)}


def depth_of(e):
    """độ sâu vào trong ô theo mép e (đơn vị đất, âm là ngoài mép), cho từng điểm ảnh"""
    return {0: 1 - GU, 1: 1 - GV, 2: GU, 3: GV}[e]


D0 = gpx(3.2)        # nét môi cách mép ở hai đầu (và ở khe giữa các vỏ sò)
AMP = gpx(12.0)      # độ cao vỏ sò
E1 = 0.2             # vỏ sò đầu mép: từ đỉnh tới khe đầu tiên (đơn vị đất); góc lồi nối hai khe này bằng một vỏ ôm góc
END_AMP = 0.78       # vỏ đầu thấp hơn vỏ giữa (vỏ ôm góc phải trùm được nó)
CVX_MID = 0.17       # vỏ ôm góc: độ sâu giữa vỏ theo đường phân giác (đơn vị đất)
O_OPA, O_FEA = 2.0, 3.0      # px ngoài mép: đục (phủ chỗ nền ô phình 1,5 px) rồi mờ dần
OUTG = gpx(O_OPA + O_FEA)
SHELLS = 3           # số vỏ sò giữa mép (giữa hai vỏ đầu), mỗi vỏ rộng (1 - 2 E1) / SHELLS = E1


def feather(*edges):
    """hệ số alpha theo khoảng cách ra ngoài mép (lấy mép xa nhất khi ở ngoài nhiều mép)"""
    out = np.zeros_like(GU)
    for e in edges:
        out = np.maximum(out, -depth_of(e) * PERP)
    return np.clip((O_OPA + O_FEA - out) / O_FEA, 0, 1)


def apply_alpha(img, k):
    a = np.asarray(img.split()[3]).astype(np.float32) * k
    img.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))


# Vân ô tuyết = vân tuyết của nền Nhà mùa Noel (người dùng 2026-11-30: "sao tuyết này không match với tuyết đang sẵn có"): lấy mẫu
# đúng tỉ lệ phóng của ảnh nền trong game ở một vùng tuyết trống, trộn bốn bản dời (giữ độ tương phản) cho lặp liền theo lưới ô lát.
# Môi / góc của ô tuyết và bản tuyết của viền nền (tuyet_o_lat.py đọc fill_tuyet.png) cũng dùng vân này.
NOEL_BASE = os.path.join(ROOT, "Assets", "03 Art", "Seasons", "Resources", "Seasons", "noel", "map", "home_base.png")
ART_SCALE = 72 * 96 / 2190.0  # px bản đồ trên một px ảnh nền (home_art.json: lưới 72 ô, thoi rộng 2190 px)
SNOW_O = (1000.0, 600.0)      # px ảnh nền Noel: góc lấy mẫu, giữa đồng tuyết trống (cần trống x ±61, y +61 px)
_snow = {}


def bilinear(src, x, y):
    h, w = src.shape[:2]
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    a, b = src[y0, x0], src[y0, x0 + 1]
    c, d = src[y0 + 1, x0], src[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def snow_tex(scale=SS):
    """vân tuyết lặp tuần hoàn theo lưới ô lát, phủ cả khung ảnh ô (mảng RGB float, cỡ H*scale x W*scale)"""
    if scale in _snow:
        return _snow[scale]
    src = np.asarray(Image.open(NOEL_BASE).convert("RGB")).astype(np.float32)
    yy, xx = np.mgrid[0:H * scale, 0:W * scale].astype(np.float32)
    a = ((xx + 0.5) / scale - TOP[0]) / GX
    b = ((yy + 0.5) / scale - TOP[1]) / GY
    u, v = (a + b) / 2, (b - a) / 2
    fu, fv = u - np.floor(u), v - np.floor(v)
    samples = []
    for i in (0, 1):
        for j in (0, 1):
            w = (fu if i == 0 else 1 - fu) * (fv if j == 0 else 1 - fv)
            su, sv = fu + i, fv + j
            ax = SNOW_O[0] + (su - sv) * GX / ART_SCALE
            ay = SNOW_O[1] + (su + sv) * GY / ART_SCALE
            samples.append((w, bilinear(src, ax, ay)))
    mean = np.mean([s.reshape(-1, 3).mean(0) for _, s in samples], axis=0)
    acc = sum(w[..., None] * (s - mean) for w, s in samples)
    norm = np.sqrt(sum(w * w for w, _ in samples))[..., None]
    _snow[scale] = np.clip(mean + acc / np.maximum(norm, 1e-4), 0, 255)
    return _snow[scale]


def snow_image(scale=SS):
    return Image.fromarray(snow_tex(scale).astype(np.uint8), "RGB").convert("RGBA")


GRASS = None


def sample_grass():
    b = Image.open(os.path.join(ROOT, "Assets", "03 Art", "Home", "home_base.png")).convert("RGB")
    a = np.asarray(b).astype(int)[440:470, 690:760].reshape(-1, 3)
    g = a[(a[:, 1] > a[:, 0] + 20) & (a[:, 1] > 150)]
    return tuple(int(v) for v in np.median(g, axis=0)) if len(g) else (150, 210, 90)


GRASS = sample_grass()
COL = {
    "grass": GRASS,
    "stone": (196, 190, 178),
    "sand": (240, 218, 160),
    "dirt": (205, 160, 104),
    "water": (92, 170, 228),
    "co": GRASS,
    "tuyet": (242, 246, 253),  # trung vị tuyết nền Noel
}
PRIO = ["water", "dirt", "sand", "stone", "co", "tuyet", "grass"]
SEED = {"water": 0, "dirt": 1, "sand": 2, "stone": 3, "grass": 4, "co": 5, "tuyet": 6}  # hạt giống môi, góc
FILL_SEED = {"dirt": 10, "sand": 11, "stone": 12, "water": 13, "co": 14, "tuyet": 15}  # hạt giống nền ô


def P(p):
    return (p[0] * SS, p[1] * SS)


def canvas():
    return Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))


def diamond_mask(grow=1.5):
    """chân thoi ô lát, phình ra grow px để hai ô chồng khít (không lộ vệt khử răng cưa)"""
    m = Image.new("L", (W * SS, H * SS), 0)
    g = grow
    ImageDraw.Draw(m).polygon([P((TOP[0], TOP[1] - g)), P((RIGHT[0] + 2 * g, RIGHT[1])), P((BOT[0], BOT[1] + g)), P((LEFT[0] - 2 * g, LEFT[1]))], fill=255)
    return m


def darker(c, k=0.78):
    return tuple(int(v * k) for v in c[:3])


def lighter(c, k=0.18):
    return tuple(int(v + (255 - v) * k) for v in c[:3])


def over(img, mask, draw_fn):
    """vẽ lên một lớp riêng rồi phủ chồng (alpha_composite) trong vùng mask: nét mờ không đục thủng nền"""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(lay))
    la = np.asarray(lay.split()[3]).astype(np.uint16) * np.asarray(mask).astype(np.uint16) // 255
    lay.putalpha(Image.fromarray(la.astype(np.uint8)))
    img.alpha_composite(lay)


# 9 bản dời theo lưới ô lát (px ảnh phóng): nền ô lặp tuần hoàn
LATTICE = [((du - dv) * GX * SS, (du + dv) * GY * SS) for du in (-1, 0, 1) for dv in (-1, 0, 1)]
DIAMOND_AREA, CANVAS_AREA = 192 * 96 / 2, W * H


def tiled(img, mask, items, draw_one):
    """vẽ từng vật (toạ độ đất u, v trong [0,1)) ở cả 9 bản dời rồi cắt theo mask: vật chạm mép ô hiện tiếp ở ô bên cạnh"""
    def fn(d):
        for it in items:
            for ox, oy in LATTICE:
                draw_one(d, it, ox, oy)
    over(img, mask, fn)


def hatch_tiled(img, mask, col, rnd, n, ln=(10, 22), alpha=70, ang=-0.55):
    """gạch chì lặp tuần hoàn; n tính như hatch cũ (số lần thử trên cả khung) để giữ độ dày nét"""
    k = max(1, round(n * DIAMOND_AREA / CANVAS_AREA))
    items = []
    for _ in range(k):
        x, y = GP((rnd.random(), rnd.random()))
        L = rnd.uniform(*ln) * SS
        a = ang + rnd.uniform(-0.15, 0.15)
        items.append((x, y, x + math.cos(a) * L, y + math.sin(a) * L))
    tiled(img, mask, items, lambda d, it, ox, oy: d.line([(it[0] + ox, it[1] + oy), (it[2] + ox, it[3] + oy)], fill=col + (alpha,), width=SS))


def hatch(img, mask, col, rnd, n=260, ln=(10, 22), alpha=70, ang=-0.55):
    """gạch chì: nét ngắn chéo, nhạt, trong vùng mask (môi, góc)"""
    mw, mh = mask.size
    mp = mask.load()

    def fn(d):
        for _ in range(n):
            x, y = rnd.uniform(0, mw), rnd.uniform(0, mh)
            if mp[int(min(mw - 1, x)), int(min(mh - 1, y))] < 128:
                continue
            L = rnd.uniform(*ln) * SS
            a = ang + rnd.uniform(-0.15, 0.15)
            d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=col + (alpha,), width=SS)
    over(img, mask, fn)


def finish(img):
    return img.resize((W, H), Image.LANCZOS)


def rand_pts(rnd, n):
    return [(rnd.random(), rnd.random()) for _ in range(n)]


def fill(kind, seed):
    # màu, vân phủ kín cả khung (vân lặp tuần hoàn nên ngoài thoi cũng đúng là vân ô bên cạnh), thu nhỏ rồi mới cắt theo thoi bằng mặt
    # nạ thu kiểu BOX: thu LANCZOS trên mép alpha cứng làm dải sát mép sáng hơn (ringing), ô vẽ sau đè lên ô trước thành vệt trắng
    rnd = random.Random(seed)
    clip = diamond_mask()
    m = Image.new("L", clip.size, 255)
    img = Image.new("RGBA", clip.size, COL[kind] + (255,))
    d = ImageDraw.Draw(img)
    if kind == "dirt":
        hatch_tiled(img, m, darker(COL[kind]), rnd, 320)
        c = darker(COL[kind], 0.68) + (200,)
        peb = [(GP(p), rnd.uniform(1.2, 2.6) * SS) for p in rand_pts(rnd, 28)]  # sỏi, hạt đất
        tiled(img, m, peb, lambda dd, it, ox, oy: dd.ellipse([it[0][0] + ox - it[1], it[0][1] + oy - it[1] * 0.7, it[0][0] + ox + it[1], it[0][1] + oy + it[1] * 0.7], fill=c))
    elif kind == "sand":
        hatch_tiled(img, m, darker(COL[kind], 0.86), rnd, 220, alpha=55)
        c = darker(COL[kind], 0.72) + (190,)
        dots = [(GP(p), rnd.uniform(0.7, 1.4) * SS) for p in rand_pts(rnd, 49)]
        tiled(img, m, dots, lambda dd, it, ox, oy: dd.ellipse([it[0][0] + ox - it[1], it[0][1] + oy - it[1], it[0][0] + ox + it[1], it[0][1] + oy + it[1]], fill=c))
    elif kind == "stone":
        hatch_tiled(img, m, darker(COL[kind], 0.85), rnd, 160, alpha=45)
        # đá cuội: viên tròn dẹt, viền mực, nằm trọn trong ô (lưới 4 x 3)
        for gy in range(3):
            for gx in range(4):
                u, v = (gx + 0.5 + rnd.uniform(-0.2, 0.2)) / 4, (gy + 0.5 + rnd.uniform(-0.2, 0.2)) / 3
                x = TOP[0] + (u - v) * 96
                y = TOP[1] + (u + v) * 48
                rx, ry = rnd.uniform(15, 20), rnd.uniform(7, 10)
                box = [P((x - rx, y - ry)), P((x + rx, y + ry))]
                box = [box[0][0], box[0][1], box[1][0], box[1][1]]
                d.ellipse(box, fill=lighter(COL[kind], rnd.uniform(0.05, 0.25)) + (255,), outline=darker(COL[kind], 0.55) + (255,), width=int(1.6 * SS))
    elif kind == "co":
        hatch_tiled(img, m, darker(COL[kind], 0.72), rnd, 560, alpha=95)  # dày như vân chì đồng cỏ của nền
        c = darker(COL[kind], 0.55) + (230,)
        tufts = []
        for p in rand_pts(rnd, 7):  # búi cỏ ngắn như đồng cỏ của nền
            x, y = GP(p)
            tufts.append([(x + k * 2.2 * SS, y, x + k * 3.6 * SS, y - rnd.uniform(4, 6.5) * SS) for k in (-1, 0, 1)])
        tiled(img, m, tufts, lambda dd, it, ox, oy: [dd.line([(a + ox, b + oy), (cc + ox, e + oy)], fill=c, width=int(1.3 * SS)) for a, b, cc, e in it])
    elif kind == "tuyet":
        img = snow_image()  # đúng vân tuyết của nền Noel
    elif kind == "water":
        hatch_tiled(img, m, lighter(COL[kind], 0.35), rnd, 180, ln=(14, 30), alpha=90, ang=0.0)
        rip = [(GP(p), rnd.uniform(8, 14) * SS) for p in rand_pts(rnd, 9)]  # gợn trắng
        tiled(img, m, rip, lambda dd, it, ox, oy: dd.arc([it[0][0] + ox - it[1], it[0][1] + oy - it[1] * 0.4, it[0][0] + ox + it[1], it[0][1] + oy + it[1] * 0.4], 200, 340, fill=(255, 255, 255, 220), width=int(1.8 * SS)))
    out = img.convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    out.putalpha(clip.resize((W, H), Image.BOX))
    return out


def gadd(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k)


def lip_profile(rnd):
    """độ sâu nét môi theo s ∈ [0,1] dọc mép: D0 ở hai đầu và ở mọi khe giữa các vỏ sò. Vỏ đầu [0, E1], [1 - E1, 1] thấp và tròn hơn
    (góc lồi trùm lên), SHELLS vỏ giữa cao"""
    w = (1 - 2 * E1) / SHELLS
    spans = [(0.0, E1, END_AMP * rnd.uniform(0.85, 1.0), 1.25)]
    spans += [(E1 + k * w, E1 + (k + 1) * w, rnd.uniform(0.62, 1.0), 0.8) for k in range(SHELLS)]
    spans += [(1 - E1, 1.0, END_AMP * rnd.uniform(0.85, 1.0), 1.25)]
    ph = rnd.uniform(0, 6.28)

    def dep(s):
        for a, b, amp, ex in spans:
            if s <= b:
                t = min(1.0, max(0.0, (s - a) / (b - a)))
                wob = 1 + 0.06 * math.sin(s * 23 + ph)  # nét tay hơi rung
                return D0 + AMP * amp * (math.sin(math.pi * t) ** ex) * wob
        return D0
    return dep


def band(img, kind, rnd, poly_g, mask_edges):
    """phủ vùng poly (toạ độ đất) bằng màu loại kind + vân chì; alpha mờ dần ra ngoài các mép mask_edges"""
    c = COL[kind]
    poly = [GP(p) for p in poly_g]
    m = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    if kind == "tuyet":  # vân tuyết lặp theo lưới: liền với ô tuyết bên cạnh
        lay = snow_image()
        lay.putalpha(m)
    else:
        lay = canvas()
        ImageDraw.Draw(lay).polygon(poly, fill=c + (255,))
        hatch(lay, m, darker(c, 0.8), rnd, 90, ln=(6, 12), alpha=80)
    apply_alpha(lay, feather(*mask_edges))
    img.alpha_composite(lay)


def ink(img, pts_g, w=1.7):
    ImageDraw.Draw(img).line([GP(p) for p in pts_g], fill=INK, width=int(w * SS), joint="curve")


def blades(img, kind, rnd, pts_g, step=5):
    """vài ngọn cỏ ở mép trong nét môi (cỏ nền, ô cỏ)"""
    if kind not in ("grass", "co"):
        return
    d = ImageDraw.Draw(img)
    for i in range(2, len(pts_g) - 1, step):
        x, y = G(*pts_g[i])
        h = rnd.uniform(3, 6)
        d.line([P((x, y)), P((x + rnd.uniform(-1.5, 1.5), y - h))], fill=darker(COL[kind], 0.6) + (255,), width=int(1.4 * SS))


def lip(kind, e, seed):
    """môi của loại kind chờm vào ô qua mép e. Nét mực từ đường mép kề này tới đường mép kề kia (hai đầu cách mép D0)"""
    rnd = random.Random(seed)
    a, b, n = EDGE_G[e]
    dep = lip_profile(rnd)
    N = 96
    inner = []
    for i in range(N + 1):
        s = i / N
        base = (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)
        inner.append(gadd(base, n, dep(s)))
    outer = [gadd(a, n, -OUTG), gadd(b, n, -OUTG)]
    img = canvas()
    band(img, kind, rnd, inner + outer[::-1], [e])
    blades(img, kind, rnd, inner)
    ink(img, inner)
    return finish(img)


def cvx(kind, q, seed):
    """góc lồi: hai mép kề góc q cùng loại kind chờm vào. Vỏ sò ôm góc là cung tròn nối khe đầu tiên của hai mép (cách đỉnh E1, sâu
    D0), giữa cung sâu CVX_MID theo đường phân giác; mảnh phủ kín phần môi giữa cung và đỉnh (hai vỏ đầu, đoạn hai nét môi chạy quá
    nhau)"""
    rnd = random.Random(seed)
    V = CORNER_G[q]
    na, nb = EDGE_G[q][2], EDGE_G[(q + 1) % 4][2]
    # toạ độ cục bộ: x dọc mép q (từ đỉnh, theo nb), y = độ sâu theo mép q (theo na); đối xứng qua đường phân giác x = y
    # tâm (c, c) cách đều (E1, D0) và (CVX_MID, CVX_MID)
    c = ((E1 ** 2 + D0 ** 2) - 2 * CVX_MID ** 2) / (2 * (E1 + D0) - 4 * CVX_MID)
    r = math.hypot(E1 - c, D0 - c)
    a0 = math.atan2(D0 - c, E1 - c)
    a1 = math.atan2(E1 - c, D0 - c)
    shell = []
    for i in range(41):
        ang = a0 + (a1 - a0) * i / 40
        x, y = c + r * math.cos(ang), c + r * math.sin(ang)
        shell.append(gadd(gadd(V, nb, x), na, y))
    a_out = gadd(gadd(V, nb, E1), na, -OUTG)
    b_out = gadd(gadd(V, na, E1), nb, -OUTG)
    v_out = gadd(gadd(V, na, -OUTG), nb, -OUTG)
    img = canvas()
    band(img, kind, rnd, [a_out] + shell + [b_out, v_out], [q, (q + 1) % 4])
    blades(img, kind, rnd, shell, step=8)
    ink(img, shell)
    return finish(img)


def corner(kind, q, seed):
    """góc lõm: ô chéo qua góc q là loại kind (cao hơn), hai ô kề không phải. Cung 1/4 bán kính D0 quanh đỉnh, nối tiếp tuyến với nét
    môi mà hai ô kề vẽ dọc mép chung với ô chéo"""
    rnd = random.Random(seed)
    V = CORNER_G[q]
    na, nb = EDGE_G[q][2], EDGE_G[(q + 1) % 4][2]
    arc = []
    for i in range(17):
        f = i / 16 * math.pi / 2
        arc.append((V[0] + D0 * (math.cos(f) * nb[0] + math.sin(f) * na[0]), V[1] + D0 * (math.cos(f) * nb[1] + math.sin(f) * na[1])))
    qa, qb = arc[0], arc[-1]
    img = canvas()
    band(img, kind, rnd, arc + [gadd(qb, nb, -OUTG), gadd(gadd(V, na, -OUTG), nb, -OUTG), gadd(qa, na, -OUTG)], [q, (q + 1) % 4])
    ink(img, arc)
    return finish(img)


def bank(e, seed, depth=15.0):
    """vách bờ đất ở mép xa (-tx, -ty) của ô nước: thấy thành đất nâu dưới môi cỏ"""
    EDGES = {2: (LEFT, TOP), 3: (TOP, RIGHT)}
    rnd = random.Random(seed)
    a, b = EDGES[e]
    cx, cy = 112, 64
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    l = math.hypot(cx - mx, cy - my)
    nx, ny = (cx - mx) / l, (cy - my) / l
    top_pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in [i / 30 for i in range(31)]]
    bot_pts = [(x + nx * 2, y + depth + ny * 2 + math.sin(i * 0.9 + rnd.uniform(0, 1)) * 1.2) for i, (x, y) in enumerate(top_pts)]
    img = canvas()
    d = ImageDraw.Draw(img)
    poly = [P(p) for p in top_pts + bot_pts[::-1]]
    soil = (150, 104, 66)
    d.polygon(poly, fill=soil + (255,))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    hatch(img, m, darker(soil, 0.7), rnd, 120, ln=(3, 7), alpha=120, ang=1.57)
    d.line([P(p) for p in bot_pts], fill=INK, width=int(1.6 * SS))
    d.line([P(p) for p in bot_pts], fill=(255, 255, 255, 200), width=int(1.0 * SS))  # viền bọt sát nước
    return finish(img)


def one_kind(kind, out):
    """fill + môi + góc lồi + tuýp góc lõm của một loại"""
    s = SEED[kind]
    if kind != "grass":
        fill(kind, FILL_SEED[kind]).save(os.path.join(out, f"fill_{kind}.png"))
    if kind != "water":
        for e in range(4):
            lip(kind, e, 100 + e + s * 10).save(os.path.join(out, f"lip_{kind}_{e}.png"))
            corner(kind, e, 200 + e + s * 10).save(os.path.join(out, f"cor_{kind}_{e}.png"))
            cvx(kind, e, 400 + e + s * 10).save(os.path.join(out, f"cvx_{kind}_{e}.png"))


if __name__ == "__main__":
    # py -3 -I make_tiles.py [loại ...] [--out thư_mục]: không ghi loại thì dựng tất cả (ghi đè ảnh cũ cùng hạt giống)
    args = [a for a in sys.argv[1:]]
    out = OUT
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        del args[i:i + 2]
    os.makedirs(out, exist_ok=True)
    kinds = args or ["dirt", "sand", "stone", "water", "grass", "co", "tuyet"]
    for kind in kinds:
        one_kind(kind, out)
    if not args:
        for e in (2, 3):
            bank(e, 300 + e).save(os.path.join(out, f"bank_{e}.png"))
    print("ok", out, kinds, "cỏ", GRASS)
