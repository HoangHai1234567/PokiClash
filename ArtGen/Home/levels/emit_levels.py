# Mặt nạ đèn đêm cho ảnh bậc cấp công trình Nhà (home_b_<loại>_t<n> → home_e_<loại>_t<n>), dùng hàm build của
# ArtGen/Home/night/home_emit.py với khung riêng từng ảnh (không ghi lại mặt nạ của ảnh gốc). Game: HomeScene.EmitArt theo ảnh đang dùng.
# Chạy: py -3 -I ArtGen/Home/levels/emit_levels.py [ảnh ...] [--xem]   (--xem: chỉ ghi tờ soi soi_emit_levels.png)
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "night"))
import home_emit  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

# ảnh → [(khung x0, y0, x1, y1 theo tỉ lệ ảnh, y từ trên; kiểu)]; khung kính chừa đỉnh tháp; không dùng "lamp" (bắt nhầm mái ngói đỏ)
LEVEL_EMIT = {
    "main_t2": [((0.02, 0.25, 0.98, 0.92), "glass")],
    "main_t3": [((0.02, 0.22, 0.98, 0.92), "glass")],
    "main_t4": [((0.02, 0.24, 0.98, 0.95), "glass"), ((0.62, 0.0, 0.92, 0.22), "gem")],
    # kho, cối nước: cửa sổ (cối nước chừa suối, kính bắt nhầm nước xanh)
    "storage_t2": [((0.48, 0.40, 0.70, 0.62), "glass")],
    "storage_t3": [((0.68, 0.38, 0.92, 0.60), "glass")],
    "storage_t4": [((0.52, 0.32, 0.95, 0.70), "glass")],
    "waterwheel_t2": [((0.60, 0.42, 0.97, 0.62), "glass")],
    "waterwheel_t3": [((0.38, 0.15, 0.95, 0.70), "glass")],
    # bếp, lò rèn: chỉ miệng lò + nồi (lửa bắt nhầm ớt, cà chua, mái sọc, đèn lồng, cờ đỏ, khiên)
    "kitchen_t2": [((0.30, 0.50, 0.58, 0.72), "fire")],
    "kitchen_t3": [((0.27, 0.60, 0.50, 0.80), "fire")],
    "kitchen_t4": [((0.18, 0.66, 0.44, 0.82), "fire")],
    "forge_t2": [((0.24, 0.58, 0.52, 0.73), "fire")],
    "forge_t3": [((0.17, 0.62, 0.47, 0.76), "fire")],
    "forge_t4": [((0.14, 0.66, 0.42, 0.78), "fire")],
    # mỏ: mọi viên đá quý + đèn lồng
    "mine_t2": [((0.0, 0.0, 1.0, 1.0), "gem"), ((0.68, 0.37, 0.80, 0.52), "lamp")],
    "mine_t3": [((0.0, 0.0, 1.0, 1.0), "gem"), ((0.62, 0.58, 0.73, 0.73), "lamp")],
    "mine_t4": [((0.0, 0.0, 1.0, 1.0), "gem"), ((0.0, 0.58, 0.11, 0.72), "lamp"), ((0.48, 0.60, 0.62, 0.73), "lamp")],
}


def main():
    xem = "--xem" in sys.argv
    rows = []
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    for d, boxes in LEVEL_EMIT.items():
        if only and d not in only:
            continue
        if not os.path.exists(os.path.join(home_emit.ART, f"home_b_{d}.png")):
            print("chưa có ảnh", d)
            continue
        home_emit.EMIT[d] = boxes
        a, e = home_emit.build(d)
        print(d, a.shape[1], "x", a.shape[0], "điểm sáng", int((e[..., 3] > 0).sum()))
        img = Image.fromarray((e * 255 + 0.5).astype(np.uint8), "RGBA")
        if not xem:
            img.save(os.path.join(home_emit.ART, f"home_e_{d}.png"))
        night = a.astype(float).copy()
        night[..., :3] *= np.array([0.42, 0.46, 0.68])
        nimg = Image.fromarray(night.clip(0, 255).astype(np.uint8))
        lit = nimg.copy()
        lit.alpha_composite(img)
        rows.append([Image.fromarray(a), nimg, lit])
    if rows:
        th = 300
        rows = [[im.resize((int(im.width * th / im.height), th)) for im in r] for r in rows]
        W = max(sum(im.width for im in r) + 40 for r in rows)
        sheet = Image.new("RGBA", (W, th * len(rows)), (40, 40, 48, 255))
        for k, r in enumerate(rows):
            x = 10
            for im in r:
                sheet.alpha_composite(im, (x, k * th))
                x += im.width + 10
        p = os.path.join(HERE, "soi_emit_levels.png")
        sheet.save(p)
        print("tờ soi", p)


if __name__ == "__main__":
    main()
