# -*- coding: utf-8 -*-
"""Bản NÉT THẲNG của ô sảnh bản 4 (người dùng 2026-12-06: "làm 1 bản nữa nét thẳng đẹp bình thường để tôi so sánh", công tắc ở Sổ tay):
- khung_bo_thang.png: như khung_bo.png (mực ngoài, dải giấy trắng, mực trong) nhưng là các hình chữ nhật bo góc đồng tâm, nét đều, không
  rung tay. Số đo lấy từ khung_bo (320 px): mực ngoài 7, giấy 17, mực trong 4, lỗ lùi 28, góc ngoài R 64; màu là trung vị của bản vẽ tay.
- nen_bo_thang.png: vân sáp của nen_bo.png giữ nguyên, mép lòng ô thành bo góc thẳng (lùi 25, nằm dưới nét mực trong).
Game đổi giữa hai bản bằng FrameSkin (UI/Kit/FrameSkin.cs) theo settings.frameStraight; menu "Ô sảnh: viền nét thẳng" gắn vào prefab.
    py -3 -I ArtGen/Hud/sanh_v4/ve_khung_thang.py           # ghi hai ảnh vào Assets/03 Art/Hud/v4
    py -3 -I ArtGen/Hud/sanh_v4/ve_khung_thang.py --xem     # thêm ảnh so sánh xem_khung_thang.png cạnh script
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
V4 = os.path.join(PROJ, "Assets", "03 Art", "Hud", "v4")
ICONS = os.path.join(PROJ, "Assets", "03 Art", "Icons")
S, K = 320, 4               # cạnh ảnh, hệ số vẽ to rồi thu nhỏ cho mượt
R = 64                      # bán kính góc ngoài
INK = (22, 20, 42, 255)     # trung vị nét mực của khung_bo
PAPER = (254, 254, 248, 255)
OUT_INK, PAPER_W, IN_INK = 7, 17, 4
HOLE = OUT_INK + PAPER_W + IN_INK   # 28
FILL = 25


def rr(img, inset, fill):
    big = S * K
    ImageDraw.Draw(img).rounded_rectangle((inset * K, inset * K, big - 1 - inset * K, big - 1 - inset * K),
                                          radius=max(1, (R - inset) * K), fill=fill)


def khung():
    big = S * K
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    rr(im, 0, INK)
    rr(im, OUT_INK, PAPER)
    rr(im, OUT_INK + PAPER_W, INK)
    hole = Image.new("L", (big, big), 0)
    ImageDraw.Draw(hole).rounded_rectangle((HOLE * K, HOLE * K, big - 1 - HOLE * K, big - 1 - HOLE * K), radius=(R - HOLE) * K, fill=255)
    a = np.asarray(im.getchannel("A")).copy()
    a[np.asarray(hole) > 0] = 0
    im.putalpha(Image.fromarray(a))
    return im.resize((S, S), Image.LANCZOS)


def nen():
    src = Image.open(os.path.join(V4, "nen_bo.png")).convert("RGBA")
    big = S * K
    m = Image.new("L", (big, big), 0)
    ImageDraw.Draw(m).rounded_rectangle((FILL * K, FILL * K, big - 1 - FILL * K, big - 1 - FILL * K), radius=(R - FILL) * K, fill=255)
    m = m.resize((S, S), Image.LANCZOS)
    arr = np.asarray(src.convert("RGB")).copy()
    old = np.asarray(src.getchannel("A")) < 128
    arr[old] = np.median(arr[~old], axis=0).astype(np.uint8)  # chỗ mép mới nằm ngoài hình cũ: màu giữa ô
    out = Image.fromarray(arr).convert("RGBA")
    out.putalpha(m)
    return out


def tile(frame, fill, icon, hue, size):
    t = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    f = np.asarray(fill).astype(float)
    f[..., :3] *= np.array(hue) / 255.0
    t.alpha_composite(Image.fromarray(f.astype(np.uint8)))
    t.alpha_composite(frame)
    ic = Image.open(icon).convert("RGBA")
    ic.thumbnail((int(S * 0.72),) * 2, Image.LANCZOS)
    t.alpha_composite(ic, ((S - ic.width) // 2, (S - ic.height) // 2))
    return t.resize((size, size), Image.LANCZOS)


def xem(kt, nt):
    kv = Image.open(os.path.join(V4, "khung_bo.png")).convert("RGBA")
    nv = Image.open(os.path.join(V4, "nen_bo.png")).convert("RGBA")
    hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    items = [("v4_menu", "#3b4f9a", 104), ("v4_hang", "#3fcf6a", 132), ("v4_so_phep", "#ffc21a", 132), ("v4_so_the", "#b04ef0", 132)]
    Z, col_w, step = 2, 132 * 2 + 60, 300
    bg = Image.new("RGBA", (col_w * 2 + 40, 40 + step * len(items)), (214, 228, 240, 255))
    for c, (k, n) in enumerate(((kv, nv), (kt, nt))):
        x0 = 20 + c * (col_w + 20)
        for i, (ic, hx, sz) in enumerate(items):
            im = tile(k, n, os.path.join(ICONS, ic + ".png"), hexc(hx), sz * Z)
            bg.alpha_composite(im, (x0 + (col_w - im.width) // 2, 20 + i * step + (step - im.height) // 2))
    bg.save(os.path.join(HERE, "xem_khung_thang.png"))


if __name__ == "__main__":
    kt, nt = khung(), nen()
    kt.save(os.path.join(V4, "khung_bo_thang.png"))
    nt.save(os.path.join(V4, "nen_bo_thang.png"))
    if "--xem" in sys.argv:
        xem(kt, nt)
    print("ok khung_bo_thang, nen_bo_thang", S)
