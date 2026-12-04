# -*- coding: utf-8 -*-
"""Uyên Xà (uyen_xa, rig ran_sung_1 / ran_sung_2): xem nhanh và kiểm clip thắng / thua ("win", "lose"), 2026-12-04
(đặc tả ArtGen/Spine/thang_thua/DAC_TA.md). Clip viết trong ran_sung.py (lech_win, lech_lose, them_tt), dựng như mọi clip khác.

    ran_sung_tt.py nhanh <1|2> [ra_dir] [phong]    nướng idle / win / lose trên rig dựng từ script (không xuất) -> tờ 12 khung + cận đầu
    ran_sung_tt.py kiem <uyen_xa_1|uyen_xa_2> [file.atomik] [--chi-so]
                                     kiểm trên file .atomik ĐÃ GHÉP (mặc định thang_thua/ra/<dạng>.atomik), tư thế tính bằng
                                     mo_xe/atomik_dang.py (chép đúng Game/Atomik/AtomikPose.cs): nối vòng, góc nhảy ở 60 khung/giây,
                                     bước dời, khung bao, đáy lúc cham_dat, độ giãn từng khúc thân so với idle; ghi GIF tốc độ thật +
                                     tờ 12 khung (giờ + sự kiện dưới mỗi khung) -> thang_thua/xem/<dạng>_win|lose.(gif|png)
    ran_sung_tt.py can <file.atomik> <clip> <giây,giây,...> <ra.png> [cx,cy,rộng,cao]   cận vài khung trên file .atomik

Dựng thật (theo thứ tự, ở gốc repo):
    py -3 -I ArtGen/Spine/ran_sung.py them_tt                 (khoá trên bộ xương gốc -> runtime Spine thật lấy mẫu -> <scan>/mau_tt.json)
    py -3 -I ArtGen/Spine/ran_sung.py lo_tt 1 ; ... lo_tt 2   (khung nào lộ đoạn mép đã bỏ mực -> da/_lien/_lo_tt.json)
    (PowerShell) $env:RS_RA="<repo>/ArtGen/Spine/thang_thua/dung"; py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/ran_sung.py all
    py -3 -I ArtGen/Spine/thang_thua/ghep_clip.py "<Assets .../Forms/uyen_xa_K/uyen_xa_K.atomik>" "<thang_thua/dung/ran_sung_K/ran_sung_K.atomik>" "<thang_thua/ra/uyen_xa_K.atomik>" win lose
    py -3 -I ArtGen/Spine/ran_sung_tt.py kiem uyen_xa_K
"""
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
# khúc thân (slot) đo độ giãn so với idle khung 0 (đặc tả: không kéo giãn mảnh quá ~10 %)
THAN = ("P_shenti01", "P_shenti02", "P_shenti03", "P_bozi", "P_weiba02", "P_weiba01", "vong2")


# ---------------------------------------------------------------- xem nhanh trên rig dựng từ script (không xuất .atomik)
def nhanh(k, ra_dir, phong=0.9):
    sys.path.insert(0, HERE)
    import ran_sung as RS
    from quai import hoat, soi
    RS.dat_dang(k)
    sk, info = RS.dung(k)
    cd = {c.ten: c for c in RS.clips(sk, info, k)}
    os.makedirs(ra_dir, exist_ok=True)
    ve = soi.Ve(sk)
    font = ImageFont.truetype(FONT, 15)
    idle0 = hoat.nuong(sk, cd["idle"])[0]
    H = info["H"]
    for ten in MOI:
        c = cd[ten]
        fr = hoat.nuong(sk, c)
        n = len(fr) - 1
        sel = [int(round(x)) for x in np.linspace(0, n, 12)]
        Bx = soi._union([ve.bao(P) for P in fr] + [ve.bao(idle0)], 0.04)
        ims = []
        for i in sel:
            im = ve.ve(fr[i], Bx, phong, bg=BG, ss=2).convert("RGB")
            ImageDraw.Draw(im).text((6, 4), f"{ten} {i / 30:.2f}s ({i})", fill=(60, 60, 60), font=font)
            ims.append(im)
        cot = 6
        out = Image.new("RGB", (ims[0].width * cot, ims[0].height * 2), BG)
        for q, im in enumerate(ims):
            out.paste(im, ((q % cot) * im.width, (q // cot) * im.height))
        p = os.path.join(ra_dir, f"nhanh_{k}_{ten}.png")
        out.save(p)
        b0 = ve.bao(idle0)
        bs = np.array([ve.bao(P) for P in fr])
        print(p, out.size, "khung bao", [round(v) for v in Bx], f"| idle0: đỉnh {b0[3]:.0f}, ngang {b0[2] - b0[0]:.0f} | {ten}: đỉnh "
              f"{bs[:, 3].min():.0f}..{bs[:, 3].max():.0f} (khung {int(bs[:, 3].argmin())}..{int(bs[:, 3].argmax())}), ngang lớn nhất "
              f"{(bs[:, 2] - bs[:, 0]).max():.0f}, đáy thấp nhất {bs[:, 1].min():.1f}")
        if os.environ.get("RS_CAN"):                                          # RS_CAN="win:14,20,37;lose:0,40": cận đầu – cổ các khung đó
            for muc in os.environ["RS_CAN"].split(";"):
                c_, ks = muc.split(":")
                if c_ != ten:
                    continue
                box = (-0.55 * H, 0.15 * H, 0.75 * H, 1.15 * H)
                ims = [ve.ve(fr[min(n, int(x))], box, 1.6, bg=BG, ss=2).convert("RGB") for x in ks.split(",")]
                o2 = Image.new("RGB", (ims[0].width * len(ims), ims[0].height), BG)
                for q, im in enumerate(ims):
                    ImageDraw.Draw(im).text((6, 4), f"{ten} khung {ks.split(',')[q]}", fill=(60, 60, 60), font=font)
                    o2.paste(im, (q * im.width, 0))
                p2 = os.path.join(ra_dir, f"can_{k}_{ten}.png")
                o2.save(p2)
                print(p2)


# ---------------------------------------------------------------- kiểm trên file đã ghép (runtime chép từ AtomikPose.cs)
def _A():
    sys.path.insert(0, os.path.join(HERE, "mo_xe"))
    import atomik_dang as A
    return A


def an_slot(J):
    """slot của dạng gộp tiến hoá (n_*): bỏ khỏi khung bao / hình vẽ."""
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


def gian(J, P, P0, an):
    """độ giãn lớn nhất từng khúc thân so với P0: tỉ số độ dài cạnh tam giác lưới (lớn nhất và nhỏ nhất)."""
    sn = [s["name"] for s in J["slots"]]
    d0, d1 = dinh(P0, an), dinh(P, an)
    ra = {}
    for (s, a), V in d1.items():
        if sn[s] not in THAN or (s, a) not in d0:
            continue
        tr = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        e = np.concatenate([tr[:, [0, 1]], tr[:, [1, 2]], tr[:, [2, 0]]])
        L0 = np.hypot(*(d0[(s, a)][e[:, 0]] - d0[(s, a)][e[:, 1]]).T)
        L1 = np.hypot(*(V[e[:, 0]] - V[e[:, 1]]).T)
        ok = L0 > 6.0
        r = L1[ok] / L0[ok]
        ra[sn[s]] = (float(r.max()), float(r.min()))
    return ra


def do(A, J, ten, fps=60):
    an = an_slot(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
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
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = np.vstack(list(dinh(P, an).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    W = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["dinh"] = (float(min(ys1)), ts[int(np.argmin(ys1))], float(max(ys1)), ts[int(np.argmax(ys1))])
    o["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in o["ev"] if nm == "cham_dat"]
    gmax, gmin = {}, {}
    for P in Ps[::2]:
        for s, (a, b) in gian(J, P, P0, an).items():
            gmax[s] = max(gmax.get(s, 0.0), a)
            gmin[s] = min(gmin.get(s, 9.0), b)
    o["gian"] = {s: (gmax[s], gmin[s]) for s in gmax}
    return o


def ve_clip(A, J, img, ten, dang, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [min(D, i / fps) for i in range(n + 1)]
    Ps = []
    for t in ts:
        P = A.Pose(J)
        P.at(ci, t)
        Ps.append(P)
    P0 = A.Pose(J)
    P0.at(A.clip(J, "idle"), 0.0)
    bs = []
    for P in Ps + [P0]:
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
    # tờ khung: 12 khung đều; khung gần sự kiện nhất thì dời đúng giờ sự kiện và ghi sự kiện dưới khung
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
          f"{di['ngang'][0] / h:.2f} × chiều cao; đỉnh y {di['dinh'][2]:.0f}; thấp nhất y {di['thap'][0]:.1f}")
    for ten in MOI:
        o = do(A, J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); đỉnh y "
              f"{o['dinh'][0]:.0f} (@ {o['dinh'][1]:.2f}s) .. {o['dinh'][2]:.0f} (@ {o['dinh'][3]:.2f}s) (idle {di['dinh'][2]:.0f}); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        print("    giãn khúc thân so với idle 0 (cạnh lưới dài nhất / ngắn nhất): "
              + ", ".join(f"{s} {a:.2f}/{b:.2f}" for s, (a, b) in sorted(o["gian"].items())))
        if ve:
            gif, png, nf = ve_clip(A, J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


def can(path, ten, gios, ra, view=None, cao_px=520):
    """cận vài khung của clip trên file .atomik (soi miệng, cổ, mép cắt)."""
    A = _A()
    J, img, _ = A.load(path)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    h = J["game"]["height"]
    if view:
        cx, cy, w, hh = view
        box = (cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2)
    else:
        box = (-0.6 * h, -0.05 * h, 0.8 * h, 1.15 * h)
    sc = cao_px / (box[3] - box[1])
    font = ImageFont.truetype(FONT, 18)
    ims = []
    for t in gios:
        P = A.Pose(J)
        P.at(A.clip(J, ten), t)
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).text((6, 4), f"{ten} {t:.2f}s", fill=(30, 30, 30), font=font)
        ims.append(im)
    cot = min(4, len(ims))
    out = Image.new("RGB", (ims[0].width * cot, ims[0].height * ((len(ims) + cot - 1) // cot)), BG)
    for q, im in enumerate(ims):
        out.paste(im, ((q % cot) * im.width, (q // cot) * im.height))
    out.save(ra)
    print(ra, out.size)


def main(a):
    if a[0] == "nhanh":
        nhanh(int(a[1]), a[2] if len(a) > 2 else os.path.join(TT, "dung", f"uyen_xa_{a[1]}_nhanh"), float(a[3]) if len(a) > 3 else 0.9)
    elif a[0] == "kiem":
        rest = [x for x in a[2:] if not x.startswith("--")]
        kiem(a[1], rest[0] if rest else os.path.join(TT, "ra", a[1] + ".atomik"), "--chi-so" not in a)
    elif a[0] == "can":
        can(a[1], a[2], [float(x) for x in a[3].split(",")], a[4], [float(x) for x in a[5].split(",")] if len(a) > 5 else None)


if __name__ == "__main__":
    main(sys.argv[1:])
