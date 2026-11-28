# Soát dải mây chuyến tàu (ShipVoyage.Build / Side bản mây mềm 2026-11-28) ngoài Unity: dựng lại lưới đám, cỡ, tông, thứ tự vẽ như C#,
# vẽ hai khung màn dọc 1080 x 1920: tàu chưa tới (mây chưa dạt) và tàu ở giữa màn (mây dạt theo bề ngang đám). Ra xem_dai_tau.png.
# Hình mây: Assets/03 Art/Islands/may_mem_1..4.png (hoặc ra/ nếu chưa xuất). Không phải mô phỏng đúng từng khung, chỉ soát cỡ / mật độ / lối tàu.
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ve_may  # noqa: E402


class CsRandom:
    """System.Random (thuật toán Knuth trừ dần của .NET) để ra đúng dãy số như C# new System.Random(19)."""

    def __init__(self, seed):
        MBIG, MSEED = 2147483647, 161803398
        self.sa = [0] * 56
        subtraction = MBIG if seed == -2147483648 else abs(seed)
        mj = MSEED - subtraction
        self.sa[55] = mj
        mk = 1
        for i in range(1, 55):
            ii = (21 * i) % 55
            self.sa[ii] = mk
            mk = mj - mk
            if mk < 0:
                mk += MBIG
            mj = self.sa[ii]
        for _ in range(4):
            for i in range(1, 56):
                self.sa[i] -= self.sa[1 + (i + 30) % 55]
                if self.sa[i] < 0:
                    self.sa[i] += MBIG
        self.inext, self.inextp = 0, 21

    def _sample(self):
        MBIG = 2147483647
        self.inext = self.inext + 1 if self.inext < 55 else 1
        self.inextp = self.inextp + 1 if self.inextp < 55 else 1
        r = self.sa[self.inext] - self.sa[self.inextp]
        if r == MBIG:
            r -= 1
        if r < 0:
            r += MBIG
        self.sa[self.inext] = r
        return r * (1.0 / MBIG)

    def next_double(self):
        return self._sample()


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def inv_lerp(a, b, v):
    return 0 if a == b else min(1, max(0, (v - a) / (b - a)))


def side(p, center, head, R, R2, i, half):
    d = (p[0] - center[0], p[1] - center[1])
    hx, hy = head
    n = (-hy, hx)
    along = d[0] * hx + d[1] * hy
    lat = d[0] * n[0] + d[1] * n[1]
    al = abs(lat)
    reach = half * 0.92 + R * 0.55 if half > 0 else R2
    if al >= reach:
        return (0, 0)
    hh = half * 0.62
    f0, f1, b0, b1 = 0.9 * R + hh, 1.8 * R + hh, -0.5 * R - hh, -1.4 * R - hh
    if along > f0:
        g = 1 - inv_lerp(f0, f1, along)
    elif along < b0:
        g = 1 - inv_lerp(b0, b1, along)
    else:
        g = 1
    g = smooth(g)
    if g <= 0:
        return (0, 0)
    s = math.copysign(1, lat) if al > 1 else (1 if i % 2 == 0 else -1)
    amt = (reach - al) * g
    return (n[0] * s * amt, n[1] * s * amt)


def build(n, size, screen_w, arts):
    margin = 260
    cols = max(2, round((size[0] + margin * 2) / 540))
    rows = min(max(round((size[1] + margin * 2) / 350), 2), max(2, n // cols))
    used = min(n, cols * rows)
    dx, dy = (size[0] + margin * 2) / cols, (size[1] + margin * 2) / rows
    unit = (min(size[0], screen_w) + margin * 2) / 3
    rng = CsRandom(19)
    out = []
    for i in range(used):
        r, c = i // cols, i % cols
        x = -size[0] / 2 - margin + (c + 0.5 + (-0.25 if r % 2 == 0 else 0.25)) * dx + (rng.next_double() - 0.5) * dx * 0.35
        q = (r + 0.5) * dy + (rng.next_double() - 0.5) * dy * 0.4
        lr = rng.next_double()
        layer = 0 if lr < 0.4 else 1 if lr < 0.75 else 2
        lo = 1.15 if layer == 0 else 1.35 if layer == 1 else 1.55
        w = unit * (lo + rng.next_double() * 0.35)
        tone = 1.0 if layer == 0 else 0.955 if layer == 1 else 0.91
        rng.next_double()  # cJit
        flip = rng.next_double() < 0.5
        out.append(dict(i=i, x=x, q=q, w=w, tone=tone, layer=layer, flip=flip, art=i % 4))
    period = rows * dy
    return out, period, cols, rows, used


def frame(clouds, period, qc, ship_q, arts, W=1080, H=1920, ship=True):
    bg = ve_may.sea_bg(W, H)
    R = 290 * 1.1
    center = (0, 110 * 1.1)  # tàu ở giữa màn (toạ độ màn: y lên trên)
    for c in sorted(clouds, key=lambda c: (c["layer"], c["i"])):
        q = qc + ((c["q"] - qc + period / 2) % period) - period / 2
        px, py = c["x"], q - qc
        off = side((px, py), center, (0, 1), R, R * 2.6, c["i"], c["w"] * 0.5) if ship else (0, 0)
        x, y = px + off[0], py + off[1]
        im = arts[c["art"]]
        w = int(c["w"])
        im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
        if c["flip"]:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        im = ve_may.tone(im, c["tone"])
        ve_may.comp(bg, im, W / 2 + x - im.width / 2, H / 2 - y - im.height / 2)
    if ship:
        d = ImageDraw.Draw(bg)
        sx, sy = W / 2, H / 2
        d.polygon([(sx, sy - 120), (sx - 70, sy + 80), (sx + 70, sy + 80)], fill=(150, 90, 50, 255), outline=(60, 40, 20, 255))
    return bg


def main():
    isl = os.path.join(ve_may.ROOT, "Assets", "03 Art", "Islands")
    arts = []
    for i in range(1, 5):
        p = os.path.join(isl, f"may_mem_{i}.png")
        if not os.path.exists(p):
            p = os.path.join(HERE, "ra", f"may_mem_{i}.png")
        arts.append(Image.open(p).convert("RGBA"))
    clouds, period, cols, rows, used = build(32, (1080, 1920), 1080, arts)
    print("lưới", cols, "x", rows, "=", used, "đám; chu kỳ", round(period), "; cỡ", round(min(c["w"] for c in clouds)), "-", round(max(c["w"] for c in clouds)))
    a = frame(clouds, period, 600, 600, arts, ship=False)
    b = frame(clouds, period, 600, 600, arts, ship=True)
    c = frame(clouds, period, 1500, 1500, arts, ship=True)
    sheet = Image.new("RGB", (1080 * 3 + 60, 1920), (255, 255, 255))
    for k, im in enumerate([a, b, c]):
        sheet.paste(im.convert("RGB"), (k * 1110, 0))
    sheet.resize((sheet.width // 3, sheet.height // 3), Image.LANCZOS).save(os.path.join(HERE, "xem_dai_tau.png"))


if __name__ == "__main__":
    main()
