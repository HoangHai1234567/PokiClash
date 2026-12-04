# -*- coding: utf-8 -*-
"""Gạc Đá (tuong_da / gac_da): clip thắng / thua ("win", "lose"), 2026-12-04 (đặc tả ArtGen/Spine/thang_thua/DAC_TA.md).
Clip viết trong tuong_da_clip.py (td_win, td_lose), rig dựng bằng tuong_da_rig.py như mọi clip khác. Script này chỉ để xem nhanh và kiểm.

    tuong_da_tt.py nhanh <1|2> [ra_dir]   xem NHANH trên rig của mình, không qua Chrome (lấy mẫu thẳng từ tầng điều khiển: khung riêng
                                          = u của clip; rig gốc FK thuần nên khớp runtime Spine tới 0,02 đơn vị) → tờ khung win / lose
    tuong_da_tt.py kiem <gac_da_1|gac_da_2> [file.atomik] [--chi-so]
                                          kiểm trên file .atomik ĐÃ GHÉP (mặc định thang_thua/ra/<dạng>.atomik), tư thế tính bằng
                                          mo_xe/atomik_dang.py (chép đúng Game/Atomik/AtomikPose.cs): nối vòng, góc nhảy 360° ở 60 khung/giây,
                                          bước dời, khung bao, đáy lúc cham_dat; ghi GIF tốc độ thật + tờ khung 12 khung (giờ + sự kiện dưới
                                          mỗi khung) → thang_thua/xem/<dạng>_win|lose.(gif|png)

Dựng thật (theo thứ tự):
    py -3 -I ArtGen/Spine/quai/khoa.py chrome -- py -3 -I ArtGen/Spine/tuong_da_clip.py mau
    (PowerShell) $env:TD_RA="<...>/thang_thua/dung/gac_da_{K}"; $env:TD_DANG="2"; py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/tuong_da_rig.py
                 (rồi TD_DANG=1: dạng 1 tự dựng bản nhẹ dạng 2 để gộp tiến hóa)
    py -3 -I ArtGen/Spine/thang_thua/ghep_clip.py "<Assets .../gac_da_K.atomik>" "<dung/gac_da_K/tuong_da_K.atomik>" "<thang_thua/ra/gac_da_K.atomik>" win lose
    py -3 -I ArtGen/Spine/tuong_da_tt.py kiem gac_da_K
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TT = os.path.join(HERE, "thang_thua")
XEM = os.environ.get("TT_XEM") or os.path.join(TT, "xem")      # TT_XEM: ghi GIF / tờ khung chỗ khác (xem thử trước bản nộp)
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"
MOI = ("win", "lose")


# ---------------------------------------------------------------- xem nhanh (không Chrome)
def nhanh(k, ra_dir):
    os.environ["TD_DANG"] = str(k)
    sys.path.insert(0, HERE)
    import tuong_da_clip as TC
    import tuong_da_rig as TR
    from quai import hoat, soi
    sk, info = TR.dung()
    S = info["S"]
    KR = json.load(open(os.path.join(TR.TD.scan(), "kenh_rieng.json"), encoding="utf-8"))
    rieng = {}
    f0 = S["td_idle"]["frames"][0]
    for ten in ("td_win", "td_lose"):
        dur, fn = TC.CLIP[ten]
        n = int(round(dur * TC.FPS)) + 1
        ts = [min(dur, i / TC.FPS) for i in range(n)]
        Ds = [fn(t) for t in ts]
        fr = []
        for d in Ds:
            l = [list(map(float, r)) + [0.0, 0.0] for r in d.u]
            fr.append({"l": l, "n": f0["n"], "a": f0["a"], "b": f0["b"]})
        S[ten] = {"dur": dur, "frames": fr}
        KR[ten] = {"dur": dur, "loi": [float(d.ex["loi"]) for d in Ds], "cau": [list(d.ex["cau"]) for d in Ds],
                   "ban": [list(d.ex["ban"]) for d in Ds], "ban_them": [[list(x) for x in d.ex["ban_them"]] for d in Ds],
                   "bay": [[0.0, 0.0] for _ in ts], "su_kien": TC.SU_KIEN.get(ten, []), "lap": True}
    _load = json.load

    def load_(fh, *a, **kw):
        v = _load(fh, *a, **kw)
        return KR if getattr(fh, "name", "").endswith("kenh_rieng.json") else v
    TR.json.load = load_
    try:
        clips = TR.lam_clip(sk, info)
    finally:
        TR.json.load = _load
    cd = {c.ten: c for c in clips}
    os.makedirs(ra_dir, exist_ok=True)
    ve = soi.Ve(sk)
    font = ImageFont.truetype(FONT, 15)
    idle0 = hoat.nuong(sk, cd["idle"])[0]
    for ten in MOI:
        c = cd[ten]
        fr = hoat.nuong(sk, c)
        n = len(fr) - 1
        sel = [int(round(x)) for x in np.linspace(0, n, 12)]
        Bx = soi._union([ve.bao(P) for P in fr] + [ve.bao(idle0)], 0.04)
        ims = []
        for i in sel:
            im = ve.ve(fr[i], Bx, 0.9, bg=BG, ss=2).convert("RGB")
            ImageDraw.Draw(im).text((6, 4), f"{ten} {i / 30:.2f}s", fill=(60, 60, 60), font=font)
            ims.append(im)
        cot = 6
        out = Image.new("RGB", (ims[0].width * cot, ims[0].height * 2), BG)
        for q, im in enumerate(ims):
            out.paste(im, ((q % cot) * im.width, (q // cot) * im.height))
        p = os.path.join(ra_dir, f"nhanh_{k}_{ten}.png")
        out.save(p)
        print(p, out.size)


# ---------------------------------------------------------------- kiểm trên file đã ghép (runtime chép từ AtomikPose.cs)
def _A():
    sys.path.insert(0, os.path.join(HERE, "mo_xe"))
    import atomik_dang as A
    return A


def an_slot(J):
    """slot của dạng gộp tiến hoá (n_*): bỏ khỏi khung bao / hình vẽ. (Không bỏ theo "fade" sẵn: lõi tắt `loi_tat` cũng ẩn sẵn mà clip
    lose bật nó lên; slot ẩn thật thì Pose.items đã lọc theo độ đậm.)"""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


def dinh(P, an):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in an}


def lech(Pa, Pb, an, chung=False):
    da, db = dinh(Pa, an), dinh(Pb, an)
    if set(da) != set(db) and not chung:
        return float("inf"), "hình khác nhau: " + str(sorted(set(da) ^ set(db))[:4])
    best, where = 0.0, ""
    for q in set(da) & set(db):
        d = float(np.hypot(*(da[q] - db[q]).T).max())
        if d > best:
            best, where = d, q
    return best, where


def do(A, J, ten, fps=60):
    an = an_slot(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    pose = A.Pose(J)
    Ps = []
    for t in ts:
        P = A.Pose(J)
        P.at(ci, t)
        Ps.append(P)
    names = [b["name"] for b in J["bones"]]
    lrot = np.array([P.l[:, 2] for P in Ps])
    wrot = np.array([np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0])) for P in Ps])
    dl = np.abs(np.diff(lrot, axis=0))
    dw = np.abs((np.diff(wrot, axis=0) + 180.0) % 360.0 - 180.0)
    o = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    o["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    o["goc_tg"] = (float(dw.max()), names[j], ts[i])
    best = (0.0, "", 0.0)
    for q in range(len(Ps) - 1):
        d, w = lech(Ps[q], Ps[q + 1], an, chung=True)
        if d > best[0]:
            best = (d, w, ts[q])
    o["buoc"] = best
    o["dau_cuoi"] = lech(Ps[0], Ps[-1], an)
    P0 = A.Pose(J)
    P0.at(A.clip(J, "idle"), 0.0)
    o["dau_idle0"] = lech(Ps[0], P0, an)
    xs0, xs1, ys0 = [], [], []
    for P in Ps:
        V = np.vstack(list(dinh(P, an).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
    W = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in o["ev"] if nm == "cham_dat"]
    del pose
    return o


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = []
    for t in ts:
        P = A.Pose(J)
        P.at(ci, t)
        Ps.append(P)
    bs = []
    for P in Ps:
        V = np.vstack(list(dinh(P, an).values()))
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.08 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = box[3] * sc
        d.line([(0, gy), (im.width, gy)], fill=(160, 160, 160), width=2)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    # khung cuối trùng khung đầu (clip lặp): GIF bỏ khung cuối để vòng lặp không đứng một nhịp
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ khung: 12 khung đều; khung nào gần sự kiện nhất thì ghi sự kiện dưới khung đó (khung đó đặt đúng giờ sự kiện)
    sel = [int(round(x)) for x in np.linspace(0, n, 12)]
    nhan = {}
    for te, nm in ev:
        q = int(np.argmin([abs(s / fps - te) for s in sel]))
        sel[q] = int(round(te * fps))
        nhan.setdefault(q, []).append(nm)
    font = ImageFont.truetype(FONT, 17)
    w0, h0 = frames[0].size
    k = min(1.0, 215.0 / w0)
    tw, th = int(w0 * k), int(h0 * k)
    lab = 44
    cot = 6
    sheet = Image.new("RGB", (tw * cot, (th + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    for q, idx in enumerate(sel):
        x0, y0 = (q % cot) * tw, (q // cot) * (th + lab)
        sheet.paste(frames[idx].resize((tw, th), Image.LANCZOS), (x0, y0))
        d.text((x0 + 6, y0 + th + 3), f"{ten} {idx / fps:.2f}s", fill=(30, 30, 30), font=font)
        if q in nhan:
            d.text((x0 + 6, y0 + th + 22), ", ".join(nhan[q]), fill=(170, 20, 20), font=font)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def kiem(dang, path, ve=True):
    A = _A()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}")
    di = do(A, J, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; góc nhảy khoá {di['goc_khoa'][0]:.1f}°; ngang {di['ngang'][0]:.0f} = "
          f"{di['ngang'][0] / h:.2f} × chiều cao; thấp nhất y {di['thap'][0]:.1f}")
    for ten in MOI:
        o = do(A, J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if ve:
            gif, png, nf = ve_clip(A, J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    if a[0] == "nhanh":
        nhanh(int(a[1]), a[2] if len(a) > 2 else os.path.join(TT, "dung", f"gac_da_{a[1]}", "nhanh"))
    elif a[0] == "kiem":
        rest = [x for x in a[2:] if not x.startswith("--")]
        kiem(a[1], rest[0] if rest else os.path.join(TT, "ra", a[1] + ".atomik"), "--chi-so" not in a)


if __name__ == "__main__":
    main(sys.argv[1:])
