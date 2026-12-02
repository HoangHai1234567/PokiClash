# -*- coding: utf-8 -*-
"""Cắt lớp banner động "Lướt sóng" (build_luot_song.py) vào game:
- căn lớp sóng / lớp Tí Tách theo concept (tai_ve/concept_dong_a.png): dò độ dời (±64 px) cho điểm ảnh của lớp khớp concept nhất (GPT
  vẽ lại hay lệch vài chục px), dời lớp theo đó;
- tách nền hồng sen (cat_v4.key_magenta), cắt cửa sổ banner y 286..738 (1536 x 452, 3,4:1), thu về 1020 x 300 ->
  Assets/03 Art/PlayerBanners/Resources/PlayerBanners/song_lon.png (trời biển), song_lon_song.png (sóng), song_lon_tuong.png (Tí Tách);
- in toạ độ tỉ lệ (gốc dưới trái của cửa sổ) của tâm Tí Tách + ván, đuôi ván, chân và ngọn sóng để đặt vào BannerView.
Tên file khác bản đầu: CHON.

    py -3 -I ArtGen/Hud/sanh_v4/cat_luot_song.py [--xem]
"""
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
OUT = os.path.join(PROJ, "Assets", "03 Art", "PlayerBanners", "Resources", "PlayerBanners")
sys.path.insert(0, HERE)
from cat_v4 import key_magenta  # noqa: E402

WIN = (316, 768)  # dời xuống 30 px so với concept (286..738): viền dày che mất ván
SIZE = (1020, 300)


def latest(stem):
    """ảnh mới nhất của một lớp (luot_tuong.png, luot_tuong_2.png ...)"""
    cands = [f for f in os.listdir(TAI) if f == stem + ".png" or (f.startswith(stem + "_") and f[len(stem) + 1:-4].isdigit())]
    cands.sort(key=lambda f: os.path.getmtime(os.path.join(TAI, f)))
    return os.path.join(TAI, cands[-1])


CHON = {"bau_troi": latest("luot_bau_troi"), "song": latest("luot_song"), "tuong": latest("luot_tuong")}


def align(layer, concept):
    """độ dời (dx, dy) để lớp (RGBA) khớp concept: tìm ở nửa cỡ, ±64 px bước 2, sai số màu trung bình trên điểm có hình"""
    L = np.asarray(layer.resize((768, 512)), dtype=np.float32)
    C = np.asarray(concept.resize((768, 512)).convert("RGB"), dtype=np.float32)
    a = L[..., 3] > 200
    ys, xs = np.nonzero(a)
    sel = np.random.default_rng(1).choice(len(ys), size=min(20000, len(ys)), replace=False)
    ys, xs = ys[sel], xs[sel]
    rgb = L[ys, xs, :3]
    best = None
    for dy in range(-32, 33, 1):
        for dx in range(-32, 33, 1):
            y2, x2 = ys + dy, xs + dx
            ok = (y2 >= 0) & (y2 < 512) & (x2 >= 0) & (x2 < 768)
            if ok.sum() < len(ys) * 0.8:
                continue
            e = np.abs(C[y2[ok], x2[ok]] - rgb[ok]).mean()
            if best is None or e < best[0]:
                best = (e, dx * 2, dy * 2)
    e0 = np.abs(C[ys, xs] - rgb).mean()
    return best[1], best[2], round(float(e0), 1), round(float(best[0]), 1)


def shift(img, dx, dy):
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(img, (max(0, dx), max(0, dy)), (max(0, -dx), max(0, -dy)))
    return out


def window(img):
    y0, y1 = WIN
    return img.crop((0, y0, img.width, y1)).resize(SIZE, Image.LANCZOS)


def norm_pts(a, name):
    """bbox lớp trong cửa sổ, tỉ lệ gốc dưới trái"""
    m = np.asarray(a.getchannel("A")) > 100
    ys, xs = np.nonzero(m)
    h, w = m.shape
    return {"x0": round(xs.min() / w, 3), "x1": round(xs.max() / w, 3), "y0": round(1 - ys.max() / h, 3), "y1": round(1 - ys.min() / h, 3)}


def main():
    write = "--xem" not in sys.argv
    concept = Image.open(os.path.join(TAI, "concept_dong_a.png")).convert("RGBA")
    sky = Image.open(CHON["bau_troi"]).convert("RGBA").resize((1536, 1024))
    layers = {}
    for k in ("song", "tuong"):
        im = key_magenta(Image.open(CHON[k]).convert("RGB").resize((1536, 1024)))
        dx, dy, e0, e1 = align(im, concept)
        print(k, os.path.basename(CHON[k]), "dời", (dx, dy), "sai số", e0, "->", e1)
        layers[k] = shift(im, dx, dy)
    wins = {"bau_troi": window(sky).convert("RGB"), "song": window(layers["song"]), "tuong": window(layers["tuong"])}
    for k in ("song", "tuong"):
        print(k, "khung trong cửa sổ", norm_pts(wins[k], k))
    # tâm Tí Tách + ván: tâm khối điểm có hình của lớp tuong; đuôi ván: điểm trái nhất của dải màu đỏ ván
    t = np.asarray(wins["tuong"])
    a = t[..., 3] > 100
    ys, xs = np.nonzero(a)
    H, W = a.shape
    print("tâm lớp Tí Tách", round(xs.mean() / W, 3), round(1 - ys.mean() / H, 3))
    red = a & (t[..., 0] > 180) & (t[..., 1] < 120) & (t[..., 2] < 120)
    ry, rx = np.nonzero(red)
    if len(rx):
        i = rx.argmin()
        print("đuôi ván (đỏ trái nhất)", round(rx[i] / W, 3), round(1 - ry[i] / H, 3), "; ván", round(rx.min() / W, 3), "..", round(rx.max() / W, 3))
    # cyan thân Tí Tách
    cy = a & (t[..., 2] > 200) & (t[..., 1] > 170) & (t[..., 0] < 140)
    qy, qx = np.nonzero(cy)
    if len(qx):
        print("thân Tí Tách", round(qx.mean() / W, 3), round(1 - qy.mean() / H, 3))
    s = np.asarray(wins["song"])
    sa = s[..., 3] > 100
    sy, sx = np.nonzero(sa)
    top = sy.argmin()
    print("đỉnh sóng", round(sx[top] / W, 3), round(1 - sy[top] / H, 3))
    # ghép thử: trời + sóng + Tí Tách, so với concept
    comp = wins["bau_troi"].convert("RGBA")
    comp.alpha_composite(wins["song"])
    comp.alpha_composite(wins["tuong"])
    ref = window(concept).convert("RGBA")
    sheet = Image.new("RGB", (SIZE[0], SIZE[1] * 2 + 10), (0, 0, 0))
    sheet.paste(ref.convert("RGB"), (0, 0))
    sheet.paste(comp.convert("RGB"), (0, SIZE[1] + 10))
    sheet.save(os.path.join(HERE, "xem_luot_ghep.jpg"), quality=88)
    print("tờ so: xem_luot_ghep.jpg (trên concept, dưới ghép lớp)")
    if write:
        os.makedirs(OUT, exist_ok=True)
        wins["bau_troi"].save(os.path.join(OUT, "song_lon.png"), optimize=True)
        wins["song"].save(os.path.join(OUT, "song_lon_song.png"), optimize=True)
        wins["tuong"].save(os.path.join(OUT, "song_lon_tuong.png"), optimize=True)
        print("đã ghi", OUT)


if __name__ == "__main__":
    main()
