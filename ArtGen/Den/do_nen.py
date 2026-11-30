# Đo bố cục 5 nền đền (ảnh 1k 752 x 1344): bảng đá trống, lòng hốc tròn (đĩa tối), mặt sân, đáy bậc thềm, màu đáy ảnh.
# Vùng đo = khối liền màu quanh một điểm hạt giống (flood fill theo khoảng cách màu), lấy khung bao.
# In ra số đo theo ảnh 1k và ảnh 2k (1144 x 2048), ghi do_nen.json cho dua_vao_unity.py.
# Chạy: py -3 -I do_nen.py
import json
import os
import sys

import cv2
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ZONES = ["thuy", "hoa", "kim", "moc", "tho"]
K2 = 1144 / 752


def region(img, seed, tol):
    h, w = img.shape[:2]
    mask = np.zeros((h + 2, w + 2), np.uint8)
    flags = 8 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE
    cv2.floodFill(img.copy(), mask, seed, 0, (tol,) * 3, (tol,) * 3, flags)
    m = mask[1:-1, 1:-1] > 0
    # bỏ nét chì vụn: đóng rồi lấy khối lớn nhất
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, ww, hh = st[k, :4]
    return [int(x), int(y), int(x + ww), int(y + hh)], (lab == k)


def main():
    out = {}
    for z in ZONES:
        img = cv2.imread(os.path.join(HERE, f"nen_{z}_1k.png"))
        blur = cv2.medianBlur(img, 7)
        sign, _ = region(blur, (376, 320), 38)
        disc, dm = region(blur, (376, 540), 40)
        plat, _ = region(blur, (376, 860), 40)
        cy = (disc[1] + disc[3]) / 2
        cx = (disc[0] + disc[2]) / 2
        r = ((disc[2] - disc[0]) + (disc[3] - disc[1])) / 4
        bottom = img[-30:, 200:552].reshape(-1, 3).mean(0)
        col = "#%02x%02x%02x" % (int(bottom[2]), int(bottom[1]), int(bottom[0]))
        top = img[:12, :].reshape(-1, 3).mean(0)
        topc = "#%02x%02x%02x" % (int(top[2]), int(top[1]), int(top[0]))
        e = {"sign": sign, "disc": [round(cx, 1), round(cy, 1), round(r, 1)], "platform": plat, "bottom_color": col, "top_color": topc}
        out[z] = e
        print(z, e, "| 2k: sign", [round(v * K2) for v in sign], "disc", [round(v * K2, 1) for v in e["disc"]], "plat",
              [round(v * K2) for v in plat])
    json.dump(out, open(os.path.join(HERE, "do_nen.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
