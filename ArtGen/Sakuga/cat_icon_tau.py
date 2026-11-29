# Cắt icon "Bỏ qua đi tàu" của Sổ tay (2026-11-29): ảnh Magnific 2048 nền trong suốt (gen/tau/icon_tau_<a|b|c>.png, mẫu nét là
# gen/icon_sheet_v1.png + tàu Assets/03 Art/Ship/tau_ngang.png) → 128 px như các icon_cd_* khác.
# Bản gen có quầng xám mờ quanh viền giấy (trông như bóng, UI không vẽ bóng): làm sắc alpha, tô trắng mép bán trong suốt.
# Chạy: py -3 -I cat_icon_tau.py [a|b|c]   (không đối số: cắt cả ba + tờ so với icon cũ gen/tau/so_sanh.png)
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "gen", "tau")
ICONS = os.path.normpath(os.path.join(HERE, "..", "..", "Assets", "03 Art", "Icons", "CaiDat"))
SIZE, PAD = 128, 4


def cut(name):
    im = np.array(Image.open(os.path.join(SRC, f"icon_tau_{name}.png")).convert("RGBA")).astype(np.float32)
    al = im[..., 3]
    # quầng mờ ngoài viền: bỏ phần alpha thấp, phần còn lại kéo dốc cho mép sắc
    hard = np.clip((al - 150) * 3.0 + 128, 0, 255)
    # mép bán trong suốt mang màu xám của quầng: đẩy về trắng giấy
    edge = (hard > 0) & (hard < 255)
    im[..., :3][edge] = np.maximum(im[..., :3][edge], 235)
    im[..., 3] = hard
    out = Image.fromarray(im.astype(np.uint8), "RGBA")
    ys, xs = np.where(hard > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    side = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    sq = out.crop((cx - side // 2, cy - side // 2, cx - side // 2 + side, cy - side // 2 + side))
    inner = SIZE - 2 * PAD
    small = sq.resize((inner, inner), Image.LANCZOS)
    canvas = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    canvas.paste(small, (PAD, PAD))
    path = os.path.join(SRC, f"icon_cd_tau_{name}.png")
    canvas.save(path)
    return canvas


def sheet(cands):
    olds = ["icon_cd_rung.png", "icon_cd_mat.png", "icon_cd_den.png"]
    tiles = [Image.open(os.path.join(ICONS, o)).convert("RGBA") for o in olds] + cands
    # hai nền: giấy kem (thẻ "Chơi" xanh lá nhạt) và nền tối để soi quầng; cỡ 64 như trong dòng Sổ tay + cỡ 128
    W = len(tiles) * 140 + 20
    out = Image.new("RGBA", (W, 2 * 140 + 2 * 76 + 20), (0, 0, 0, 255))
    for r, col in enumerate([(230, 245, 219, 255), (40, 60, 95, 255)]):
        band = Image.new("RGBA", (W, 140 + 76), col)
        for i, t in enumerate(tiles):
            band.alpha_composite(t, (10 + i * 140, 6))
            band.alpha_composite(t.resize((64, 64), Image.LANCZOS), (10 + i * 140 + 32, 140))
        out.alpha_composite(band, (0, r * (140 + 76) + 10))
    out.save(os.path.join(SRC, "so_sanh.png"))


if __name__ == "__main__":
    names = sys.argv[1:] or ["a", "b", "c"]
    cands = [cut(n) for n in names]
    if len(names) > 1:
        sheet(cands)
    print("xong:", ", ".join(f"icon_cd_tau_{n}.png" for n in names))
