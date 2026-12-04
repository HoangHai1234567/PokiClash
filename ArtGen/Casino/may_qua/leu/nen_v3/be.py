# -*- coding: utf-8 -*-
# Bệ tròn dưới chân máy quả thành lớp riêng (người dùng 2026-12-04: "cái bệ chân của slotmachine làm cảm giác con slotmachine đứng lệch
# gây khó chịu"; bệ cũ vẽ liền trong nền: rộng 906 / 1080, tâm lệch phải ~95 px so với giữa hai chân máy, bị cắt mép trái ở màn 18:9).
# - Nền bản 3 (tai_ve/nen_khong_be_mg.png) không còn bệ; lớp này cắt bệ từ nền bản 2 (../nen_v2/nen_2k.jpg, chưa mờ): dò viền mực từng cột
#   (mép trên ngoài + đáy dải gỗ, ép gần hình trụ để không bắt nhầm vạch quầy); dải trái x < OCC bị cột dây đồng che thì lấy đối xứng
#   từ bên phải (cả viền lẫn điểm ảnh), phần còn lại giữ nét gốc (lật cả bệ thì vân chì giữa thảm thành chữ V).
# - Thu nhỏ còn W_RA px, làm mờ nhẹ như sàn (nền làm mờ 1,4 px phía dưới), ghi Assets/03 Art/Casino/Leu/sl_be.png + be.json (cỡ ảnh,
#   tâm thảm đỏ theo phần ảnh để menu đặt tâm thảm đúng giữa hai chân máy: Editor/CasinoSlotMenu BeX / BeY / BeW).
# Chạy: py -3 -I be.py [--xem]   (--xem: chỉ ghi be_xem.png cạnh script)
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
SRC = os.path.join(HERE, "..", "nen_v2", "nen_2k.jpg")
OUT = os.path.join(PROJECT, "Assets", "03 Art", "Casino", "Leu", "sl_be.png")
CX = 483                    # tâm bệ (giữa hai mép trái 3 / phải 963 ở hàng 1550)
YC, B, A = 1545, 145, 480   # elip mép trên ngoài: tâm y, bán trục dọc, ngang (mép trên 1400, mép trước vành 1690)
H = 75                      # bề cao dải gỗ (đáy 1765 - mép trước vành 1690)
OCC = 115                   # cột dây đồng che bệ ở x < OCC
# bờ trái bệ gốc không đối xứng hẳn: các vạch đo ở cột 120 (gốc) và 846 (đối xứng): mép trên ngoài, mép thảm sau, mép thảm trước,
# mép trước vành, đáy dải gỗ. Dải lật được uốn dọc theo cặp điểm này để các vạch nối liền ở chỗ ghép.
WARP_M = [1286, 1446, 1476, 1614, 1645, 1727, 1800]   # y ở cột đối xứng
WARP_O = [1300, 1460, 1490, 1603, 1642, 1732, 1805]   # y tương ứng ở bờ trái gốc
CARPET = (CX, 1547)         # tâm thảm đỏ
W_RA = 760                  # bề ngang ảnh ra (hiện ~580 px sân khấu, màn cao nhất phóng 1,22)
INK = 80                    # độ sáng dưới mức này là mực


def thick_runs(col, y0, y1, minlen=5):
    d = col[y0:y1] < INK
    out, i = [], 0
    while i < len(d):
        if d[i]:
            j = i
            while j < len(d) and d[j]:
                j += 1
            if j - i >= minlen:
                out.append((y0 + i, y0 + j - 1))
            i = j
        else:
            i += 1
    return out


def main():
    rgb = Image.open(SRC).convert("RGB")
    src = np.asarray(rgb).astype(np.uint8)
    L = np.asarray(rgb.convert("L")).astype(int)
    xl, xr = CX - A, CX + A
    xs = np.arange(xl, xr + 1)
    tops, bots = {}, {}
    for x in xs:
        if x < OCC:      # dải trái bị cột dây che: lấy theo cột đối xứng bên phải
            continue
        u = min(1.0, abs(x - CX) / A)
        e = np.sqrt(max(0.0, 1 - u * u))
        top_exp = YC - B * e
        bot_exp = YC + B * e + H
        rt = [r for r in thick_runs(L[:, x], 1360, 1620) if abs(r[0] - top_exp) < 16]
        rb = [r for r in thick_runs(L[:, x], 1520, 1776) if abs(r[1] - bot_exp) < 40]
        if rt:
            tops[x] = min(rt, key=lambda r: abs(r[0] - top_exp))[0]
        if rb:
            bots[x] = min(rb, key=lambda r: abs(r[1] - bot_exp))[1]
    fwd = lambda y: float(np.interp(y, WARP_M, WARP_O))
    for x in xs[xs < OCC]:
        m = 2 * CX - x
        if m in tops: tops[x] = fwd(tops[m])
        if m in bots: bots[x] = fwd(bots[m])

    def smooth(d, model):
        v = np.array([d.get(x, np.nan) for x in xs], dtype=float)
        ok = ~np.isnan(v)
        v = np.interp(xs, xs[ok], v[ok])
        pad = np.pad(v, 4, mode="edge")
        v = np.array([np.median(pad[i:i + 9]) for i in range(len(v))])
        mdl = np.array([model(x) for x in xs])
        return np.clip(v, mdl - 12, mdl + 12)   # không cho lệch xa hình trụ (bắt nhầm vạch quầy, vân chì)

    ee = lambda x: np.sqrt(max(0.0, 1 - min(1.0, abs(x - CX) / A) ** 2))
    top = smooth(tops, lambda x: YC - B * ee(x))
    bot = smooth(bots, lambda x: YC + B * ee(x) + H)
    print("dò được mép trên %d / đáy %d trên %d cột" % (len(tops), len(bots), len(xs)))
    y0, y1 = int(top.min()) - 3, int(bot.max()) + 4
    h, w = y1 - y0, len(xs) + 4
    x0 = xl - 2
    mask = np.zeros((h, w), np.float32)
    for i, x in enumerate(xs):
        a, b = int(round(top[i])) - 1 - y0, int(round(bot[i])) + 2 - y0
        mask[max(0, a):min(h, b), x - x0] = 1
    mask[:, :2] = mask[:, 2:3]
    mask[:, -2:] = mask[:, -3:-2]
    crop = src[y0:y1, x0:x0 + w].copy()
    # dải trái (x < OCC) lấy điểm ảnh đối xứng từ bên phải, hoà dần 10 px ở chỗ nối
    for x in range(x0, OCC + 10):
        m = 2 * CX - x
        if m - x0 >= w or x - x0 < 0:
            continue
        t = 1.0 if x < OCC else 1.0 - (x - OCC) / 10.0
        ym = np.interp(np.arange(y0, y1), WARP_O, WARP_M)          # uốn dọc dải lật
        col = src[np.clip(np.round(ym).astype(int), 0, src.shape[0] - 1), m]
        crop[:, x - x0] = (crop[:, x - x0] * (1 - t) + col * t).astype(np.uint8)
    alpha = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(np.uint8)
    im = Image.fromarray(np.dstack([crop, alpha]), "RGBA")
    k = W_RA / im.width
    small = im.resize((W_RA, round(im.height * k)), Image.LANCZOS)
    r = max(0.5, 1.4 * k)
    small = Image.merge("RGBA", [c.filter(ImageFilter.GaussianBlur(r)) for c in small.split()])
    cx_px = (CARPET[0] - x0) * k
    cy_px = (CARPET[1] - y0) * k
    info = {"size": [small.width, small.height], "carpet": [round(cx_px / small.width, 4), round(cy_px / small.height, 4)],
            "src_w": im.width, "scale": round(k, 4)}
    print(json.dumps(info))
    if "--xem" in sys.argv:
        bg = Image.new("RGBA", small.size, (120, 40, 110, 255))
        bg.alpha_composite(small)
        bg.save(os.path.join(HERE, "be_xem.png"))
        return
    small.save(OUT)
    json.dump(info, open(os.path.join(HERE, "be.json"), "w"), indent=1)
    print("đã ghi", OUT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
