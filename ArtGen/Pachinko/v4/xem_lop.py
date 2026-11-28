# Ghép thử nền cầu tàu 3 lớp theo giờ (như MachineDayBg + MachinePier lúc chạy, không có shader nước, không có vật động ngẫu nhiên):
# trời ngày / chiều / đêm pha theo độ hoàng hôn, độ đêm của DayCycle; mặt trời, trăng theo cung giờ; mây; biển, cầu tàu ngày / đêm; rồi
# máy, bảng số, đèn lồng như xem_man.py. Công thức giờ phải trùng App/Scenes/DayCycle.cs và Game/Machine/MachinePier.cs.
# Chạy: py -3 -I ArtGen/Pachinko/v4/xem_lop.py [giờ ...]   (mặc định 7 12 17.5 18.3 22) -> v4/xem_lop.jpg
import importlib.util
import json
import math
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("xm", os.path.join(HERE, "xem_man.py"))
xm = importlib.util.module_from_spec(spec)
sys.argv, argv = ["x"], sys.argv
spec.loader.exec_module(xm)
sys.argv = argv
ART = xm.ART
LOP = json.load(open(os.path.join(HERE, "refs", "lop_do.json"), encoding="utf-8"))
HZ = LOP["horizon"]


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def night(h):
    return 1 - smooth(4.65, 6.0, h) if h < 12 else smooth(18.5, 20, h)


def dusk(h):
    bell = lambda c, w: math.exp(-(h - c) ** 2 / (2 * w * w))
    return max(bell(5.92, 0.7), bell(18.17, 0.8))


PAD = 0.16


def theta(h, rise, sett):
    return (h - rise) / (sett - rise) * (math.pi + 2 * PAD) - PAD


def arc(th):
    return 0.5 - 0.36 * math.cos(th), HZ + 0.016 - 0.25 * math.sin(th)


def bg_at(h, W=2048, H=3072):
    n = night(h)
    d = dusk(h) * (1 - n)
    can = Image.new("RGBA", (W, H))

    def band(name, b, alpha=1.0, tint=(1, 1, 1)):
        im = Image.open(os.path.join(ART, name + ".png")).convert("RGBA")
        im = im.resize((W, round((b[1] - b[0]) * H)), Image.LANCZOS)
        if tint != (1, 1, 1) or alpha < 1:
            r, g, bb, a = im.split()
            r = r.point(lambda v: int(v * tint[0])); g = g.point(lambda v: int(v * tint[1])); bb = bb.point(lambda v: int(v * tint[2]))
            a = a.point(lambda v: int(v * alpha))
            im = Image.merge("RGBA", (r, g, bb, a))
        can.alpha_composite(im, (0, round(b[0] * H)))

    def spr(name, u, v, w, alpha=1.0, tint=(1, 1, 1)):
        im = Image.open(os.path.join(ART, name + ".png")).convert("RGBA")
        ww = round(w * W)
        im = im.resize((ww, round(ww * im.height / im.width)), Image.LANCZOS)
        r, g, b, a = im.split()
        r = r.point(lambda x: int(x * tint[0])); g = g.point(lambda x: int(x * tint[1])); b = b.point(lambda x: int(x * tint[2]))
        a = a.point(lambda x: int(x * alpha))
        im = Image.merge("RGBA", (r, g, b, a))
        can.alpha_composite(im, (round(u * W - im.width / 2), round(v * H - im.height / 2)))

    band("pk_nen_troi_sang", LOP["troi"])
    if d > 0.003: band("pk_nen_troi_chieu", LOP["troi"], d)
    if n > 0.003: band("pk_nen_troi_dem", LOP["troi"], n)
    th = theta(h, 6.0, 18.42)
    if -PAD < th < math.pi + PAD:
        s = math.sin(min(math.pi, max(0, th)))
        low = 1 - smooth(0.12, 0.42, s)
        u, v = arc(th)
        w = 0.07 + (0.095 - 0.07) * low
        if low < 0.99: spr("pk_mat_troi", u, v, w * 1.25, 1 - low)
        if low > 0.01: spr("pk_mat_troi_lan", u, v, w, low)
    hm = h + 24 if h < 12 else h
    mth = theta(hm, 18.85, 29.6)
    if -PAD < mth < math.pi + PAD and n > 0.02:
        u, v = arc(mth)
        spr("pk_mat_trang", u, v, 0.07, min(1, n * 1.6))
    cc = [1 + (1 - 1) * d, 1 + (0.86 - 1) * d, 1 + (0.8 - 1) * d]
    cc = [cc[0] + (0.42 - cc[0]) * n, cc[1] + (0.5 - cc[1]) * n, cc[2] + (0.75 - cc[2]) * n]
    for name, u, v, w in (("pk_may_1", 0.12, 0.1, 0.17), ("pk_may_2", 0.85, 0.21, 0.24), ("pk_may_3", 0.55, 0.15, 0.12), ("pk_may_4", 0.3, 0.06, 0.22), ("pk_may_5", 0.95, 0.25, 0.15)):
        spr(name, u, v, w, 0.95 - 0.15 * n, tuple(cc))
    dsea = (1, 0.9 + 0.1 * (1 - d), 0.82 + 0.18 * (1 - d))
    band("pk_nen_bien_ngay", LOP["bien"], 1, dsea)
    if n > 0.003: band("pk_nen_bien_dem", LOP["bien"], n)
    dpier = (1, 0.85 + 0.15 * (1 - d), 0.74 + 0.26 * (1 - d))
    band("pk_nen_cau_ngay", LOP["cau"], 1, dpier)
    if n > 0.003: band("pk_nen_cau_dem", LOP["cau"], n)
    return can, n, d


def main():
    hours = [float(x) for x in sys.argv[1:]] or [6.4, 9, 17, 18, 18.6, 22]
    out = os.path.join(HERE, "xem_lop.jpg")
    tmp = os.path.join(HERE, "_tmp_lop.jpg")
    panels = []
    for h in hours:
        bg, n, d = bg_at(h)
        scr = xm.compose(None, n + 0.8 * d > 0.4, tmp, bg_img=bg)
        panels.append((h, scr.convert("RGB").resize((540, 960), Image.LANCZOS)))
    os.remove(tmp) if os.path.exists(tmp) else None
    sheet = Image.new("RGB", (len(panels) * 560, 1000), (30, 30, 30))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(sheet)
    for i, (h, im) in enumerate(panels):
        sheet.paste(im, (i * 560, 40))
        dr.text((i * 560 + 10, 10), f"{int(h)}h{int(round((h % 1) * 60)):02d}", fill=(255, 240, 200))
    sheet.save(out, quality=88)
    print("ảnh ghép thử:", out)


if __name__ == "__main__":
    main()
