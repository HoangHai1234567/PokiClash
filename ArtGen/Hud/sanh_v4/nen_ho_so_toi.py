# -*- coding: utf-8 -*-
"""Nền hồ sơ bản tối (người dùng 2026-12-04: "thiết kế lại profile background ít chi tiết đi, phối màu tối, làm nổi bật banner và các
tướng cùng các chỉ số lên"): chép tai_ve/ho_so_nen_toi.png (gui_gpt/ho_so_nen_toi.txt, Codex) vào Assets/03 Art/Hud/ho_so_nen.png (giữ
tên cũ để prefab Dialogs/HoSo giữ tham chiếu). Bản cam cũ vẫn ở tai_ve/ho_so_nen.png.

Vành banner: khung xiên (v4/khung_xien.png, viền mực đậm) chìm trên nền tối, nên dựng thêm v4/khung_xien_vanh.png: hình bóng trắng
của khung (lấp lòng) nở VANH px đều mọi phía (đĩa tròn), ảnh rộng thêm VANH mỗi bên; HubHudMenu đặt sau banner, tô kem, rộng hơn banner
VANH x (bề ngang banner / 1360) mỗi phía (viền giấy như sticker của tướng).

Bục trên ảnh (đo lúc chép, in ra): mặt bục elip tâm y ~1006, rộng ~604; mặt trước tới ~1165. Editor/HubHudMenu.cs đặt chân tướng ở StageY,
viên lực chiến ở PowerY theo số này.

    py -3 -I ArtGen/Hud/sanh_v4/nen_ho_so_toi.py [tên file trong tai_ve, mặc định ho_so_nen_toi]   (nền + vành)
    py -3 -I ArtGen/Hud/sanh_v4/nen_ho_so_toi.py --vanh                                          (chỉ vành)
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
DST = os.path.join(ROOT, "Assets", "03 Art", "Hud", "ho_so_nen.png")
V4 = os.path.join(ROOT, "Assets", "03 Art", "Hud", "v4")
VANH = 12  # px ảnh khung 1360 x 400


def gold(p):
    r, g, b = p
    return r > 150 and g > 110 and b < 110 and r - b > 70


def vanh():
    import cv2
    import numpy as np
    a = np.array(Image.open(os.path.join(V4, "khung_xien.png")).getchannel("A"))
    solid = (a > 128).astype(np.uint8)
    # lấp lòng khung: tô từ góc ngoài, phần không tới được là trong khung
    pad = np.pad(solid, 1)
    flood = pad.copy()
    mask = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(flood, mask, (0, 0), 2)
    filled = (flood != 2)[1:-1, 1:-1].astype(np.uint8)
    big = np.pad(filled, VANH)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * VANH + 1, 2 * VANH + 1))
    grown = cv2.dilate(big, k)
    # mép mềm 1 px cho khỏi răng cưa
    alpha = cv2.GaussianBlur(grown.astype(np.float32) * 255, (3, 3), 0).clip(0, 255).astype(np.uint8)
    rgb = Image.new("RGB", (alpha.shape[1], alpha.shape[0]), (255, 255, 255))
    rgb.putalpha(Image.fromarray(alpha))
    rgb.save(os.path.join(V4, "khung_xien_vanh.png"), optimize=True)
    print("đã ghi khung_xien_vanh.png", rgb.size)


def main():
    if "--vanh" in sys.argv:
        vanh()
        return
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    stem = args[0] if args else "ho_so_nen_toi"
    im = Image.open(os.path.join(TAI, stem + ".png")).convert("RGB")
    if im.size != (1024, 1536):
        im = im.resize((1024, 1536), Image.LANCZOS)
    # vành vàng mặt bục ở cột giữa (lệch khỏi đường nẹp giữa): đỉnh và đáy elip
    ys = [y for y in range(800, 1300) if gold(im.getpixel((400, y)))]
    if ys:
        top, bottom = ys[0], ys[-1]
        print(f"mặt bục: vành trên y {top}, vành dưới y {bottom}, tâm ~{(top + bottom) // 2}")
    im.save(DST, optimize=True)
    print("đã ghi", DST)
    vanh()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
