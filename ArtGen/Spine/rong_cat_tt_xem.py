# -*- coding: utf-8 -*-
"""(ho_khoan / Sa Long, 2026-12-04) GIF + tờ khung cho hai clip thắng / thua ("win", "lose") từ file .atomik ĐÃ GHÉP (thang_thua/ra/),
tư thế tính bằng mo_xe/atomik_dang.py (chép đúng AtomikPose.cs của game), bỏ các slot dạng sau của rig gộp tiến hoá (fade = 1):
  - GIF tốc độ thật 25 khung/giây (40 ms, đúng nhịp GIF), nền xám nhạt, khung bao chung cả clip → xem/<dạng>_<clip>.gif;
  - tờ khung 12 khung đều t = i·D/12 (như mẫu Tí Tách): giờ ghi DƯỚI khung, sự kiện ghi đỏ (kèm giờ thật) dưới khung gần nhất
    → xem/<dạng>_<clip>.png.

    py -3 -I ArtGen/Spine/rong_cat_tt_xem.py <dạng: rong_cat_non|rong_cat_1> [file.atomik] [clip ...]
    (mặc định file thang_thua/ra/<dạng>.atomik, clip win lose)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402

TT = os.path.join(HERE, "thang_thua")
XEM = os.path.join(TT, "xem")
BG_GIF = (214, 214, 214)
BG_TO = (204, 204, 204)
FONT = "C:/Windows/Fonts/arial.ttf"
FPS = 25


def cat_chung(ims, bg, le):
    """cắt mọi ảnh theo cùng một khung: hợp vùng khác nền của cả loạt, chừa lề le px."""
    x0 = y0 = 10 ** 9
    x1 = y1 = -1
    for im in ims:
        a = np.abs(np.asarray(im, np.int16) - np.array(bg, np.int16)).sum(2) > 12
        ys, xs = np.nonzero(a)
        if len(xs):
            x0, x1, y0, y1 = min(x0, xs.min()), max(x1, xs.max()), min(y0, ys.min()), max(y1, ys.max())
    W, H = ims[0].size
    b = (max(0, x0 - le), max(0, y0 - le), min(W, x1 + le + 1), min(H, y1 + le + 1))
    return [im.crop(b) for im in ims]


def ve(J, img, ten, dang, cao_gif=300, cao_to=230):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    an = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    only = [i for i in range(len(J["slots"])) if i not in an]
    n = int(round(D * FPS))
    ts = [i / FPS for i in range(n)]                     # lặp: bỏ khung cuối (trùng khung đầu)
    t12 = [i * D / 12 for i in range(12)]
    Ps = {t: A.Pose(J).at(ci, t) for t in ts + t12}
    bs = []
    for P in Ps.values():
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.04 * h
    box = (bs[:, 0].min() - pad, bs[:, 1].min() - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    # GIF (cắt theo vùng có hình của cả clip: khung bao đỉnh lưới còn phần lưới trong suốt)
    sc = cao_gif / h
    frames = [A.render(J, img, Ps[t], box, sc, bg=BG_GIF, ss=2, only=only).convert("RGB") for t in ts]
    frames = cat_chung(frames, BG_GIF, 10)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=1000 // FPS, loop=0, optimize=False, disposal=1)
    # tờ khung
    sc2 = cao_to / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    cells = [A.render(J, img, Ps[t], box, sc2, bg=BG_TO, ss=2, only=only).convert("RGB") for t in t12]
    cells = cat_chung(cells, BG_TO, 8)
    cw, chh = cells[0].size
    lab = 44
    font = ImageFont.truetype(FONT, 13)
    sheet = Image.new("RGB", (cw * 6, (chh + lab) * 2), BG_TO)
    d = ImageDraw.Draw(sheet)
    gan = {}                                             # sự kiện ghi dưới khung GẦN nhất (kèm giờ thật của sự kiện)
    for te, e in ev:
        q = min(range(12), key=lambda i: abs(t12[i] - te))
        gan.setdefault(q, []).append(f"{e} {te:.2f}s")
    for q, (t, im) in enumerate(zip(t12, cells)):
        x, y = (q % 6) * cw, (q // 6) * (chh + lab)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + chh + 4), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=font)
        if q in gan:
            d.text((x + 4, y + chh + 21), ", ".join(gan[q]), fill=(170, 0, 0), font=font)
    for q in range(1, 6):
        d.line([(q * cw, 0), (q * cw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames)


def main(a):
    dang = a[0]
    rest = a[1:]
    path = rest[0] if rest and rest[0].endswith(".atomik") else os.path.join(TT, "ra", dang + ".atomik")
    clips = [x for x in rest if not x.endswith(".atomik")] or ["win", "lose"]
    J, img, _ = A.load(path)
    for ten in clips:
        gif, png, nf = ve(J, img, ten, dang)
        print(f"{gif} ({nf} khung, {1000 // FPS} ms) | {png}")


if __name__ == "__main__":
    main(sys.argv[1:])
