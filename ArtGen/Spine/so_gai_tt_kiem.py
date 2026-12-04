# -*- coding: utf-8 -*-
"""(Sò Ngoạm / ha_ba, rig so_gai, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") trên file .atomik ĐÃ GHÉP (bản sẽ vào game),
tính tư thế bằng mo_xe/atomik_dang.py (chép đúng Game/Atomik/AtomikPose.cs), theo cách của tinh_sat_tt_kiem.py / mat_lua_tt_kiem.py:
  - nối vòng: khung đầu so khung cuối từng clip; win còn so khung 0 idle (đỉnh hình lệch lớn nhất, đơn vị rig);
  - góc nhảy: góc riêng (khoá) và góc thế giới của mọi xương giữa hai mẫu liền ở 60 khung/giây (> 40° là quay ngược một vòng);
  - bước dời: đỉnh hình đi xa nhất giữa hai mẫu 60 khung/giây;
  - khung bao theo điểm ĐỤC (không theo góc khung ảnh): bề ngang lớn nhất / chiều cao game; điểm thấp nhất lúc `cham_dat` (~0 = mặt
    đất) và thấp nhất cả clip;
  - GIF tốc độ thật (30 khung/giây, nền xám nhạt, vạch đất) + tờ 12 khung (giờ + sự kiện dưới mỗi khung, như mẫu Tí Tách)
    → thang_thua/xem/<dạng>_win.gif, _lose.gif, _win.png, _lose.png (--ra <thư mục>: ghi chỗ khác, để soi nháp);
  - --can: ảnh cận (×1,6) chỗ lưỡi qua mép vành / nằm đất ở vài khung cực trị → <ra>/<dạng>_<clip>_can.png.

    py -3 -I ArtGen/Spine/so_gai_tt_kiem.py <dạng: ha_ba_1|ha_ba_2> [file.atomik] [--chi-so] [--can] [--ra <thư mục>]
    (mặc định file thang_thua/ra/<dạng>.atomik)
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
BG = (204, 204, 204)
FONT = "C:/Windows/Fonts/arial.ttf"


def an_slot(J):
    """slot dạng sau của rig gộp tiến hoá (n_*): ẩn, bỏ khỏi mọi phép đo."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


def mau(J, ci, t):
    return A.Pose(J).at(ci, t)


def dinh(P, bo=()):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in bo}


def lech(Pa, Pb, chung=False, bo=()):
    da, db = dinh(Pa, bo), dinh(Pb, bo)
    if set(da) != set(db) and not chung:
        return float("inf"), "hình khác nhau: " + str(sorted(set(da) ^ set(db))[:4])
    best, where = 0.0, ""
    for k in set(da) & set(db):
        d = float(np.hypot(*(da[k] - db[k]).T).max())
        if d > best:
            best, where = d, k
    return best, where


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
    ti_, bc_ = [], []
    for ti, t in enumerate(tris):
        a, b, c = uv[t]
        M = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        if abs(np.linalg.det(M)) < 1e-9 or not len(pts):
            continue
        lam = np.linalg.solve(M, (pts - a).T).T
        ok = (lam[:, 0] >= -1e-6) & (lam[:, 1] >= -1e-6) & (lam.sum(1) <= 1 + 1e-6)
        for l in lam[ok]:
            ti_.append(ti)
            bc_.append((1 - l[0] - l[1], l[0], l[1]))
        pts = pts[~ok]
    _DIEM[ai] = (tris, np.array(ti_, int), np.array(bc_, float).reshape(-1, 3))
    return _DIEM[ai]


def duc_tg(J, img, P, bo=()):
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05 or s in bo:
            continue
        tris, ti, bc = diem_duc(J, img, a)
        if len(ti) == 0:
            continue
        T = V[tris[ti]]
        res.append((T * bc[:, :, None]).sum(1))
    return np.vstack(res)


def goc_tg(P):
    return np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0]))


def do(J, img, ten, fps=60):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [mau(J, ci, t) for t in ts]
    an = an_slot(J)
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
        d, w = lech(Ps[k], Ps[k + 1], chung=True, bo=an)
        if d > best[0]:
            best = (d, w, ts[k])
    out["buoc"] = best
    out["dau_cuoi"] = lech(Ps[0], Ps[-1], bo=an)
    out["dau_idle0"] = lech(Ps[0], mau(J, A.clip(J, "idle"), 0.0), bo=an)
    xs0, xs1, ys0 = [], [], []
    for P in Ps:
        V = duc_tg(J, img, P, an)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
    W = np.array(xs1) - np.array(xs0)
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    out["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    out["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in out["ev"] if nm == "cham_dat"]
    return out


def ve_clip(J, img, ten, dang, xem, cao_px=300):
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [mau(J, ci, t) for t in ts]
    bs = []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.06 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = int(round((box[3] - 0.0) * sc))
        d.line([(0, gy), (im.width, gy)], fill=(168, 168, 168), width=2)
        frames.append(im)
    os.makedirs(xem, exist_ok=True)
    gif = os.path.join(xem, f"{dang}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ khung: 12 khung đều (như mẫu Tí Tách), khung có sự kiện thay khung gần nhất; giờ + sự kiện ghi dưới mỗi khung
    sel = [int(round(x)) for x in np.linspace(0, n - 1, 12)]
    for te, _ in ev:
        k = int(round(te * fps))
        j = int(np.argmin([abs(s - k) for s in sel]))
        sel[j] = k
    sel = sorted(set(sel))
    cot = 6
    hang = (len(sel) + cot - 1) // cot
    w0, h0 = frames[0].size
    k = min(1.0, 215.0 / w0)
    tw, th = int(w0 * k), int(h0 * k)
    nh = 40
    font = ImageFont.truetype(FONT, 13)
    sheet = Image.new("RGB", (tw * cot, (th + nh) * hang), BG)
    d = ImageDraw.Draw(sheet)
    for q, idx in enumerate(sel):
        x, y = (q % cot) * tw, (q // cot) * (th + nh)
        sheet.paste(frames[idx].resize((tw, th), Image.LANCZOS), (x, y))
        t = idx / fps
        d.text((x + 4, y + th + 4), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=font)
        evs = [nm for te, nm in ev if abs(te * fps - idx) < 0.51]
        if evs:
            d.text((x + 4, y + th + 20), " ".join(evs), fill=(170, 20, 20), font=font)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    for r in range(1, hang):
        d.line([(0, r * (th + nh) - 1), (sheet.width, r * (th + nh) - 1)], fill=(150, 150, 150))
    png = os.path.join(xem, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def ve_can(J, img, ten, dang, xem, ts, sc=1.6):
    """ảnh cận nửa trước thân (đầu miệng, mép vành, lưỡi) ở các giây ts, runtime thật."""
    ci = A.clip(J, ten)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ims = []
    for t in ts:
        P = mau(J, ci, t)
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        box = (float(np.percentile(V[:, 0], 35)), -15.0, float(V[:, 0].max()) + 15, float(V[:, 1].max()) + 10)
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).text((6, 4), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=ImageFont.truetype(FONT, 16))
        ims.append(im)
    W = sum(i.width for i in ims) + 6 * (len(ims) - 1)
    H = max(i.height for i in ims)
    c = Image.new("RGB", (W, H), (150, 150, 150))
    x = 0
    for i in ims:
        c.paste(i, (x, 0))
        x += i.width + 6
    p = os.path.join(xem, f"{dang}_{ten}_can.png")
    c.save(p)
    return p


def main(a):
    dang = a[0]
    xem = os.path.join(TT, "xem")
    if "--ra" in a:
        xem = a[a.index("--ra") + 1]
    rest = [x for i, x in enumerate(a[1:], 1) if not x.startswith("--") and a[i - 1] != "--ra"]
    path = rest[0] if rest else os.path.join(TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f} (60 khung/giây); ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × chiều cao; "
          f"thấp nhất y {di['thap'][0]:.1f}")
    for ten in ("win", "lose"):
        o = do(J, img, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if "--chi-so" not in a:
            gif, png, nf = ve_clip(J, img, ten, dang, xem)
            print(f"    {gif} ({nf} khung) | {png}")
        if "--can" in a:
            D = o["dur"]
            ts = ([0.0, 0.30 * D, 0.41 * D, 0.47 * D, 0.62 * D] if ten == "lose" else
                  [t for t, _ in o["ev"]] + [0.5 * (o["ev"][-1][0] + D)])
            print(f"    cận: {ve_can(J, img, ten, dang, xem, ts)}")


if __name__ == "__main__":
    main(sys.argv[1:])
