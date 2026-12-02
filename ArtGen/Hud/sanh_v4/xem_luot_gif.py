# -*- coding: utf-8 -*-
"""Dựng thử chuyển động banner "Lướt sóng" ra GIF (cùng công thức với BannerView: SurfBg / SurfFg) để soi trước khi vào game:
khung 680 x 200 (ô banner ở sảnh), 30 khung / giây, 0..6 s: đoạn mở đầu (Tí Tách phóng vào, toé, sóng dâng) rồi đoạn lặp.
    py -3 -I ArtGen/Hud/sanh_v4/xem_luot_gif.py   -> xem_luot.gif
"""
import math
import os
import random

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "PlayerBanners", "Resources", "PlayerBanners"))
W, H, FPS, DUR = 680, 200, 30, 6.0
SURF_PIVOT, SURF_TAIL, WAVE_BASE, WAVE_LIP = (0.30, 0.20), (0.13, 0.08), (0.86, 0.0), (0.40, 0.64)


def load(n, size=None):
    im = Image.open(os.path.join(PB, n)).convert("RGBA")
    return im.resize(size, Image.LANCZOS) if size else im


sky = load("song_lon.png", (W, H))
wave = load("song_lon_song.png", (W, H))
hero = load("song_lon_tuong.png", (W, H))
fx = {n: load("fx/" + n + ".png") for n in ("giot", "bot", "toe", "hai_au_1", "hai_au_2", "lap_lanh")}
frame_img = Image.open(os.path.join(HERE, "..", "..", "..", "Assets", "03 Art", "Hud", "v4", "khung_day.png")).convert("RGBA")


def transform(img, pivot, scale=(1, 1), rot=0, offset=(0, 0)):
    """xoay / co giãn quanh pivot (tỉ lệ, gốc dưới trái), cộng dời; trả ảnh cùng cỡ"""
    px, py = pivot[0] * W, (1 - pivot[1]) * H
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    sx, sy = scale
    # ánh xạ ngược: điểm ra -> điểm vào
    ox, oy = offset[0], -offset[1]
    # out = R S (in - p) + p + o  => in = S^-1 R^-1 (out - p - o) + p ; Unity xoay ngược chiều kim đồng hồ, ảnh y xuống: đổi dấu góc
    a = -a
    ca, sa = math.cos(a), math.sin(a)
    m = [ca / sx, sa / sx, 0, -sa / sy, ca / sy, 0]
    cx, cy = px + ox, py + oy
    m[2] = px - (m[0] * cx + m[1] * cy)
    m[5] = py - (m[3] * cx + m[4] * cy)
    return img.transform((W, H), Image.AFFINE, m, resample=Image.BILINEAR)


def ease_out_back(x):
    c1 = 1.70158
    c3 = c1 + 1
    x -= 1
    return 1 + c3 * x ** 3 + c1 * x ** 2


def paste_sprite(canvas, sp, x, y, h, rot=0, alpha=1.0, scale=1.0):
    s = sp.resize((max(1, int(h * sp.width / sp.height * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if rot:
        s = s.rotate(rot, expand=True, resample=Image.BILINEAR)
    if alpha < 1:
        a = s.getchannel("A").point(lambda v: int(v * alpha))
        s.putalpha(a)
    canvas.alpha_composite(s, (int(x - s.width / 2), int(H - y - s.height / 2)))


def main():
    random.seed(3)
    drops = []
    frames = []
    spray_t = lip_t = 0
    splashed = False
    crown_t = -1
    dt = 1 / FPS
    for k in range(int(DUR * FPS)):
        t = k * dt
        intro = t
        img = sky.copy()
        # sóng
        kk = 0.5 + 0.5 * math.sin(t / 2.3 * math.pi * 2)
        up = 1 if intro >= 0.9 else (lambda x: x * x * (3 - 2 * x))(intro / 0.9)
        img.alpha_composite(transform(wave, WAVE_BASE, ((1 + kk * 0.02) * (1 + 0.08 * (1 - up)), (1 + kk * 0.035) * (1 + 0.14 * (1 - up)))))
        # hải âu
        q = (t / 12 + 0.25) % 1
        gull = fx["hai_au_1"] if (t * 4 + 0.25) % 1 < 0.5 else fx["hai_au_2"]
        paste_sprite(img, gull, (-0.12 + 1.24 * q) * W, (0.80 + math.sin((t + 1.75) * 1.7) * 0.03) * H, 0.15 * H)
        # bọt ngọn sóng
        lip_t += dt
        if lip_t > 0.18 and intro > 0.6:
            lip_t = 0
            lx, ly = (WAVE_LIP[0] + random.uniform(-0.05, 0.04)) * W, WAVE_LIP[1] * H
            drops.append([lx, ly, random.uniform(-0.5, -0.1) * H, random.uniform(-0.1, 0.3) * H, 0, random.uniform(0.5, 0.8),
                          random.choice(["bot", "giot"]), H * random.uniform(0.06, 0.1), random.uniform(-160, 160), 0])
        # Tí Tách
        slide = ease_out_back(min(1, intro / 0.75)) if intro < 0.75 else 1
        bob = math.sin(t / 1.15 * math.pi * 2)
        lean = (1 - slide) * -10 if intro < 0.75 else 0
        rot = lean + math.sin(t / 1.15 * math.pi * 2 + 0.7) * 1.4
        if not splashed and intro >= 0.6:
            splashed = True
            crown_t = 0
            sx, sy = SURF_PIVOT[0] * W, 0.12 * H
            for i in range(15):
                ang = math.radians(random.uniform(-70, 70))
                sp = random.uniform(0.9, 1.7) * H
                kind = "giot" if i < 10 else "bot" if i < 12 else "lap_lanh"
                drops.append([sx, sy, math.sin(ang) * sp, math.cos(ang) * sp, 0, random.uniform(0.7, 1.1), kind,
                              H * (random.uniform(0.08, 0.13) if i < 10 else 0.1), random.uniform(-200, 200), 0])
        if intro >= 0.375:
            spray_t += dt
            while spray_t > 0.07:
                spray_t -= 0.07
                f = random.random() < 0.3
                drops.append([SURF_TAIL[0] * W, SURF_TAIL[1] * H + (bob * 0.5 + 0.5) * 0.016 * H, random.uniform(-1.6, -0.8) * H, random.uniform(0.3, 1.0) * H, 0,
                              random.uniform(0.45, 0.75), "bot" if f else "giot", H * (random.uniform(0.08, 0.12) if f else random.uniform(0.05, 0.09)),
                              random.uniform(-160, 160), 0])
        # hạt (trong mặt nạ, dưới tiền cảnh)
        for d in drops:
            d[4] += dt
            d[3] -= 2.6 * H * dt
            d[0] += d[2] * dt
            d[1] += d[3] * dt
            d[9] += d[8] * dt
            a = max(0, min(1, (d[5] - d[4]) / (d[5] * 0.3)))
            paste_sprite(img, fx[d[6]], d[0], d[1], d[7], d[9], a)
        drops = [d for d in drops if d[4] < d[5]]
        if crown_t >= 0:
            crown_t += dt
            kc = 0.3 + (1.15 - 0.3) * crown_t / 0.22 if crown_t < 0.22 else 1.15 - 0.15 * min(1, (crown_t - 0.22) / 0.15)
            ac = max(0, min(1, 1 - (crown_t - 0.35) / 0.5))
            paste_sprite(img, fx["toe"], SURF_PIVOT[0] * W, 0.12 * H + 0.31 * H * kc, 0.62 * H * kc, 0, ac)
            if crown_t > 0.9:
                crown_t = -1
        # tiền cảnh (cùng khung ảnh, nhô qua viền: vẽ sau khung)
        fgl = transform(hero, SURF_PIVOT, (1 + bob * 0.014, 1 - bob * 0.014), rot, ((slide - 1) * 0.8 * W, (bob * 0.5 + 0.5) * 0.016 * H))
        # khung viền dày (9 phần đơn giản: phóng khung 256 lên cỡ banner, góc giữ nguyên bằng cắt 64)
        fr = nine(frame_img, W, H, 64, 1 / 1.2)
        out = Image.new("RGBA", (W, H))
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).rounded_rectangle((10, 10, W - 11, H - 11), radius=30, fill=255)
        layer = img.copy()
        layer.alpha_composite(fgl)  # tiền cảnh trong mặt nạ, dưới viền (hạt vẽ trước trên img: gần đúng thứ tự game)
        out.paste(layer, (0, 0), mask)
        out.alpha_composite(fr)
        bg = Image.new("RGBA", (W, H), (70, 120, 170, 255))
        bg.alpha_composite(out)
        frames.append(bg.convert("P", palette=Image.ADAPTIVE, colors=200))
    frames[0].save(os.path.join(HERE, "xem_luot.gif"), save_all=True, append_images=frames[1:], duration=int(1000 / FPS), loop=0)
    print("xem_luot.gif", len(frames), "khung")


def nine(src, w, h, b, k):
    """khung cắt 9 phần: góc giữ cỡ b*k, cạnh / giữa giãn"""
    bb = int(b * k)
    out = Image.new("RGBA", (w, h))
    S = src.width
    def part(x0, y0, x1, y1):
        return src.crop((x0, y0, x1, y1))
    cs = [(0, b), (b, S - b), (S - b, S)]
    ds_x = [(0, bb), (bb, w - bb), (w - bb, w)]
    ds_y = [(0, bb), (bb, h - bb), (h - bb, h)]
    for i, (sy0, sy1) in enumerate(cs):
        for j, (sx0, sx1) in enumerate(cs):
            dx0, dx1 = ds_x[j]
            dy0, dy1 = ds_y[i]
            if dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(part(sx0, sy0, sx1, sy1).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out


if __name__ == "__main__":
    main()
