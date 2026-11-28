# Cắt tờ món phía dưới tủ hải trình (người dùng 2026-11-28: "phần dưới này chưa match với cả máy ... nút x1 x2... chưa match với
# máy, gen lại đi"): tai_ve/hai_trinh/mon_duoi.png (Magnific GPT 2.6 1k, lưới 3 x 2):
#   viên cược đồng men xanh than -> pk_v2_cuoc; khung khay rương -> pk_v2_khay; thanh túi bi có ô cửa sổ tròn chứa bi -> pk_v2_dem;
#   khung thanh mốc quà -> pk_khung_qua; đĩa ô quà -> pk_dia_qua; viên cược men đỏ -> pk_v2_cuoc_max.
# Đo lòng xanh than của mỗi món (tỉ lệ khung ảnh: trái, trên, phải, dưới) để menu đặt chữ, phần đầy thanh vào đúng lòng; ghi
# v4/refs/duoi_do.json (cỡ ảnh, lòng).
# Chạy: py -3 -I ArtGen/Pachinko/v4/cat_duoi.py
import importlib.util
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PK, "..", ".."))
SRC = os.path.join(PK, "tai_ve", "hai_trinh", "mon_duoi.png")
ART = os.path.join(ROOT, "Assets", "03 Art", "Pachinko")
spec = importlib.util.spec_from_file_location("cat_dong", os.path.join(HERE, "cat_dong.py"))
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)
NAMES = ["pk_v2_cuoc", "pk_v2_khay", "pk_v2_dem", "pk_khung_qua", "pk_dia_qua", "pk_v2_cuoc_max"]


def inner(a):
    """lòng: mảng màu sẫm (xanh than / đỏ) liền lớn nhất; trả hộp tỉ lệ (trái, trên, phải, dưới)"""
    r, g, b, al = [a[..., i].astype(int) for i in range(4)]
    dark = (al > 200) & (((b > r + 30) & (r < 110)) | ((r > 150) & (g < 90) & (b < 90)))
    dark = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark, 8)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h, _ = st[i]
    H, W = dark.shape
    return [round(x / W, 4), round(y / H, 4), round((x + w) / W, 4), round((y + h) / H, 4)]


def main():
    a = cd.clean(np.array(Image.open(SRC).convert("RGBA")))
    do = {}
    for c, n in zip(cd.cells(a, 3, 2), NAMES):
        x0, y0, x1, y1 = cd.bbox(c)
        c = c[max(0, y0 - 4):y1 + 4, max(0, x0 - 4):x1 + 4]
        im = Image.fromarray(c, "RGBA")
        im = cd.fit(im, 512)
        im.save(os.path.join(ART, n + ".png"))
        do[n] = {"size": list(im.size), "inner": inner(np.array(im))}
    with open(os.path.join(HERE, "refs", "duoi_do.json"), "w", encoding="utf-8") as f:
        json.dump(do, f, ensure_ascii=False, indent=1)
    for k, v in do.items():
        print(k, v)


if __name__ == "__main__":
    main()
