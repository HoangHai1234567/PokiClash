# Cắt tờ icon hàng nút đáy (dock_v1.png: Magnific GPT 2.6 nền trong, 1k high, ảnh mẫu nét là hud_v1.png, project PokiWar; bản B người dùng
# chọn 2026-12-03, "nhìn xấu, chưa nổi bật và chưa rõ chức năng nhưng cũng đừng làm nhiều chi tiết quá, đẹp và dễ hiểu").
# Tờ 2 hàng: trên 4 icon (Cửa hàng, Tướng, Casino, Đấu trường), dưới 3 icon (Nhà, Bản đồ, Máy Bi). Icon chạm nhau ở viền sticker: cắt hàng
# ở dòng thưa nhất giữa hai hàng, cắt cột ở cột thưa nhất gần chỗ chia đều, rồi giữ các mảng lớn (bỏ mẩu viền icon bên cạnh).
# Ra Assets/03 Art/Icons/icon_dock_<tên>.png, 256 x 256, icon đặt giữa, cạnh dài nhất FIT px (icon cũ chiếm ~220, mới to hơn cho nổi).
# Chỉ hàng nút đáy dùng (LobbyDock.DockIcon, HubDockMenu); các màn khác giữ icon chung shop, team, arena, house, map, casino.
# Chạy: py -3 -I ArtGen/Hud/dock/cat_dock.py   (thêm --xem: chỉ ghép tờ xem ArtGen/Hud/dock/out/xem.png, không ghi Assets)
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "Assets", "03 Art", "Icons")
SHEET = os.path.join(HERE, "dock_v1.png")
NAMES = ["shop", "team", "casino", "arena", "house", "map", "machine"]
SIDE, FIT = 256, 236


def cut(path):
    a = np.array(Image.open(path).convert("RGBA"))
    m = a[..., 3] > 16
    h = m.shape[0]
    rows = m.sum(1)
    ymid = h // 3 + int(rows[h // 3: 2 * h // 3].argmin())  # dòng thưa nhất giữa hai hàng
    out = []
    for y0, y1, k in ((0, ymid, 4), (ymid, h, 3)):
        col = m[y0:y1].sum(0)
        xs = np.where(col > 0)[0]
        left, right = xs.min(), xs.max()
        cuts = [left]
        for j in range(1, k):
            c = left + (right - left) * j / k
            lo, hi = int(c - 70), int(c + 70)
            cuts.append(lo + int(col[lo:hi].argmin()))
        cuts.append(right + 1)
        for j in range(k):
            sub = a[y0:y1, cuts[j]:cuts[j + 1]].copy()
            sm = sub[..., 3] > 16
            lab, n = ndimage.label(sm)
            if n > 1:
                sizes = ndimage.sum(sm, lab, range(1, n + 1))
                keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.02 * sizes.max()])
                sub[..., 3] = np.where(keep, sub[..., 3], 0)
            ys, xs2 = np.where(sub[..., 3] > 16)
            out.append(Image.fromarray(sub[ys.min():ys.max() + 1, xs2.min():xs2.max() + 1]))
    return out


def square(im):
    w, h = im.size
    k = FIT / max(w, h)
    t = im.resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS)
    sq = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0))
    sq.alpha_composite(t, ((SIDE - t.width) // 2, (SIDE - t.height) // 2))
    return sq


def main():
    icons = cut(SHEET)
    if len(icons) != len(NAMES):
        sys.exit(f"cắt ra {len(icons)} icon, cần {len(NAMES)}")
    if "--xem" in sys.argv:
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        sheet = Image.new("RGBA", (len(NAMES) * (SIDE + 16) + 16, SIDE + 32), (255, 248, 231, 255))
        for i, im in enumerate(icons):
            sheet.alpha_composite(square(im), (16 + i * (SIDE + 16), 16))
        p = os.path.join(HERE, "out", "xem.png")
        sheet.save(p)
        print("tờ xem:", p)
        return
    os.makedirs(OUT, exist_ok=True)
    for name, im in zip(NAMES, icons):
        p = os.path.join(OUT, f"icon_dock_{name}.png")
        square(im).save(p, optimize=True)
        print(name, im.size, "->", p)


if __name__ == "__main__":
    main()
