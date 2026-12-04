# -*- coding: utf-8 -*-
"""(cua_xich / Thiết Cưa, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") trên file .atomik (bản ghép sẽ vào game), tư thế tính bằng
mo_xe/atomik_dang.py (chép đúng Game/Atomik/AtomikPose.cs). Cách đo theo tinh_sat_tt_kiem.py; tờ khung ghi giờ + sự kiện DƯỚI mỗi khung như
mẫu Tí Tách (thang_thua/xem/ti_tach_1_win.png).
  - nối vòng: khung đầu ↔ khung cuối; win còn so khung 0 idle (đỉnh lệch lớn nhất, đơn vị rig);
  - góc nhảy 60 khung/giây: góc khoá và góc thế giới mọi xương giữa hai mẫu liền (> 40° là quay ngược một vòng);
  - bước dời lớn nhất giữa hai mẫu 60 khung/giây; khung bao: ngang lớn nhất / chiều cao game; điểm thấp nhất lúc cham_dat và cả clip;
  - GIF tốc độ thật 30 khung/giây nền xám nhạt + vạch đất, tờ 12 khung → thang_thua/xem/<dạng>_<clip>.gif / .png.

    py -3 -I ArtGen/Spine/cua_xich_tt_kiem.py <dạng> [file.atomik] [--chi-so]      (mặc định thang_thua/ra/<dạng>.atomik)
    py -3 -I ArtGen/Spine/cua_xich_tt_kiem.py soi <file.atomik> <clip> <giây,...> <ra.png> [tỉ lệ] [x0,y0,x1,y1]   tờ soi riêng
    py -3 -I ArtGen/Spine/cua_xich_tt_kiem.py th <dạng 1 vừa dựng.atomik> <dạng 2 trong game.atomik> <thư mục ra>
        bản GỘP TIẾN HOÁ của dạng 1 (dạng 1 trong game là cua_xich_1_th.atomik: mang dạng 2 + clip evolve) dựng bằng ĐÚNG hàm th() của
        quai/doi_cua_xich.py (doi_quai_bun.th), chỉ đổi thư mục inbox sang một thư mục tạm → <ra>/cua_xich_1/rig/cua_xich_1_th.atomik;
        rồi ghép bằng thang_thua/ghep_clip.py như mọi dạng (xương / slot / hình trùng bản trong game).
"""
import math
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
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"


def an_slot(J):
    """slot ẩn sẵn (dạng gộp tiến hoá n_*, slot phụ fade 1): bỏ khỏi khung bao và khỏi hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}


def mau(J, ci, t):
    return A.Pose(J).at(ci, t)


def dinh(P, an=()):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in an}


def lech(Pa, Pb, chung=False, an=()):
    da, db = dinh(Pa, an), dinh(Pb, an)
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
        a, b, c = uv[t]
        M = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        if abs(np.linalg.det(M)) < 1e-9:
            continue
        lam = np.linalg.solve(M, (pts - a).T).T
        ok = (lam[:, 0] >= -1e-6) & (lam[:, 1] >= -1e-6) & (lam.sum(1) <= 1 + 1e-6)
        for l in lam[ok]:
            out.append((ti, 1 - l[0] - l[1], l[0], l[1]))
        pts = pts[~ok]
    _DIEM[ai] = (tris, np.array([o[0] for o in out], int), np.array([o[1:] for o in out], float))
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
    # góc thế giới: bỏ đĩa cưa (bone25 quay nhanh có chủ ý: tới ~2600 °/s = 43° mỗi mẫu 60 khung/giây)
    dw2 = dw.copy()
    if "bone25" in names:
        dw2[:, names.index("bone25")] = 0
        dw2[:, [k for k, nm in enumerate(names) if nm.startswith("n_")]] = 0
    i, j = np.unravel_index(int(np.argmax(dw2)), dw2.shape)
    out["goc_tg"] = (float(dw2.max()), names[j], ts[i])
    if "bone25" in names:
        k = names.index("bone25")
        out["dia"] = float(dw[:, k].max())
    best = (0.0, "", 0.0)
    for k in range(len(Ps) - 1):
        d, w = lech(Ps[k], Ps[k + 1], chung=True, an=an)
        if d > best[0]:
            best = (d, w, ts[k])
    out["buoc"] = best
    out["dau_cuoi"] = lech(Ps[0], Ps[-1], an=an)
    out["dau_idle0"] = lech(Ps[0], mau(J, A.clip(J, "idle"), 0.0), an=an)
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = duc_tg(J, img, P, an)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    W = np.array(xs1) - np.array(xs0)
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    out["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    out["cao"] = (float(max(ys1)), ts[int(np.argmax(ys1))])
    out["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in out["ev"] if nm == "cham_dat"]
    out["box"] = (min(xs0), min(ys0), max(xs1), max(ys1))
    return out


def khung_bao(J, Ps, an):
    bs = []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    return np.array(bs)


def ve_khung(J, img, P, box, sc, only, font, nhan=None, ev=None):
    im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
    d = ImageDraw.Draw(im)
    gy = box[3] * sc                                    # y = 0 (đất)
    d.line([(0, gy), (im.width, gy)], fill=(160, 160, 160), width=2)
    return im


def ve_clip(J, img, ten, dang, cao_px=300):
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [mau(J, ci, t) for t in ts]
    bs = khung_bao(J, Ps, an)
    h = J["game"]["height"]
    pad = 0.08 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    font = ImageFont.truetype(FONT, 15)
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    frames = []
    for t, P in zip(ts, Ps):
        im = ve_khung(J, img, P, box, sc, only, font)
        d = ImageDraw.Draw(im)
        txt = f"{ten} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 3.5 / fps:
                txt += f"  {nm}"
        d.text((8, 6), txt, fill=(90, 90, 90), font=font)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ khung: 12 khung đều trong [0, D), khung gần giờ sự kiện dời đúng vào sự kiện
    sel = [int(round(x)) for x in np.linspace(0, n, 13)[:-1]]
    da_dung = set()                      # mỗi khung chỉ nhận một sự kiện (hai sự kiện gần nhau thì khung bên cạnh nhận cái thứ hai)
    for te, _ in ev:
        k = int(round(te * fps))
        j = int(np.argmin([abs(s - k) + (1e9 if q in da_dung else 0) for q, s in enumerate(sel)]))
        sel[j] = k
        da_dung.add(j)
    sel = sorted(set(sel))
    sheet_frames = []
    for idx in sel:
        im = ve_khung(J, img, Ps[idx], box, sc, only, font)
        sheet_frames.append((idx, im))
    cot = 6
    hang = (len(sel) + cot - 1) // cot
    w0, h0 = sheet_frames[0][1].size
    k = 0.62
    tw, th = int(w0 * k), int(h0 * k)
    lab = 40
    sheet = Image.new("RGB", (tw * cot, (th + lab) * hang), BG)
    d = ImageDraw.Draw(sheet)
    fnt = ImageFont.truetype(FONT, 14)
    for q, (idx, im) in enumerate(sheet_frames):
        x, y = (q % cot) * tw, (q // cot) * (th + lab)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        t = idx / fps
        d.text((x + 4, y + th + 2), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=fnt)
        evs = [nm for te, nm in ev if abs(te * fps - idx) < 0.51]
        if evs:
            d.text((x + 4, y + th + 19), ", ".join(evs), fill=(170, 0, 0), font=fnt)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    for r in range(1, hang):
        d.line([(0, r * (th + lab)), (sheet.width, r * (th + lab))], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def soi(path, ten, ts, ra, sc=0.8, box=None):
    J, img, _ = A.load(path)
    ci = A.clip(J, ten)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [mau(J, ci, t) for t in ts]
    if box is None:
        bs = khung_bao(J, Ps, an)
        pad = 20
        box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    font = ImageFont.truetype(FONT, 14)
    ims = []
    for t, P in zip(ts, Ps):
        im = ve_khung(J, img, P, box, sc, only, font)
        ImageDraw.Draw(im).text((4, 4), f"{ten} {t:.2f}", fill=(0, 0, 0), font=font)
        ims.append(im)
    cot = min(6, len(ims))
    hang = (len(ims) + cot - 1) // cot
    out = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang), BG)
    for i, im in enumerate(ims):
        out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    out.save(ra)
    print(ra, out.size)


def th(dang1, dang2, ra):
    import shutil
    sys.path.insert(0, os.path.join(HERE, "quai"))
    import doi_cua_xich as X                                  # đặt bảng DANG / tên cho doi_quai_bun (không ghi gì lúc nạp)
    Q = X.Q
    (_, ma1, tep1, _), (_, ma2, tep2, _) = Q.DANG
    for ma, tep, src in ((ma1, tep1, dang1), (ma2, tep2, dang2)):
        d = os.path.join(ra, ma, "rig")
        os.makedirs(d, exist_ok=True)
        shutil.copyfile(src, os.path.join(d, tep))
    Q.INBOX = os.path.normpath(ra)
    Q.th()
    print(os.path.join(ra, ma1, "rig", f"{ma1}_th.atomik"))


def main(a):
    if a[:1] == ["th"]:
        th(a[1], a[2], a[3])
        return
    if a[:1] == ["soi"]:
        box = tuple(float(x) for x in a[6].split(",")) if len(a) > 6 else None
        soi(a[1], a[2], [float(x) for x in a[3].split(",")], a[4], float(a[5]) if len(a) > 5 else 0.8, box)
        return
    dang = a[0]
    rest = [x for x in a[1:] if not x.startswith("--")]
    path = rest[0] if rest else os.path.join(TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}")
    di = do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f} (60 khung/giây); ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × chiều cao; "
          f"thấp nhất y {di['thap'][0]:.1f}; cao nhất y {di['cao'][0]:.0f}")
    for ten in ("win", "lose"):
        o = do(J, img, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" + (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}"
                                                                          if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới (trừ đĩa) {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s); đĩa cưa {o.get('dia', 0):.1f}°/mẫu")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} = {o['cao'][0] / h:.2f} × chiều cao "
              f"(@ {o['cao'][1]:.2f}s); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if "--chi-so" not in a:
            gif, png, nf = ve_clip(J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


if __name__ == "__main__":
    main(sys.argv[1:])
