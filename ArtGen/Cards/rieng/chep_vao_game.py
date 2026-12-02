# -*- coding: utf-8 -*-
"""Chép tranh thẻ riêng đã cắt (ArtGen/Cards/rieng/cat/<mã thẻ>.png, 448 x 280 RGBA) vào Assets/03 Art/Cards/tranh_<mã thẻ>.png, cùng chỗ
với 75 tranh thẻ chung (ASTC 6x6, sprite, không mipmap như chúng).

    py -3 -I ArtGen/Cards/rieng/chep_vao_game.py           # chép (ghi đè tranh_<mã>.png cũ nếu có)
    py -3 -I ArtGen/Cards/rieng/chep_vao_game.py --kiem    # chỉ liệt kê

Sau khi chép, trong Unity: nhập ảnh, menu "PokiClash/Tải sau/Gán gói (tướng + ảnh đảo + ảnh hạt)" (dựng lại danh mục ảnh: tranh thẻ của
tướng ngoài dòng khởi đầu vào gói noi_dung_<hệ>, ContentPackSetup.CardPack; tướng khởi đầu ở bản cài).
"""
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(HERE, "cat")
DST = os.path.join(ROOT, "Assets", "03 Art", "Cards")


def main(argv):
    kiem = "--kiem" in argv
    ids = [c["id"] for h in json.load(open(os.path.join(HERE, "_vao", "tat_ca.json"), encoding="utf-8")) for c in h["cards"]]
    thieu = [i for i in ids if not os.path.exists(os.path.join(SRC, i + ".png"))]
    if thieu:
        print(f"thiếu {len(thieu)} tranh trong cat/: {', '.join(thieu)}")
    n = 0
    for i in ids:
        s = os.path.join(SRC, i + ".png")
        if not os.path.exists(s):
            continue
        if not kiem:
            shutil.copyfile(s, os.path.join(DST, f"tranh_{i}.png"))
        n += 1
    print(f"{'sẽ chép' if kiem else 'đã chép'} {n} tranh → {DST}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
