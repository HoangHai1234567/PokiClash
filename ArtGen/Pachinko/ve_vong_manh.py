# Vòng mảnh có viền mực cho hiệu ứng "một vòng tròn toả ra quanh tâm rồi mờ đi" của máy bi (người dùng 2026-12-06: bi chạm cốc quà
# và u lồi đỉnh máy). Cùng nét với pk_fx_vong_day (mực nâu sẫm ~4 px trên ảnh 256, ruột trắng) nhưng dải trắng mảnh hơn nhiều để phóng to
# vẫn ra một đường vòng chứ không thành khoanh béo. Bán kính hơi rung (vẽ tay), khử răng cưa bằng vẽ 4x rồi thu nhỏ.
#   py -3 -I ve_vong_manh.py          -> ghi Assets/03 Art/Pachinko/pk_fx_vong_manh.png (+ ảnh xem trên nền tối cạnh file này)
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "Assets", "03 Art", "Pachinko", "pk_fx_vong_manh.png")
XEM = os.path.join(HERE, "v5", "xem_vong_manh.png")

N = 256
SS = 4
INK = (37, 23, 8)
R = 113.0  # bán kính giữa dải (px, ảnh 256)
BAND = 5.0  # nửa bề dày dải trắng
LINE = 4.2  # bề dày nét mực mỗi bên


def wobble(a):
    # rung chậm vài nhịp quanh vòng, biên độ ~0,8 px: nét tay, không méo
    return 0.55 * math.sin(3 * a + 0.7) + 0.35 * math.sin(5 * a + 2.1) + 0.2 * math.sin(9 * a + 4.0)


def main():
    big = N * SS
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    px = img.load()
    c = big / 2 - 0.5
    for y in range(big):
        dy = y - c
        for x in range(big):
            dx = x - c
            d = math.hypot(dx, dy) / SS
            a = math.atan2(dy, dx)
            off = abs(d - (R + wobble(a)))
            if off <= BAND:
                px[x, y] = (255, 255, 255, 255)
            elif off <= BAND + LINE:
                px[x, y] = INK + (255,)
    img = img.resize((N, N), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT)
    print("ghi", OUT)
    if "--khong-xem" not in sys.argv:
        bg = Image.new("RGBA", (N * 2 + 30, N), (60, 60, 80, 255))
        old = os.path.join(os.path.dirname(OUT), "pk_fx_vong_day.png")
        if os.path.exists(old):
            bg.alpha_composite(Image.open(old).convert("RGBA"), (0, 0))
        bg.alpha_composite(img, (N + 30, 0))
        os.makedirs(os.path.dirname(XEM), exist_ok=True)
        bg.save(XEM)
        print("xem", XEM)


if __name__ == "__main__":
    main()
