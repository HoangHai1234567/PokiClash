# -*- coding: utf-8 -*-
"""Cắt tranh thẻ riêng từ tấm GPT (tai_ve/<mã tướng>.png, 3 ô 704 x 440 theo bo_cuc_3 của build.py) thành từng ảnh 448 x 280 RGBA,
cat/<mã thẻ>.png. Cách cắt như ArtGen/Cards/cat.py (dò khung ô có viền mực, giữ viền rung, trắng ngoài viền thành trong suốt).

    py -3 -I ArtGen/Cards/rieng/cat.py                    # mọi tướng có ảnh (bản mới nhất: <mã>_N.png lớn nhất)
    py -3 -I ArtGen/Cards/rieng/cat.py thiet_phu ...      # vài tướng
    py -3 -I ArtGen/Cards/rieng/cat.py thiet_phu --file thiet_phu_2.png
"""
import importlib.util
import json
import os
import re
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(HERE, "cat")
VAO = os.path.join(HERE, "_vao", "tat_ca.json")

_spec = importlib.util.spec_from_file_location("cat_chung", os.path.join(HERE, "..", "cat.py"))
cat_chung = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cat_chung)
_bspec = importlib.util.spec_from_file_location("build_rieng", os.path.join(HERE, "build.py"))
build = importlib.util.module_from_spec(_bspec)
_bspec.loader.exec_module(build)

SIZE = (448, 280)
OUTSET = 3
# GPT hay vẽ ô cao hơn khuôn 16:10 (lượt thử 2026-12-02: 1,40-1,48). Ép dọc tối đa EP (khó thấy), lệch hơn thì cắt bớt giữa trên dưới
# tới 1,6 / EP rồi dán lại dải viền mực trên / dưới của ô gốc.
EP = 1.08
VIEN = 12


def latest(hid):
    best, bn = None, -1
    for f in os.listdir(TAI):
        m = re.fullmatch(re.escape(hid) + r"(?:_(\d+))?\.png", f)
        if m:
            n = int(m.group(1) or 1)
            if n > bn:
                best, bn = f, n
    return best


def khung(im, box):
    """Khung ô tranh quanh box (toạ độ bo_cuc): khe giữa các ô trắng tinh, trong ô là giấy kem / màu, nên ô = dải hàng (rồi dải cột)
    liền nhau có phần lớn điểm không trắng, chứa tâm box. Không lẫn viền ô bên cạnh như cách dò điểm tối của ArtGen/Cards/cat.py."""
    import numpy as np
    a = np.asarray(im).min(axis=2) < 238
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    rows = a[:, x0 + 80:x1 - 80].mean(axis=1)
    if rows[cy] < 0.5:
        return None
    ya = cy
    while ya > 0 and rows[ya - 1] >= 0.5:
        ya -= 1
    yb = cy
    while yb < a.shape[0] - 1 and rows[yb + 1] >= 0.5:
        yb += 1
    # viền mực rung: ở một hàng chỉ một phần cột là mực, dải >= 0,5 dừng ở mép trong của viền; nới thêm qua các hàng còn chút mực
    for _ in range(14):
        if ya > 0 and rows[ya - 1] > 0.08:
            ya -= 1
        if yb < a.shape[0] - 1 and rows[yb + 1] > 0.08:
            yb += 1
    cols = a[ya + 30:yb - 30, :].mean(axis=0)
    xa = cx
    while xa > 0 and cols[xa - 1] >= 0.5:
        xa -= 1
    xb = cx
    while xb < a.shape[1] - 1 and cols[xb + 1] >= 0.5:
        xb += 1
    for _ in range(14):
        if xa > 0 and cols[xa - 1] > 0.08:
            xa -= 1
        if xb < a.shape[1] - 1 and cols[xb + 1] > 0.08:
            xb += 1
    return (xa, ya, xb + 1, yb + 1)


def cut(hid, cards, name):
    im = Image.open(os.path.join(TAI, name)).convert("RGB")
    if im.size != (build.W, build.H):
        im = im.resize((build.W, build.H), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    bad = []
    for c, box in zip(cards, build.BOXES):
        k = khung(im, box)
        if not k:
            print(f"  {c['id']}: KHÔNG thấy ô quanh {box}")
            bad.append(c["id"])
            continue
        x0, y0, x1, y1 = k
        tile = im.crop((max(0, x0 - OUTSET), max(0, y0 - OUTSET), min(build.W, x1 + OUTSET), min(build.H, y1 + OUTSET)))
        r = tile.width / tile.height
        note = ""
        lo, hi = 1.6 / EP, 1.6 * EP
        if r < lo - 0.12 or r > hi + 0.15:
            note = f"  LỆCH TỈ LỆ {r:.2f}"
            bad.append(c["id"])
        if r > hi:
            # ô rộng quá (ô dưới lượt thử: 856 x 472): cắt bớt hai bên tới 1,6 x EP, dán lại dải viền trái / phải
            full = tile
            w = round(full.height * hi)
            left = (full.width - w) // 2
            tile = full.crop((left, 0, left + w, full.height))
            tile.paste(full.crop((0, 0, VIEN, full.height)), (0, 0))
            tile.paste(full.crop((full.width - VIEN, 0, full.width, full.height)), (w - VIEN, 0))
            note += f"  cắt hai bên {full.width}->{w}"
        if r < lo:
            full = tile
            h = round(full.width / lo)
            top = (full.height - h) // 2
            tile = full.crop((0, top, full.width, top + h))
            tile.paste(full.crop((0, 0, full.width, VIEN)), (0, 0))
            tile.paste(full.crop((0, full.height - VIEN, full.width, full.height)), (0, h - VIEN))
            note += f"  cắt giữa {full.height}->{h}"
        cat_chung.nen_trong(tile).resize(SIZE, Image.LANCZOS).save(os.path.join(OUT, c["id"] + ".png"), optimize=True)
        print(f"  {c['id']}: ô {x1 - x0}x{y1 - y0} tại ({x0},{y0}){note}")
    return bad


def main(argv):
    rows = {h["hero_id"]: h for h in json.load(open(VAO, encoding="utf-8"))}
    files = {}
    if "--file" in argv:
        i = argv.index("--file")
        files[argv[0]] = argv[i + 1]
        argv = argv[:i]
    ids = argv or [h for h in rows if latest(h)]
    bad = []
    for hid in ids:
        name = files.get(hid) or latest(hid)
        if not name:
            print(f"{hid}: chưa có ảnh")
            continue
        print(f"{hid} ({name})")
        bad += cut(hid, rows[hid]["cards"], name)
    print(f"xong {len(ids)} tướng" + (f"; cần xem lại: {' '.join(bad)}" if bad else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
