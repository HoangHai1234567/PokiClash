# Mây mềm trên đảo vùng đất (người dùng 2026-11-28: "đổi luôn mây trên các đảo vùng đất", sau khi chê mây "quá nhiều và outline quá
# đậm"; ảnh mẫu ArtGen/UI/may_mem/ref_may_mem.png, hình mây Assets/03 Art/Islands/may_mem_1..4.png từ ArtGen/UI/may_mem/ve_may.py).
# Sửa tại chỗ (không dựng lại ảnh đảo):
#   zones.json, khối "land" từng đảo: "cloud" → may_mem_1; mây phủ vùng boss chưa mở (secs[].clouds) chọn lại ít đám to hơn: mỗi đám
#     mới nằm trong vết mây cũ (giữ khe lộ rương, ghi chú, không tràn sang vùng khác), chọn tham lam tới khi che kín lõi vết cũ.
#     Số thứ tư của mỗi đám (trước là lật 0/1) nay = lật + 2 x hình (0..3) + 8 x tông (0: trắng, 1: 0,955, 2: 0,91); 0/1 cũ vẫn đọc đúng.
#   island_anim.json, khoá land_<hệ>: vành mây (frame) dùng 4 hình mới, ít hàng hơn, đám to hơn, tông theo hàng (sát bản đồ trắng,
#     ngoài xám dần), khối phủ ngoài cùng màu hàng ngoài; mây trôi (drift) đổi hình, to thêm 25%.
# Ra tờ soi xem_may_mem_dao_<hệ>.png (trái: mây vùng cũ, phải: mới, cả vành mây mới) cạnh file này.
# Rồi trong Unity: menu "PokiClash/Nhập dữ liệu" (zones.json vào ZoneDb).
# Dựng lại mây vùng thì chạy tiếp may_vung_nhuong.py --ghi (mây vùng khoá không đè vùng trước nó, vành mây không đè cờ ải).
# Chạy: py -3 -I may_mem_dao.py [--ghi] [--zone thuy]
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art", "Islands")
ZONES = os.path.join(ROOT, "Assets", "02 Data", "Json", "zones.json")
ANIM = os.path.join(ART, "island_anim.json")
ARTS = [f"may_mem_{i}" for i in range(1, 5)]
TONES = [1.0, 0.955, 0.91]
TONE_W = [0.45, 0.35, 0.20]
ZONES_ALL = ["thuy", "hoa", "kim", "moc", "tho"]
# vành mây mới (IslandAnim.Frame đọc): cỡ mây (lần bề ngang ảnh), hàng trên / dưới, hàng trái / phải, số đám mỗi hàng (trên dưới, hai
# bên), khoảng hàng (lần bề ngang mây), tông từng hàng, màu khối phủ ngoài = tông hàng ngoài cùng x ruột mây (vân giấy ~0,99)
FRAME = {"s": 0.17, "rows": [3, 2], "n": [13, 9], "gap": 0.5, "t": [1.0, 0.955, 0.91]}


def load_arts():
    ims = []
    for n in ARTS:
        p = os.path.join(ART, n + ".png")
        if not os.path.exists(p):
            p = os.path.join(ROOT, "ArtGen", "UI", "may_mem", "ra", n + ".png")
        ims.append(Image.open(p).convert("RGBA"))
    return ims


def land_block_span(txt, zid):
    """(đầu, cuối) chuỗi object khối land của đảo zid trong zones.json (như build_land.py tìm)."""
    i = txt.index(f'"id": "{zid}"')
    j = txt.index('"world"', i)
    k2 = txt.index("]", j) + 1
    m = re.match(r'\s*,\s*"land":\s*', txt[k2:])
    if not m:
        return None
    s0 = k2 + m.end()
    depth, p = 0, s0
    while True:
        ch = txt[p]
        depth += ch == '{'
        depth -= ch == '}'
        p += 1
        if depth == 0:
            break
    return s0, p


def convert_sec(clouds, LW, LH, old_asp, aspects, rng, S=6.0):
    """Mây phủ một vùng: đám mới to (1–2,6 lần đám cũ), 92% elip nằm trong vết mây cũ, chọn tham lam che kín lõi (80%) vết cũ."""
    if not clouds:
        return [], 0.0
    pts = [(c[0] * LW, c[1] * LH, c[2] * LW) for c in clouds]
    pad = max(w for _, _, w in pts) * 1.4
    x0, x1 = min(p[0] for p in pts) - pad, max(p[0] for p in pts) + pad
    y0, y1 = min(p[1] for p in pts) - pad, max(p[1] for p in pts) + pad
    Wp, Hp = int((x1 - x0) / S) + 1, int((y1 - y0) / S) + 1
    yy, xx = np.mgrid[0:Hp, 0:Wp]
    X, Y = x0 + xx * S, y0 + yy * S

    def ell(cx, cy, rx, ry):
        ix0, ix1 = max(0, int((cx - rx - x0) / S) - 1), min(Wp, int((cx + rx - x0) / S) + 2)
        iy0, iy1 = max(0, int((cy - ry - y0) / S) - 1), min(Hp, int((cy + ry - y0) / S) + 2)
        m = np.zeros((Hp, Wp), bool)
        if ix0 < ix1 and iy0 < iy1:
            m[iy0:iy1, ix0:ix1] = ((X[iy0:iy1, ix0:ix1] - cx) / rx) ** 2 + ((Y[iy0:iy1, ix0:ix1] - cy) / ry) ** 2 < 1
        return m

    allowed = np.zeros((Hp, Wp), bool)
    need = np.zeros((Hp, Wp), bool)
    for x, y, w in pts:
        allowed |= ell(x, y, 0.5 * w * 0.95, 0.5 * w * old_asp * 0.95)
        need |= ell(x, y, 0.5 * w * 0.8, 0.5 * w * old_asp * 0.8)
    allowed = ndimage.binary_dilation(allowed, iterations=2)
    cands = []
    def fit(x, y, w, art, factors):
        """cỡ lớn nhất trong factors (lần w) mà 92% elip đám nằm trong vết cũ; None nếu không cỡ nào vừa"""
        asp = aspects[art]
        for f in factors:
            W = w * f
            e = ell(x, y, 0.46 * W, 0.46 * W * asp)
            n = e.sum()
            if n and (e & allowed).sum() >= 0.97 * n:
                return W
        return None

    for x, y, w in pts:
        art = int(rng.integers(len(aspects)))
        W = fit(x, y, w, art, (2.6, 2.2, 1.9, 1.6, 1.35, 1.1, 0.95, 0.8))
        if W is None:
            continue
        # cỡ lớn nhất vừa, kèm hai cỡ nhỏ hơn để vá lỗ giữa các đám to
        for k in (1.0, 0.72, 0.52):
            cands.append([x, y, W * k, art, ell(x, y, 0.42 * W * k, 0.42 * W * k * aspects[art])])
    total = need.sum()
    unc = need.copy()
    chosen = []
    while cands and unc.sum() > 0.003 * total:
        gains = [(c[4] & unc).sum() for c in cands]
        b = int(np.argmax(gains))
        if gains[b] < 0.0004 * total:
            break
        c = cands.pop(b)
        chosen.append(c)
        unc &= ~c[4]
    # vá nốt: đặt đám ở điểm hở sâu nhất (xa mép chỗ hở nhất), cỡ vừa vết cũ
    for _ in range(40):
        if unc.sum() <= 0.003 * total:
            break
        dm = ndimage.distance_transform_edt(unc)
        iy, ix = np.unravel_index(int(np.argmax(dm)), dm.shape)
        x, y = x0 + ix * S, y0 + iy * S
        w0 = float(np.median([p[2] for p in pts]))
        art = int(rng.integers(len(aspects)))
        W = fit(x, y, w0, art, (1.6, 1.3, 1.0, 0.8, 0.6, 0.45))
        if W is None:
            W = w0 * 0.45
        m = ell(x, y, 0.42 * W, 0.42 * W * aspects[art])
        if not (m & unc).any():
            break
        chosen.append([x, y, W, art, m])
        unc &= ~m
    left = unc.sum() / max(1, total)
    out = []
    for x, y, W, art, _ in chosen:
        ti = int(rng.choice(3, p=TONE_W))
        out.append([x, y, W, int(rng.random() < 0.5), art, ti])
    out.sort(key=lambda c: (c[5], c[1]))  # tông trắng (lớp sau) vẽ trước, xám (lớp trước) sau
    enc = [[round(x / LW, 4), round(y / LH, 4), round(W / LW, 4), f + 2 * a + 8 * t] for x, y, W, f, a, t in out]
    return enc, left


def decode(c):
    code = int(c[3])
    return code & 1, (code >> 1) & 3, min(2, code >> 3)


def frame_clouds(L, H, cfg):
    """Vị trí vành mây như IslandAnim.Frame (bản mây mềm), toạ độ ảnh (y xuống): [(x, y, w, art, tông, lật)]."""
    cw = cfg["s"] * L
    rows_tb, rows_side = cfg["rows"]
    n_tb, n_side = cfg["n"]
    gap = cfg["gap"]
    out = []
    idx = 0
    for row in range(rows_tb):
        for side in range(4):
            horiz = side < 2
            if row >= (rows_tb if horiz else rows_side):
                continue
            n = n_tb if horiz else n_side
            for k in range(n):
                hsh = lambda i: (math.sin(idx * 12.9898 + i * 78.233) * 43758.547) % 1.0
                jx, jy = hsh(1) - 0.5, hsh(2) - 0.5
                scale, flip = 0.85 + hsh(3) * 0.3, hsh(4) > 0.5
                span = (L if horiz else H) + 2 * cw
                step = span / (n - 1)
                along = -cw + k * step + jx * step * 0.5
                off = (0.04 + row * gap) * cw + jy * cw * 0.12
                if side == 0:
                    p = (along, -off)
                elif side == 1:
                    p = (along, H + off)
                elif side == 2:
                    p = (-off, along)
                else:
                    p = (L + off, along)
                w = cw * scale * (1 + row * 0.12)
                out.append((p[0], p[1], w, idx % 4, cfg["t"][min(row, len(cfg["t"]) - 1)], flip))
                idx += 1
    return out


def paste(dst, im, x, y, w, tone=1.0, flip=False, alpha=1.0):
    im = im.resize((max(2, int(w)), max(2, int(w * im.height / im.width))), Image.LANCZOS)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.asarray(im, np.float32).copy()
    a[..., :3] *= tone
    a[..., 3] *= alpha
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    X, Y = int(x - im.width / 2), int(y - im.height / 2)
    sx0, sy0 = max(0, -X), max(0, -Y)
    sx1, sy1 = min(im.width, dst.width - X), min(im.height, dst.height - Y)
    if sx0 < sx1 and sy0 < sy1:
        dst.alpha_composite(im.crop((sx0, sy0, sx1, sy1)), (X + sx0, Y + sy0))


def preview(zid, land, new_secs, arts, old_art):
    LW, LH = land["size"]
    k = 0.2
    padx, pady = int(0.08 * LW * k), int(0.3 * LW * k)
    mp = Image.open(os.path.join(ART, land["art"] + ".png")).convert("RGBA").resize((int(LW * k), int(LH * k)), Image.LANCZOS)

    def base():
        b = Image.new("RGBA", (mp.width + 2 * padx, mp.height + 2 * pady), (200, 200, 200, 255))
        b.alpha_composite(mp, (padx, pady))
        return b

    old = base()
    for s in land["secs"][1:]:
        for c in s["clouds"]:
            paste(old, old_art, padx + c[0] * LW * k, pady + c[1] * LH * k, c[2] * LW * k, flip=c[3] > 0.5)
    new = base()
    fc = int(255 * FRAME["t"][-1] * 0.99)
    fill = Image.new("RGBA", new.size, (fc, fc, fc, 255))
    # khối phủ ngoài: ngoài hàng mây ngoài cùng
    cw = FRAME["s"] * LW * k
    ins_tb = cw * (0.04 + (FRAME["rows"][0] - 1) * FRAME["gap"] + 0.05)
    ins_sd = cw * (0.04 + (FRAME["rows"][1] - 1) * FRAME["gap"] + 0.05)
    m = Image.new("L", new.size, 255)
    m.paste(0, (int(padx - ins_sd), int(pady - ins_tb), int(padx + mp.width + ins_sd), int(pady + mp.height + ins_tb)))
    new.paste(fill, (0, 0), m)
    for s in new_secs[1:]:
        for c in s:
            f, a, t = decode(c)
            paste(new, arts[a], padx + c[0] * LW * k, pady + c[1] * LH * k, c[2] * LW * k, TONES[t], f)
    for x, y, w, a, t, f in frame_clouds(LW * k, LH * k, FRAME):
        paste(new, arts[a], padx + x, pady + y, w, t, f)
    sheet = Image.new("RGB", (old.width * 2 + 20, old.height), (255, 255, 255))
    sheet.paste(old.convert("RGB"), (0, 0))
    sheet.paste(new.convert("RGB"), (old.width + 20, 0))
    sheet = sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS)
    sheet.save(os.path.join(HERE, f"xem_may_mem_dao_{zid}.png"))


def main():
    ghi = "--ghi" in sys.argv
    only = sys.argv[sys.argv.index("--zone") + 1] if "--zone" in sys.argv else None
    zones = [only] if only else ZONES_ALL
    arts = load_arts()
    aspects = [im.height / im.width for im in arts]
    txt = open(ZONES, encoding="utf-8").read()
    data = json.loads(txt)
    zlist = data if isinstance(data, list) else data.get("zones", list(data.values()))
    byid = {z.get("id"): z for z in zlist if isinstance(z, dict)}
    for zid in zones:
        land = byid[zid]["land"]
        LW, LH = land["size"]
        old_name = land.get("cloud") or f"land_{zid}_may_2"
        if old_name.startswith("may_mem"):
            print(zid, ": đã là mây mềm, bỏ qua")
            continue
        old_art = Image.open(os.path.join(ART, old_name + ".png")).convert("RGBA")
        old_asp = old_art.height / old_art.width
        rng = np.random.default_rng(101 + ZONES_ALL.index(zid))
        new_secs, before, after, worst = [], 0, 0, 0.0
        for s in land["secs"]:
            enc, left = convert_sec(s["clouds"], LW, LH, old_asp, aspects, rng)
            new_secs.append(enc)
            before += len(s["clouds"])
            after += len(enc)
            worst = max(worst, left)
        print(f"{zid}: mây vùng {before} → {after} đám; chỗ hở lớn nhất {worst * 100:.2f}% lõi vết cũ;",
              [len(c) for c in new_secs])
        preview(zid, land, new_secs, arts, old_art)
        if ghi:
            land["cloud"] = ARTS[0]
            for s, enc in zip(land["secs"], new_secs):
                s["clouds"] = enc
            span = land_block_span(txt, zid)
            block = json.dumps(land, ensure_ascii=False, separators=(", ", ": "))
            txt = txt[:span[0]] + block + txt[span[1]:]
    if ghi:
        json.loads(txt)
        open(ZONES, "w", encoding="utf-8", newline="").write(txt)
        raw = open(ANIM, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        anim = json.loads(raw.decode("utf-8"))
        fc = int(round(255 * FRAME["t"][-1] * 0.99))
        for zid in zones:
            e = anim.get("land_" + zid)
            if not e:
                continue
            fr = e.get("frame") or {}
            fr.update({"a": ARTS, "s": FRAME["s"], "fill": "#%02x%02x%02x" % (fc, fc, fc), "rows": FRAME["rows"], "n": FRAME["n"],
                       "gap": FRAME["gap"], "t": FRAME["t"]})
            e["frame"] = fr
            for i, it in enumerate(e.get("items", [])):
                if it.get("k") == "drift" and not str(it.get("a", "")).startswith("may_mem"):
                    it["a"] = ARTS[i % 4]
                    it["s"] = round(it["s"] * 1.25, 4)
        open(ANIM, "w", encoding="utf-8", newline=nl).write(json.dumps(anim, ensure_ascii=False, indent=1))
        print("đã ghi zones.json (khối land) và island_anim.json (vành mây, mây trôi)")


if __name__ == "__main__":
    main()
