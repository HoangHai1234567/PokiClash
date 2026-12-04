# Cắt 4 icon nút Bến câu từ tai_ve/icon_ben_cau.png (Codex, nền #FF00FF, lưới 2 x 2: sách Sổ Cá, giỏ cá, hộp mồi, phao) ra
# Assets/03 Art/Icons/icon_cau_<tên>.png: ô vuông 256 px (cạnh 2^n, ArtImporter bật mipmap cho Icons/ nên nén ASTC được), khử viền hồng.
# Phao: bỏ sợi dây cong trên chuôi (nhìn như ngòi pháo ở cỡ nhỏ).
# Chạy: py -3 -I ArtGen/Casino/ben_cau/ca_v2/cat_icon.py   (ra thêm tai_ve/xem_icon.png để soát)
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SRC = os.path.join(HERE, "tai_ve", "icon_ben_cau.png")
OUT = os.path.join(ROOT, "Assets", "03 Art", "Icons")
NAMES = ["icon_cau_so_ca", "icon_cau_gio", "icon_cau_moi", "icon_cau_phao"]
SIZE, PAD = 256, 8


def main():
    a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    alpha = np.clip((np.abs(a - bg).sum(-1) - 40) / 90, 0, 1)
    tiles = []
    for k, name in enumerate(NAMES):
        x0, y0 = (k % 2) * w // 2, (k // 2) * h // 2
        al = alpha[y0:y0 + h // 2, x0:x0 + w // 2].copy()
        rgb = a[y0:y0 + h // 2, x0:x0 + w // 2]
        solid = (al > 0.5).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
        if name == "icon_cau_phao":
            # sợi dây đi ra từ đỉnh chuôi đỏ, nằm trên đỉnh quả phao: tìm khung chuôi (điểm đỏ ở 1/3 trên), xoá mọi thứ phía trên
            # quả phao trừ khung chuôi nới 12 px (viền mực của chuôi)
            r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
            red = (r > 170) & (g < 110) & (b < 110) & (al > 0.5)
            width = red.sum(1)
            first = int(np.argmax(width > 8))                      # hàng đỏ đầu tiên: đỉnh chuôi
            ball_top = next(y for y in range(first, len(width)) if width[y] > 150)   # quả phao rộng hẳn chuôi
            ry, rx = np.nonzero(red[first:ball_top - 4])
            sx0, sx1, sy0 = rx.min() - 12, rx.max() + 13, first - 12
            cut = np.zeros_like(al, dtype=bool)
            cut[:ball_top - 6] = True
            cut[sy0:ball_top, sx0:sx1] = False
            # đỉnh chuôi (chỗ dây chui ra) cắt bằng, rồi vẽ nắp elip viền mực
            cy = first + 16
            cut[:cy] = True
            al[cut] = 0
            row = np.nonzero(red[cy + 8])[0]
            xr0, xr1 = row.min(), row.max()
            ink = np.median(rgb[(al > 0.9) & (rgb.sum(-1) < 200)], axis=0)
            fill = np.median(rgb[cy + 8, xr0:xr1 + 1], axis=0)
            hw = (xr1 - xr0) / 2 + 8
            cx = (xr0 + xr1) / 2
            rgb = rgb.copy()
            for col, ax, val in ((ink, (hw, 13), 1.0), (fill, (hw - 9, 6), 1.0)):
                msk = np.zeros(al.shape, np.uint8)
                cv2.ellipse(msk, (int(round(cx)), cy), (int(round(ax[0])), ax[1]), 0, 0, 360, 1, -1, cv2.LINE_AA)
                rgb[msk > 0] = col
                al[msk > 0] = val
            solid = (al > 0.5).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        m = cv2.dilate((lab == big).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
        al = al * m
        ys, xs = np.nonzero(al > 0.02)
        y1, y2, x1, x2 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = al[y1:y2, x1:x2]
        c = rgb[y1:y2, x1:x2]
        aa = np.maximum(al, 1e-3)[..., None]
        c = np.clip((c - (1 - aa) * bg) / aa, 0, 255)   # khử hồng ở mép
        im = Image.fromarray(np.dstack([c, al * 255]).astype(np.uint8), "RGBA")
        s = (SIZE - 2 * PAD) / max(im.size)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        out = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        out.alpha_composite(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
        out.save(os.path.join(OUT, name + ".png"), optimize=True)
        tiles.append(out)
        print(name, im.size)
    sheet = Image.new("RGBA", (SIZE * 4 + 50, SIZE + 20), (255, 250, 240, 255))
    for k, t in enumerate(tiles):
        sheet.alpha_composite(t, (10 + k * (SIZE + 10), 10))
    sheet.save(os.path.join(HERE, "tai_ve", "xem_icon.png"))


if __name__ == "__main__":
    main()
