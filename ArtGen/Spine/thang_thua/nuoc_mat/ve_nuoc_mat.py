# -*- coding: utf-8 -*-
"""Ảnh nước mắt (256 x 128): nửa trái = vệt nước đọng mi dưới (thấu kính cong như mi), nửa phải = giọt nước mắt (đầu nhọn lên).
Tô phẳng xanh nhạt, viền mực nâu sẫm hơi rung như nét bút, một chấm sáng trắng nhỏ; không bóng, không quầng.
    py -3 -I ve_nuoc_mat.py <file ra .png> [xem.png]
"""
import math, sys

from PIL import Image, ImageDraw

SS = 4
W, H = 256, 128
INK = (59, 40, 28, 255)
FILL = (140, 208, 250, 235)
HL = (255, 255, 255, 255)


def wob(pts, amp, seed):
    out = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = 2 * math.pi * i / n
        r = amp * (0.6 * math.sin(3 * a + seed) + 0.4 * math.sin(7 * a + 2 * seed))
        out.append((x + r, y + r * 0.7))
    return out


def poly(d, pts, fill, ink, wpx):
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=ink, width=wpx, joint="curve")


def lens(cx, cy, w, h, sag):
    """thấu kính cong võng: mép trên cong nhẹ, mép dưới cong sâu (theo mi dưới), hai đầu nhọn."""
    top, bot = [], []
    n = 60
    for i in range(n + 1):
        u = i / n
        x = cx - w / 2 + w * u
        s = math.sin(math.pi * u)
        top.append((x, cy - h * 0.18 * s + sag * s))
        bot.append((x, cy + h * 0.82 * (s ** 0.8) + sag * s))
    return top + bot[::-1]


def drop(cx, cy, h):
    """giọt nước: đầu nhọn trên, đáy tròn; h = chiều cao."""
    r = h * 0.36
    by = cy + h / 2 - r
    pts = []
    for i in range(80):
        t = i / 80 * 2 * math.pi
        if t < math.pi:   # nửa dưới tròn (t: 0 → π quét từ phải qua đáy sang trái)
            pts.append((cx + r * math.cos(t), by + r * math.sin(t)))
    tip = (cx, cy - h / 2)
    left = pts[-1]
    right = pts[0]
    curve_l = [(left[0] + (tip[0] - left[0]) * k ** 1.25 * 1.0, left[1] + (tip[1] - left[1]) * k) for k in [j / 20 for j in range(1, 20)]]
    curve_r = [(tip[0] + (right[0] - tip[0]) * (1 - (1 - k) ** 1.25), tip[1] + (right[1] - tip[1]) * k) for k in [j / 20 for j in range(1, 20)]]
    return pts + curve_l + [tip] + curve_r


def main(out, xem=None):
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = SS
    # vệt đọng: ô trái 128 x 128, tâm (64, 52)
    L = wob([(x * k, y * k) for x, y in lens(64, 46, 112, 46, 10)], 0.9 * k, 1.3)
    poly(d, L, FILL, INK, int(4.6 * k))
    d.ellipse([(30 * k, 58 * k), (40 * k, 66 * k)], fill=HL)
    d.ellipse([(44 * k, 64 * k), (49 * k, 68 * k)], fill=HL)
    # giọt: ô phải, tâm (192, 64), cao 104
    D = wob([(x * k, y * k) for x, y in drop(192, 66, 104)], 0.8 * k, 0.4)
    poly(d, D, FILL, INK, int(5.0 * k))
    d.ellipse([(174 * k, 78 * k), (184 * k, 96 * k)], fill=HL)
    im = im.resize((W // 2, H // 2), Image.LANCZOS)
    im.save(out)
    if xem:
        bg = Image.new("RGBA", (W * 2, H * 2), (214, 214, 214, 255))
        bg.alpha_composite(im.resize((W * 2, H * 2), Image.NEAREST))
        bg.save(xem)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
