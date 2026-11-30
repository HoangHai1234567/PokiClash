# -*- coding: utf-8 -*-
"""Đảo Đấu Trường (GD_Claude/40): cắt ảnh gen (gen/*_v1.png, Magnific GPT 2.6, project PokiWar) vào Assets.

    py -3 -I ArtGen/Arena/xu_ly.py [--xem]

- gen/dao_v1.png (1536 x 1024, nền trong suốt) -> 03 Art/Arena/arena_dao.png 2048 x 1365 + arena_art.json (khung từng công trình, px ảnh
  2048, gốc trên trái; bến tàu, chỗ đậu tàu). Khung đo trên ảnh gen, ghi tay ở KHUNG_DAO (x0, y0, x1, y1 theo phần ảnh 0..1).
- gen/san_trong_v1.png (752 x 1344) -> 03 Art/Arena/arena_san.jpg 1146 x 2048 + arena_san.json (bảng điểm, cổng, sàn cát, rào).
- gen/san_tap_v1.png (752 x 1344) -> 03 Art/Arena/arena_tap.jpg 1146 x 2048 + arena_tap.json (bảng gỗ, cổng gỗ, bãi tập vòng dây, rào gỗ):
  nền màn Sân tập (scene ArenaTraining), khác hẳn đấu trường đá để người chơi không nhầm với trận xếp hạng.
- gen/icon_phang_v1.png (4 icon phẳng) -> 03 Art/Fallback/Icons/arena.png, arena_coin.png, arena_ticket.png, trophy.png (256 x 256).
- gen/o_so_the_v1.png -> 03 Art/Icons/san_so_the.png (400 x 400, hình ô Sổ thẻ ở cột công trình sảnh).
- gen/huy_hieu_v1.png (7 huy hiệu, 4 + 3) -> 03 Art/Icons/arena_hang_1..7.png (256 x 256, bậc Đồng -> Huyền Thoại).
--xem: ghi ảnh soát khung vào ArtGen/Arena/xem/. Đối số "tap" / "san" / "dao" / "icon": chỉ làm phần đó.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art")
GEN = os.path.join(HERE, "gen")
XEM = os.path.join(HERE, "xem")

# khung công trình trên ảnh đảo (phần ảnh 0..1, đo trên gen/dao_v1.png): mã -> (x0, y0, x1, y1)
KHUNG_DAO = {
    "dau_truong": (0.285, 0.055, 0.705, 0.665),  # đấu trường giữa đảo (cả cờ trên vành)
    "bang_vang": (0.110, 0.105, 0.275, 0.425),  # bảng vàng (bảng xếp hạng) góc trên trái, cả đuốc
    "buc_vinh_quang": (0.715, 0.120, 0.915, 0.395),  # bục vinh quang (quà mùa) góc trên phải
    "quay_xu": (0.080, 0.500, 0.320, 0.770),  # quầy đổi xu góc dưới trái
    "san_tap": (0.675, 0.465, 0.950, 0.745),  # sân tập (đấu tập) bên phải
    "ben_tau": (0.310, 0.765, 0.690, 0.985),  # bến tàu đáy giữa
}
# chỗ tàu đậu (mặt nước cạnh đầu phải bến, phần ảnh) và đường ra khơi về nam (có thể ra ngoài ảnh)
DOCK = (0.735, 0.900)
SOUTH = [(0.745, 1.05), (0.76, 1.45)]

# sân trong (phần ảnh 0..1, đo trên gen/san_trong_v1.png)
KHUNG_SAN = {
    "bang": (0.318, 0.200, 0.684, 0.320),  # lòng bảng điểm trống (đặt huy hiệu bậc + điểm)
    "cong": (0.380, 0.370, 0.625, 0.512),  # lòng cổng song sắt
    "san": (0.0, 0.525, 1.0, 0.770),  # sàn cát (chỗ đứng đội đối thủ)
    "rao": (0.0, 0.745, 1.0, 0.880),  # rào đá cờ hệ
}

# bãi tập (phần ảnh 0..1, đo trên gen/san_tap_v1.png)
KHUNG_TAP = {
    "bang": (0.283, 0.141, 0.716, 0.266),  # mặt bảng gỗ trống (tên đội tập, hệ)
    "cong": (0.326, 0.294, 0.672, 0.413),  # cổng gỗ hai cánh mở (đội tập chạy ra từ lối giữa)
    "san": (0.0, 0.446, 1.0, 0.733),  # bãi đất vòng dây (chỗ đứng hai đội)
    "rao": (0.0, 0.737, 1.0, 0.856),  # rào gỗ trước
}


def save_png(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)
    print("  ->", os.path.relpath(path, ROOT), im.size)


def clean_alpha(im, lo=10):
    a = np.array(im)
    a[..., 3][a[..., 3] < lo] = 0
    return Image.fromarray(a)


def blobs(im, n, grow=6, min_px=400):
    """n vật rời theo alpha (gộp mảnh sát nhau bằng giãn grow px), xếp theo hàng rồi cột; trả về hộp (x0, y0, x1, y1)."""
    a = np.array(im.convert("RGBA"))[..., 3] > 24
    lab, k = ndimage.label(ndimage.binary_dilation(a, iterations=grow))
    boxes = []
    for sl in ndimage.find_objects(lab):
        if sl is None:
            continue
        ys, xs = sl
        if (ys.stop - ys.start) * (xs.stop - xs.start) < min_px:
            continue
        boxes.append((xs.start, ys.start, xs.stop, ys.stop))
    boxes.sort(key=lambda b: (b[1] + b[3]) / 2)
    # gom hàng: tâm y cách nhau < 1/4 chiều cao vật
    rows, cur = [], []
    for b in boxes:
        if cur and abs((b[1] + b[3]) / 2 - (cur[0][1] + cur[0][3]) / 2) > (cur[0][3] - cur[0][1]) / 4:
            rows.append(cur)
            cur = []
        cur.append(b)
    if cur:
        rows.append(cur)
    out = [b for r in rows for b in sorted(r, key=lambda b: b[0])]
    if len(out) != n:
        raise SystemExit(f"cần {n} vật, thấy {len(out)}: {out}")
    return out


def fit(im, box, size, margin):
    """cắt hộp box (cắt sát alpha), co vừa khung size x size chừa margin px, đặt giữa."""
    crop = im.crop(box)
    bb = crop.getbbox()
    if bb:
        crop = crop.crop(bb)
    room = size - 2 * margin
    k = min(room / crop.width, room / crop.height)
    crop = crop.resize((max(1, round(crop.width * k)), max(1, round(crop.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(crop, ((size - crop.width) // 2, (size - crop.height) // 2))
    return out


def to_px(fr, w, h):
    x0, y0, x1, y1 = fr
    return {"x0": round(x0 * w), "y0": round(y0 * h), "x1": round(x1 * w), "y1": round(y1 * h)}


def dao(xem):
    src = Image.open(os.path.join(GEN, "dao_v1.png")).convert("RGBA")
    W = 2048
    H = round(src.height * W / src.width)
    im = clean_alpha(src.resize((W, H), Image.LANCZOS))
    save_png(im, os.path.join(ART, "Arena", "arena_dao.png"))
    info = {
        "w": W, "h": H,
        "items": {k: to_px(v, W, H) for k, v in KHUNG_DAO.items()},
        "dock": [round(DOCK[0] * W), round(DOCK[1] * H)],
        "south": [[round(x * W), round(y * H)] for x, y in SOUTH],
    }
    p = os.path.join(ART, "Arena", "arena_art.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    print("  ->", os.path.relpath(p, ROOT))
    if xem:
        bg = Image.new("RGBA", im.size, (8, 222, 251, 255))
        bg.alpha_composite(im)
        d = ImageDraw.Draw(bg)
        for k, r in info["items"].items():
            d.rectangle((r["x0"], r["y0"], r["x1"], r["y1"]), outline=(255, 0, 0, 255), width=6)
            d.text((r["x0"] + 10, r["y0"] + 8), k, fill=(255, 0, 0, 255))
        dx, dy = info["dock"]
        d.ellipse((dx - 30, dy - 30, dx + 30, dy + 30), outline=(255, 0, 255, 255), width=8)
        os.makedirs(XEM, exist_ok=True)
        bg.convert("RGB").resize((1024, round(1024 * H / W))).save(os.path.join(XEM, "dao_khung.jpg"), quality=85)


def san(xem):
    src = Image.open(os.path.join(GEN, "san_trong_v1.png")).convert("RGB")
    H = 2048
    W = round(src.width * H / src.height)
    im = src.resize((W, H), Image.LANCZOS)
    p = os.path.join(ART, "Arena", "arena_san.jpg")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=92)
    print("  ->", os.path.relpath(p, ROOT), im.size)
    # màu đáy (hàng khán giả trước): nền canvas dưới ảnh khi màn cao hơn ảnh
    bottom = np.array(im.crop((0, H - 40, W, H))).reshape(-1, 3).mean(axis=0)
    info = {"size": [W, H], "bottom_color": "#%02x%02x%02x" % tuple(int(c) for c in bottom)}
    info.update({k: [round(v[0] * W), round(v[1] * H), round(v[2] * W), round(v[3] * H)] for k, v in KHUNG_SAN.items()})
    p = os.path.join(ART, "Arena", "arena_san.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    print("  ->", os.path.relpath(p, ROOT))
    if xem:
        bg = im.copy()
        d = ImageDraw.Draw(bg)
        for k in KHUNG_SAN:
            d.rectangle(tuple(info[k]), outline=(255, 0, 0), width=6)
        os.makedirs(XEM, exist_ok=True)
        bg.resize((W // 2, H // 2)).save(os.path.join(XEM, "san_khung.jpg"), quality=85)


def nen(src_name, out_name, khung, xem):
    src = Image.open(os.path.join(GEN, src_name)).convert("RGB")
    H = 2048
    W = round(src.width * H / src.height)
    im = src.resize((W, H), Image.LANCZOS)
    p = os.path.join(ART, "Arena", out_name + ".jpg")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=92)
    print("  ->", os.path.relpath(p, ROOT), im.size)
    bottom = np.array(im.crop((0, H - 40, W, H))).reshape(-1, 3).mean(axis=0)
    info = {"size": [W, H], "bottom_color": "#%02x%02x%02x" % tuple(int(c) for c in bottom)}
    info.update({k: [round(v[0] * W), round(v[1] * H), round(v[2] * W), round(v[3] * H)] for k, v in khung.items()})
    p = os.path.join(ART, "Arena", out_name + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    print("  ->", os.path.relpath(p, ROOT))
    if xem:
        bg = im.copy()
        d = ImageDraw.Draw(bg)
        for k in khung:
            d.rectangle(tuple(info[k]), outline=(255, 0, 0), width=6)
        os.makedirs(XEM, exist_ok=True)
        bg.resize((W // 2, H // 2)).save(os.path.join(XEM, out_name + "_khung.jpg"), quality=85)


def icons():
    src = Image.open(os.path.join(GEN, "icon_phang_v1.png")).convert("RGBA")
    names = ["arena", "arena_coin", "arena_ticket", "trophy"]
    for name, box in zip(names, blobs(src, 4)):
        save_png(fit(src, box, 256, 6), os.path.join(ART, "Fallback", "Icons", name + ".png"))

    src = Image.open(os.path.join(GEN, "o_so_the_v1.png")).convert("RGBA")
    (box,) = blobs(src, 1, grow=12)
    save_png(fit(src, box, 400, 2), os.path.join(ART, "Icons", "san_so_the.png"))

    src = Image.open(os.path.join(GEN, "huy_hieu_v1.png")).convert("RGBA")
    for i, box in enumerate(blobs(src, 7, grow=4)):
        save_png(fit(src, box, 256, 4), os.path.join(ART, "Icons", f"arena_hang_{i + 1}.png"))


if __name__ == "__main__":
    xem = "--xem" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not only or "dao" in only:
        print("Đảo:")
        dao(xem)
    if not only or "san" in only:
        print("Sân trong:")
        san(xem)
    if not only or "tap" in only:
        print("Bãi tập:")
        nen("san_tap_v1.png", "arena_tap", KHUNG_TAP, xem)
    if not only or "icon" in only:
        print("Icon:")
        icons()
