# Sprite 3 hộp Đảo Đấu Trường bản 2 (người dùng 2026-12-04: "thiết kế lại 3 pop up này cho đẹp hơn, nhìn phải ra chất luôn, hiện nhìn quá
# đơn giản và xấu quá": Bảng vàng, Quầy đổi xu, Bục vinh quang). Cùng nét vẽ tay với cửa hàng bản 3 (ArtGen/Shop/v3/ve_ui.py: viền mực
# rung, nét chì chéo, vân giấy; tô phẳng, không gradient trơn, không quầng sáng). Hình xám / trắng để code tô màu (trắng nhân màu thành
# đúng màu đó, nét mực giữ tối). Vẽ bằng PIL, không lấy hình của game khác.
# - hop_dong 320×120 (Sliced 34, 34, 34, 42): tấm một dòng (bảng hạng, bậc): thân sáng, môi tối dưới, viền sáng trong, viền mực tay.
# - hop_buc 300×300 (Sliced trái / phải 40, trên 112, dưới 40): khối bục nhìn hơi từ trên: mặt trên sáng hình thang, đai trang trí,
#   mặt trước có nét chì, chân tối; tô vàng / bạc / đồng.
# - hop_huy_chuong 128×128: huy chương răng cưa (vành tối, lòng sáng, vòng mảnh trong) để ghi số hạng; tô theo hạng.
# - hop_nguyet_que 400×300: vòng nguyệt quế hai cành ôm từ đáy lên, lá có gân; tô vàng sau huy hiệu bậc / hạng 1.
# - hop_vien_sang 320×120 (Sliced 34): viền tô sáng một dòng (dòng của bạn, bậc đang đứng): khung rỗng nét đậm.
# Chạy: py -3 -I ve_hop.py [--assets]  → out/ (xem trước + to_xem.png) hoặc Assets/03 Art/Arena/hop/.
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get("POKI_PROJ") or os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Shop", "v3"))
import ve_ui as V  # noqa: E402  (chỉ dùng hàm vẽ; OUT của ve_ui không dùng)
from PIL import Image, ImageChops, ImageDraw, ImageFilter  # noqa: E402

SS = V.SS
INK = V.INK
OUT = os.path.join(PROJ, "Assets", "03 Art", "Arena", "hop") if "--assets" in sys.argv else os.path.join(HERE, "out")


def finish(im, w, h, name):
    im = im.resize((w, h), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"))
    print(name, w, h)
    return im


def poly_mask(w, h, poly):
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in poly], fill=255)
    return m


def lum_fill(w, h, level, seed, spacing=6, drop=(6, 16)):
    return V.tex_fill(w, h, seed, level=level, spacing=spacing, drop=drop, grain_amp=6)


def ink_poly(w, h, poly, width, seed, wob=0.7):
    ring, shape = V.hand_stroke(w, h, V.poly_path(poly, 1.5), width, seed, wob=wob, double=False)
    return ring, shape


def wavy_line(w, h, x0, x1, y, width, seed, amp=1.2):
    m = Image.new("L", (w * SS, h * SS), 0)
    wob = V.Wobble(seed, amp)
    pts = [((x) * SS, (y + wob(x)) * SS) for x in range(int(x0), int(x1) + 1, 3)]
    ImageDraw.Draw(m).line(pts, fill=255, width=max(1, int(width * SS)), joint="curve")
    return m.filter(ImageFilter.GaussianBlur(SS * 0.35))


# ---------- tấm dòng ----------

def row_plate(w=320, h=120, r=26, line=5, body=236, lip=168, lip_h=16):
    path = V.rr_path(line / 2 + 1, line / 2 + 1, w - line / 2 - 1, h - line / 2 - 1, r - line / 2)
    ring, shape = V.hand_stroke(w, h, path, line, 501)
    lum = lum_fill(w, h, body, 503)
    wob = V.Wobble(505, 1.3)
    lip_m = Image.new("L", lum.size, 0)
    ImageDraw.Draw(lip_m).polygon([(0, h * SS)] + [(x * SS, (h - line - lip_h + wob(x)) * SS) for x in range(0, w + 1, 3)] + [(w * SS, h * SS)], fill=255)
    lum = Image.composite(lum_fill(w, h, lip, 507, drop=(6, 14)), lum, lip_m)
    # viền sáng trong bám trong viền mực (như nút giá)
    rim, _ = V.hand_stroke(w, h, V.rr_path(line + 4, line + 4, w - line - 4, h - line - lip_h - 4, r - line - 3), 3.0, 509, wob=0.6, double=False)
    lum = Image.composite(Image.new("L", lum.size, 255), lum, ImageChops.multiply(rim, Image.new("L", rim.size, 150)))
    im = V.gray_rgba(lum, shape)
    im.alpha_composite(V.ink_layer(ring))
    return finish(im, w, h, "hop_dong")


def row_glow(w=320, h=120, r=26, line=9):
    # khung rỗng nét đậm trắng (code tô vàng / lá) đè lên tấm dòng để tô sáng dòng của bạn
    path = V.rr_path(line / 2 + 1, line / 2 + 1, w - line / 2 - 1, h - line / 2 - 1, r - line / 2)
    ring, _ = V.hand_stroke(w, h, path, line, 521, wob=0.9, double=False)
    im = Image.new("RGBA", ring.size, (255, 255, 255, 0))
    im.putalpha(ring)
    return finish(im, w, h, "hop_vien_sang")


# ---------- khối bục ----------

def podium(w=300, h=300, line=6):
    inset, top0, top1 = 30, 8, 60      # mặt trên: hình thang y 8..60, hai góc trên thụt vào 30
    band0, band1 = 78, 100             # đai trang trí trên mặt trước
    foot0, bot = 262, 292              # chân tối
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    x0, x1 = line + 2, w - line - 2
    front = [(x0, top1), (x1, top1), (x1, bot), (x0, bot)]
    top = [(x0 + inset, top0), (x1 - inset, top0), (x1, top1), (x0, top1)]
    sil = [(x0 + inset, top0), (x1 - inset, top0), (x1, top1), (x1, bot), (x0, bot), (x0, top1)]
    shape = poly_mask(w, h, sil)
    lum = lum_fill(w, h, 214, 531, spacing=6, drop=(8, 20))
    lum = Image.composite(lum_fill(w, h, 252, 533, drop=(3, 9)), lum, poly_mask(w, h, top))
    lum = Image.composite(lum_fill(w, h, 172, 535, drop=(6, 14)), lum, poly_mask(w, h, [(x0, band0), (x1, band0), (x1, band1), (x0, band1)]))
    lum = Image.composite(lum_fill(w, h, 156, 537, drop=(6, 14)), lum, poly_mask(w, h, [(x0, foot0), (x1, foot0), (x1, bot), (x0, bot)]))
    # vạch sáng dọc mép trái mặt trước (ánh vẽ, không gradient)
    lum = Image.composite(Image.new("L", lum.size, 236), lum, poly_mask(w, h, [(x0 + 10, band1 + 8), (x0 + 22, band1 + 8), (x0 + 22, foot0 - 10), (x0 + 10, foot0 - 10)]))
    im = V.gray_rgba(lum, shape)
    # chấm đinh trên đai
    dots = Image.new("L", im.size, 0)
    dd = ImageDraw.Draw(dots)
    for k in range(7):
        cx = x0 + 22 + k * (x1 - x0 - 44) / 6
        cy = (band0 + band1) / 2
        dd.ellipse([(cx - 4.5) * SS, (cy - 4.5) * SS, (cx + 4.5) * SS, (cy + 4.5) * SS], fill=255)
    im.alpha_composite(Image.merge("RGBA", (Image.new("L", dots.size, 250),) * 3 + (ImageChops.multiply(dots, shape),)))
    # nét mực: viền ngoài, mép mặt trên / mặt trước, hai mép đai, mép chân
    ring, _ = ink_poly(w, h, sil, line, 541, wob=0.9)
    inner = ImageChops.lighter(wavy_line(w, h, x0, x1, top1, 4.2, 543), wavy_line(w, h, x0, x1, band0, 3.0, 545))
    inner = ImageChops.lighter(inner, wavy_line(w, h, x0, x1, band1, 3.0, 547))
    inner = ImageChops.lighter(inner, wavy_line(w, h, x0, x1, foot0, 3.4, 549))
    im.alpha_composite(V.ink_layer(ImageChops.multiply(inner, shape)))
    im.alpha_composite(V.ink_layer(ring))
    return finish(im, w, h, "hop_buc")


# ---------- huy chương ----------

def medal(w=128, h=128, line=5, bumps=16):
    cx, cy = w / 2, h / 2
    R0, R1 = w / 2 - line - 2, w / 2 - line - 9
    pts = []
    n = bumps * 8
    for i in range(n):
        a = 2 * math.pi * i / n
        r = R1 + (R0 - R1) * (0.5 + 0.5 * math.cos(a * bumps))
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    ring, shape = ink_poly(w, h, pts, line, 551, wob=0.5)
    lum = lum_fill(w, h, 196, 553, drop=(6, 16))
    rin = R1 - 9
    disk = Image.new("L", lum.size, 0)
    ImageDraw.Draw(disk).ellipse([(cx - rin) * SS, (cy - rin) * SS, (cx + rin) * SS, (cy + rin) * SS], fill=255)
    lum = Image.composite(lum_fill(w, h, 250, 555, drop=(3, 10)), lum, disk)
    im = V.gray_rgba(lum, shape)
    r2, _ = V.hand_stroke(w, h, V.ellipse_path(cx, cy, rin, rin), 3.4, 557, wob=0.5, double=False)
    im.alpha_composite(V.ink_layer(r2))
    r3, _ = V.hand_stroke(w, h, V.ellipse_path(cx, cy, rin - 8, rin - 8), 1.8, 559, wob=0.4, double=False)
    im.alpha_composite(V.ink_layer(r3.point(lambda v: int(v * 0.45))))
    im.alpha_composite(V.ink_layer(ring))
    return finish(im, w, h, "hop_huy_chuong")


# ---------- vòng nguyệt quế ----------

def leaf_poly(cx, cy, length, width, ang):
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((t * length, math.sin(t * math.pi) * width * (1 - 0.35 * t)))
    for i in range(25):
        t = 1 - i / 24
        pts.append((t * length, -math.sin(t * math.pi) * width * 0.75 * (1 - 0.35 * t)))
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def laurel(w=400, h=300, line=3.4):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    cx, by = w / 2, h - 26
    rnd = random.Random(571)
    for side in (-1, 1):
        # cành: cung tròn từ đáy giữa lên mép bên
        R = 150
        ox, oy = cx - side * 6, by - R + 10
        stem = []
        for i in range(60):
            t = i / 59
            a = math.pi / 2 + side * (0.12 + t * 1.9)
            stem.append((ox + math.cos(a) * R * 1.0, oy + math.sin(a) * R * 0.92))
        sm = Image.new("L", im.size, 0)
        ImageDraw.Draw(sm).line([(x * SS, y * SS) for x, y in stem], fill=255, width=int(5 * SS), joint="curve")
        im.alpha_composite(Image.merge("RGBA", (Image.new("L", sm.size, 200),) * 3 + (sm,)))
        im.alpha_composite(V.ink_layer(ImageChops.subtract(sm.filter(ImageFilter.MaxFilter(5)), sm.filter(ImageFilter.MinFilter(3)))))
        for k in range(9):
            t = 0.08 + k * 0.105
            i = min(59, int(t * 59))
            x, y = stem[i]
            nx, ny = stem[min(59, i + 1)][0] - stem[max(0, i - 1)][0], stem[min(59, i + 1)][1] - stem[max(0, i - 1)][1]
            tang = math.atan2(ny, nx)
            size = 46 - k * 2.2
            for out in (1, -1):
                ang = tang + out * side * 0.75 + rnd.uniform(-0.08, 0.08)
                # lá trong (hướng vào giữa) nhỏ hơn
                L = size * (1.0 if out == 1 else 0.82)
                poly = leaf_poly(x, y, L, L * 0.36, ang)
                m = poly_mask(w, h, poly)
                lv = 255 if out == 1 else 226
                lum = lum_fill(w, h, lv, 573 + k * 3 + (out + 1), drop=(5, 12))
                im.alpha_composite(V.gray_rgba(lum, m))
                ring, _ = ink_poly(w, h, poly, line, 580 + k * 7 + out, wob=0.35)
                im.alpha_composite(V.ink_layer(ring))
                vein = Image.new("L", im.size, 0)
                ex, ey = x + math.cos(ang) * L * 0.8, y + math.sin(ang) * L * 0.8
                ImageDraw.Draw(vein).line([(x * SS, y * SS), (ex * SS, ey * SS)], fill=150, width=int(1.6 * SS))
                im.alpha_composite(V.ink_layer(ImageChops.multiply(vein, m)))
        # quả mọng nhỏ ở ngọn
        x, y = stem[-1]
        for j in range(2):
            bx, by2 = x + side * (6 + j * 10), y + 8 + j * 12
            bm = Image.new("L", im.size, 0)
            ImageDraw.Draw(bm).ellipse([(bx - 7) * SS, (by2 - 7) * SS, (bx + 7) * SS, (by2 + 7) * SS], fill=255)
            im.alpha_composite(V.gray_rgba(Image.new("L", bm.size, 246), bm))
            rr, _ = V.hand_stroke(w, h, V.ellipse_path(bx, by2, 7, 7), 2.6, 600 + j, wob=0.3, double=False)
            im.alpha_composite(V.ink_layer(rr))
    # nơ buộc ở đáy
    knot = [(cx - 22, by - 8), (cx + 22, by - 8), (cx + 16, by + 14), (cx - 16, by + 14)]
    m = poly_mask(w, h, knot)
    im.alpha_composite(V.gray_rgba(lum_fill(w, h, 210, 611), m))
    ring, _ = ink_poly(w, h, knot, 3.6, 613, wob=0.4)
    im.alpha_composite(V.ink_layer(ring))
    return finish(im, w, h, "hop_nguyet_que")


# ---------- tờ xem trước ----------

def tint(im, rgb):
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r.point(lambda v: v * rgb[0] // 255), g.point(lambda v: v * rgb[1] // 255), b.point(lambda v: v * rgb[2] // 255), a))


def preview(dong, glow, buc, med, lau):
    W, H = 1100, 760
    sheet = Image.new("RGBA", (W, H), (31, 31, 43, 255))
    sheet.alpha_composite(tint(lau, (255, 206, 70)), (350, 10))
    for k, (col, hh, x) in enumerate((((255, 200, 50), 260, 400), ((200, 210, 230), 210, 100), ((214, 132, 76), 180, 700))):
        b = tint(buc, col).resize((300, 300))
        # kéo cao giả 9 mảnh: chỉ xem trước, cắt dán phần giữa
        top, mid, bot = b.crop((0, 0, 300, 112)), b.crop((0, 112, 300, 260)), b.crop((0, 260, 300, 300))
        mh = hh - 112 - 40
        body = Image.new("RGBA", (300, hh))
        body.alpha_composite(top, (0, 0))
        body.alpha_composite(mid.resize((300, max(1, mh))), (0, 112))
        body.alpha_composite(bot, (0, 112 + mh))
        sheet.alpha_composite(body, (x, 560 - hh))
        sheet.alpha_composite(tint(med, col).resize((96, 96)), (x + 102, 560 - hh + 50))
    for i, col in enumerate(((59, 53, 102), (255, 214, 92))):
        d = tint(dong, col).resize((1000, 120))
        sheet.alpha_composite(d, (50, 580 + i * 0))
    sheet.alpha_composite(tint(glow, (255, 216, 74)).resize((1000, 120)), (50, 580))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    sheet.save(os.path.join(HERE, "out", "to_xem.png"))
    print("to_xem.png")


if __name__ == "__main__":
    dong = row_plate()
    glow = row_glow()
    buc = podium()
    med = medal()
    lau = laurel()
    preview(dong, glow, buc, med, lau)
