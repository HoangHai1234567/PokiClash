# -*- coding: utf-8 -*-
"""(Lộc Phong / huou_go, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") trên file .atomik (bản ghép sẽ vào game), tính tư thế bằng
mo_xe/atomik_dang.py (chép đúng Game/Atomik/AtomikPose.cs), theo mẫu tinh_sat_tt_kiem.py:
  - nối vòng: khung đầu so khung cuối từng clip; win còn so khung 0 idle (đỉnh hình lệch lớn nhất, đơn vị rig);
  - góc nhảy: góc riêng (khoá) và góc thế giới mọi xương giữa hai mẫu liền ở 60 khung/giây (> 40° là lỗi quay ngược một vòng);
  - bước dời: đỉnh hình đi xa nhất giữa hai mẫu 60 khung/giây (so với bước thường của idle);
  - khung bao: bề ngang lớn nhất / chiều cao game; điểm thấp nhất cả clip so với idle (lá đuôi không lún đất) và lúc `cham_dat`;
  - GIF tốc độ thật (30 khung/giây, nền xám nhạt, vạch đất) + tờ khung 12 khung (giờ + sự kiện dưới mỗi khung, như mẫu Tí Tách)
    → thang_thua/xem/<dạng>_win.gif, _lose.gif, _win.png, _lose.png.

    py -3 -I ArtGen/Spine/huou_go_tt_kiem.py <dạng: bom_la_1|bom_la_2> [file.atomik] [--chi-so]
    (mặc định file thang_thua/ra/<dạng>.atomik; --chi-so: chỉ in số đo, không vẽ)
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
BG = (204, 204, 204)
FONT = "C:/Windows/Fonts/arial.ttf"


def an_slot(J):
    """slot ẩn sẵn (dạng gộp tiến hoá n_*, lá rơi ẩn): bỏ khỏi khung bao."""
    return {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}


def mau(J, ci, t):
    return A.Pose(J).at(ci, t)


def dinh(P, bo=()):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in bo}


def lech(Pa, Pb, chung=False):
    """đỉnh lệch lớn nhất; chung=True: chỉ so hình hiện ở cả hai (bước dời: mồm đổi hình không tính)."""
    da, db = dinh(Pa), dinh(Pb)
    if set(da) != set(db) and not chung:
        return float("inf"), "hình khác nhau: " + str(sorted(set(da) ^ set(db))[:4])
    best, where = 0.0, ""
    for k in set(da) & set(db):
        d = float(np.hypot(*(da[k] - db[k]).T).max())
        if d > best:
            best, where = d, k
    return best, where


def goc_tg(P):
    return np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0]))


def bao_duc(J, P, an):
    """khung bao các đỉnh hình đang hiện (trừ slot ẩn sẵn)."""
    V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
    return V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()


_DIEM = {}


def diem_duc(J, img, ai, buoc=3):
    """điểm ảnh đục (alpha > 128) của hình ai, lấy thưa: (tam giác, toạ độ trọng tâm) để đổi sang thế giới theo đỉnh."""
    if ai in _DIEM:
        return _DIEM[ai]
    uv = A.uv_px(J, img, ai)
    tris = np.array(J["atts"][ai]["tris"]).reshape(-1, 3)
    x0, y0 = np.floor(uv.min(0)).astype(int)
    x1, y1 = np.ceil(uv.max(0)).astype(int)
    al = img[max(0, y0):y1, max(0, x0):x1, 3]
    ys, xs = np.nonzero(al[::buoc, ::buoc] > 128)
    pts = np.c_[xs * buoc + max(0, x0) + 0.5, ys * buoc + max(0, y0) + 0.5]
    out = []
    for ti, t in enumerate(tris):
        p0, p1, p2 = uv[t]
        M = np.array([[p1[0] - p0[0], p2[0] - p0[0]], [p1[1] - p0[1], p2[1] - p0[1]]])
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        lam = np.linalg.solve(M, (pts - p0).T).T
        ok = (lam[:, 0] >= -1e-6) & (lam[:, 1] >= -1e-6) & (lam.sum(1) <= 1 + 1e-6)
        for l_ in lam[ok]:
            out.append((ti, 1 - l_[0] - l_[1], l_[0], l_[1]))
        pts = pts[~ok]
    _DIEM[ai] = (tris, np.array([o[0] for o in out], int), np.array([o[1:] for o in out], float))
    return _DIEM[ai]


def bao_that(J, img, P, an):
    """khung bao điểm ẢNH ĐỤC thế giới của mọi hình đang hiện (trừ slot ẩn sẵn)."""
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05 or s in an:
            continue
        tris, ti, bc = diem_duc(J, img, a)
        if len(ti):
            res.append((V[tris[ti]] * bc[:, :, None]).sum(1))
    V = np.vstack(res)
    return V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()


def do(J, img, ten, fps=60):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [mau(J, ci, t) for t in ts]
    out = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    lrot = np.array([P.l[:, 2] for P in Ps])
    wrot = np.array([goc_tg(P) for P in Ps])
    dl = np.abs(np.diff(lrot, axis=0))
    dw = np.abs((np.diff(wrot, axis=0) + 180.0) % 360.0 - 180.0)
    names = [b["name"] for b in J["bones"]]
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    out["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    out["goc_tg"] = (float(dw.max()), names[j], ts[i])
    best = (0.0, "", 0.0)
    for k in range(len(Ps) - 1):
        d, w = lech(Ps[k], Ps[k + 1], chung=True)
        if d > best[0]:
            best = (d, w, ts[k])
    out["buoc"] = best
    out["dau_cuoi"] = lech(Ps[0], Ps[-1])
    out["dau_idle0"] = lech(Ps[0], mau(J, A.clip(J, "idle"), 0.0))
    an = an_slot(J)
    B = np.array([bao_that(J, img, P, an) for P in Ps])
    W = B[:, 2] - B[:, 0]
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    out["thap"] = (float(B[:, 1].min()), ts[int(np.argmin(B[:, 1]))])
    out["cham"] = [(t, float(B[int(round(t * fps)), 1])) for t, nm in out["ev"] if nm == "cham_dat"]
    return out


def ve_clip(J, img, ten, dang, cao_px=300):
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [mau(J, ci, t) for t in ts]
    bs = np.array([bao_duc(J, P, an) for P in Ps])
    h = J["game"]["height"]
    pad = 0.08 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    gy = box[3] * sc
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).line([(0, gy), (im.width, gy)], fill=(160, 160, 160), width=1)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    # clip lặp: khung cuối trùng khung đầu, bỏ để vòng GIF không khựng
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ khung: 12 khung đều trong vòng (khung có sự kiện thế vào khung đều gần nhất)
    sel = [int(round(x)) for x in np.linspace(0, n, 13)[:12]]
    for te, _ in ev:
        k = int(round(te * fps))
        q = int(np.argmin([abs(s - k) for s in sel]))
        sel[q] = k
    sel = sorted(set(sel))
    font = ImageFont.truetype(FONT, 14)
    cot = 6
    hang = (len(sel) + cot - 1) // cot
    w0, h0 = frames[0].size
    k_ = min(1.0, 215.0 / w0)
    tw, th = int(w0 * k_), int(h0 * k_)
    nh = 38
    sheet = Image.new("RGB", (tw * cot, (th + nh) * hang), BG)
    d = ImageDraw.Draw(sheet)
    for q, idx in enumerate(sel):
        x0, y0 = (q % cot) * tw, (q // cot) * (th + nh)
        sheet.paste(frames[idx].resize((tw, th), Image.LANCZOS), (x0, y0))
        t = idx / fps
        d.text((x0 + 4, y0 + th + 2), f"{ten} {t:.2f}s", fill=(30, 30, 30), font=font)
        evs = [nm for te, nm in ev if abs(te - t) < 0.5 / fps + 1e-6]
        if evs:
            d.text((x0 + 4, y0 + th + 19), ", ".join(evs), fill=(170, 20, 20), font=font)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def main(a):
    dang = a[0]
    rest = [x for x in a[1:] if not x.startswith("--")]
    path = rest[0] if rest else os.path.join(TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}")
    di = do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f} (60 khung/giây); ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × chiều cao; "
          f"thấp nhất y {di['thap'][0]:.1f}")
    for ten in ("win", "lose"):
        o = do(J, img, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" + (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}"
                                                                          if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s; idle {di['thap'][0]:.1f}); lúc cham_dat: "
              f"{[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if "--chi-so" not in a:
            gif, png, nf = ve_clip(J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


if __name__ == "__main__":
    main(sys.argv[1:])
