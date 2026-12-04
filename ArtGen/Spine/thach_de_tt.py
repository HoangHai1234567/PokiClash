# -*- coding: utf-8 -*-
"""Thổ Tinh (giap_nham: thach_de_non → thach_de_1): clip thắng / thua ("win", "lose"), 2026-12-04 (đặc tả ArtGen/Spine/thang_thua/DAC_TA.md).
Clip viết trong thach_de_rig.py (clip_thang_thua, chung hai dạng, TH_DANG=non là dạng 1) như mọi clip khác. Script này chỉ dựng ra thư mục
riêng, gộp tiến hoá cho dạng 1, ghép hai clip mới vào file game, kiểm và xuất GIF + tờ khung. Không ghi vào Assets.

    py -3 -I ArtGen/Spine/thach_de_tt.py dung <1|2>
        dựng rig (thach_de_rig.py qua quai/khoa.py nang, TD_RA) → thang_thua/dung/<dạng>/rig/. Dạng 1 trong game là bản GỘP dạng 2 + evolve
        (thach_de_non.th): gộp lại y như vậy, dạng 2 lấy file trong Assets (chỉ đọc) → dung/thach_de_non/rig/thach_de_non_th.atomik.
    py -3 -I ArtGen/Spine/thach_de_tt.py ghep <1|2> [--nop]
        chép CHỈ win + lose vào file trong Assets (thang_thua/ghep_clip.py) → dung/<dạng>_ghep.atomik (--nop: thang_thua/ra/<dạng>.atomik).
    py -3 -I ArtGen/Spine/thach_de_tt.py kiem <1|2> [file] [--nop] [--chi-so]
        tư thế tính như runtime (mo_xe/atomik_dang.py chép AtomikPose.cs, phủ clip aura cùng giây như AtomikPose.Overlay): nối vòng (đầu ↔
        cuối; win còn so khung 0 idle của file), góc nhảy 360° mọi xương ở 60 khung/giây, bước dời, vật cứng nhiều mảnh (nắm đấm + đốt +
        cẳng tay) lệch so với idle, hàm dính bản lề, khung bao so chiều cao, đáy lúc cham_dat; GIF tốc độ thật + tờ 12 khung (giờ + sự kiện)
        → dung/xem/ (--nop: thang_thua/xem/<dạng>_win|lose.(gif|png)).
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
TT = os.path.join(HERE, "thang_thua")
DUNG = os.path.join(TT, "dung")
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"
MOI = ("win", "lose")
DANG = {"1": "thach_de_non", "2": "thach_de_1"}
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
sys.path.insert(0, TT)


def file_game(ten):
    return os.path.join(FORMS, ten, ten + ".atomik")


# ---------------------------------------------------------------- dựng, gộp, ghép
def dung(k):
    ten = DANG[k]
    goc = os.path.join(DUNG, ten)
    ra = os.path.join(goc, "rig")
    os.makedirs(ra, exist_ok=True)
    e = dict(os.environ, PYTHONHASHSEED="0", TD_RA=ra)
    e.pop("TH_DANG", None)
    if k == "1":
        e["TH_DANG"] = "non"
    py = sys.executable
    rc = subprocess.call([py, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", py, "-I", os.path.join(HERE, "thach_de_rig.py")],
                         env=e, stdin=subprocess.DEVNULL)
    if rc:
        raise SystemExit(f"dựng lỗi ({rc})")
    if k == "1":                                       # gộp tiến hoá như thach_de_non.th, dạng 2 = bản đang chạy trong game
        sys.path.insert(0, HERE)
        import thach_de_non as TH
        TH.BASE = goc
        TH.SRC = file_game(DANG["2"])
        TH.th()
    print("xong", ra)


def file_dung(k):
    ten = DANG[k]
    return os.path.join(DUNG, ten, "rig", (ten + "_th" if k == "1" else ten) + ".atomik")


def ghep(k, nop):
    import ghep_clip
    ten = DANG[k]
    ra = os.path.join(TT, "ra", ten + ".atomik") if nop else os.path.join(DUNG, ten + "_ghep.atomik")
    ghep_clip.main([file_game(ten), file_dung(k), ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- tư thế như runtime
def _A():
    import atomik_dang as A
    return A


def overlay(A, P, J, ci, t):
    """AtomikPose.Overlay: xoay, dời cộng; tỉ lệ nhân; hình theo khoá; độ đậm nhân."""
    c = J["anims"][ci]
    for tl in c.get("tls") or []:
        i = tl["bone"]
        if tl["type"] == 0:
            P.l[i, 2] += A.s1(tl["keys"], t)
        else:
            vx, vy = A.s2(tl["keys"], t)
            if tl["type"] == 1:
                P.l[i, 0] += vx
                P.l[i, 1] += vy
            else:
                P.l[i, 3] *= vx
                P.l[i, 4] *= vy
    for kk in c.get("sk") or []:
        for tt, a in zip(kk["times"], kk["atts"]):
            if tt <= t + 1e-5:
                P.att[kk["slot"]] = a
    for kk in c.get("sa") or []:
        P.alpha[kk["slot"]] *= min(1.0, max(0.0, A.s1(kk["keys"], t)))


def tu_the(A, J, ci, t, aura=True):
    P = A.Pose(J)
    P.sample(ci, t)
    ia = A.clip(J, "aura")
    if aura and ia is not None and ia >= 0:
        overlay(A, P, J, ia, t % J["anims"][ia]["dur"])
    return P.world()


def an_slot(J):
    """slot của dạng gộp tiến hoá (n_*) và mặt nạ đất: bỏ khỏi khung bao / hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_") or s["name"] == "dat_cat"}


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


def ten_slot(J, w):
    return J["slots"][w[0]]["name"] if isinstance(w, tuple) and w else w


def goc_w(P, b):
    return float(np.degrees(np.arctan2(P.w[b, 2], P.w[b, 0])))


# vật cứng nhiều mảnh: (xương gốc, [xương mảnh đi kèm], slot phải đang hiện) — nắm đấm mặt trăng + đốt tay + cẳng tay trăng giữ thế với nhau
# như idle khi nắm đấm hiện (lúc bàn tay xoè thì nắm đấm, đốt ẩn); hàm chỉ xoay quanh bản lề (chỗ gốc hàm trong hệ đầu không đổi)
CUNG = {"tay to": ("bone96", ["bone97", "bone26", "bone33", "bone35", "bone36"], "P_R_xiaobi06"),
        "tay nhỏ": ("bone102", ["bone103", "bone54", "bone55", "bone57", "bone59"], "P_L_xiaobi05"),
        "hàm (bản lề)": ("bone7", ["ham"], None)}


def _M(P, i):
    return np.array([[P.w[i, 0], P.w[i, 1], P.w[i, 4]], [P.w[i, 2], P.w[i, 3], P.w[i, 5]], [0, 0, 1.0]])


def lech_cung(P, P0, bi, sl):
    """lệch góc (độ) và lệch chỗ (đơn vị) của từng mảnh so với idle khung 0, tính trong hệ của xương gốc (biến đổi chung của cả cụm,
    kể cả co giãn lệch trục của xương cha, không tính là lệch). None nếu cụm đang ẩn."""
    out = {}
    for nm, (g, ds, hien) in CUNG.items():
        if hien and not any(P.alpha[i] > 0.05 and P.att[i] >= 0 for n_, i in sl.items() if n_.split("@")[0] == hien):
            out[nm] = None
            continue
        ig = bi[g]
        Mi, Mi0 = np.linalg.inv(_M(P, ig)), np.linalg.inv(_M(P0, ig))
        ga, dd = 0.0, 0.0
        for d in ds:
            R, R0 = Mi @ _M(P, bi[d]), Mi0 @ _M(P0, bi[d])
            dd = max(dd, float(np.hypot(*(R[:2, 2] - R0[:2, 2]))))
            if d != "ham":
                a = np.degrees(np.arctan2(R[1, 0], R[0, 0]) - np.arctan2(R0[1, 0], R0[0, 0]))
                ga = max(ga, abs((a + 180.0) % 360.0 - 180.0))
        out[nm] = (ga, dd)
    return out


def do(A, J, ten, fps=60):
    an = an_slot(J)
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [tu_the(A, J, ci, t, aura=False) for t in ts]
    Pa = [tu_the(A, J, ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
    bi = {b: i for i, b in enumerate(names)}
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
            best = (d, ten_slot(J, w), ts[q])
    o["buoc"] = best
    d, w = lech(Ps[0], Ps[-1], an)
    o["dau_cuoi"] = (d, ten_slot(J, w))
    P0 = tu_the(A, J, A.clip(J, "idle"), 0.0, aura=False)
    d, w = lech(Ps[0], P0, an)
    o["dau_idle0"] = (d, ten_slot(J, w))
    cung = {nm: (0.0, 0.0, 0.0) for nm in CUNG}
    sl = {s["name"]: i for i, s in enumerate(J["slots"])}
    for q, P in enumerate(Ps):
        for nm, v in lech_cung(P, P0, bi, sl).items():
            if v is None:
                continue
            ga, dd = v
            if ga > cung[nm][0] or dd > cung[nm][1]:
                cung[nm] = (max(ga, cung[nm][0]), max(dd, cung[nm][1]), ts[q])
    o["cung"] = cung
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Pa:
        V = np.vstack(list(dinh(P, an).values()))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    W = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    o["cao_max"] = (float(max(ys1) - min(ys0)),)
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    V0 = np.vstack(list(dinh(P0, an).values()))
    o["dat0"] = float(V0[:, 1].min())
    o["ngang0"] = float(V0[:, 0].max() - V0[:, 0].min())
    o["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in o["ev"] if nm == "cham_dat"]
    return o


def ve_clip(A, J, img, ten, dang, xem, cao_px=300):
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [tu_the(A, J, ci, t) for t in ts]
    P0 = tu_the(A, J, A.clip(J, "idle"), 0.0)
    bs = []
    for P in Ps + [P0]:
        V = np.vstack(list(dinh(P, an).values()))
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.08 * h
    dat = float(np.vstack(list(dinh(P0, an).values()))[:, 1].min())
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), dat) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = (box[3] - dat) * sc
        d.line([(0, gy), (im.width, gy)], fill=(160, 160, 160), width=2)
        frames.append(im)
    os.makedirs(xem, exist_ok=True)
    gif = os.path.join(xem, f"{dang}_{ten}.gif")
    # khung cuối trùng khung đầu (clip lặp): GIF bỏ khung cuối để vòng lặp không đứng một nhịp
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    sel = [int(round(x)) for x in np.linspace(0, n, 12)]
    for te, nm in ev:                                  # kéo khung về đúng sự kiện chính (cham_dat, gam), giữ khung đầu / cuối
        if nm in ("cham_dat", "gam"):
            q = 1 + int(np.argmin([abs(s / fps - te) for s in sel[1:-1]]))
            sel[q] = int(round(te * fps))
    nhan = {}
    for te, nm in ev:
        q = int(np.argmin([abs(s / fps - te) for s in sel]))
        if abs(sel[q] / fps - te) <= 0.05 and nm not in nhan.get(q, []):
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
    png = os.path.join(xem, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def kiem(dang, path, xem, ve=True):
    A = _A()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(A, J, "idle")
    print(f"  idle: góc nhảy khoá {di['goc_khoa'][0]:.1f}°; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × chiều cao "
          f"(idle khung 0 {di['ngang0'] / h:.2f}); đáy idle khung 0 y {di['dat0']:.1f}")
    for ten in MOI:
        o = do(A, J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f} ({o['dau_idle0'][1]})" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print("    vật cứng nhiều mảnh so với idle (góc lệch lớn nhất, chỗ lệch lớn nhất): " +
              "; ".join(f"{nm} {g:.2f}° / {dd:.2f} (@ {t:.2f}s)" for nm, (g, dd, t) in o["cung"].items()))
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s, đáy idle {o['dat0']:.1f}); "
              f"lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if ve:
            gif, png, nf = ve_clip(A, J, img, ten, dang, xem)
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    if not a or a[0] not in ("dung", "ghep", "kiem") or len(a) < 2 or a[1] not in DANG:
        print(__doc__)
        return
    nop = "--nop" in a
    if a[0] == "dung":
        dung(a[1])
    elif a[0] == "ghep":
        ghep(a[1], nop)
    else:
        ten = DANG[a[1]]
        rest = [x for x in a[2:] if not x.startswith("--")]
        mac = os.path.join(TT, "ra", ten + ".atomik") if nop else os.path.join(DUNG, ten + "_ghep.atomik")
        kiem(ten, rest[0] if rest else mac, os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem_thach_de"), "--chi-so" not in a)


if __name__ == "__main__":
    main(sys.argv[1:])
