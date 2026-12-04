# -*- coding: utf-8 -*-
"""(hong_lien, 2026-12-04) Clip thắng / thua ("win", "lose") của Viêm Sư (hong_lien: phap_lua_non, phap_lua_1), theo
ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết trong phap_lua_rig.py (lam_clip: win, lose); script này dựng, gộp tiến hoá, ghép vào bản
game, kiểm và xuất GIF + tờ khung. Phần đo / vẽ theo rua_lua_thang_thua.py (tư thế đúng như runtime: mo_xe/atomik_dang.py), thêm phủ clip
lặp "aura" như AtomikPose.Overlay (lưỡi lửa, khói, tim lửa của rig này chạy trong aura).

    py -3 -I ArtGen/Spine/phap_lua_thang_thua.py dung [1|2]
        dựng rig (phap_lua_rig.py, qua khoá "nang"; dạng 1: PL_NON=1) → thang_thua/dung/<dạng>/. Dạng 1 trong game là bản GỘP dạng 2 +
        evolve (phap_lua_non.py th): gộp lại y như vậy, dạng 2 lấy file trong Assets (chỉ đọc) → dung/phap_lua_non/phap_lua_non_th.atomik.
    py -3 -I ArtGen/Spine/phap_lua_thang_thua.py ghep [1|2] [--nop]
        chép CHỈ hai clip win, lose vào file trong Assets (thang_thua/ghep_clip.py) → dung/<dạng>_ghep.atomik (--nop: thang_thua/ra/).
    py -3 -I ArtGen/Spine/phap_lua_thang_thua.py kiem [1|2] [file] [--nop] [--chi-so]
        nối vòng (đầu ↔ cuối; win còn so khung 0 idle của FILE GAME), góc nhảy 360° mọi xương ở 60 khung/giây, bước dời, bề ngang /
        chiều cao, điểm thấp nhất lúc cham_dat, lệch trượng ↔ ngón tay cầm; GIF tốc độ thật + tờ 12 khung → dung/xem/
        (--nop: thang_thua/xem/<dạng>_win.gif …).
    py -3 -I ArtGen/Spine/phap_lua_thang_thua.py soi [1|2] <clip> <giây,..> [file] [--to]
        khung lớn (có aura) → dung/xem/soi_<dạng>_<clip>.png (--to: phóng to gấp đôi).
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TT = os.path.join(HERE, "thang_thua")
DUNG = os.path.join(TT, "dung")
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
sys.path.insert(0, TT)
import atomik_dang as A  # noqa: E402

BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"


def ten(d):
    return "phap_lua_non" if d == 1 else "phap_lua_1"


def file_game(d):
    return os.path.join(FORMS, ten(d), ten(d) + ".atomik")


# ---------------------------------------------------------------- dựng
def dung(d):
    ra = os.path.join(DUNG, ten(d))
    env = dict(os.environ, PL_RA=ra, PYTHONHASHSEED="0")
    if d == 1:
        env["PL_NON"] = "1"
    else:
        env.pop("PL_NON", None)
    lenh = [sys.executable, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", sys.executable, "-I", os.path.join(HERE, "phap_lua_rig.py")]
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"dựng dạng {d} lỗi ({r.returncode})")
    if d == 1:
        gop(os.path.join(ra, "phap_lua_non.atomik"), file_game(2), os.path.join(ra, "phap_lua_non_th.atomik"))


def gop(p_a, p_b, p_ra):
    """gộp tiến hoá y như phap_lua_non.th() (chỉ khác đường dẫn: dạng 1 vừa dựng, dạng 2 = file trong Assets, ra thư mục dựng), không vẽ
    chân dung / tờ evolve."""
    sys.path.insert(0, HERE)
    import phap_lua_non as N
    J, img, ver = A.load(p_a)
    JB, imgB, _ = A.load(p_b)
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1 or s["name"].startswith("khoi_")}
    idB = JB["anims"][A.clip(JB, "idle")]
    hien = {i for i in range(len(JB["slots"])) if i not in an_B}
    for x in idB.get("sa") or []:
        if x["slot"] not in hien and JB["slots"][x["slot"]]["name"].startswith("khoi_") is False and max(x["keys"][1::7]) > 0.01:
            hien.add(x["slot"])
            an_B.discard(x["slot"])
    can = {JB["slots"][i].get("att", -1) for i in hien}
    for x in idB.get("sk") or []:
        if x["slot"] in hien:
            can |= set(x["atts"])
    for i, a in enumerate(JB["atts"]):
        if i not in can and a["slot"] not in hien:
            a["uvs"], a["tris"], a["wInfo"] = [0, 0, 0, 0, 0, 0], [0, 1, 2], [1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1]
    nA_s, nA_b = len(J["slots"]), len(J["bones"])
    hA, hB = J["game"]["height"], JB["game"]["height"]
    k_B = N.SIZE_B / N.SIZE_A * hA / hB
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, nhe=N.NHE, than_A=A.bi(J)["bone4"])
    ev = J["anims"][-1]
    for tl in ev["tls"]:
        if tl["bone"] < nA_b:
            S = 7 if tl["type"] == 0 else 12
            kk = tl["keys"]
            m = len(kk) // S
            giu = [i for i in range(m) if kk[i * S] <= 1.5]
            if giu and len(giu) < m:
                giu.append(giu[-1] + 1)
                tl["keys"] = [v for i in giu for v in kk[i * S:(i + 1) * S]]
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
    kq = A.save(p_ra, J, img, ver)
    print(f"gộp tiến hoá → {p_ra}: {kq}")


def ghep(d, nop):
    import ghep_clip
    moi = os.path.join(DUNG, ten(d), ten(d) + ("_th" if d == 1 else "") + ".atomik")
    ra = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    ghep_clip.main([file_game(d), moi, ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- tư thế (clip + aura phủ lên như AtomikPose.Overlay)
def tu_the(J, ci, t, aura=True):
    P = A.Pose(J).sample(ci, t)
    if aura:
        ai = A.clip(J, "aura")
        c = J["anims"][ai]
        ta = t % c["dur"]
        for tl in c.get("tls") or []:
            i = tl["bone"]
            if tl["type"] == 0:
                P.l[i, 2] += A.s1(tl["keys"], ta)
            else:
                vx, vy = A.s2(tl["keys"], ta)
                if tl["type"] == 1:
                    P.l[i, 0] += vx
                    P.l[i, 1] += vy
                else:
                    P.l[i, 3] *= vx
                    P.l[i, 4] *= vy
        for k in c.get("sk") or []:
            for tt, a in zip(k["times"], k["atts"]):
                if tt <= ta + 1e-5:
                    P.att[k["slot"]] = a
        for k in c.get("sa") or []:
            P.alpha[k["slot"]] *= min(1.0, max(0.0, A.s1(k["keys"], ta)))
    return P.world()


_DIEM = {}


def diem_duc(J, img, ai, buoc=3):
    """điểm ảnh đục của hình ai, lấy thưa: (tam giác, toạ độ trọng tâm)."""
    if ai in _DIEM:
        return _DIEM[ai]
    uv = A.uv_px(J, img, ai)
    tris = np.array(J["atts"][ai]["tris"]).reshape(-1, 3)
    x0, y0 = np.floor(uv.min(0)).astype(int)
    x1, y1 = np.ceil(uv.max(0)).astype(int)
    al = img[max(0, y0):y1, max(0, x0):x1, 3]
    ys, xs = np.nonzero(al[::buoc, ::buoc] > 128)
    pts = np.c_[xs * buoc + max(0, x0) + 0.5, ys * buoc + max(0, y0) + 0.5]
    ti_, bc = [], []
    for i, t in enumerate(tris):
        a, b, c = uv[t]
        M = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        if abs(np.linalg.det(M)) < 1e-9 or not len(pts):
            continue
        lam = np.linalg.solve(M, (pts - a).T).T
        ok = (lam[:, 0] >= -1e-6) & (lam[:, 1] >= -1e-6) & (lam.sum(1) <= 1 + 1e-6)
        for l in lam[ok]:
            ti_.append(i)
            bc.append((1 - l[0] - l[1], l[0], l[1]))
        pts = pts[~ok]
    _DIEM[ai] = (tris, np.array(ti_, int), np.array(bc, float).reshape(-1, 3))
    return _DIEM[ai]


def duc_tg(J, img, P, chi=None):
    """điểm đục của mọi hình đang hiện (thế giới); chi: chỉ các slot có tên trong tập này."""
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05 or (chi is not None and J["slots"][s]["name"] not in chi):
            continue
        tris, ti_, bc = diem_duc(J, img, a)
        if not len(ti_):
            continue
        res.append((V[tris[ti_]] * bc[:, :, None]).sum(1))
    return np.vstack(res) if res else np.zeros((0, 2))


# ---------------------------------------------------------------- đo
TRUONG = ("wuqi", "wuqi_t")
NGON = ("shouzhiR_01", "shouzhiR_02", "shouzhiR_03", "shouzhiR_04")


def do(J, img, clip, fps=60):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    ts = [i / fps for i in range(int(round(D * fps)) + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
    B = A.bi(J)
    o = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    L = np.array([P.l[:, 2] for P in Ps])
    dl = np.abs(np.diff(L, axis=0))
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    o["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    Wr = np.array([np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0])) for P in Ps])
    det = np.array([P.w[:, 0] * P.w[:, 3] - P.w[:, 1] * P.w[:, 2] for P in Ps])
    dw = np.abs((np.diff(Wr, axis=0) + 180.0) % 360.0 - 180.0)
    lat = (np.sign(det[1:]) != np.sign(det[:-1])) & (np.abs(det[1:]) >= 0.05) & (np.abs(det[:-1]) >= 0.05)
    o["lat_guong"] = int(lat.any(axis=1).sum())
    lat |= (np.abs(det[1:]) < 0.05) | (np.abs(det[:-1]) < 0.05)
    dw = np.where(lat, 0.0, dw)
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    o["goc_tg"] = (float(dw.max()), names[j], ts[i])
    best = (0.0, "", 0.0)
    for k in range(len(Ps) - 1):
        a_, b_ = {(s, a): V for s, a, V, al in Ps[k].items() if al > 0.05}, {(s, a): V for s, a, V, al in Ps[k + 1].items() if al > 0.05}
        for q in set(a_) & set(b_):
            dd = float(np.hypot(*(a_[q] - b_[q]).T).max())
            if dd > best[0]:
                best = (dd, J["slots"][q[0]]["name"], ts[k])
    o["buoc"] = best

    def lech(Pa, Pb):
        da = {(s, a): V for s, a, V, al in Pa.items() if al > 0.05}
        db = {(s, a): V for s, a, V, al in Pb.items() if al > 0.05}
        if set(da) != set(db):
            return float("inf")
        return max([float(np.hypot(*(da[q] - db[q]).T).max()) for q in da] or [0.0])
    o["dau_cuoi"] = lech(Ps[0], Ps[-1])
    o["dau_idle0"] = lech(Ps[0], A.Pose(J).at(A.clip(J, "idle"), 0.0))
    # vật cứng nhiều mảnh: trượng + bốn ngón tay cầm cùng một xương tay (bone45 → bone56): đo góc / chỗ lệch so với idle khung 0
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    if "bone56" in B and "bone45" in B:
        def rel(P):
            a = np.degrees(np.arctan2(P.w[B["bone56"], 2], P.w[B["bone56"], 0]) - np.arctan2(P.w[B["bone45"], 2], P.w[B["bone45"], 0]))
            inv = np.linalg.inv(np.array([[P.w[B["bone45"], 0], P.w[B["bone45"], 1]], [P.w[B["bone45"], 2], P.w[B["bone45"], 3]]]))
            p = inv @ (P.w[B["bone56"], 4:6] - P.w[B["bone45"], 4:6])
            return a, p
        a0, p0 = rel(P0)
        o["truong"] = max((abs((rel(P)[0] - a0 + 180) % 360 - 180), float(np.hypot(*(rel(P)[1] - p0)))) for P in Ps)
    xs0, xs1, ys0, ys1 = [], [], [], []
    tr_thap = []
    for t, P in zip(ts, Ps):
        Pa = tu_the(J, ci, t)
        V = duc_tg(J, img, Pa)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
        Vt = duc_tg(J, img, Pa, chi=set(TRUONG))
        tr_thap.append(float(Vt[:, 1].min()) if len(Vt) else float("nan"))
    Wd = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(Wd.max()), ts[int(np.argmax(Wd))])
    o["cao"] = (float(max(ys1)), ts[int(np.argmax(ys1))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["cham"] = [(t, float(tr_thap[int(round(t * fps))])) for t, n in o["ev"] if n == "cham_dat"]
    o["tr_thap"] = (float(np.nanmin(tr_thap)), ts[int(np.nanargmin(tr_thap))])
    return o


# ---------------------------------------------------------------- GIF + tờ khung
def khung_nhin(J, img, ci, D, fps=30):
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [tu_the(J, ci, t) for t in ts]
    bs = np.array([[V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()] for V in (duc_tg(J, img, P) for P in Ps)])
    h = J["game"]["height"]
    pad = 0.07 * h
    return ts, Ps, (bs[:, 0].min() - pad, min(bs[:, 1].min(), -0.05 * h) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)


def ve(J, img, clip, dang, ra_dir, cao_px=250):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    fps = 30
    n = int(round(D * fps))
    ts, Ps, box = khung_nhin(J, img, ci, D, fps)
    h = J["game"]["height"]
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    f15 = ImageFont.truetype(FONT, 15)
    frames = []
    for t, P in zip(ts, Ps):
        im = A.render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = box[3] * sc
        d.line([(0, gy), (im.width, gy)], fill=(168, 168, 168), width=2)
        txt = f"{dang} {clip} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 3.5 / fps:
                txt += f"  [{nm}]"
        d.text((8, 6), txt, fill=(70, 70, 70), font=f15)
        frames.append(im)
    os.makedirs(ra_dir, exist_ok=True)
    gif = os.path.join(ra_dir, f"{dang}_{clip}.gif")
    seq = frames[:-1]
    seq[0].save(gif, save_all=True, append_images=seq[1:], duration=int(round(1000 / fps)), loop=0, optimize=False)
    sel = [i * n / 12.0 for i in range(12)]
    for te, _ in ev:
        k = int(np.argmin([abs(x - te * fps) for x in sel]))
        sel[k] = te * fps
    sel = sorted(sel)
    tw = frames[0].width
    th0 = frames[0].height
    k = min(1.0, 215.0 / tw)
    tw2, th2 = int(tw * k), int(th0 * k)
    lab = 40
    cot = 6
    sheet = Image.new("RGB", (tw2 * cot, (th2 + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    f13 = ImageFont.truetype(FONT, 13)
    for q, x in enumerate(sel):
        t = x / fps
        P = tu_the(J, ci, t)
        im = A.render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        dd = ImageDraw.Draw(im)
        gy = box[3] * sc
        dd.line([(0, gy), (im.width, gy)], fill=(176, 176, 176), width=2)
        ox, oy = (q % cot) * tw2, (q // cot) * (th2 + lab)
        sheet.paste(im.resize((tw2, th2), Image.LANCZOS), (ox, oy))
        d.text((ox + 4, oy + th2 + 3), f"{clip} {t:.2f}s", fill=(30, 30, 30), font=f13)
        evs = [nm for te, nm in ev if abs(te - t) < 0.5 / fps]
        if evs:
            d.text((ox + 4, oy + th2 + 19), " ".join(evs), fill=(170, 20, 20), font=f13)
    for q in range(1, cot):
        d.line([(q * tw2, 0), (q * tw2, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(ra_dir, f"{dang}_{clip}.png")
    sheet.save(png)
    return gif, png, n


def soi(d, clip, ts, path, to):
    J, img, _ = A.load(path)
    ci = A.clip(J, clip)
    D = J["anims"][ci]["dur"]
    _, _, box = khung_nhin(J, img, ci, D, 15)
    sc = (560 if to else 300) / J["game"]["height"]
    ims = []
    f = ImageFont.truetype(FONT, 16)
    for t in ts:
        im = A.render(J, img, tu_the(J, ci, t), box, sc, bg=BG, ss=2).convert("RGB")
        dr = ImageDraw.Draw(im)
        gy = box[3] * sc
        dr.line([(0, gy), (im.width, gy)], fill=(168, 168, 168), width=2)
        dr.text((6, 4), f"{clip} {t:.2f}s", fill=(40, 40, 40), font=f)
        ims.append(im)
    cot = min(len(ims), 4 if to else 6)
    hang = (len(ims) + cot - 1) // cot
    out = Image.new("RGB", (ims[0].width * cot, ims[0].height * hang), BG)
    for i, im in enumerate(ims):
        out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    os.makedirs(os.path.join(DUNG, "xem"), exist_ok=True)
    p = os.path.join(DUNG, "xem", f"soi_{ten(d)}_{clip}.png")
    out.save(p)
    print(p, out.size)


def kiem(d, path, nop, chi_so):
    _DIEM.clear()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; trượng thấp nhất y "
          f"{di['tr_thap'][0]:.1f}")
    for c in ("win", "lose"):
        o = do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s); bước lật gương bỏ qua: {o['lat_guong']}")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        if "truong" in o:
            print(f"    trượng ↔ bàn tay cầm: lệch góc lớn nhất {o['truong'][0]:.2f}°, lệch chỗ {o['truong'][1]:.2f}")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} "
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); trượng thấp nhất y {o['tr_thap'][0]:.1f} "
              f"(@ {o['tr_thap'][1]:.2f}s); đáy trượng lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if not chi_so:
            gif, png, nf = ve(J, img, c, ten(d), os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem"))
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    to = "--to" in a
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    ds = [int(a[1])] if len(a) > 1 and a[1] in ("1", "2") else [1, 2]
    if cmd == "dung":
        for d in ds:
            dung(d)
    elif cmd == "ghep":
        for d in ds:
            ghep(d, nop)
    elif cmd == "kiem":
        for d in ds:
            p = a[2] if len(a) > 2 else (os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik"))
            kiem(d, p, nop, chi_so)
    elif cmd == "soi":
        d = ds[0]
        p = a[4] if len(a) > 4 else os.path.join(DUNG, ten(d) + "_ghep.atomik")
        soi(d, a[2], [float(x) for x in a[3].split(",")], p, to)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
