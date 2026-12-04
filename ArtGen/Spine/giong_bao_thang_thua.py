# -*- coding: utf-8 -*-
"""(giong_bao, 2026-12-04) Clip thắng / thua ("win", "lose") của Giông Bão (pháp sư nước, rig phap_su: giong_bao_1, giong_bao_2), theo
ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết trong phap_su.py (win_fn, lose_fn trong clips()); script này dựng, ghép vào bản game, kiểm
và xuất GIF + tờ khung. Phần đo / vẽ chép từ quang_sat_thang_thua.py, thêm phần riêng của pháp sư (chân gậy, bàn tay).

    py -3 -I ArtGen/Spine/giong_bao_thang_thua.py dung
        phap_su.py all (qua khoá "nang", PS_RA = thang_thua/dung/giong_bao_{k}): dựng dạng 2, rồi dạng 1 GỘP bản nhẹ của dạng 2 (xương
        n_*, clip evolve) y như bản trong game → dung/giong_bao_<d>/phap_su_<d>.atomik.
    py -3 -I ArtGen/Spine/giong_bao_thang_thua.py ghep [1|2] [--nop]
        chép CHỈ hai clip win, lose vào file trong Assets (thang_thua/ghep_clip.py) → dung/giong_bao_<d>_ghep.atomik
        (--nop: thang_thua/ra/giong_bao_<d>.atomik, bản nộp).
    py -3 -I ArtGen/Spine/giong_bao_thang_thua.py kiem [1|2] [file] [--nop] [--chi-so]
        trên file đã ghép, tính tư thế đúng như runtime (mo_xe/atomik_dang.py chép AtomikPose.cs; thêm mặt nạ cắt như ClipTris):
        nối vòng (đầu ↔ cuối; win còn so khung 0 idle), góc nhảy 360° mọi xương ở 60 khung/giây (riêng + thế giới), bước dời, bề ngang /
        chiều cao, áo thấp nhất (chìm đất?), CHÂN GẬY (thấp nhất, lúc cham_dat), slot n_* của dạng sau có lộ không; GIF tốc độ thật
        (30 khung/giây, nền xám nhạt, vạch đất) + tờ 12 khung (giờ + sự kiện dưới mỗi khung) → dung/xem_* (--nop: thang_thua/xem/).
"""
import os
import subprocess
import sys

import cv2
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
    return f"giong_bao_{d}"


def file_game(d):
    return os.path.join(FORMS, ten(d), ten(d) + ".atomik")


# ---------------------------------------------------------------- dựng
def dung():
    env = dict(os.environ, PS_RA=os.path.join(DUNG, "giong_bao_{k}"))
    lenh = [sys.executable, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", sys.executable, "-I", os.path.join(HERE, "phap_su.py"), "all"]
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"dựng lỗi ({r.returncode})")


def ghep(d, nop):
    import ghep_clip
    moi = os.path.join(DUNG, ten(d), f"phap_su_{d}.atomik")
    ra = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    ghep_clip.main([file_game(d), moi, ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- tư thế + mặt nạ cắt (như AtomikPose.ClipTris)
def mat_na(J, P):
    out = []
    for m in J.get("masks") or []:
        v = np.array(m["verts"], float).reshape(-1, 2)
        a, b, c, d_, x, y = P.w[m["bone"]]
        out.append((m["slot"], m["end"], np.c_[a * v[:, 0] + b * v[:, 1] + x, c * v[:, 0] + d_ * v[:, 1] + y]))
    return out


def trong_da_giac(pts, poly):
    n = len(poly)
    area = sum(poly[i, 0] * poly[(i + 1) % n, 1] - poly[(i + 1) % n, 0] * poly[i, 1] for i in range(n))
    o = 1.0 if area >= 0 else -1.0
    ok = np.ones(len(pts), bool)
    for i in range(n):
        e, f = poly[i], poly[(i + 1) % n]
        dx, dy = (f - e) * o
        ok &= dx * (pts[:, 1] - e[1]) - dy * (pts[:, 0] - e[0]) >= -1e-6
    return ok


def render(J, img, P, box, scale, bg=None, ss=2, bo=()):
    x0, y0, x1, y1 = box
    k = scale * ss
    Wc, Hc = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    acc = np.zeros((Hc, Wc, 4), np.float32)
    tex = img.astype(np.float32) / 255.0
    tex[..., :3] *= tex[..., 3:4]
    mk = []
    for s0, s1, poly in mat_na(J, P):
        m = np.zeros((Hc, Wc), np.float32)
        q = np.c_[(poly[:, 0] - x0) * k, (y1 - poly[:, 1]) * k]
        q = np.clip(q, -1e5, 1e5)
        cv2.fillPoly(m, [np.round(q * 16).astype(np.int64).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
        mk.append((s0, s1, m))
    for s, a, V, al in P.items():
        if s in bo:
            continue
        mm = next((m for s0, s1, m in mk if s0 <= s <= s1), None)
        uv = A.uv_px(J, img, a)
        dst = np.c_[(V[:, 0] - x0) * k, (y1 - V[:, 1]) * k]
        tris = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        for t in tris:
            src_t, dst_t = uv[t].astype(np.float32), dst[t].astype(np.float32)
            r = cv2.boundingRect(dst_t)
            if r[2] <= 0 or r[3] <= 0:
                continue
            rx, ry, rw, rh = r
            rx0, ry0, rx1, ry1 = max(rx, 0), max(ry, 0), min(rx + rw, Wc), min(ry + rh, Hc)
            if rx1 <= rx0 or ry1 <= ry0:
                continue
            M = cv2.getAffineTransform(src_t, dst_t - np.float32([rx, ry]))
            patch = cv2.warpAffine(tex, M, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            mask = np.zeros((rh, rw), np.float32)
            cv2.fillConvexPoly(mask, np.round((dst_t - np.float32([rx, ry])) * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4)
            pm = patch * (mask[..., None] * al)
            pp = pm[ry0 - ry:ry1 - ry, rx0 - rx:rx1 - rx]
            if mm is not None:
                pp = pp * mm[ry0:ry1, rx0:rx1, None]
            sub = acc[ry0:ry1, rx0:rx1]
            sub[:] = pp + sub * (1 - pp[..., 3:4])
    if bg is not None:
        acc = acc + (np.array(list(bg) + [255], np.float32) / 255.0) * (1 - acc[..., 3:4])
        acc[..., 3] = 1.0
    a = np.clip(acc[..., 3:4], 1e-6, 1)
    out = acc.copy()
    out[..., :3] = np.where(acc[..., 3:4] > 0, acc[..., :3] / a, 0)
    im = Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")
    return im.resize((Wc // ss, Hc // ss), Image.LANCZOS) if ss > 1 else im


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


def duc_tg(J, img, P, chi=None, bo=()):
    """điểm đục THẤY ĐƯỢC (đã trừ phần bị mặt nạ cắt) của các hình đang hiện (chi: chỉ các slot này; bo: trừ các slot này), thế giới."""
    mk = mat_na(J, P)
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05 or (chi is not None and s not in chi) or s in bo:
            continue
        tris, ti_, bc = diem_duc(J, img, a)
        if not len(ti_):
            continue
        Q = (V[tris[ti_]] * bc[:, :, None]).sum(1)
        for s0, s1, poly in mk:
            if s0 <= s <= s1:
                Q = Q[trong_da_giac(Q, poly)]
        if len(Q):
            res.append(Q)
    return np.vstack(res) if res else np.zeros((0, 2))


def chan_gay(J):
    """(slot gậy, chỉ số đỉnh chân gậy): đỉnh thấp nhất của lưới gậy ở dáng gốc."""
    sg = A.si(J)["gay"]
    P = A.Pose(J).at(None, 0.0)
    a = P.att[sg]
    return sg, a, int(np.argmin(P.verts(a)[:, 1]))


# ---------------------------------------------------------------- đo
def do(J, img, clip, fps=60):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    ts = [i / fps for i in range(int(round(D * fps)) + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
    si = A.si(J)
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
    # góc thế giới, bỏ các xương con của gậy đang xoay (gậy xoay cả vòng trong clip thắng: nhảy lớn là đúng)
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
        m = max([float(np.hypot(*(da[q] - db[q]).T).max()) for q in da] or [0.0])
        for (s0, s1, p0), (_, _, p1) in zip(mat_na(J, Pa), mat_na(J, Pb)):
            m = max(m, float(np.hypot(*(p0 - p1).T).max()) if np.abs(p0).max() < 5000 else 0.0)
        return m
    o["dau_cuoi"] = lech(Ps[0], Ps[-1])
    o["dau_idle0"] = lech(Ps[0], A.Pose(J).at(A.clip(J, "idle"), 0.0))
    n_hien = [J["slots"][s]["name"] for P in Ps for s, a, V, al in P.items() if J["slots"][s]["name"].startswith("n_")]
    o["n_hien"] = sorted(set(n_hien))
    ao = {si[n] for n in ("ao", "choang", "vat", "tay_t")}
    xs0, xs1, ys0, ys1, ya = [], [], [], [], []
    for P in Ps:
        V = duc_tg(J, img, P)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
        ya.append(duc_tg(J, img, P, chi=ao)[:, 1].min())
    Wd = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(Wd.max()), ts[int(np.argmax(Wd))])
    o["cao"] = (float(max(ys1)), ts[int(np.argmax(ys1))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["ao_thap"] = (float(min(ya)), ts[int(np.argmin(ya))])
    o["ao_thap_idle0"] = float(duc_tg(J, img, A.Pose(J).at(A.clip(J, "idle"), 0.0), chi=ao)[:, 1].min())
    sg, ag, vi = chan_gay(J)
    yc = np.array([P.verts(ag)[vi, 1] for P in Ps])
    o["chan_gay_thap"] = (float(yc.min()), ts[int(np.argmin(yc))])
    o["chan_gay_cham"] = [(t, float(yc[int(round(t * fps))])) for t, n in o["ev"] if n == "cham_dat"]
    o["chan_gay_idle0"] = float(A.Pose(J).at(A.clip(J, "idle"), 0.0).verts(ag)[vi, 1])
    return o


# ---------------------------------------------------------------- GIF + tờ khung
def ve(J, img, clip, dang, ra_dir, cao_px=250):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    bs = np.array([[V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()] for V in (duc_tg(J, img, P) for P in Ps)])
    h = J["game"]["height"]
    pad = 0.07 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), -0.05 * h) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    f15 = ImageFont.truetype(FONT, 15)
    frames = []
    for t, P in zip(ts, Ps):
        im = render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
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
        P = A.Pose(J).at(ci, t)
        im = render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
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


def kiem(d, path, nop, chi_so):
    _DIEM.clear()
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao")
    for c in ("win", "lose"):
        o = do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s); bước lật gương bỏ qua: {o['lat_guong']}")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} "
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s)")
        print(f"    áo (áo dài, áo choàng, vạt, tay áo) thấp nhất y {o['ao_thap'][0]:.1f} (@ {o['ao_thap'][1]:.2f}s; idle khung 0: "
              f"{o['ao_thap_idle0']:.1f}); chân gậy thấp nhất y {o['chan_gay_thap'][0]:.1f} (@ {o['chan_gay_thap'][1]:.2f}s; idle khung 0: "
              f"{o['chan_gay_idle0']:.1f}); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['chan_gay_cham']]}")
        print(f"    slot dạng sau (n_*) hiện: {o['n_hien'] or 'không'}")
        if not chi_so:
            gif, png, nf = ve(J, img, c, ten(d), os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem"))
            print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    ds = [int(a[1])] if len(a) > 1 and a[1] in ("1", "2") else [1, 2]
    if cmd == "dung":
        dung()
    elif cmd == "ghep":
        for d in ds:
            ghep(d, nop)
    elif cmd == "kiem":
        for d in ds:
            p = a[2] if len(a) > 2 else (os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik"))
            kiem(d, p, nop, chi_so)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
