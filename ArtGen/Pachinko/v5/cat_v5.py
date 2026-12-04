# Cắt các tờ máy bi bản 5 (build_v5.py; ảnh Codex nền magenta ở tai_ve/hai_trinh/v5) và đo số cho Unity.
#   o_thuong_v5.png  -> Assets/03 Art/Kit/OThuong/ot_khung, ot_vien_so, ot_vong, ot_khung_quy (RewardTileMenu.LayoutV3)
#   tranh_mon_v5.png -> Assets/03 Art/Cards/tranh_mon_bi|xp|da_tiem_nang|da_tien_hoa|da_tinh|the (RewardTile.ItemArt)
#   nam_v5.png       -> Assets/03 Art/Pachinko/pk_bumper, pk_bumper_sang (đè bản phao cũ; git giữ bản cũ), pk_qua_ruong_bac, pk_qua_bi,
#                       pk_vong_nam_v5 (phần đầy vòng tiến độ vẽ bằng mã đúng rãnh đo được)
#   bang_so_v5.png   -> Assets/03 Art/Pachinko/pk_bang_so_v2 (đè; MachineScoreBoard đọc số đo trong v5/refs/v5_do.json chép vào mã)
#   cot_bang_v5.png  -> Assets/03 Art/Pachinko/pk_cot_bang (cột gỗ đỡ bảng số, rộng 64; MachineV2Menu đặt hai cột sau thân máy)
#   ban_v5.png       -> tai_ve/hai_trinh/v5/ban_dieu_khien_v5.png (nền trong suốt, cắt sát) cho v2/cat_v2.py ghép vào thân máy
# Số đo ghi v5/refs/v5_do.json và in ra. Chạy: py -3 -I ArtGen/Pachinko/v5/cat_v5.py [tên tờ ...]
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PK, "..", ".."))
IN = os.path.join(PK, "tai_ve", "hai_trinh", "v5")
ART = os.path.join(ROOT, "Assets", "03 Art")
KIT = os.path.join(ART, "Kit", "OThuong")
CARDS = os.path.join(ART, "Cards")
PACH = os.path.join(ART, "Pachinko")
DO = os.path.join(HERE, "refs", "v5_do.json")
M = np.array([255.0, 0.0, 255.0])


def key(a, flood=True):
    """bỏ nền magenta: độ đục theo s = min(R, B) - G (magenta 255, mực / kem / xanh than < 20); flood: chỉ vùng magenta nối ra mép ảnh
    (giữ màu hồng bên trong vật, vd viên bi); tách màu magenta khỏi điểm ảnh viền nửa trong"""
    rgb = a[..., :3].astype(float)
    s = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]
    alpha = np.clip((150 - s) / 90, 0, 1)
    if flood:
        mag = (s > 60).astype(np.uint8)
        n, lab = cv2.connectedComponents(mag, connectivity=8)
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        bg = np.isin(lab, list(edge))
        alpha = np.where(bg, alpha, 1.0)
    al = alpha[..., None]
    out = np.where(al > 0.02, (rgb - (1 - al) * M) / np.maximum(al, 0.02), 0)
    res = np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
    return res


def bbox(a, thr=40):
    ys, xs = np.where(a[..., 3] > thr)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def crop(a, pad=4):
    x0, y0, x1, y1 = bbox(a)
    return a[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]


def cells(a, cols, rows):
    H, W = a.shape[:2]
    return [a[r * H // rows:(r + 1) * H // rows, c * W // cols:(c + 1) * W // cols] for r in range(rows) for c in range(cols)]


def save(a, folder, name, size=None, square=False):
    os.makedirs(folder, exist_ok=True)
    im = Image.fromarray(a, "RGBA")
    if size:
        if square:
            im = im.resize((size, size), Image.LANCZOS)
        else:
            k = size / max(im.size)
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    im.save(os.path.join(folder, name + ".png"))
    print(name, im.size)
    return im


def load(name):
    return np.array(Image.open(os.path.join(IN, name)).convert("RGBA"))


def do_tiles(do):
    a = key(load("o_thuong_v5.png"), flood=False)  # lòng khung là magenta kín: bỏ hết magenta
    c = cells(a, 2, 2)
    fr = save(crop(c[0], 2), KIT, "ot_khung", 256, square=True)
    save(crop(c[3], 2), KIT, "ot_khung_quy", 256, square=True)
    save(crop(c[1], 2), KIT, "ot_vien_so", 256)
    save(crop(c[2], 2), KIT, "ot_vong", 128, square=True)
    # bề dày viền khung (tỉ lệ cạnh ảnh) đo theo hàng giữa
    f = np.array(fr)[..., 3]
    row = f[f.shape[0] // 2] > 128
    xs = np.where(row)[0]
    gap = np.where(np.diff(xs) > 1)[0]
    rim = (xs[gap[0]] + 1) / f.shape[1] if len(gap) else None
    v = np.array(Image.open(os.path.join(KIT, "ot_vong.png")))[..., 3]
    vr = v[v.shape[0] // 2] > 128
    vx = np.where(vr)[0]
    vg = np.where(np.diff(vx) > 1)[0]
    do["o_thuong"] = {"rim": round(float(rim), 4) if rim else None,
                      "ring_inner": round(float((vx[vg[0] + 1] - vx[vg[0]]) / v.shape[1]), 4) if len(vg) else None}
    print("ô thưởng", do["o_thuong"])


def do_items(do):
    a = load("tranh_mon_v5.png")
    names = ["mon_bi", "mon_xp", "mon_da_tiem_nang", "mon_da_tien_hoa", "mon_da_tinh", "mon_the"]
    for c, n in zip(cells(a, 3, 2), names):
        k = key(c)
        x0, y0, x1, y1 = bbox(k, 200)
        # cắt sát trong mép thẻ giấy: tranh chữ nhật đục (viền mực của thẻ phần lớn bỏ, RewardTile còn cắt thêm ArtCrop)
        sub = c[y0 + 7:y1 - 7, x0 + 7:x1 - 7].copy()
        sub[..., 3] = 255
        save(sub, CARDS, "tranh_" + n, 300)  # ô thưởng hiện ~136 px, không mipmap: giữ thu nhỏ trong khoảng 2 lần


def ring_sprite(size, r_in, r_out, color=(255, 196, 64)):
    """phần đầy vòng tiến độ (Filled Radial360): vành màu (mặc định vàng cam) vân sáp, mép mực mảnh, đầu vào rãnh nấm"""
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    c = (size - 1) / 2
    d = np.hypot(xx - c, yy - c)
    rng = np.random.default_rng(7)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (size, size)), (0, 0), 1.2)
    ang = np.arctan2(yy - c, xx - c)
    hatch = np.sin((xx + yy) * 0.9) * 0.5 + 0.5
    base = np.array(color, float)
    light = np.clip(1 + grain * 0.07 + (hatch - 0.5) * 0.08, 0.8, 1.15)
    rgb = base[None, None, :] * light[..., None]
    # dải sáng giữa vành (kem) cho có khối mềm như đèn
    mid = (r_in + r_out) / 2
    band = np.clip(1 - np.abs(d - mid) / ((r_out - r_in) * 0.22), 0, 1)
    rgb = rgb * (1 - band[..., None] * 0.45) + np.array([255, 240, 190])[None, None, :] * band[..., None] * 0.45
    ink = np.array([74, 40, 24], float)
    edge = np.clip(1.6 - np.minimum(np.abs(d - r_in), np.abs(d - r_out)), 0, 1)
    rgb = rgb * (1 - edge[..., None] * 0.85) + ink[None, None, :] * edge[..., None] * 0.85
    alpha = np.clip(np.minimum(d - r_in + 1, r_out + 1 - d), 0, 1)
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    return out


def do_bumper(do):
    a = load("nam_v5.png")
    c = cells(a, 2, 2)
    out = {}
    for cell, n in ((c[0], "pk_bumper"), (c[1], "pk_bumper_sang")):
        k = key(cell)
        x0, y0, x1, y1 = bbox(k, 128)
        D = max(x1 - x0, y1 - y0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        # nấm cũ: đường kính chiếm 0,934 ảnh 256 (MachineBoard: ảnh chừa 2 đơn vị quanh viền)
        S = D / 0.934
        canvas = np.zeros((int(math.ceil(S)), int(math.ceil(S)), 4), np.uint8)
        ox, oy = int(round(S / 2 - cx)), int(round(S / 2 - cy))
        h, w = k.shape[:2]
        sx0, sy0 = max(0, -ox), max(0, -oy)
        dx0, dy0 = max(0, ox), max(0, oy)
        ww, hh = min(w - sx0, canvas.shape[1] - dx0), min(h - sy0, canvas.shape[0] - dy0)
        canvas[dy0:dy0 + hh, dx0:dx0 + ww] = k[sy0:sy0 + hh, sx0:sx0 + ww]
        im = save(canvas, PACH, n, 256, square=True)
        if n == "pk_bumper":
            # rãnh tối: đo bán kính trong / ngoài theo tia từ tâm (điểm tối liền nhất)
            b = np.array(im).astype(int)
            C = 127.5
            dark = (b[..., :3].max(2) < 70) & (b[..., 3] > 200)
            rin, rout = [], []
            for t in np.linspace(0, 2 * math.pi, 72, endpoint=False):
                rs = np.arange(20, 128)
                xs = np.clip((C + np.cos(t) * rs).astype(int), 0, 255)
                ys = np.clip((C + np.sin(t) * rs).astype(int), 0, 255)
                dk = dark[ys, xs]
                # đoạn tối dài nhất
                best, cur, start, bs = 0, 0, 0, 0
                for i, v in enumerate(dk):
                    if v:
                        if cur == 0:
                            start = i
                        cur += 1
                        if cur > best:
                            best, bs = cur, start
                    else:
                        cur = 0
                if best > 6:
                    rin.append(rs[bs])
                    rout.append(rs[bs + best - 1])
            ri, ro = float(np.median(rin)), float(np.median(rout))
            out["channel"] = [round(ri / 256, 4), round(ro / 256, 4)]
            # phần đầy vòng: vẽ ở 256, lấn 1 px vào hai mép rãnh (mép mực của rãnh vẫn lộ)
            save(ring_sprite(256, ri + 1.5, ro - 1.5, (118, 214, 64)), PACH, "pk_vong_nam_v5")  # xanh lá: khác hẳn vành vàng, đọc rõ phần đã đầy
    for cell, n in ((c[2], "pk_qua_ruong_bac"), (c[3], "pk_qua_bi")):
        save(crop(key(cell), 3), PACH, n, 128)  # hiện ~60 px trong nấm, không mipmap: thu nhỏ quá 2 lần thì song tuyến vỡ răng cưa
    do["nam"] = out
    print("nấm", out)


def bulbs(a, rmin, rmax):
    """bóng kem (tròn sáng, có viền mực) trên ảnh RGBA: tâm và bán kính"""
    rgb = a[..., :3].astype(int)
    cream = (rgb[..., 0] > 225) & (rgb[..., 1] > 205) & (rgb[..., 2] > 150) & (a[..., 3] > 200)
    cream = cv2.morphologyEx(cream.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(cream, 8)
    res = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        r = math.sqrt(area / math.pi)
        if rmin <= r <= rmax and 0.6 < w / max(h, 1) < 1.6 and area > 0.55 * w * h:
            res.append((float(cen[i][0]), float(cen[i][1]), r))
    return res


def do_board(do):
    k = crop(key(load("bang_so_v5.png")), 2)
    im = save(k, PACH, "pk_bang_so_v2", 1024)
    b = np.array(im)
    W, H = im.size
    # màn tối: mảng xanh than liền lớn nhất
    rgb = b[..., :3].astype(int)
    navy = ((rgb[..., 2] > rgb[..., 0] + 25) & (rgb[..., 0] < 110) & (rgb[..., 1] < 130) & (b[..., 3] > 200)).astype(np.uint8)
    navy = cv2.morphologyEx(navy, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(navy, 8)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h, _ = st[i]
    uv = [round(x / W, 4), round(y / H, 4), round((x + w) / W, 4), round((y + h) / H, 4)]
    found = bulbs(b, 6, 22)
    rs = sorted(r for _, _, r in found)
    med = rs[len(rs) // 2] if rs else 0
    found = [f for f in found if 0.7 * med <= f[2] <= 1.35 * med]
    # thứ tự như bản cũ: bắt đầu bên trái giữa, đi theo chiều kim đồng hồ quanh tâm bảng
    cx, cy = W / 2, H / 2
    found.sort(key=lambda p: (math.atan2(p[1] - cy, p[0] - cx) - math.atan2(0, -1)) % (2 * math.pi))
    bl = [[round(px / W, 4), round(py / H, 4), round(r / H, 4)] for px, py, r in found]
    do["bang_so"] = {"size": [W, H], "screen_uv": uv, "bulbs": bl}
    print("bảng số", W, H, "màn", uv, "bóng", len(bl))


def do_console(do):
    k = crop(key(load("ban_v5.png")), 0)
    out = os.path.join(IN, "ban_dieu_khien_v5.png")
    Image.fromarray(k, "RGBA").save(out)
    H, W = k.shape[:2]
    rgb = k[..., :3].astype(int)
    al = k[..., 3] > 200

    def comp(mask, pick):
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(mask, 8)
        items = [(st[i], cen[i]) for i in range(1, n) if st[i][4] > 2000]
        return pick(items)

    # lòng xanh than (B trội cả R lẫn G; ván xanh ngọc G ~ B nên không lẫn); lòng ổ nâu (R > G > B, tối hơn gỗ, đồng)
    navy = (rgb[..., 2] > rgb[..., 0] + 50) & (rgb[..., 2] > rgb[..., 1] + 30) & al
    brown = (rgb[..., 0] > 85) & (rgb[..., 0] < 200) & (rgb[..., 1] < 100) & (rgb[..., 2] < 25) & (rgb[..., 0] > rgb[..., 1] + 35) & al
    top = H * 0.5  # tấm cược, khay, ổ nằm trên mặt bàn (nửa trên ảnh)
    up = np.arange(H)[:, None] < top
    nv = comp(navy & up, lambda it: sorted(it, key=lambda s: s[1][0]))
    bet, tray = nv[0][0], nv[-1][0]
    # nét mực nâu đỏ cũng lọt màu này: mở 9x9 bỏ nét mảnh, rồi nở lại 4 px cho đúng mép lòng
    brown = cv2.dilate(cv2.morphologyEx((brown & up).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), np.ones((5, 5), np.uint8)) > 0
    sock = comp(brown, lambda it: max([s for s in it if 0.4 * W < s[1][0] < 0.6 * W], key=lambda s: s[0][4]))[0]
    # mặt bàn (gỗ mật ong) và mặt trước (ván xanh ngọc): dải hàng theo tỉ lệ điểm cùng màu ở cột giữa tấm cược
    teal = (rgb[..., 1] > rgb[..., 0] + 30) & (rgb[..., 2] > rgb[..., 0] + 15) & al
    col = slice(int(W * 0.25), int(W * 0.35))
    trow = teal[:, col].mean(1) > 0.5
    face = np.where(trow)[0]
    # ---- đổi ra px khối máy (gốc trên trái, y xuống) như v2/cat_v2.py paste_console: bề ngang bàn = bề ngang thân máy 1020 px khối từ
    # x 30; mép trên ở BAN_TOP 1283,75; cao co cho vừa chỗ còn lại dưới thân máy (ảnh thân 1360 x 2040, bàn từ y 1565)
    kx = 1020 / W
    ky = min(1360 * H / W, 2040 - 1565) / H * (1020 / 1360)

    def blk(r):
        x, y, w, h = r[:4]
        return [round(30 + x * kx, 1), round(1283.75 + y * ky, 1), round(30 + (x + w) * kx, 1), round(1283.75 + (y + h) * ky, 1)]

    def outer(r):
        """vành đồng ngoài của lòng r: từ mép lòng đi ra tới gỗ mật ong (sau nét mực), lấy khoảng vành phải và dưới"""
        x, y, w, h = [int(v) for v in r[:4]]
        cy, cx = y + h // 2, x + w // 2

        def wood(px):
            return px[0] > 225 and px[1] > 185 and 70 < px[2] < 175

        dx = next((i for i in range(4, 80) if wood(rgb[cy, x + w + i])), 30)
        dy = next((i for i in range(4, 60) if wood(rgb[y + h + i, cx])), 14)
        return [x - dx, y - dy, w + 2 * dx, h + 2 * dy]

    bo = outer(bet)
    # tấm cược cắt từ bàn (thường) và bản men đỏ (mức cược cao nhất): mặt nạ elip vành ngoài, lòng xanh than đổi sang đỏ
    x0, y0, bw2, bh2 = bo
    sub = k[y0:y0 + bh2, x0:x0 + bw2].copy()
    yy, xx = np.mgrid[0:bh2, 0:bw2].astype(float)
    e = ((xx - (bw2 - 1) / 2) / (bw2 / 2)) ** 2 + ((yy - (bh2 - 1) / 2) / (bh2 / 2)) ** 2
    sub[..., 3] = (np.clip((1 - e) * min(bw2, bh2) / 2.5, 0, 1) * 255).astype(np.uint8)
    os.makedirs(PACH, exist_ok=True)
    Image.fromarray(sub, "RGBA").save(os.path.join(PACH, "pk_v5_cuoc.png"))
    red = sub.copy()
    c3 = red[..., :3].astype(float)
    nv2 = (c3[..., 2] > c3[..., 0] + 30) & (c3[..., 2] > c3[..., 1] + 20)
    rr = np.dstack([c3[..., 2] * 1.6 + 25, c3[..., 1] * 0.7, c3[..., 0] * 0.8 + 6])
    c3[nv2] = rr[nv2]
    red[..., :3] = np.clip(c3, 0, 255).astype(np.uint8)
    Image.fromarray(red, "RGBA").save(os.path.join(PACH, "pk_v5_cuoc_max.png"))
    # bóng elip mềm dưới rương lơ lửng trên khay (vẽ bằng mã: luật không bóng chỉ cho ảnh gen)
    sw, sh = 256, 96
    yy, xx = np.mgrid[0:sh, 0:sw].astype(float)
    e = ((xx - (sw - 1) / 2) / (sw / 2)) ** 2 + ((yy - (sh - 1) / 2) / (sh / 2)) ** 2
    sa = np.clip(1 - e, 0, 1) ** 0.8
    shadow = np.dstack([np.full_like(sa, 8), np.full_like(sa, 14), np.full_like(sa, 40), sa * 255]).astype(np.uint8)
    Image.fromarray(shadow, "RGBA").save(os.path.join(PACH, "pk_v5_bong.png"))
    print("pk_v5_cuoc", sub.shape[1::-1], "pk_v5_bong", (sw, sh))
    do["ban_block"] = {"bet_outer": blk(bo), "bet_inner": blk(bet), "tray_inner": blk(tray), "socket_recess": blk(sock),
                       "front_face_y": [round(1283.75 + face.min() * ky, 1), round(1283.75 + face.max() * ky, 1)] if len(face) else None}
    print("px khối", do["ban_block"])
    do["ban"] = {"size": [W, H],
                 "bet_inner": [int(v) for v in bet[:4]], "tray_inner": [int(v) for v in tray[:4]], "socket_recess": [int(v) for v in sock[:4]],
                 "front_face_y": [int(face.min()), int(face.max())] if len(face) else None}
    print("bàn điều khiển", do["ban"])


def do_pole(do):
    """cột đỡ bảng số: bỏ nền, cắt sát hai bên (đầu trên, dưới cắt thẳng), lưu rộng 64 (hiện ~30 px, không mipmap)"""
    a = crop(key(load("cot_bang_v5.png")), 0)
    h, w = a.shape[:2]
    # hai đầu: bỏ vài hàng mép (nét mực ngang của đầu cắt) cho đầu cột thẳng, khuất sau bảng / vòm
    a = a[6:h - 6]
    h = a.shape[0]
    im = save(a, PACH, "pk_cot_bang", round(64 * h / w))
    do["cot_bang"] = {"size": list(im.size)}
    print("cột", im.size)


def main():
    want = set(sys.argv[1:])
    do = json.load(open(DO, encoding="utf-8")) if os.path.exists(DO) else {}
    steps = [("o_thuong", do_tiles), ("tranh_mon", do_items), ("nam", do_bumper), ("bang_so", do_board), ("ban", do_console), ("cot", do_pole)]
    for n, f in steps:
        if want and n not in want:
            continue
        src = {"o_thuong": "o_thuong_v5.png", "tranh_mon": "tranh_mon_v5.png", "nam": "nam_v5.png", "bang_so": "bang_so_v5.png",
               "ban": "ban_v5.png", "cot": "cot_bang_v5.png"}[n]
        if not os.path.exists(os.path.join(IN, src)):
            print("chưa có", src)
            continue
        f(do)
    with open(DO, "w", encoding="utf-8") as fh:
        json.dump(do, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
