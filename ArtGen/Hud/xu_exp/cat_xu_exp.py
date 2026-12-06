# -*- coding: utf-8 -*-
"""Đồng xu tung lượt (Đấu Trường) và thanh EXP sảnh, nét v2 (người dùng 2026-12-06: "gen lại coin mới cho đẹp", "thanh kinh nghiệm gen
lại 1 thanh mới to hơn, đẹp hơn, rõ ràng hơn"). Gen Magnific GPT 2.6 3:2 1k nền trong, ảnh mẫu tờ icon v4 (sanh_v4/tai_ve/to_icon_a.png)
và sao cấp (sanh_v4/tai_ve/sao_cap.png); ảnh tải về ở tai_ve/ (xu_a, xu_b: hai mặt; thanh_a, thanh_b: khung, ruột xanh, ruột vàng).

Cắt:
- đồng xu: hai hình tròn trái (mặt Bạn, xanh) / phải (mặt Đối thủ, đỏ) -> xu_ban.png, xu_doi.png (vuông 384, hình chạm mép; đồng xu
  hiện 280 đơn vị);
- thanh: ba viên thuốc trên / giữa / dưới -> exp_khung.png, exp_day.png, exp_day_vang.png, dựng lại thành sprite 9-slice ngang
  [đầu trái][dải giữa 8 px lấy ở chính giữa][đầu phải], cao 128; số đo (viền 9-slice, lòng rãnh) -> exp_geo.json.

    py -3 -I ArtGen/Hud/xu_exp/cat_xu_exp.py [--xu a|b] [--thanh a|b] [--game] [--xem]
      mặc định ghi vào ArtGen/Hud/xu_exp/cut/ (nháp); --game ghi đồng xu vào Assets/03 Art/Arena/xu/, thanh vào Assets/03 Art/Hud/
      (menu "PokiClash/Prefab/Đảo Đấu Trường/Trận: đồng xu nét v2" và "PokiClash/Prefab/Sảnh và đảo/Sảnh: thanh EXP nét v2" gắn vào prefab)
      --xem: ảnh ghép thử (đồng xu có chữ, thanh EXP có sao cấp và chữ, cạnh bản cũ) -> cut/xem_*.png
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TAI = os.path.join(HERE, "tai_ve")
DRAFT = os.path.join(HERE, "cut")
GAME = os.path.join(PROJ, "Assets", "03 Art", "Hud")
GAME_XU = os.path.join(PROJ, "Assets", "03 Art", "Arena", "xu")
COIN = 384
FONT = os.path.join(PROJ, "Assets", "03 Art", "Fonts", "Baloo2-ExtraBold.ttf")
STAR = os.path.join(PROJ, "Assets", "03 Art", "Icons", "v4_sao_cap.png")
INK = (0x3a, 0x2a, 0x1e, 255)
BAR_H = 128          # cao sprite thanh (px)
MID = 8              # bề ngang dải giữa


def opt(args, k, d):
    return args[args.index(k) + 1] if k in args else d


def bbox(a, thr=8):
    ys, xs = np.where(a[..., 3] > thr)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def clean_alpha(a):
    """bỏ viền mờ lẻ ngoài hình (alpha rất thấp) cho mép sạch khi thu nhỏ"""
    a = a.copy()
    a[a[..., 3] < 10, 3] = 0
    return a


# ---------- đồng xu ----------

def cut_coins(src):
    a = clean_alpha(np.asarray(Image.open(src).convert("RGBA")))
    h, w = a.shape[:2]
    out = []
    for half in (a[:, : w // 2], a[:, w // 2:]):
        x0, y0, x1, y1 = bbox(half)
        c = half[y0:y1, x0:x1]
        s = max(c.shape[0], c.shape[1])
        sq = np.zeros((s, s, 4), np.uint8)
        sq[(s - c.shape[0]) // 2:(s - c.shape[0]) // 2 + c.shape[0], (s - c.shape[1]) // 2:(s - c.shape[1]) // 2 + c.shape[1]] = c
        out.append(Image.fromarray(sq, "RGBA").resize((COIN, COIN), Image.LANCZOS))
    return out


# ---------- thanh ----------

def pieces(a):
    """ba dải hàng có hình (trên xuống)"""
    rows = (a[..., 3] > 8).any(axis=1)
    bands, y = [], 0
    while y < len(rows):
        if rows[y]:
            y0 = y
            while y < len(rows) and rows[y]:
                y += 1
            if y - y0 > 20:
                bands.append((y0, y))
        y += 1
    return bands


def rebuild(c):
    """viên thuốc (mảng RGBA đã cắt sát) -> [đầu trái][dải giữa MID px][đầu phải], cao BAR_H"""
    h, w = c.shape[:2]
    k = BAR_H / h
    img = Image.fromarray(c, "RGBA").resize((max(1, round(w * k)), BAR_H), Image.LANCZOS)
    c = np.asarray(img)
    h, w = c.shape[:2]
    cap = h // 2 + 6
    mid = c[:, w // 2 - MID // 2: w // 2 + MID // 2]
    out = np.concatenate([c[:, :cap], mid, c[:, w - cap:]], axis=1)
    return Image.fromarray(out, "RGBA"), cap


def track_box(frame):
    """lòng rãnh tím sẫm của khung (px trong sprite đã dựng lại): lề trái / phải / trên / dưới tới mép rãnh trong nét mực"""
    a = np.asarray(frame).astype(int)
    h, w = a.shape[:2]
    dark = (a[..., 3] > 200) & (a[..., :3].sum(axis=2) < 200) & (a[..., 2] > a[..., 0] + 8)   # tím sẫm, không phải mực nâu
    ys, xs = np.where(dark)
    col = dark[:, w // 2]
    yy = np.where(col)[0]
    row = dark[h // 2]
    xx = np.where(row)[0]
    return dict(left=int(xx.min()), right=int(w - 1 - xx.max()), top=int(yy.min()), bottom=int(h - 1 - yy.max()))


def cut_bar(src):
    a = clean_alpha(np.asarray(Image.open(src).convert("RGBA")))
    bands = pieces(a)
    assert len(bands) == 3, f"cần 3 viên thuốc, thấy {len(bands)}"
    res = []
    for y0, y1 in bands:
        strip = a[y0:y1]
        cols = np.where((strip[..., 3] > 8).any(axis=0))[0]
        res.append(rebuild(np.ascontiguousarray(strip[:, cols.min():cols.max() + 1])))
    return res


# ---------- xem thử ----------

def font(sz):
    return ImageFont.truetype(FONT, sz)


def ink_text(d, xy, text, sz, fill=(255, 255, 255, 255), stroke=None, anchor="mm"):
    d.text(xy, text, font=font(sz), fill=fill, anchor=anchor, stroke_width=stroke or max(2, sz // 9), stroke_fill=INK)


def nine_h(spr, cap, w, h):
    """9-slice ngang: spr cao BAR_H, đầu cap px -> đích w x h"""
    k = h / spr.height
    c = round(cap * k)
    L = spr.crop((0, 0, cap, spr.height)).resize((c, h), Image.LANCZOS)
    R = spr.crop((spr.width - cap, 0, spr.width, spr.height)).resize((c, h), Image.LANCZOS)
    M = spr.crop((cap, 0, spr.width - cap, spr.height)).resize((max(1, w - 2 * c), h), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(L, (0, 0))
    out.alpha_composite(M, (c, 0))
    out.alpha_composite(R, (w - c, 0))
    return out


def old_bar(w, h, p, z):
    """thanh cũ: viên thuốc tím than #2b2340, lòng lùi 6, ruột #7ed13c (Sketch.Pill, mực ~3 px)"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(0x2b, 0x23, 0x40, 255), outline=INK, width=round(3 * z))
    i = round(6 * z)
    fw = max(h - 2 * i, round((w - 2 * i) * p))
    d.rounded_rectangle((i, i, i + fw, h - 1 - i), radius=(h - 2 * i) // 2, fill=(0x7e, 0xd1, 0x3c, 255))
    return im


def preview_bar(frame, fill, gold, cap, geo, z=2):
    star = Image.open(STAR).convert("RGBA")
    rows = []
    cases = [("cũ", None, 0.42, "523 / 1250"), ("cũ", None, 1.0, "Max level"),
             ("mới", fill, 0.42, "523 / 1250"), ("mới", gold, 1.0, "Max level")]
    for kind, f, p, label in cases:
        if kind == "cũ":
            W, H, sz = 580, 46, 28
        else:
            W, H, sz = 600, 68, 34
        w, h = W * z, H * z
        S = 104 * z if kind == "cũ" else 116 * z
        canvas = Image.new("RGBA", (w + S, max(h, S) + 20), (0x2c, 0x3e, 0x7a, 255))   # nền trời sảnh tối
        oy = (canvas.height - h) // 2
        ox = S // 2
        if kind == "cũ":
            canvas.alpha_composite(old_bar(w, h, p, z), (ox, oy))
        else:
            fr = nine_h(frame, cap, w, h)
            canvas.alpha_composite(fr, (ox, oy))
            k = h / BAR_H
            l, r, t, b = (round(geo[s] * k) for s in ("left", "right", "top", "bottom"))
            lw, lh = w - l - r, h - t - b
            fw = max(lh, round(lw * p))
            canvas.alpha_composite(nine_h(f, cap, fw, lh), (ox + l, oy + t))
        d = ImageDraw.Draw(canvas)
        tx = ox + (S // 2 + 8 * z + (w - 12 * z)) // 2
        ink_text(d, (tx, oy + h // 2), label, sz * z)
        st = star.resize((S, S), Image.LANCZOS)
        canvas.alpha_composite(st, (ox - S // 2 + 4 * z, (canvas.height - S) // 2))
        ink_text(d, (ox + 4 * z, canvas.height // 2 - 5 * z), "200" if p >= 1 else "37", 34 * z)
        rows.append(canvas)
    W = max(r.width for r in rows)
    sheet = Image.new("RGBA", (W, sum(r.height for r in rows) + 12 * len(rows)), (255, 255, 255, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 12
    return sheet


def preview_coin(ban, doi):
    z = 1.6
    S = int(280 * z)
    sheet = Image.new("RGBA", (S * 3 + 80, S + 60), (0x22, 0x1c, 0x24, 255))
    d = ImageDraw.Draw(sheet)
    # cũ: đĩa xanh + vòng vàng phẳng, chữ trắng
    x0, y0 = 20, 30
    d.ellipse((x0, y0, x0 + S, y0 + S), fill=(0xd9, 0x48, 0x3a, 255))
    d.ellipse((x0, y0, x0 + S, y0 + S), outline=(0xf2, 0xc2, 0x30, 255), width=int(18 * z))
    ink_text(d, (x0 + S // 2, y0 + S // 2), "RIVAL", int(46 * z), stroke=0)
    for i, (img, txt) in enumerate(((ban, "YOU"), (doi, "RIVAL"))):
        x = 40 + S * (i + 1)
        sheet.alpha_composite(img.resize((S, S), Image.LANCZOS), (x, y0))
        ink_text(d, (x + S // 2, y0 + S // 2), txt, int(54 * z))
    return sheet


def main(args):
    xu = opt(args, "--xu", "a")
    th = opt(args, "--thanh", "b")
    out = GAME if "--game" in args else DRAFT
    out_xu = GAME_XU if "--game" in args else DRAFT
    os.makedirs(out, exist_ok=True)
    os.makedirs(out_xu, exist_ok=True)
    ban, doi = cut_coins(os.path.join(TAI, f"xu_{xu}.png"))
    ban.save(os.path.join(out_xu, "xu_ban.png"))
    doi.save(os.path.join(out_xu, "xu_doi.png"))
    (frame, cap), (fill, _), (gold, _) = cut_bar(os.path.join(TAI, f"thanh_{th}.png"))
    frame.save(os.path.join(out, "exp_khung.png"))
    fill.save(os.path.join(out, "exp_day.png"))
    gold.save(os.path.join(out, "exp_day_vang.png"))
    geo = track_box(frame)
    geo.update(cap=cap, height=BAR_H, fill_cap=cut_bar(os.path.join(TAI, f"thanh_{th}.png"))[1][1])
    with open(os.path.join(HERE, "exp_geo.json"), "w", encoding="utf-8") as f:
        json.dump(geo, f, indent=1)
    print(f"ghi {out}: xu_ban/xu_doi (xu_{xu}), exp_khung/exp_day/exp_day_vang (thanh_{th}); khung {frame.size}, viền {cap}, lòng {geo}")
    if "--xem" in args:
        os.makedirs(DRAFT, exist_ok=True)
        preview_coin(ban, doi).convert("RGB").save(os.path.join(DRAFT, f"xem_xu_{xu}.png"))
        preview_bar(frame, fill, gold, cap, geo).convert("RGB").save(os.path.join(DRAFT, f"xem_thanh_{th}.png"))
        print("xem:", os.path.join(DRAFT, f"xem_xu_{xu}.png"), os.path.join(DRAFT, f"xem_thanh_{th}.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
