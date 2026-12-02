# -*- coding: utf-8 -*-
"""Ảnh mảnh rig cho lớp hạt của Thiết Vệ (chiến binh sắt khiên giáo, chien_sat_1 / chien_sat_2; HatGiao.cs), người dùng 2026-12-02: "chiêu mana
và chiêu cuối các giáo mini và mũi kim nhìn xấu quá" → chọn "lấy giáo của tướng": giáo mini = bản thu nhỏ CÂY GIÁO vẽ tay của rig, kim sắt =
LƯỠI GIÁO + đai cổ cắt từ chính ảnh đó (bỏ tua đỏ, cán).

    py -3 -I ArtGen/Spine/chien_sat_tt.py [thư mục ra]     mặc định Assets/03 Art/Heroes/Resources/<dạng>/<dạng>_tt_{giao,mui}.png

Ảnh dựng đứng, mũi lên trên (HatGiao xoay theo hướng bay). AolaImport nhập tên có "_tt_" thành Sprite. Ghi kèm tỉ lệ (phần chiều cao tính từ
đuôi) chỗ hết lưỡi / đai cổ của ảnh giáo vào _tt_giao.json để code biết phần nào ngập trong thân khi găm."""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from quai import anh  # noqa: E402

# dạng → (ảnh giáo của rig, hàng cắt mũi kim (dưới đai cổ), cao ảnh giáo ra (px), cao ảnh mũi ra (px), hàng đáy đai cổ)
DANG = {
    "chien_sat_1": ("inbox/chien_sat_1/manh/wuqi_01.png", 319, 300, 170, 318),
    "chien_sat_2": ("inbox/chien_sat_2/manh/giao.png", 452, 340, 190, 450),
}


def lam_gon(im):
    a = np.asarray(im)[..., 3]
    ys, xs = np.nonzero(a > 8)
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def thu(im, cao):
    k = cao / im.height
    out = im.convert("RGBa").resize((max(2, round(im.width * k)), cao), Image.LANCZOS).convert("RGBA")
    return anh.loang_mau(out)


def bo_tua(im):
    """bỏ tua đỏ lòi vào dải đáy (tua vẽ đè lên đai cổ ở ảnh gốc): điểm đỏ → trong suốt."""
    A = np.asarray(im).copy()
    r, g, b = A[..., 0].astype(int), A[..., 1].astype(int), A[..., 2].astype(int)
    do = (r > 120) & (r - g > 55) & (r - b > 45)
    A[do, 3] = 0
    return Image.fromarray(A, "RGBA")


def vien_day(im, day=6):
    """đáy đai cổ bị cắt hở (ở ảnh gốc tua đỏ đè lên): kẻ viền mực `day` px dọc mép dưới của mảng đặc ở các cột chạm đáy ảnh."""
    A = np.asarray(im).copy()
    a = A[..., 3] > 128
    h = A.shape[0]
    muc = np.array([0x2B, 0x21, 0x18, 255], np.uint8)
    for x in range(A.shape[1]):
        ys = np.nonzero(a[:, x])[0]
        if len(ys) and ys.max() >= h - 14:
            yb = int(ys.max())
            A[max(0, yb - day + 1):yb + 1, x] = muc
    return Image.fromarray(A, "RGBA")


def main(ra_goc=None):
    for dang, (nguon, cat, cao_g, cao_m, day_dai) in DANG.items():
        src = lam_gon(Image.open(os.path.join(HERE, nguon)).convert("RGBA"))
        ra = ra_goc or os.path.join(ROOT, "Assets", "03 Art", "Heroes", "Resources", dang)
        os.makedirs(ra, exist_ok=True)
        g = thu(src, cao_g)
        g.save(os.path.join(ra, f"{dang}_tt_giao.png"))
        m = thu(vien_day(lam_gon(bo_tua(src.crop((0, 0, src.width, cat))))), cao_m)
        m = lam_gon(m)
        m.save(os.path.join(ra, f"{dang}_tt_mui.png"))
        tl = {"day_dai": round(1 - day_dai / src.height, 4), "rong_cao": round(src.width / src.height, 4)}
        print(f"{dang}: giáo {g.size}, mũi {m.size}, đáy đai cổ ở {tl['day_dai']:.3f} chiều cao tính từ đuôi")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
