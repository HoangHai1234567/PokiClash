# Ghép thử 5 đảo rời mới (gen/<hệ>_1.png) lên biển sảnh theo bố cục cũ, chỉ để xem, không ghi Assets.
# Cắt đảo: điểm không phải màu biển, giữ khối lớn nhất (cả viền bọt trắng), lấp lỗ.
# py -3 -I xem_bo_cuc.py   -> cat/<hệ>.png (đảo trong suốt, cắt sát), xem_bo_cuc.jpg
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ISL = os.path.join(ROOT, "Assets", "03 Art", "Islands")

# (hệ, tâm x, tâm y, bề ngang đảo) theo khung bản đồ 1024 x 1700: Hỏa trên trái, Kim trên phải, Mộc giữa trái, Thổ giữa phải, Thủy dưới
LAYOUT = [("hoa", 265, 250, 480), ("kim", 765, 265, 470), ("moc", 255, 715, 430), ("tho", 770, 735, 420), ("thuy", 520, 1195, 600)]
W, H = 1024, 1600
# cầu (gen/cau_1.png, nền trong suốt; thứ tự theo mép trái: 0 ngang dài, 1 ngang ngắn, 2 dọc dài, 3 dọc ngắn): (cầu, tâm x, tâm y, tỉ lệ)
BRIDGES = [(3, 300, 462, 0.165), (2, 650, 497, 0.124), (1, 515, 760, 0.168), (3, 650, 995, 0.16)]  # vẽ dưới đảo: hai đầu luồn dưới mép đảo


def cut(zone):
    im = Image.open(os.path.join(HERE, "gen", f"{zone}_1.png")).convert("RGB")
    a = np.asarray(im, dtype=np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    sea = (b > 185) & (g > 140) & (r < 150) & ((b - r) > 80)
    k3 = np.ones((3, 3), np.uint8)
    land = cv2.morphologyEx((~sea).astype(np.uint8), cv2.MORPH_OPEN, k3, iterations=2)
    n, lab, st, _ = cv2.connectedComponentsWithStats(land, connectivity=8)
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    cs, _ = cv2.findContours((lab == big).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = np.zeros(land.shape, np.uint8)
    cv2.drawContours(m, cs, -1, 1, thickness=cv2.FILLED)  # lấp lỗ
    m = cv2.dilate(m, k3, iterations=1).astype(bool)
    alpha = Image.fromarray((m * 255).astype(np.uint8))
    ys, xs = np.where(m)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    out = im.convert("RGBA")
    out.putalpha(alpha)
    out = out.crop(box)
    os.makedirs(os.path.join(HERE, "cat"), exist_ok=True)
    out.save(os.path.join(HERE, "cat", f"{zone}.png"))
    print(zone, "đảo", out.size)
    return out


def cut_bridges():
    im = Image.open(os.path.join(HERE, "gen", "cau_1.png")).convert("RGBA")
    a = np.asarray(im)[..., 3]
    m = cv2.dilate((a > 8).astype(np.uint8), np.ones((15, 15), np.uint8))  # gom cột, dây, ván của một cầu
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    idx = sorted((i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 20000), key=lambda i: st[i, cv2.CC_STAT_LEFT])
    out = []
    for j, i in enumerate(idx):
        x, y, w, h = st[i, :4]
        piece = np.asarray(im).copy()
        piece[lab != i, 3] = 0
        p = Image.fromarray(piece).crop((x, y, x + w, y + h))
        p.save(os.path.join(HERE, "cat", f"cau_{j}.png"))
        print("cầu", j, p.size)
        out.append(p)
    return out


def main():
    sea = Image.open(os.path.join(ISL, "sanh_bien.png")).convert("RGBA").resize((512, 512))
    can = Image.new("RGBA", (W, H))
    for y in range(0, H, 512):
        for x in range(0, W, 512):
            can.paste(sea, (x, y))
    if os.path.exists(os.path.join(HERE, "gen", "cau_1.png")):
        cau = cut_bridges()
        for i, cx, cy, k in BRIDGES:
            b = cau[i].resize((round(cau[i].width * k), round(cau[i].height * k)), Image.LANCZOS)
            can.alpha_composite(b, (cx - b.width // 2, cy - b.height // 2))
    for zone, cx, cy, w in LAYOUT:
        isl = cut(zone)
        h = round(isl.height * w / isl.width)
        isl = isl.resize((w, h), Image.LANCZOS)
        can.alpha_composite(isl, (cx - w // 2, cy - h // 2))
    can.convert("RGB").save(os.path.join(HERE, "xem_bo_cuc.jpg"), quality=88)


if __name__ == "__main__":
    main()
