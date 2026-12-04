# Nhập tờ bậc cấp công trình Nhà (build_levels.py → GPT → tai_ve/<loại>_tiers.png) vào Unity:
# cắt mỗi chỗ một cột, tách nền trắng bằng tô loang từ mép, đo góc dưới + bề ngang chân thoi, gọt thoi cỏ dưới chân như import_home.py,
# ghi Assets/03 Art/Home/home_b_<loại>_t<n>.png + khoá trong home_art.json; ghi tờ soi soi_<loại>.png (bậc 1..4 cùng cỡ chân thoi như trong
# game, trên nền cỏ và nền tuyết). Sau đó trong Unity: menu "PokiClash/Prefab/Nhà và side meta/Nhà: nạp ảnh theo cấp công trình"
# (hoặc tạo cờ Temp/home_level_art.flag).
# Chạy: py -3 -I ArtGen/Home/levels/import_levels.py <loại> [tờ.png] [--xem]   (--xem: chỉ ghi tờ soi, không ghi Assets)
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from build_levels import TIERS, ART, OUT  # noqa: E402
from foot_strip import measure_diamond, strip_foot  # noqa: E402

KEY = (255, 0, 255)
NO_STRIP = {"field", "orchard", "sawmill", "mine"}  # như import_home.py: công trình tự có nền riêng trên cả chân thoi
# bậc có hàng rào cây / bụi dọc mép thoi: luật gọt loang theo màu xanh vàng nhạt ăn lan vào ngọn bụi (Nhà chính bậc 4, 2026-12-04)
NO_STRIP_TIER = {"main_t4"}


def cut_region(im, box=None, thresh=45):
    """Tách nền trắng của một vùng ảnh: trả RGBA cắt sát (khối lớn nhất giữ lại, vụn rời bỏ)."""
    src = (im.crop(box) if box else im.copy()).convert("RGB")
    w, h = src.size
    work = src.copy()
    seeds = [(x, 0) for x in range(0, w, 16)] + [(x, h - 1) for x in range(0, w, 16)] + [(0, y) for y in range(0, h, 16)] + [(w - 1, y) for y in range(0, h, 16)]
    for xy in seeds:
        p = work.getpixel(xy)
        if p == KEY:
            continue
        if sum(p) > 690:
            ImageDraw.floodfill(work, xy, KEY, thresh=thresh)
    out = Image.new("RGBA", (w, h))
    wp, sp, op = work.load(), src.load(), out.load()
    for y in range(h):
        for x in range(w):
            if wp[x, y] != KEY:
                op[x, y] = sp[x, y] + (255,)
    # bỏ khối dính mép trái / phải của ô (mẩu công trình bên cạnh lấn sang cột này) và đốm vụn; khối lớn nhất luôn giữ
    a = np.array(out.split()[3]) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8), connectivity=8)
    if n > 2:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        drop = np.zeros(n, bool)
        for i in range(1, n):
            if i == big:
                continue
            x0, x1 = st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_LEFT] + st[i, cv2.CC_STAT_WIDTH]
            if x0 <= 0 or x1 >= w or st[i, cv2.CC_STAT_AREA] < 12:
                drop[i] = True
        if drop.any():
            arr = np.array(out)
            arr[drop[lab]] = 0
            out = Image.fromarray(arr)
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def footprint(img):
    """Góc dưới chân thoi và bề ngang chân thoi, đo trên khối liền lớn nhất (đồ rời cạnh chân như chậu hoa, xô không tính):
    bề ngang = điểm trái nhất, phải nhất ở 35% dưới; neo ngang = giữa bề ngang đó; neo dọc = điểm thấp nhất trong dải giữa ±8% bề ngang
    (cầu cá, xe gỗ chĩa ra một bên thấp hơn góc thoi không kéo lệch neo; 2026-12-04, ao bậc 2, 3 lệch 12% khi lấy điểm thấp nhất)."""
    a = np.array(img.split()[3]) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8), connectivity=8)
    if n > 2:
        a = lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    h, w = a.shape
    ys, xs = np.nonzero(a)
    y0 = ys.min() + int((ys.max() - ys.min() + 1) * 0.65)
    lo = xs[ys >= y0]
    x0, x1 = int(lo.min()), int(lo.max())
    fw = x1 - x0
    mid = (x0 + x1) / 2
    yb = int(ys.max())
    xb = float(xs[ys == yb].mean())
    if abs(xb - mid) <= 0.08 * fw:  # điểm thấp nhất là góc thoi: giữ (đúng hơn điểm giữa khi một bên có đồ nhô ra)
        return xb, yb, fw
    band = np.abs(xs - mid) <= max(2, 0.08 * fw)
    return mid, (int(ys[band].max()) if band.any() else yb), fw


def process(key, tier, img, cells):
    w, h = img.size
    bx, by, fw = footprint(img)
    m = {"w": w, "h": h, "kind": "object", "pivot": [round(bx / w, 4), round(1 - (by + 1) / h, 4)], "foot": fw, "cells": cells}
    if key not in NO_STRIP and f"{key}_t{tier}" not in NO_STRIP_TIER:
        dx, _, dfw = measure_diamond(img, by)
        img = strip_foot(img, dx, by, dfw)
    return img, m


def sheet_path(key, given):
    if given:
        return given
    c = [f for f in os.listdir(OUT) if f.startswith(key + "_tiers") and f.endswith(".png")]
    if not c:
        sys.exit(f"Chưa có tờ {key}_tiers*.png trong {OUT}")
    return os.path.join(OUT, max(c, key=lambda f: os.path.getmtime(os.path.join(OUT, f))))


def preview(key, imgs, metas, cells):
    """bậc 1..n cùng tỉ lệ như trong game (chân thoi = cells x 96 px), hai hàng: nền cỏ, nền tuyết"""
    CW = 96
    sc = 0.55
    items = []
    for im, m in zip(imgs, metas):
        k = cells * CW / max(1, m["foot"]) * sc
        items.append(im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS))
    gap = 30
    W = sum(i.width for i in items) + gap * (len(items) + 1)
    Hh = max(i.height for i in items) + 40
    out = Image.new("RGB", (W, Hh * 2), (255, 255, 255))
    for row, col in enumerate([(176, 206, 104), (240, 245, 252)]):
        out.paste(col, (0, row * Hh, W, (row + 1) * Hh))
        x = gap
        for i in items:
            out.paste(i, (x, row * Hh + Hh - 20 - i.height), i)
            x += i.width + gap
    p = os.path.join(HERE, f"soi_{key}.png")
    out.save(p)
    return p


def main(argv):
    look = "--xem" in argv
    argv = [a for a in argv if a != "--xem"]
    if not argv:
        sys.exit("py -3 -I import_levels.py <loại> [tờ.png] [--xem]")
    key = argv[0]
    name, cells, tiers = TIERS[key]
    src = Image.open(sheet_path(key, argv[1] if len(argv) > 1 else None))
    w, h = src.size
    n = len(tiers)
    base = Image.open(os.path.join(ART, f"home_b_{key}.png")).convert("RGBA")
    meta_path = os.path.join(ART, "home_art.json")
    meta = json.load(open(meta_path, encoding="utf-8"))
    imgs, metas = [base], [meta[f"home_b_{key}"]]
    for k in range(n):
        box = (int(k * w / n), 0, int((k + 1) * w / n), h)
        img, m = process(key, k + 2, cut_region(src, box), cells)
        name_k = f"home_b_{key}_t{k + 2}"
        imgs.append(img)
        metas.append(m)
        print(name_k, img.size, "foot", m["foot"], "pivot", m["pivot"], "cao/chân", round(img.height / max(1, m["foot"]), 2))
        if not look:
            img.save(os.path.join(ART, name_k + ".png"))
            meta[name_k] = m
    if not look:
        json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("soi:", preview(key, imgs, metas, cells))


if __name__ == "__main__":
    main(sys.argv[1:])
