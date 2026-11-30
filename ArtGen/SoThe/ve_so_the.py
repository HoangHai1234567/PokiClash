# Sprite Sổ thẻ kiểu kệ trưng bày theo độ hiếm (người dùng 2026-11-30: "thiết kế kiểu này chưa đủ ấn tượng" → chọn "Kệ theo độ hiếm":
# cuộn dọc qua 5 kệ, mỗi độ hiếm một cảnh, càng xuống càng sang; thẻ chưa mở úp mặt, lưng mang màu và dấu độ hiếm).
# Cùng nét vẽ tay với cửa hàng bản 3 (ArtGen/Shop/v3/ve_ui.py: viền mực rung, nét chì chéo, vân giấy, caro thoi vẽ tay; tô phẳng, không
# gradient trơn, không quầng sáng). Vẽ bằng PIL, không lấy hình của game khác.
# - lung_<bậc> 320×464: lưng thẻ (bằng thẻ kit The): nền màu độ hiếm trầm có caro thoi, khung kem mảnh, huy hiệu tròn giữa với dấu độ
#   hiếm (Thường chấm tròn, Khá lá, Hiếm viên ngọc, Sử thi sao, Huyền thoại vương miện); chừa chỗ đáy cho nhãn "Mở ở cấp n" của code.
# - ke_<bậc> 1060×140: tấm kệ dưới mỗi hàng thẻ (mặt trên sáng, mặt trước, mép dưới): Thường ván gỗ, Khá cành gỗ có lá, Hiếm gờ pha lê
#   rủ tinh thể, Sử thi đệm nhung tím viền vàng có nút, Huyền thoại bệ vàng hoa văn gắn ngọc. Ảnh Simple (hàng thẻ luôn rộng ~1040).
# - nen_ke 400×400 (9 mảnh 64): tấm nền mục xám để code tô màu độ hiếm trầm; bang_ke 700×100 (9 mảnh 44): băng tên mục xám để tô màu
#   độ hiếm (trắng nhân màu thành màu đó, nét mực giữ đen).
# Chạy: py -3 -I ve_so_the.py [--assets]  → out/ (xem trước + to_xem.png) hoặc Assets/03 Art/SoThe/.
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get("POKI_PROJ") or os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Shop", "v3"))
import ve_ui as V  # noqa: E402  (chỉ dùng hàm vẽ; OUT của ve_ui không dùng)
from PIL import Image, ImageChops, ImageDraw, ImageFilter  # noqa: E402

SS = V.SS
OUT = os.path.join(PROJ, "Assets", "03 Art", "SoThe") if "--assets" in sys.argv else os.path.join(HERE, "out")
CREAM = (243, 234, 214, 255)
INK = V.INK

# màu độ hiếm (Elements.RarityColor)
RAR = [("thuong", "#b9b1a3"), ("kha", "#6cbf4f"), ("hiem", "#4a90d9"), ("suthi", "#9a6ad6"), ("huyenthoai", "#f39a2d")]


def finish(im, w, h, name):
    im = im.resize((w, h), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"))
    print(name, w, h)
    return im


def mul(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def colored(lum, color, alpha):
    """Tô màu color theo độ sáng lum (255 = đúng màu), alpha là mặt nạ."""
    ch = [ImageChops.multiply(lum, Image.new("L", lum.size, color[i])) for i in range(3)]
    return Image.merge("RGBA", ch + [alpha])


def two_tone(w, h, mask, lo, hi, seed, spacing=6, drop=(10, 26)):
    hv = V.hatch(w, h, seed, spacing=spacing, drop=drop, angle=-58)
    out = []
    for c in range(3):
        a = Image.new("L", mask.size, lo[c])
        b = Image.new("L", mask.size, hi[c])
        ch = Image.composite(b, a, mask)
        ch = ImageChops.multiply(ch, ImageChops.add(hv, Image.new("L", hv.size, 20)))
        out.append(V.add_grain(ch, V.paper(w, h, 6, seed + c)))
    return out


def poly_mask(w, h, poly):
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in poly], fill=255)
    return m


def fill_poly(im, poly, color, seed, ink=3.0, tex=True, wob=0.6):
    """Tô đa giác màu phẳng (có nét chì) + viền mực tay."""
    w, h = im.size[0] // SS, im.size[1] // SS
    m = poly_mask(w, h, poly)
    lum = V.tex_fill(w, h, seed, level=255, spacing=6, drop=(6, 16), grain_amp=6) if tex else Image.new("L", m.size, 255)
    im.alpha_composite(colored(lum, color, m))
    if ink > 0:
        ring, _ = V.hand_stroke(w, h, V.poly_path(poly, 1.5), ink, seed + 5, wob=wob, double=False)
        im.alpha_composite(V.ink_layer(ring, INK))


def ellipse_poly(cx, cy, rx, ry, n=48, rot=0.0):
    return [(cx + math.cos(rot) * math.cos(2 * math.pi * i / n) * rx - math.sin(rot) * math.sin(2 * math.pi * i / n) * ry,
             cy + math.sin(rot) * math.cos(2 * math.pi * i / n) * rx + math.cos(rot) * math.sin(2 * math.pi * i / n) * ry) for i in range(n)]


def star_poly(cx, cy, r_out, r_in, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        a = rot + math.pi * i / n
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


# ---------- dấu độ hiếm (giữa lưng thẻ) ----------

def emblem(im, k, cx, cy, s, color, seed):
    bright = mix(color, (255, 255, 255), 0.18)
    if k == 0:  # Thường: chấm tròn trong vòng
        fill_poly(im, ellipse_poly(cx, cy, s * 0.62, s * 0.62), CREAM, seed, 3.2)
        fill_poly(im, ellipse_poly(cx, cy, s * 0.3, s * 0.3), bright, seed + 1, 3.0)
    elif k == 1:  # Khá: chiếc lá có gân
        leaf = []
        for i in range(41):
            t = i / 40
            leaf.append((cx - s * 0.75 + t * s * 1.5, cy - math.sin(t * math.pi) * s * 0.52 + (t - 0.5) * s * 0.3))
        for i in range(41):
            t = 1 - i / 40
            leaf.append((cx - s * 0.75 + t * s * 1.5, cy + math.sin(t * math.pi) * s * 0.42 + (t - 0.5) * s * 0.3))
        fill_poly(im, leaf, CREAM, seed, 3.2)
        w, h = im.size[0] // SS, im.size[1] // SS
        vein = Image.new("L", im.size, 0)
        ImageDraw.Draw(vein).line([((cx - s * 0.66) * SS, (cy - s * 0.12) * SS), ((cx + s * 0.7) * SS, (cy + s * 0.1) * SS)], fill=255, width=int(3 * SS))
        for j in range(3):
            x = cx - s * 0.35 + j * s * 0.35
            y = cy - s * 0.06 + j * s * 0.06
            ImageDraw.Draw(vein).line([(x * SS, y * SS), ((x + s * 0.18) * SS, (y - s * 0.28) * SS)], fill=255, width=int(2.4 * SS))
            ImageDraw.Draw(vein).line([(x * SS, y * SS), ((x + s * 0.2) * SS, (y + s * 0.24) * SS)], fill=255, width=int(2.4 * SS))
        im.alpha_composite(V.ink_layer(vein.filter(ImageFilter.GaussianBlur(SS * 0.4)), INK))
    elif k == 2:  # Hiếm: viên ngọc mài mặt
        top, mid, bot = cy - s * 0.66, cy - s * 0.18, cy + s * 0.74
        gem = [(cx - s * 0.42, top), (cx + s * 0.42, top), (cx + s * 0.78, mid), (cx, bot), (cx - s * 0.78, mid)]
        fill_poly(im, gem, CREAM, seed, 3.4)
        fill_poly(im, [(cx - s * 0.42, top), (cx + s * 0.42, top), (cx + s * 0.2, mid), (cx - s * 0.2, mid)], bright, seed + 2, 2.4)
        fill_poly(im, [(cx - s * 0.2, mid), (cx + s * 0.2, mid), (cx, bot)], mix(color, (255, 255, 255), 0.5), seed + 3, 2.4)
    elif k == 3:  # Sử thi: sao năm cánh, lõi sao nhỏ
        fill_poly(im, star_poly(cx, cy + s * 0.06, s * 0.86, s * 0.38), CREAM, seed, 3.4)
        fill_poly(im, star_poly(cx, cy + s * 0.06, s * 0.36, s * 0.16), bright, seed + 2, 2.4)
    else:  # Huyền thoại: vương miện ba đỉnh gắn ngọc
        b, t = cy + s * 0.5, cy - s * 0.62
        crown = [(cx - s * 0.82, b), (cx - s * 0.86, t + s * 0.32), (cx - s * 0.44, cy - s * 0.02), (cx, t), (cx + s * 0.44, cy - s * 0.02),
                 (cx + s * 0.86, t + s * 0.32), (cx + s * 0.82, b)]
        fill_poly(im, crown, (255, 214, 92, 255), seed, 3.4)
        fill_poly(im, [(cx - s * 0.86, b - s * 0.04), (cx + s * 0.86, b - s * 0.04), (cx + s * 0.86, b + s * 0.24), (cx - s * 0.86, b + s * 0.24)],
                  (232, 170, 50, 255), seed + 1, 3.0)
        for j, (gx, gc) in enumerate(((-0.46, (232, 72, 72, 255)), (0.0, (74, 150, 232, 255)), (0.46, (232, 72, 72, 255)))):
            fill_poly(im, ellipse_poly(cx + gx * s, b + s * 0.1, s * 0.1, s * 0.1, 20), gc, seed + 4 + j, 2.0, tex=False)
        for px in (-0.86, 0.0, 0.86):
            yy = t + s * 0.32 if px else t
            fill_poly(im, ellipse_poly(cx + px * s, yy - s * 0.04, s * 0.11, s * 0.11, 20), CREAM, seed + 8, 2.0, tex=False)


# ---------- lưng thẻ ----------

def card_back(k, key, hexcol, w=320, h=464, r=20, line=6):
    col = V.hexc(hexcol)
    lo, hi = mul(col, 0.34), mul(col, 0.46)
    path = V.rr_path(line / 2 + 1.5, line / 2 + 1.5, w - line / 2 - 1.5, h - line / 2 - 1.5, r - line / 2)
    ring, shape = V.hand_stroke(w, h, path, line, 300 + k)
    m = V.diamonds_hand(w, h, 46, 0, 255, 310 + k)
    rr_, gg, bb = two_tone(w, h, m, lo, hi, 320 + k)
    im = Image.merge("RGBA", (rr_, gg, bb, shape))
    # khung kem mảnh bên trong + thoi nhỏ ở bốn góc
    ins = 17
    fpath = V.rr_path(ins, ins, w - ins, h - ins, r - 8)
    fr, _ = V.hand_stroke(w, h, fpath, 2.6, 330 + k, wob=0.6, var=0.15, double=False)
    im.alpha_composite(V.ink_layer(fr.point(lambda v: int(v * 0.85)), CREAM))
    for (x, y) in ((ins + 14, ins + 14), (w - ins - 14, ins + 14), (ins + 14, h - ins - 14), (w - ins - 14, h - ins - 14)):
        fill_poly(im, [(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], CREAM, 340 + k, 1.8, tex=False)
    # huy hiệu giữa: tia vẽ tay mờ, vòng màu độ hiếm viền mực, dấu độ hiếm kem
    cx, cy, R = w / 2, h * 0.43, 82
    a = V.rays(w, h, cx, cy, 20, 170, 30, 350 + k)
    a = ImageChops.multiply(a, ImageChops.subtract(shape, ring))
    im.alpha_composite(V.ink_layer(a, CREAM))
    fill_poly(im, ellipse_poly(cx, cy, R, R, 64), mix(col, (0, 0, 0), 0.08), 360 + k, 5.0)
    inner, _ = V.hand_stroke(w, h, V.ellipse_path(cx, cy, R - 12, R - 12), 2.2, 365 + k, wob=0.5, double=False)
    im.alpha_composite(V.ink_layer(inner.point(lambda v: int(v * 0.6)), CREAM))
    emblem(im, k, cx, cy, 60, col, 370 + k * 11)
    im.alpha_composite(V.ink_layer(ring))
    return finish(im, w, h, "lung_" + key)


# ---------- tấm kệ ----------

def shelf(k, key, w=1060, h=140, line=5):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    top0, top1, bot = 10, 40, 100  # mặt trên y 10..40, mặt trước 40..100
    rnd = random.Random(400 + k)
    if k == 0:  # ván gỗ
        fill_poly(im, [(14, top1), (w - 14, top1), (w - 6, bot), (6, bot)], (138, 92, 54, 255), 401, line)
        fill_poly(im, [(30, top0), (w - 30, top0), (w - 14, top1), (14, top1)], (176, 124, 78, 255), 402, line - 1)
        grain = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(grain)
        for j in range(4):
            wob = V.Wobble(410 + j, 1.6, ((260, 1.0), (90, 0.5)))
            y = top1 + 12 + j * 12
            x0 = rnd.uniform(30, 200)
            pts = [((x0 + x) * SS, (y + wob(x)) * SS) for x in range(0, int(w - 60 - x0), 4)]
            d.line(pts, fill=150, width=int(2 * SS))
        im.alpha_composite(V.ink_layer(ImageChops.multiply(grain, poly_mask(w, h, [(14, top1), (w - 14, top1), (w - 6, bot), (6, bot)])), (70, 42, 22, 255)))
        for x in (40, w - 40):
            fill_poly(im, ellipse_poly(x, (top1 + bot) / 2, 6, 6, 16), (70, 60, 60, 255), 420, 1.6, tex=False)
    elif k == 1:  # cành gỗ có lá, rêu
        fill_poly(im, [(14, top1), (w - 14, top1), (w - 6, bot - 8), (6, bot - 8)], (112, 96, 58, 255), 431, line)
        fill_poly(im, [(30, top0), (w - 30, top0), (w - 14, top1), (14, top1)], (150, 170, 80, 255), 432, line - 1)  # rêu mặt trên
        for i in range(9):
            x = 60 + i * (w - 120) / 8 + rnd.uniform(-20, 20)
            for j in range(3):
                ang = math.radians(rnd.uniform(55, 125)) + (j - 1) * 0.5
                lx, ly = x + math.cos(ang) * 22, bot - 8 + math.sin(ang) * 22
                fill_poly(im, ellipse_poly(lx, ly, 20, 9, 24, ang), (96, 176, 70, 255) if j != 1 else (124, 200, 88, 255), 440 + i * 3 + j, 2.4)
        for i in range(14):  # búi rêu trên mép
            x = 40 + i * (w - 80) / 13 + rnd.uniform(-10, 10)
            fill_poly(im, ellipse_poly(x, top0 + 4, rnd.uniform(14, 22), 7, 20), (120, 186, 76, 255), 470 + i, 2.0)
    elif k == 2:  # gờ pha lê rủ tinh thể
        face = [(14, top1), (w - 14, top1), (w - 6, bot - 18), (6, bot - 18)]
        fill_poly(im, face, (84, 160, 232, 255), 481, line)
        fill_poly(im, [(30, top0), (w - 30, top0), (w - 14, top1), (14, top1)], (196, 232, 255, 255), 482, line - 1)
        x = 10
        i = 0
        while x < w - 30:
            ww = rnd.uniform(26, 46)
            L = rnd.uniform(14, 30) if i % 3 else rnd.uniform(28, 40)
            col = (120, 190, 245, 255) if i % 2 else (160, 212, 250, 255)
            fill_poly(im, [(x, bot - 20), (x + ww, bot - 20), (x + ww * 0.5, bot - 20 + L)], col, 490 + i, 2.6)
            x += ww - 2
            i += 1
        for i in range(10):  # mặt vát pha lê trên mặt trước
            cx = 70 + i * (w - 140) / 9
            fill_poly(im, [(cx - 22, top1 + 4), (cx + 10, top1 + 4), (cx - 6, bot - 22)], (140, 200, 246, 255), 520 + i, 0, tex=False)
    elif k == 3:  # đệm nhung tím viền vàng có nút
        fill_poly(im, [(14, top1), (w - 14, top1), (w - 6, bot), (6, bot)], (106, 63, 176, 255), 531, line)
        fill_poly(im, [(30, top0), (w - 30, top0), (w - 14, top1), (14, top1)], (138, 92, 210, 255), 532, line - 1)
        fill_poly(im, [(12, top1 - 2), (w - 12, top1 - 2), (w - 12, top1 + 8), (12, top1 + 8)], (232, 184, 74, 255), 533, 2.6)
        fill_poly(im, [(8, bot - 10), (w - 8, bot - 10), (w - 6, bot), (6, bot)], (232, 184, 74, 255), 534, 2.6)
        for i in range(12):
            x = 50 + i * (w - 100) / 11
            fill_poly(im, ellipse_poly(x, (top1 + bot) / 2 + 2, 7, 7, 18), (232, 184, 74, 255), 540 + i, 2.0, tex=False)
            if i < 11:
                seam = Image.new("L", im.size, 0)
                xm = x + (w - 100) / 22
                ImageDraw.Draw(seam).line([(xm * SS, (top1 + 12) * SS), (xm * SS, (bot - 14) * SS)], fill=120, width=int(2 * SS))
                im.alpha_composite(V.ink_layer(seam.filter(ImageFilter.GaussianBlur(SS * 0.4)), (60, 30, 110, 255)))
    else:  # bệ vàng hoa văn gắn ngọc
        fill_poly(im, [(14, top1), (w - 14, top1), (w - 6, bot), (6, bot)], (224, 165, 46, 255), 551, line)
        fill_poly(im, [(30, top0), (w - 30, top0), (w - 14, top1), (14, top1)], (255, 215, 106, 255), 552, line - 1)
        fill_poly(im, [(6, bot - 14), (w - 6, bot - 14), (w - 2, bot + 6), (2, bot + 6)], (168, 112, 28, 255), 553, 3.0)
        for i in range(16):  # vòng cung hoa văn
            x0 = 30 + i * (w - 60) / 16
            x1 = x0 + (w - 60) / 16
            arc = [(x0 + (x1 - x0) * t / 12, top1 + 8 + math.sin(math.pi * t / 12) * 22) for t in range(13)]
            mk = Image.new("L", im.size, 0)
            ImageDraw.Draw(mk).line([(x * SS, y * SS) for x, y in arc], fill=200, width=int(2.4 * SS))
            im.alpha_composite(V.ink_layer(mk.filter(ImageFilter.GaussianBlur(SS * 0.4)), (140, 88, 20, 255)))
        for i in range(5):
            x = 110 + i * (w - 220) / 4
            gc = (220, 60, 70, 255) if i % 2 == 0 else (70, 140, 230, 255)
            fill_poly(im, [(x, top1 + 10), (x + 14, top1 + 26), (x, top1 + 42), (x - 14, top1 + 26)], gc, 560 + i, 2.4)
    return finish(im, w, h, "ke_" + key)


# ---------- nền mục, băng tên mục (xám để code tô màu) ----------

def section_panel(w=400, h=400, r=34, line=6):
    path = V.rr_path(line / 2 + 1.5, line / 2 + 1.5, w - line / 2 - 1.5, h - line / 2 - 1.5, r - line / 2)
    ring, shape = V.hand_stroke(w, h, path, line, 601)
    lum = ImageChops.multiply(V.tex_fill(w, h, 603, level=255, spacing=8, drop=(8, 18)), V.diamonds_hand(w, h, 64, 222, 255, 605))
    im = V.gray_rgba(lum, shape)
    im.alpha_composite(V.ink_layer(ring))
    return finish(im, w, h, "nen_ke")


def section_band(w=700, h=100, r=22, line=6):
    path = V.rr_path(line / 2 + 1, line / 2 + 1, w - line / 2 - 1, h - line / 2 - 1, r - line / 2)
    ring, shape = V.hand_stroke(w, h, path, line, 611)
    m = V.diamonds_hand(w, h, 44, 0, 255, 613)
    lum = Image.composite(Image.new("L", m.size, 255), Image.new("L", m.size, 222), m)
    lum = ImageChops.multiply(lum, V.tex_fill(w, h, 615, level=255, spacing=6, drop=(8, 20), grain_amp=6))
    im = V.gray_rgba(lum, shape)
    hl = Image.new("L", im.size, 0)
    wob = V.Wobble(617, 1.2)
    pts = [((line + 10 + x) * SS, (line + 7 + wob(x)) * SS) for x in range(0, w - 2 * line - 20, 3)]
    ImageDraw.Draw(hl).line(pts, fill=140, width=int(4 * SS), joint="curve")
    hl = ImageChops.multiply(hl, shape)
    im.alpha_composite(Image.merge("RGBA", (Image.new("L", hl.size, 255),) * 3 + (hl,)))
    im.alpha_composite(V.ink_layer(ring))
    return finish(im, w, h, "bang_ke")


def preview(backs, shelves):
    # tờ xem trước: nền tối như trang Sổ thẻ, 5 lưng thẻ đứng trên kệ tương ứng
    W, H = 1100, 5 * 260 + 40
    sheet = Image.new("RGBA", (W, H), (31, 31, 43, 255))
    for i, (b, s) in enumerate(zip(backs, shelves)):
        y = 20 + i * 260
        bb = b.resize((140, 203))
        for j in range(5):
            sheet.alpha_composite(bb, (60 + j * 200, y + 10))
        sheet.alpha_composite(s, (20, y + 150))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    sheet.save(os.path.join(HERE, "out", "to_xem.png"))
    print("to_xem.png")


if __name__ == "__main__":
    backs = [card_back(k, key, c) for k, (key, c) in enumerate(RAR)]
    shelves = [shelf(k, key) for k, (key, c) in enumerate(RAR)]
    section_panel()
    section_band()
    preview(backs, shelves)
