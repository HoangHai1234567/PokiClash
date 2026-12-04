# Ghép thử bản 5 ngoài Unity để soi trước khi dựng prefab (không thay được xem trong game): ô thưởng bản 3 theo đúng số của RewardTile /
# RewardTileMenu.LayoutV3, nấm có vòng tiến độ, phần dưới tủ có chữ cược nằm phẳng + rương lơ lửng, bảng số trên đỉnh vòm.
# Ra v5/xem_v5.jpg. Chạy: py -3 -I ArtGen/Pachinko/v5/xem_v5.py
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art")
P = lambda *a: os.path.join(ART, *a)
FONT = os.path.join(ART, "Fonts")


def font(n):
    for f in ("Baloo2-ExtraBold.ttf", "Baloo2-Bold.ttf"):
        p = os.path.join(FONT, f)
        if os.path.exists(p):
            return ImageFont.truetype(p, n)
    return ImageFont.truetype("arialbd.ttf", n)


def tint(im, hexc):
    c = np.array([int(hexc[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    a = np.array(im).astype(float)
    a[..., :3] *= c
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def text_outline(d, xy, s, f, fill=(255, 243, 196), ink=(43, 33, 24), w=3, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=w, stroke_fill=ink)


def tile(art, count, rarity, owner=None):
    """ô 150 x 150 (khung) như RewardTileMenu.LayoutV3, phóng x2 cho dễ soi"""
    K = 2
    S = 150 * K
    out = Image.new("RGBA", (S, S + 40 * K), (0, 0, 0, 0))
    cols = {"common": "#b9b1a3", "uncommon": "#6cbf4f", "rare": "#4a90d9", "epic": "#9a6ad6", "legend": "#f39a2d", None: "#d9a54a"}
    c = cols[rarity]
    inset = 13 * K
    paper = Image.new("RGBA", (S - 2 * inset, S - 2 * inset), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    pa = np.array(paper).astype(float)
    pa[..., :3] = pa[..., :3] * 0.22 + 255 * 0.78
    paper = Image.fromarray(pa.astype(np.uint8))
    aw, ah = 124 * K, 88 * K
    a = Image.open(art).convert("RGBA")
    asp = a.width / a.height
    w = aw * 1.1
    h = w / asp
    if h < ah * 1.1:
        h = ah * 1.1
        w = h * asp
    a = a.resize((round(w), round(h)), Image.LANCZOS)
    box = Image.new("RGBA", (aw, ah))
    box.alpha_composite(a, (round((aw - w) / 2), round((ah - h) / 2)))
    paper.alpha_composite(box, ((paper.width - aw) // 2, 0))
    plate = Image.open(P("Kit", "OThuong", "ot_vien_so.png")).convert("RGBA").resize((116 * K, 33 * K), Image.LANCZOS)
    paper.alpha_composite(plate, ((paper.width - plate.width) // 2, paper.height - 3 * K - plate.height))
    dd = ImageDraw.Draw(paper)
    text_outline(dd, (paper.width // 2, paper.height - 3 * K - plate.height // 2 - 2), count, font(27 * K), w=3 * K)
    out.alpha_composite(paper, (inset, inset))
    rimn = "ot_khung_quy" if rarity in ("epic", "legend") else "ot_khung"
    rim = tint(Image.open(P("Kit", "OThuong", rimn + ".png")).convert("RGBA").resize((S, S), Image.LANCZOS), c)
    out.alpha_composite(rim)
    if owner:
        r = Image.open(owner).convert("RGBA")
        D = 52 * K
        mr = int(20.5 * K)
        face = r.resize((2 * mr, 2 * mr), Image.LANCZOS)
        m = Image.new("L", face.size, 0)
        ImageDraw.Draw(m).ellipse([0, 0, face.width - 1, face.height - 1], fill=255)
        bg = Image.new("RGBA", face.size, (255, 230, 194, 255))
        bg.paste(face, (0, 0), face)
        cx, cy = 12 * K, 12 * K
        out.paste(bg, (cx - mr, cy - mr), m)
        ring = tint(Image.open(P("Kit", "OThuong", "ot_vong.png")).convert("RGBA").resize((D, D), Image.LANCZOS), "#f3dfb0")
        out.alpha_composite(ring, (cx - D // 2, cy - D // 2))
    return out


def tiles_row():
    cards = sorted(f for f in os.listdir(P("Cards")) if f.startswith("tranh_") and f.endswith(".png") and not f.startswith("tranh_mon_"))
    face = None
    for root, _, fs in os.walk(P("Heroes")):
        for f in fs:
            if f.endswith(".png") and "mat" in f:
                face = os.path.join(root, f)
                break
        if face:
            break
    items = [(P("Cards", "tranh_mon_bi.png"), "×3", None, None), (P("Cards", "tranh_ho_khoan_skill.png"), "×1", "common", face),
             (P("Cards", cards[5]), "×2", "rare", face), (P("Cards", cards[20]), "×1", "epic", face),
             (P("Cards", "tranh_mon_xp.png"), "×120", None, None), (P("Cards", "tranh_mon_da_tien_hoa.png"), "×5", "legend", None)]
    ims = [tile(*it) for it in items]
    W = sum(i.width for i in ims) + 20 * (len(ims) + 1)
    row = Image.new("RGBA", (W, ims[0].height + 40), (24, 30, 52, 255))
    x = 20
    for i in ims:
        row.alpha_composite(i, (x, 20))
        x += i.width + 20
    return row


def bumper(fill):
    b = Image.open(P("Pachinko", "pk_bumper.png")).convert("RGBA")
    ring = np.array(Image.open(P("Pachinko", "pk_vong_nam_v5.png")).convert("RGBA"))
    H, W = ring.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    ang = (np.degrees(np.arctan2(xx - W / 2, -(yy - H / 2))) + 360) % 360  # từ đỉnh, chiều kim đồng hồ
    ring[..., 3][ang > fill * 360] = 0
    b.alpha_composite(Image.fromarray(ring))
    ic = Image.open(P("Pachinko", "pk_qua_ruong_bac.png")).convert("RGBA")
    s = 0.38 * 256 / max(ic.size)
    ic = ic.resize((round(ic.width * s), round(ic.height * s)), Image.LANCZOS)
    b.alpha_composite(ic, ((256 - ic.width) // 2, (256 - ic.height) // 2 - 3))
    b2 = Image.open(P("Pachinko", "pk_bumper.png")).convert("RGBA")
    r2 = np.array(Image.open(P("Pachinko", "pk_vong_nam_v5.png")).convert("RGBA"))
    r2[..., 3][ang > 0.3 * 360] = 0
    b2.alpha_composite(Image.fromarray(r2))
    ic = Image.open(P("Pachinko", "pk_qua_bi.png")).convert("RGBA")
    s = 0.29 * 256 / max(ic.size)
    ic = ic.resize((round(ic.width * s), round(ic.height * s)), Image.LANCZOS)
    b2.alpha_composite(ic, ((256 - ic.width) // 2, (256 - ic.height) // 2 - 13))
    text_outline(ImageDraw.Draw(b2), (128, 128 + 33), "+5", font(44), w=4)
    row = Image.new("RGBA", (560, 280), (24, 40, 90, 255))
    row.alpha_composite(b, (12, 12))
    row.alpha_composite(b2, (292, 12))
    return row


# số của MachineV5Menu / MachineScene (bản 5 lượt 2): tấm cược phóng BetScale, dời phải BetShiftX, chữ co dọc BetFlatK;
# rương chờ nhỏ (tối đa 5, hàng trước + hàng sau), mờ MiniAlpha
BET_SCALE, BET_SHIFT, BET_FLAT, BET_FONT = 1.22, 14, 0.62, 96
MINI_ALPHA, MINI_BASE, MINI_BACK = 0.8, 6, 30


def mini_layout(n):
    """[(x, y tâm trên tâm khay (y lên), bề ngang, tỉ lệ)] theo thứ tự vẽ (hàng sau trước), như MachineScene.TrayMinis"""
    w = 66 if n <= 1 else 60 if n == 2 else 56 if n <= 4 else 54
    front = (n + 1) // 2 if n >= 4 else n
    back = n - front
    h = w * 0.84
    out = []
    for j in range(back):
        out.append(((j - (back - 1) / 2) * (w + 6), MINI_BASE + MINI_BACK + h * 0.88 / 2, w, 0.88))
    for j in range(front):
        out.append(((j - (front - 1) / 2) * (w + 4), MINI_BASE + h / 2, w, 1.0))
    return out


def console(bet="×3", kinds=("bac",)):
    """phần dưới thân máy (px khối = px ảnh / 1,3333): tấm cược to + chữ nằm phẳng, rương nhỏ lơ lửng + bóng"""
    import json
    do = json.load(open(os.path.join(HERE, "refs", "v5_do.json"), encoding="utf-8"))["ban_block"]
    th = Image.open(P("Pachinko", "pk_than_may_v2.png")).convert("RGBA")
    k = 1360 / 1020
    top = 1250
    crop = th.crop((0, round((top - 110) * k), 1360, 2040))
    im = Image.new("RGBA", crop.size, (120, 170, 200, 255))
    im.alpha_composite(crop)

    def B(x, y):
        return (x - 30) * k, (y - top) * k

    bo, bi = do["bet_outer"], do["bet_inner"]
    ccx, ccy = (bo[0] + bo[2]) / 2 + BET_SHIFT, (bo[1] + bo[3]) / 2
    pw_, ph_ = (bo[2] - bo[0]) * BET_SCALE * k, (bo[3] - bo[1]) * BET_SCALE * k
    plate = Image.open(P("Pachinko", "pk_v5_cuoc.png")).convert("RGBA").resize((round(pw_), round(ph_)), Image.LANCZOS)
    cx, cy = B(ccx, ccy)
    im.alpha_composite(plate, (round(cx - pw_ / 2), round(cy - ph_ / 2)))
    icx = ccx + ((bi[0] + bi[2]) / 2 - (bo[0] + bo[2]) / 2) * BET_SCALE
    icy = ccy + ((bi[1] + bi[3]) / 2 - (bo[1] + bo[3]) / 2) * BET_SCALE
    cx, cy = B(icx, icy)
    t = Image.new("RGBA", (400, 300), (0, 0, 0, 0))
    text_outline(ImageDraw.Draw(t), (200, 150), bet, font(round(BET_FONT * k)), w=6)
    t = t.resize((400, round(300 * BET_FLAT)), Image.LANCZOS)
    im.alpha_composite(t, (round(cx - 200), round(cy - t.height / 2)))

    ti = do["tray_inner"]
    cx, cy = B((ti[0] + ti[2]) / 2, (ti[1] + ti[3]) / 2)
    n = len(kinds)
    fx, fy = (0.65, 1.0) if n == 1 else (1.2, 1.0) if n == 2 else (1.5, 1.0) if n == 3 else (1.5, 1.35)
    sh = Image.open(P("Pachinko", "pk_v5_bong.png")).convert("RGBA")
    sw, shh = round((ti[2] - ti[0]) * 0.6 * k * fx * 0.94), round((ti[3] - ti[1]) * 0.62 * k * fy * 0.94)
    sh = sh.resize((sw, shh), Image.LANCZOS)
    sa = np.array(sh)
    sa[..., 3] = (sa[..., 3] * 0.8).astype(np.uint8)
    im.alpha_composite(Image.fromarray(sa), (round(cx - sw / 2), round(cy + 3 * k - shh / 2)))
    lay = mini_layout(n)
    order = list(kinds[(n + 1) // 2 if n >= 4 else n:]) + list(kinds[:(n + 1) // 2 if n >= 4 else n])
    for (x, y, w, sc), kd in zip(lay, order):
        ch = Image.open(P("Pachinko", "pk_ruong_%s.png" % kd)).convert("RGBA")
        ww = w * sc * k
        ch = ch.resize((round(ww), round(ww * ch.height / ch.width)), Image.LANCZOS)
        a = np.array(ch)
        a[..., 3] = (a[..., 3] * MINI_ALPHA).astype(np.uint8)
        im.alpha_composite(Image.fromarray(a), (round(cx + x * k - ch.width / 2), round(cy - (y + 3) * k - ch.height / 2)))
    nut = Image.open(P("Pachinko", "pk_push_thuong.png")).convert("RGBA")
    pw = round(215 * k)
    nut = nut.resize((pw, round(nut.height * pw / nut.width)), Image.LANCZOS)
    sx, sy = B(537.3, 1393.7)
    pad = 8 * pw / 640
    im.alpha_composite(nut, (round(sx - pw / 2), round(sy + pad - nut.height)))
    return im


# cột đỡ bảng (MachineV2Menu, người dùng 2026-12-04 "nối bản thông báo điểm với máy"): tâm cột dưới tâm trụ đầu bảng (PoleIn từ mép),
# rộng PoleW, từ giữa bảng xuống PoleBottom (khuất sau vành vòm), sau thân máy
POLE_W, POLE_IN, POLE_BOTTOM, BOARD_BOTTOM = 34, 19.6, 360, 168


def board():
    """đỉnh tủ: cột đỡ (sau thân máy) + thân máy + bảng số v5 (x 240..840, đáy 152 px khối)"""
    th = Image.open(P("Pachinko", "pk_than_may_v2.png")).convert("RGBA")
    k = 1360 / 1020
    bs = Image.open(P("Pachinko", "pk_bang_so_v2.png")).convert("RGBA")
    W = round(600 * k)
    H = round(W * bs.height / bs.width)
    bs = bs.resize((W, H), Image.LANCZOS)
    top = -40
    im = Image.new("RGBA", (1360, round((420 - top) * k)), (150, 200, 235, 255))
    pole = P("Pachinko", "pk_cot_bang.png")
    if os.path.exists(pole):
        po = Image.open(pole).convert("RGBA")
        bh = 600 * 267 / 1024
        y0 = BOARD_BOTTOM - bh / 2
        ph = POLE_BOTTOM - y0
        po = po.resize((round(POLE_W * k), round(ph * k)), Image.LANCZOS)
        for cx in (240 + POLE_IN, 840 - POLE_IN):
            pp = po if cx < 540 else po.transpose(Image.FLIP_LEFT_RIGHT)
            im.alpha_composite(pp, (round((cx - 30) * k - pp.width / 2), round((y0 - top) * k)))
    im.alpha_composite(th.crop((0, 0, 1360, round((420 - 110) * k))), (0, round((110 - top) * k)))
    im.alpha_composite(bs, (round((240 - 30) * k), round((BOARD_BOTTOM - top) * k) - H))
    return im


def main():
    if "--bang" in sys.argv:  # chỉ đỉnh tủ (bảng số + cột đỡ)
        b = board()
        p = os.path.join(HERE, "xem_v5_bang.jpg")
        b.convert("RGB").resize((1020, round(b.height * 0.75))).save(p, quality=90)
        print(p)
        return
    if "--ban" in sys.argv:  # chỉ phần dưới tủ: 1, 3, 5 rương
        cs = [console("×1", ("bac",)), console("×10", ("vang", "bac", "go")), console("×3", ("vang", "bac", "bac", "go", "go"))]
        out = Image.new("RGB", (1020, sum(round(c.height * 0.75) + 8 for c in cs)), (40, 40, 40))
        y = 0
        for c in cs:
            c = c.resize((1020, round(c.height * 0.75)))
            out.paste(c.convert("RGB"), (0, y))
            y += c.height + 8
        p = os.path.join(HERE, "xem_v5_ban.jpg")
        out.save(p, quality=88)
        print(p, out.size)
        return
    c, b = console(), board()
    rows = [tiles_row(), bumper(0.64), c.resize((1020, round(c.height * 1020 / 1360))), b.resize((1020, round(b.height * 1020 / 1360)))]
    W = max(r.width for r in rows)
    H = sum(r.height for r in rows) + 10 * len(rows)
    out = Image.new("RGB", (W, H), (40, 40, 40))
    y = 0
    for r in rows:
        out.paste(r.convert("RGB"), (0, y))
        y += r.height + 10
    p = os.path.join(HERE, "xem_v5.jpg")
    out.save(p, quality=88)
    print(p, out.size)


if __name__ == "__main__":
    main()
