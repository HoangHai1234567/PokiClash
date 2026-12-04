# -*- coding: utf-8 -*-
# Nền lều Hội Máy Quả bản 2 (một màu trơn, người dùng 2026-12-04) -> Unity: phóng 752 x 1344 lên 1144 x 2048 (cỡ nền cũ, menu dựng lều
# đặt theo cỡ này), làm mờ nhẹ theo chiều sâu (tường + đèn lồng phía trên mờ hơn, bục / sàn phía dưới mờ ít) và nhạt màu một chút để máy
# quả + Lão Mực nổi lên; đo mép trên quầy (đường nỉ xanh thẳng ngang) ở cả ảnh cũ và ảnh mới để chắc chỗ cắt thân Lão Mực (QuayY) vẫn khớp.
# Ảnh vào: tai_ve/nen_leu_tron_mg.png (Magnific GPT 2.6, 9:16). Ra: nen_2k.jpg (chưa mờ), nen_2k_mo.jpg, và Assets/03 Art/Casino/Leu/sl_nen.jpg.
# Chạy: py -3 -I lam_mo.py [--mo 3.4] [--mo_duoi 1.4] [--nhat 0.1] [--src ảnh] [--ra thư mục] [--xem]
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
SRC = os.path.join(HERE, "tai_ve", "nen_leu_tron_mg.png")
# bản 3 (2026-12-04, bỏ bệ tròn): --src ../nen_v3/tai_ve/nen_khong_be_mg.png --ra ../nen_v3 (ghi nen_2k*.jpg vào thư mục đó)
OLD = os.path.join(HERE, "..", "nen_leu_qua_1k.png")
OUT = os.path.join(PROJECT, "Assets", "03 Art", "Casino", "Leu", "sl_nen.jpg")
W, H = 1144, 2048


def arg(name, default):
    if name in sys.argv:
        return float(sys.argv[sys.argv.index(name) + 1])
    return default


def counter_top(im):
    """y (theo phần chiều cao) của mép trên dải nỉ xanh của quầy: dò từ trên xuống ở mấy cột bên phải."""
    a = np.asarray(im.convert("RGB")).astype(np.int32)
    h, w = a.shape[:2]
    ys = []
    for fx in (0.80, 0.86, 0.92, 0.97):
        x = int(w * fx)
        col = a[:, x]
        green = (col[:, 1] > col[:, 0] + 25) & (col[:, 1] > col[:, 2] + 10)
        idx = np.where(green[int(h * 0.4):int(h * 0.75)])[0]
        if len(idx):
            ys.append(idx[0] + int(h * 0.4))
    return float(np.median(ys)) / h if ys else None


def main():
    mo, mo_duoi, nhat = arg("--mo", 3.4), arg("--mo_duoi", 1.4), arg("--nhat", 0.1)
    src_path = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else SRC
    ra = os.path.abspath(os.path.join(HERE, sys.argv[sys.argv.index("--ra") + 1])) if "--ra" in sys.argv else HERE
    src = Image.open(os.path.join(HERE, src_path)).convert("RGB")
    old = Image.open(OLD).convert("RGB")
    ct_old, ct_new = counter_top(old), counter_top(src)
    print("mép quầy (phần chiều cao): cũ %.4f, mới %.4f -> 2k y %.0f / %.0f" % (ct_old, ct_new, ct_old * H, ct_new * H))
    big = src.resize((W, H), Image.LANCZOS)
    big.save(os.path.join(ra, "nen_2k.jpg"), quality=94)
    # mờ theo chiều sâu: trên (tường) mo px, dưới (sàn) mo_duoi px, chuyển mượt quanh mép quầy
    top = big.filter(ImageFilter.GaussianBlur(mo))
    bot = big.filter(ImageFilter.GaussianBlur(mo_duoi))
    y = np.linspace(0, 1, H)[:, None, None]
    c = ct_new if ct_new else 0.59
    k = np.clip((y - (c - 0.06)) / 0.22, 0, 1)          # 0 = trên, 1 = dưới
    k = k * k * (3 - 2 * k)
    out = np.asarray(top).astype(np.float32) * (1 - k) + np.asarray(bot).astype(np.float32) * k
    img = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    img = ImageEnhance.Color(img).enhance(1 - nhat)
    img.save(os.path.join(ra, "nen_2k_mo.jpg"), quality=94)
    if "--xem" in sys.argv:   # chỉ ghi nen_2k*.jpg, chưa ghi Assets
        return
    img.save(OUT, quality=92)
    print("đã ghi", OUT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
