# Ghép thử một trang Sổ thẻ kiểu kệ (soát màu, bố cục) từ ảnh out/: nền caro chàm, mỗi kệ: nền mục tô màu độ hiếm trầm, băng tên,
# hàng lưng thẻ (thu 0,94) đứng trên tấm kệ. Không phải ảnh game thật (thẻ ngửa thay bằng khung kem).
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
RAR = [("thuong", "#b9b1a3", 2), ("kha", "#6cbf4f", 1), ("hiem", "#4a90d9", 1), ("suthi", "#9a6ad6", 1), ("huyenthoai", "#f39a2d", 1)]
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def tint(im, c):
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r.point(lambda v: v * c[0] // 255), g.point(lambda v: v * c[1] // 255), b.point(lambda v: v * c[2] // 255), a))
def slice9(im, w, h, b):
    W, H = im.size; out = Image.new("RGBA", (w, h))
    xs = [(0, b, 0, b), (b, W - b, b, w - b), (W - b, W, w - b, w)]; ys = [(0, b, 0, b), (b, H - b, b, h - b), (H - b, H, h - b, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if dx1 > dx0 and dy1 > dy0: out.alpha_composite(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0)), (dx0, dy0))
    return out
W = 1000; HEADER, ROWH, GAP, PAD = 132, 552, 22, 30
deep = hexc("#16142a")
caro = Image.open(os.path.join(HERE, "..", "..", "Assets", "03 Art", "Shop", "v3", "nen_trang.png")).convert("RGBA")
secs = []
for key, col, rows in RAR:
    h = HEADER + rows * ROWH + (rows - 1) * GAP + PAD
    sec = Image.new("RGBA", (W, h))
    sec.alpha_composite(tint(slice9(Image.open(os.path.join(OUT, "nen_ke.png")).convert("RGBA"), W, h, 64), lerp(hexc(col), deep, 0.66)))
    back = Image.open(os.path.join(OUT, "lung_" + key + ".png")).convert("RGBA").resize((301, 436))
    plank = Image.open(os.path.join(OUT, "ke_" + key + ".png")).convert("RGBA").resize((W + 20, 140))
    for r in range(rows):
        y = HEADER + r * (ROWH + GAP)
        sec.alpha_composite(plank.crop((10, 0, W + 10, 140)), (0, y + ROWH - 140))
        for j in range(3):
            x = (W - 951) // 2 + j * int((320 + 26) * 0.94)
            if (r + j) % 2 == 0 or key == "thuong":
                card = Image.new("RGBA", (301, 436), (255, 250, 240, 255)); ImageDraw.Draw(card).rectangle([0, 0, 300, 52], fill=hexc(col) + (255,))
                ImageDraw.Draw(card).rectangle([0, 0, 300, 435], outline=(43, 33, 24, 255), width=5)
                sec.alpha_composite(card, (x, y))
            else:
                sec.alpha_composite(back, (x, y))
    band = tint(slice9(Image.open(os.path.join(OUT, "bang_ke.png")).convert("RGBA"), W - 44, 100, 44), hexc(col))
    sec.alpha_composite(band, (22, 16))
    secs.append(sec)
total = sum(s.size[1] for s in secs) + 44 * (len(secs) - 1) + 80
page = Image.new("RGBA", (W + 80, total), (31, 31, 43, 255))
for y in range(0, total, 96):
    for x in range(0, W + 80, 96): page.alpha_composite(caro, (x, y))
y = 40
for s in secs: page.alpha_composite(s, (40, y)); y += s.size[1] + 44
page.convert("RGB").resize(((W + 80) // 2, total // 2)).save(os.path.join(OUT, "ghep_thu.jpg"), quality=88)
print("ghep_thu.jpg", page.size)
