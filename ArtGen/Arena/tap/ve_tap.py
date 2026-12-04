# Sprite màn Sân tập bản 2 (người dùng 2026-12-04: "thiết kế lại spar, nhìn không đẹp, tướng đứng díu nhau quá, chọn hệ chưa nổi bật").
# Đồ gỗ mộc đặt trên bãi tập (nền arena_tap.jpg vẽ chì màu, viền nâu): cùng nét tay với cửa hàng bản 3 / hộp Đấu Trường (ArtGen/Shop/v3/
# ve_ui.py: viền rung, nét chì chéo, vân giấy; tô phẳng, không gradient trơn, không quầng sáng, không bóng) nhưng viền NÂU sẫm cho hợp nền.
# Hình xám / trắng để code tô màu (trắng nhân màu thành đúng màu đó, nét viền giữ nâu). Vẽ bằng PIL, không lấy hình của game khác.
# - tap_tam_go 360×150 (Sliced 44): tấm ván đóng đinh: vân gỗ ngang, mép trên sáng, môi dưới tối, 4 đinh ở góc. Bảng chọn hệ, thanh độ mạnh.
# - tap_khien 160×160: lòng khiên tròn (tô màu hệ khi chọn, kem khi không), vòng mảnh trong.
# - tap_vanh 160×160: vành khiên rỗng giữa, 8 đinh tán (tô vàng khi chọn, gỗ khi không).
# - tap_bang_ten 300×84 (Sliced 64, 10, 64, 10): băng rôn hai đuôi gấp, ghi tên hệ đang chọn.
# - tap_nut 240×88 (Sliced 40): núm trượt của thanh Yếu / Ngang / Mạnh (thân sáng, môi tối dưới, viền sáng trong).
# Chạy: py -3 -I ve_tap.py [--assets]  → out/ (xem trước + to_xem.png) hoặc Assets/03 Art/Arena/tap/.
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get("POKI_PROJ") or os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Shop", "v3"))
import ve_ui as V  # noqa: E402  (chỉ dùng hàm vẽ)
from PIL import Image, ImageChops, ImageDraw, ImageFilter  # noqa: E402

SS = V.SS
INK = (62, 36, 20, 255)  # nâu sẫm như viền nền bãi tập
OUT = os.path.join(PROJ, "Assets", "03 Art", "Arena", "tap") if "--assets" in sys.argv else os.path.join(HERE, "out")


def finish(im, w, h, name):
    im = im.resize((w, h), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, name + ".png"))
    print(name, w, h)
    return im


def ink(mask):
    return V.ink_layer(mask, INK)


def fill(w, h, level, seed, spacing=6, drop=(6, 16), angle=-58):
    return V.tex_fill(w, h, seed, level=level, spacing=spacing, drop=drop, grain_amp=6, angle=angle)


def wavy(w, h, x0, x1, y, width, seed, amp=1.4, lam=None):
    m = Image.new("L", (w * SS, h * SS), 0)
    wob = V.Wobble(seed, amp) if lam is None else V.Wobble(seed, amp, lam)
    pts = [(x * SS, (y + wob(x)) * SS) for x in range(int(x0), int(x1) + 1, 3)]
    ImageDraw.Draw(m).line(pts, fill=255, width=max(1, int(width * SS)), joint="curve")
    return m.filter(ImageFilter.GaussianBlur(SS * 0.35))


def disc(w, h, cx, cy, r):
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=255)
    return m


def nail(im, w, h, cx, cy, r, seed):
    m = disc(w, h, cx, cy, r)
    im.alpha_composite(V.gray_rgba(Image.new("L", m.size, 150), m))
    ring, _ = V.hand_stroke(w, h, V.ellipse_path(cx, cy, r, r), 2.4, seed, wob=0.25, double=False)
    im.alpha_composite(ink(ring))
    hl = disc(w, h, cx - r * 0.3, cy - r * 0.3, r * 0.32)
    im.alpha_composite(V.gray_rgba(Image.new("L", hl.size, 235), hl))


# ---------- tấm ván ----------

def plank(w=360, h=150, r=22, line=6, lip_h=16):
    path = V.rr_path(line / 2 + 1, line / 2 + 1, w - line / 2 - 1, h - line / 2 - 1, r - line / 2)
    ring, shape = V.hand_stroke(w, h, path, line, 701)
    lum = fill(w, h, 222, 703, spacing=7, drop=(5, 12), angle=-8)
    # vân gỗ: sóng ngang dài, đậm nhạt khác nhau
    grain = Image.new("L", lum.size, 0)
    for k, y in enumerate(range(26, h - lip_h - 10, 17)):
        g = wavy(w, h, 12, w - 12, y + (k % 2) * 3, 1.6 + (k % 3) * 0.5, 711 + k, amp=2.2, lam=((220, 1.0), (90, 0.5), (37, 0.2)))
        grain = ImageChops.lighter(grain, g.point(lambda v, a=(0.55 + 0.15 * (k % 3)): int(v * a)))
    lum = ImageChops.subtract(lum, grain.point(lambda v: int(v * 0.32)))
    # mắt gỗ ở giữa (bị kéo ngang khi Sliced: vẫn là vòng dẹt)
    for j, (kx, ky) in enumerate(((w * 0.42, h * 0.46), (w * 0.66, h * 0.36))):
        kr, _ = V.hand_stroke(w, h, V.ellipse_path(kx, ky, 13 - j * 3, 5 - j), 1.8, 731 + j, wob=0.3, double=False)
        lum = ImageChops.subtract(lum, kr.point(lambda v: int(v * 0.35)))
    # môi tối dưới, mép sáng trên
    wob = V.Wobble(741, 1.3)
    lip = Image.new("L", lum.size, 0)
    ImageDraw.Draw(lip).polygon([(0, h * SS)] + [(x * SS, (h - line - lip_h + wob(x)) * SS) for x in range(0, w + 1, 3)] + [(w * SS, h * SS)], fill=255)
    lum = Image.composite(fill(w, h, 160, 743, drop=(6, 14), angle=-8), lum, lip)
    top = wavy(w, h, r, w - r, line + 5, 3.2, 745, amp=0.8)
    lum = Image.composite(Image.new("L", lum.size, 246), lum, top)
    im = V.gray_rgba(lum, shape)
    lipline = ImageChops.multiply(wavy(w, h, line, w - line, h - line - lip_h, 2.6, 747, amp=1.0), shape)
    im.alpha_composite(ink(lipline.point(lambda v: int(v * 0.8))))
    im.alpha_composite(ink(ring))
    for i, (nx, ny) in enumerate(((24, 26), (w - 24, 26), (24, h - lip_h - 24), (w - 24, h - lip_h - 24))):
        nail(im, w, h, nx, ny, 6.5, 751 + i)
    return finish(im, w, h, "tap_tam_go")


# ---------- khiên ----------

def shield_face(w=160, h=160):
    cx, cy, R = w / 2, h / 2, 66
    m = disc(w, h, cx, cy, R)
    lum = fill(w, h, 246, 761, drop=(3, 10))
    im = V.gray_rgba(lum, m)
    r2, _ = V.hand_stroke(w, h, V.ellipse_path(cx, cy, R - 18, R - 18), 2.2, 763, wob=0.4, double=False)
    im.alpha_composite(ink(r2.point(lambda v: int(v * 0.35))))
    return finish(im, w, h, "tap_khien")


def shield_rim(w=160, h=160, line=5):
    cx, cy = w / 2, h / 2
    Ro, Ri = w / 2 - line / 2 - 2, 57
    ring_m = ImageChops.subtract(disc(w, h, cx, cy, Ro), disc(w, h, cx, cy, Ri))
    lum = fill(w, h, 228, 771, drop=(5, 14))
    # vạch sáng mảnh trên nửa trên vành (nét vẽ, không gradient)
    arc = Image.new("L", lum.size, 0)
    rm = (Ro + Ri) / 2 + 2
    ImageDraw.Draw(arc).arc([(cx - rm) * SS, (cy - rm) * SS, (cx + rm) * SS, (cy + rm) * SS], 200, 300, fill=255, width=int(3 * SS))
    lum = Image.composite(Image.new("L", lum.size, 252), lum, arc)
    im = V.gray_rgba(lum, ring_m)
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        rr = (Ro + Ri) / 2
        nail(im, w, h, cx + math.cos(a) * rr, cy + math.sin(a) * rr, 4.6, 781 + i)
    o, _ = V.hand_stroke(w, h, V.ellipse_path(cx, cy, Ro, Ro), line, 791, wob=0.6)
    i2, _ = V.hand_stroke(w, h, V.ellipse_path(cx, cy, Ri, Ri), 3.6, 793, wob=0.5, double=False)
    im.alpha_composite(ink(o))
    im.alpha_composite(ink(i2))
    return finish(im, w, h, "tap_vanh")


# ---------- băng rôn ----------

def poly_mask(w, h, poly):
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in poly], fill=255)
    return m


def banner(w=300, h=84, line=4.6):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    # hai đuôi gấp phía sau, thấp hơn thân, khía chữ V ở đầu
    for side, seed in ((-1, 801), (1, 803)):
        if side < 0:
            tail = [(6, 22), (54, 22), (54, h - 6), (6, h - 6), (22, (22 + h - 6) / 2)]
            fold = [(40, h - 22), (54, h - 6), (54, h - 22)]
        else:
            tail = [(w - 54, 22), (w - 6, 22), (w - 22, (22 + h - 6) / 2), (w - 6, h - 6), (w - 54, h - 6)]
            fold = [(w - 40, h - 22), (w - 54, h - 6), (w - 54, h - 22)]
        m = poly_mask(w, h, tail)
        im.alpha_composite(V.gray_rgba(fill(w, h, 172, seed, drop=(6, 14)), m))
        r, _ = V.hand_stroke(w, h, V.poly_path(tail, 1.5), line, seed + 1, wob=0.6, double=False)
        im.alpha_composite(ink(r))
        fm = poly_mask(w, h, fold)
        im.alpha_composite(V.gray_rgba(Image.new("L", fm.size, 120), fm))
    body = [(34, 6), (w - 34, 6), (w - 34, h - 22), (34, h - 22)]
    m = poly_mask(w, h, body)
    lum = fill(w, h, 244, 811, drop=(3, 10))
    top = wavy(w, h, 42, w - 42, 13, 2.6, 813, amp=0.6)
    lum = Image.composite(Image.new("L", lum.size, 255), lum, top)
    im.alpha_composite(V.gray_rgba(lum, m))
    r, _ = V.hand_stroke(w, h, V.poly_path(body, 1.5), line + 0.6, 815, wob=0.7)
    im.alpha_composite(ink(r))
    return finish(im, w, h, "tap_bang_ten")


# ---------- núm trượt ----------

def knob(w=240, h=88, r=34, line=5, lip_h=13):
    path = V.rr_path(line / 2 + 1, line / 2 + 1, w - line / 2 - 1, h - line / 2 - 1, r - line / 2)
    ring, shape = V.hand_stroke(w, h, path, line, 821)
    lum = fill(w, h, 240, 823, drop=(4, 12))
    wob = V.Wobble(825, 1.0)
    lip = Image.new("L", lum.size, 0)
    ImageDraw.Draw(lip).polygon([(0, h * SS)] + [(x * SS, (h - line - lip_h + wob(x)) * SS) for x in range(0, w + 1, 3)] + [(w * SS, h * SS)], fill=255)
    lum = Image.composite(fill(w, h, 176, 827, drop=(6, 14)), lum, lip)
    rim, _ = V.hand_stroke(w, h, V.rr_path(line + 4, line + 4, w - line - 4, h - line - lip_h - 3, r - line - 3), 2.8, 829, wob=0.5, double=False)
    lum = Image.composite(Image.new("L", lum.size, 255), lum, ImageChops.multiply(rim, Image.new("L", rim.size, 170)))
    im = V.gray_rgba(lum, shape)
    im.alpha_composite(ink(ring))
    return finish(im, w, h, "tap_nut")


# ---------- tờ xem trước ----------

def tint(im, rgb):
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r.point(lambda v: v * rgb[0] // 255), g.point(lambda v: v * rgb[1] // 255), b.point(lambda v: v * rgb[2] // 255), a))


def sliced(im, w, h, bl, bt, br, bb):
    W, H = im.size
    out = Image.new("RGBA", (w, h))
    xs = [(0, bl, 0, bl), (bl, W - br, bl, w - br), (W - br, W, w - br, w)]
    ys = [(0, bt, 0, bt), (bt, H - bb, bt, h - bb), (H - bb, H, h - bb, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 > sx0 and sy1 > sy0 and dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0)), (dx0, dy0))
    return out


def preview(go, khien, vanh, bang, nut):
    W, H = 1080, 520
    sheet = Image.new("RGBA", (W, H), (190, 222, 120, 255))
    sheet.alpha_composite(tint(sliced(go, 1000, 196, 44, 44, 44, 44), (176, 118, 70)), (40, 30))
    cols = [(244, 196, 64), (120, 200, 90), (80, 160, 240), (240, 100, 70), (200, 150, 90)]
    for i, c in enumerate(cols):
        sel = i == 2
        s = 182 if sel else 126
        x = 540 + (i - 2) * 186 - s // 2
        y = 124 - s // 2 - (10 if sel else 0)
        sheet.alpha_composite(tint(khien, c if sel else (246, 234, 210)).resize((s, s)), (x, y))
        sheet.alpha_composite(tint(vanh, (255, 207, 63) if sel else (150, 100, 58)).resize((s, s)), (x, y))
    sheet.alpha_composite(tint(sliced(bang, 230, 64, 64, 10, 64, 10) if False else bang.resize((230, 64)), (40, 110, 200)), (540 - 115, 200))
    sheet.alpha_composite(tint(sliced(go, 690, 92, 44, 44, 44, 44), (110, 69, 39)), (195, 330))
    sheet.alpha_composite(tint(sliced(nut, 222, 78, 40, 40, 40, 40), (255, 208, 74)), (540 - 111, 337))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    sheet.save(os.path.join(HERE, "out", "to_xem.png"))
    print("to_xem.png")


if __name__ == "__main__":
    go = plank()
    kh = shield_face()
    va = shield_rim()
    bg = banner()
    nu = knob()
    preview(go, kh, va, bg, nu)
