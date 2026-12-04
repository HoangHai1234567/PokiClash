# -*- coding: utf-8 -*-
"""(quang_sat, 2026-12-04) Clip thắng / thua ("win", "lose") của Thiết Khoáng (bo_ngua: quang_sat_1, quang_sat_2), theo
ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết trong quang_sat_rig.py (f_win, f_lose); script này dựng, gộp tiến hoá, ghép vào bản game,
kiểm và xuất GIF + tờ khung.

    py -3 -I ArtGen/Spine/quang_sat_thang_thua.py dung [1|2]
        dựng rig (quang_sat_rig.py, qua khoá "nang") → thang_thua/dung/quang_sat_<d>/. Dạng 1 trong game là bản GỘP dạng 2 + evolve
        (quai/doi_quang_sat.py th: xương / slot / hình n_* nối sau): gộp lại y như vậy (dạng 2 lấy file trong Assets) →
        dung/quang_sat_1/quang_sat_1_th.atomik, để tên xương / slot / hình trùng bản game.
    py -3 -I ArtGen/Spine/quang_sat_thang_thua.py ghep [1|2] [--nop]
        chép CHỈ hai clip win, lose vào file trong Assets (thang_thua/ghep_clip.py) → dung/quang_sat_<d>_ghep.atomik
        (--nop: thang_thua/ra/quang_sat_<d>.atomik, bản nộp).
    py -3 -I ArtGen/Spine/quang_sat_thang_thua.py kiem [1|2] [file] [--nop] [--chi-so]
        trên file đã ghép, tính tư thế đúng như runtime (mo_xe/atomik_dang.py chép AtomikPose.cs; thêm mặt nạ cắt như ClipTris):
        nối vòng (đầu ↔ cuối; win còn so khung 0 idle), góc nhảy 360° mọi xương ở 60 khung/giây (riêng + thế giới; bước lật gương của
        cú xoay tít bỏ qua và đếm riêng), bước dời, bề ngang / chiều cao, điểm thấp nhất lúc cham_dat; GIF tốc độ thật (30 khung/giây,
        nền xám nhạt, vạch đất) + tờ 12 khung (giờ + sự kiện dưới mỗi khung) → dung/xem_* (--nop: thang_thua/xem/<dạng>_win.gif …).
"""
import math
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
    return f"quang_sat_{d}"


def file_game(d):
    return os.path.join(FORMS, ten(d), ten(d) + ".atomik")


# ---------------------------------------------------------------- dựng
def dung(d):
    ra = os.path.join(DUNG, ten(d))
    env = dict(os.environ, QS_DANG=str(d), QS_RA=ra)
    lenh = [sys.executable, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", sys.executable, "-I",
            os.path.join(HERE, "quang_sat_rig.py")]
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"dựng dạng {d} lỗi ({r.returncode})")
    if d == 1:
        sys.path.insert(0, os.path.join(HERE, "quai"))
        import doi_quang_sat as Q
        Q.RIG1 = ra                                       # dạng 1 vừa dựng (có win, lose)
        Q.RIG2 = os.path.dirname(file_game(2))            # dạng 2 đúng bản đang chạy trong game (chỉ đọc)
        Q.th()


def ghep(d, nop):
    import ghep_clip
    moi = os.path.join(DUNG, ten(d), ten(d) + ("_th" if d == 1 else "") + ".atomik")
    ra = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    ghep_clip.main([file_game(d), moi, ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- tư thế + mặt nạ cắt (như AtomikPose.ClipTris)
def mat_na(J, P):
    """[(slot đầu, slot cuối, đa giác thế giới)] của mọi mặt nạ."""
    out = []
    for m in J.get("masks") or []:
        v = np.array(m["verts"], float).reshape(-1, 2)
        a, b, c, d_, x, y = P.w[m["bone"]]
        out.append((m["slot"], m["end"], np.c_[a * v[:, 0] + b * v[:, 1] + x, c * v[:, 0] + d_ * v[:, 1] + y]))
    return out


def trong_da_giac(pts, poly):
    """điểm nào nằm trong đa giác LỒI poly (chiều quay bất kỳ)."""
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
    """như atomik_dang.render, thêm mặt nạ cắt (slot trong khoảng của mặt nạ nhân với đa giác)."""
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


def duc_tg(J, img, P):
    """điểm đục THẤY ĐƯỢC (đã trừ phần bị mặt nạ cắt) của mọi hình đang hiện, thế giới."""
    mk = mat_na(J, P)
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05:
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


# ---------------------------------------------------------------- đo
def do(J, img, clip, fps=60):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    ts = [i / fps for i in range(int(round(D * fps)) + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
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
    lat |= (np.abs(det[1:]) < 0.05) | (np.abs(det[:-1]) < 0.05)            # xương co gần 0 (hố ẩn): góc vô nghĩa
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
        m = max([float(np.hypot(*(da[q] - db[q]).T).max()) for q in da] or [0.0])
        for (s0, s1, p0), (_, _, p1) in zip(mat_na(J, Pa), mat_na(J, Pb)):
            m = max(m, float(np.hypot(*(p0 - p1).T).max()) if np.abs(p0).max() < 5000 else 0.0)
        return m
    o["dau_cuoi"] = lech(Ps[0], Ps[-1])
    o["dau_idle0"] = lech(Ps[0], A.Pose(J).at(A.clip(J, "idle"), 0.0))
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = duc_tg(J, img, P)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    Wd = np.array(xs1) - np.array(xs0)
    o["ngang"] = (float(Wd.max()), ts[int(np.argmax(Wd))])
    o["cao"] = (float(max(ys1)), ts[int(np.argmax(ys1))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, n in o["ev"] if n == "cham_dat"]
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
    seq = frames[:-1]                       # khung cuối = khung đầu: bỏ cho vòng lặp đều
    seq[0].save(gif, save_all=True, append_images=seq[1:], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ 12 khung đều trên [0, D), khung gần mỗi sự kiện thay bằng đúng giờ sự kiện; dưới mỗi khung: giờ + sự kiện (như mẫu Tí Tách)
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
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: "
              f"{[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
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
        for d in ds:
            dung(d)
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
