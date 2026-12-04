# -*- coding: utf-8 -*-
"""Xem trước nước mắt (chép đúng AolaTears.cs) trên clip lose: GIF <dạng>_lose.gif trong thang_thua/xem/ (đè bản không nước mắt),
dài hai vòng clip (đồng hồ nước mắt chạy liền từ 0 như lúc kết trận).
    py -3 -I khoc.py <nuoc_mat_diem.json> [dạng ...] [--fps 20] [--cao 240]
"""
import glob, json, math, os, sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
XEM = os.path.join(HERE, "..", "xem")
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Spine", "mo_xe"))
import atomik_dang as A  # noqa: E402

TEX = np.array(Image.open(os.path.join(HERE, "nuoc_mat.png")).convert("RGBA")).astype(np.float32) / 255.0
BG = (214, 214, 214)
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)

# hằng số như AolaTears.cs
PoolIn, PoolLen = 0.2, 0.6
First, Period, EyeLag = 0.75, 1.9, 0.95
Swell, Slide, Fall = 0.4, 0.55, 0.5
PoolW, DropW, SlideLen, Gravity = 0.95, 0.34, 0.9, 2.6
DropEyeMin, DropEyeMax = 0.065, 0.15
PoolUv = (2, 20, 60, 29)    # px trên ảnh 128 x 64: x, y (từ trên), rộng, cao
DropUv = (74, 5, 44, 57)
PoolAspect, PoolAnchor = 29 / 60, 0.85
DropAspect, DropAnchor = 57 / 44, 0.06


def smooth(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def rot(v, deg):
    r = math.radians(deg)
    return np.array([v[0] * math.cos(r) - v[1] * math.sin(r), v[0] * math.sin(r) + v[1] * math.cos(r)])


class Tears:
    def __init__(self, J, eyes):
        bi = A.bi(J)
        self.eyes = [dict(bone=bi[e["bone"]], x=e["x"], y=e["y"], w=e["w"], a=e["a"], cycle=-1, detach=None) for e in eyes if e["bone"] in bi]

    def quads(self, P, clock, height):
        out = []
        for i, e in enumerate(self.eyes):
            p0 = P.bone_pt(e["bone"], e["x"], e["y"])
            p1 = P.bone_pt(e["bone"], e["x"] + 10, e["y"])
            d = p1 - p0
            tilt = math.degrees(math.atan2(d[1], d[0])) - e["a"]
            w = e["w"] * min(2, max(0.5, np.hypot(*d) / 10))
            lid = p0
            k = min(1.0, max(0.0, (clock - PoolIn) / PoolLen))
            if k > 0:
                pw = PoolW * w * (0.55 + 0.45 * smooth(k))
                ph = pw * PoolAspect * (1 + 0.07 * math.sin(clock * 6.5 + i * 1.9))
                out.append((lid, pw, ph, PoolAnchor, tilt, PoolUv, smooth(k)))
            u = clock - First - i * EyeLag
            if u < 0:
                continue
            cyc = math.floor(u / Period)
            lt = u - cyc * Period
            if cyc != e["cycle"]:
                e["cycle"], e["detach"] = cyc, None
            wd = min(max(w, DropEyeMin * height), DropEyeMax * height)
            dw = DropW * wd
            below = rot((0, -0.06 * w), tilt)
            if lt < Swell:
                s = 0.3 + 0.5 * smooth(lt / Swell)
                out.append((lid + below, dw * s, dw * s * DropAspect, DropAnchor, tilt * 0.5, DropUv, min(1, lt / 0.12)))
            elif lt < Swell + Slide:
                sv = (lt - Swell) / Slide
                at = lid + below + np.array([0, -SlideLen * wd * sv * sv])
                e["detach"] = at
                s = 0.8 + 0.2 * sv
                out.append((at, dw * s, dw * s * DropAspect, DropAnchor, tilt * 0.5 * (1 - sv), DropUv, 1))
            elif lt < Swell + Slide + Fall:
                f = lt - Swell - Slide
                frm = e["detach"] if e["detach"] is not None else lid + below + np.array([0, -SlideLen * wd])
                v0 = 2 * SlideLen * wd / Slide
                at = frm + np.array([0, -(v0 * f + 0.5 * Gravity * height * f * f)])
                fade = 1 - smooth((f - (Fall - 0.22)) / 0.22)
                out.append((at, dw, dw * DropAspect, DropAnchor, 0, DropUv, fade))
        return out


def draw_quads(im, quads, box, sc):
    """im: PIL RGB; vẽ ô ảnh nước mắt (alpha thường)."""
    x0, y0, x1, y1 = box
    arr = np.array(im).astype(np.float32) / 255.0
    H, W = arr.shape[:2]
    for at, w, h, anchor, rr, uvr, a in quads:
        if a <= 0.004:
            continue
        top, bot = anchor * h, anchor * h - h
        cs = [at + rot((-w / 2, top), rr), at + rot((w / 2, top), rr), at + rot((-w / 2, bot), rr)]  # trên trái, trên phải, dưới trái
        dst = np.float32([[(c[0] - x0) * sc, (y1 - c[1]) * sc] for c in cs])
        ux, uy, uw, uh = uvr
        src = np.float32([[ux, uy], [ux + uw, uy], [ux, uy + uh]])
        M = cv2.getAffineTransform(src, dst)
        warped = cv2.warpAffine(TEX, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        al = warped[..., 3:4] * a
        arr[..., :3] = warped[..., :3] * al + arr[..., :3] * (1 - al)
    return Image.fromarray(np.clip(arr * 255 + 0.5, 0, 255).astype(np.uint8), "RGB")


def gif(form, eyes, fps=20, cao=240):
    p = glob.glob(os.path.join(PROJ, "Assets", "03 Art", "Heroes", "*", form, form + ".atomik"))[0]
    J, img, _ = A.load(p)
    ci = A.clip(J, "lose")
    c = J["anims"][ci]
    D = c["dur"]
    n = max(2, int(round(D * fps)))
    loops = 2
    clocks = [k * D / n for k in range(n * loops)]
    Ps = [A.Pose(J).at(ci, t % D) for t in clocks]
    bs = np.array([A.bounds(P) for P in Ps])
    h = (J.get("game") or {}).get("height") or float(bs[:, 3].max() - bs[:, 1].min())
    pad = 0.07 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), -0.05 * h) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao / h
    gy = box[3] * sc
    T = Tears(J, eyes)
    frames = []
    for clock, P in zip(clocks, Ps):
        im = A.render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        im = draw_quads(im, T.quads(P, clock, h), box, sc)
        d = ImageDraw.Draw(im)
        d.line([(0, gy), (im.width, gy)], fill=(168, 168, 168), width=2)
        d.text((8, 6), f"{form} lose {clock % D:.2f}s", fill=(70, 70, 70), font=FONT)
        frames.append(im)
    out = os.path.join(XEM, f"{form}_lose.gif")
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(round(1000 * D / n)), loop=0, optimize=False)
    return out, len(frames)


def main():
    a = sys.argv[1:]
    data = json.load(open(a.pop(0), encoding="utf-8"))
    fps, cao, only = 20, 240, []
    while a:
        x = a.pop(0)
        if x == "--fps":
            fps = int(a.pop(0))
        elif x == "--cao":
            cao = int(a.pop(0))
        else:
            only.append(x)
    for f in data["forms"]:
        if only and f["form"] not in only:
            continue
        out, nf = gif(f["form"], f["eyes"], fps, cao)
        print(f"{f['form']}: {nf} khung → {out}", flush=True)


if __name__ == "__main__":
    main()
