# -*- coding: utf-8 -*-
"""(rua_nui / Sa Trùng, 2026-12-04) Clip thắng / thua ("win", "lose") của Sa Trùng Nhi (sau_dat_non) và Sa Trùng (sau_dat_1), theo
ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết trong sau_dat_rig.py (lam_clip: f_win, f_lose); script này dựng, gộp tiến hoá, ghép vào bản
game, kiểm và xuất GIF + tờ khung (khung sườn theo quang_sat_thang_thua.py).

    py -3 -I ArtGen/Spine/sau_dat_thang_thua.py dung [non|1]
        dựng rig (sau_dat_rig.py qua khoá "nang"; dạng 1: SD_DANG=non) → thang_thua/dung/<dạng>/. Dạng 1 trong game là bản GỘP dạng 2 +
        evolve (quai/doi_sau_dat.py dang_1 → doi_tho5_dang2.th: xương / slot / hình n_* nối sau): gộp lại y như vậy, dạng 2 lấy ĐÚNG file
        trong Assets (chỉ đọc) → dung/sau_dat_non/sau_dat_non_th.atomik (đã soát: bản gộp lại trùng từng byte file game trước khi thêm clip).
    py -3 -I ArtGen/Spine/sau_dat_thang_thua.py ghep [non|1] [--nop]
        chép CHỈ hai clip win, lose vào file trong Assets (thang_thua/ghep_clip.py) → dung/<dạng>_ghep.atomik
        (--nop: thang_thua/ra/<dạng>.atomik, bản nộp).
    py -3 -I ArtGen/Spine/sau_dat_thang_thua.py kiem [non|1] [file] [--nop] [--chi-so]
        trên file đã ghép, tư thế tính đúng như runtime (mo_xe/atomik_dang.py chép AtomikPose.cs; thêm mặt nạ đất như ClipTris): nối vòng
        (đầu ↔ cuối; win so cả khung 0 idle của file game), góc nhảy 360° mọi xương ở 60 khung/giây (riêng + thế giới), bước dời, độ GIÃN
        (khúc chuỗi thân so với khung 0 idle; cạnh tam giác mảnh thân / đầu / hàm), độ há hàm so với các clip đã duyệt, bề ngang / chiều cao,
        đáy lúc cham_dat; GIF tốc độ thật (25 khung/giây = 40 ms, đúng nhịp GIF; nền xám nhạt, vạch đất) + tờ 12 khung (giờ + sự kiện dưới
        mỗi khung) → dung/xem/ (--nop: thang_thua/xem/<dạng>_win.gif …).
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
DANG = {"non": "sau_dat_non", "1": "sau_dat_1"}
XICH = ("bone6", "bone7", "bone8", "bone9", "bone10", "bone11", "bone16")
NHOM = {"khúc thân": tuple(f"P_bozi_{k:02d}" for k in range(1, 11)), "lót thân": ("than_lot",),
        "đầu": ("P_shange", "P_xiae_01", "P_jiao_07", "P_jiao_09"), "lòng miệng": ("P_xiae_02",)}


def file_game(ten):
    return os.path.join(FORMS, ten, ten + ".atomik")


# ---------------------------------------------------------------- dựng
def dung(d):
    ten = DANG[d]
    ra = os.path.join(DUNG, ten)
    env = dict(os.environ, SD_RA=ra)
    env.pop("SD_DANG", None)
    if d == "non":
        env["SD_DANG"] = "non"
    lenh = [sys.executable, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", sys.executable, "-I",
            os.path.join(HERE, "sau_dat_rig.py")]
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"dựng {ten} lỗi ({r.returncode})")
    if d == "non":
        sys.path.insert(0, os.path.join(HERE, "quai"))
        import doi_tho5_dang2 as T2
        T2.TUONG2["rua_nui"] = ("sau_dat_non", "sau_dat_1", "Sa Trùng", 0.85, 1.1)      # như quai/doi_sau_dat.py dang_1
        cho = {"sau_dat_non": ra, "sau_dat_1": os.path.dirname(file_game("sau_dat_1"))}  # dạng 2: bản game, chỉ đọc
        T2.rig = lambda ma: cho[ma]
        T2.th("rua_nui")


def ghep(d, nop):
    import ghep_clip
    ten = DANG[d]
    moi = os.path.join(DUNG, ten, ten + ("_th" if d == "non" else "") + ".atomik")
    ra = os.path.join(TT, "ra", ten + ".atomik") if nop else os.path.join(DUNG, ten + "_ghep.atomik")
    ghep_clip.main([file_game(ten), moi, ra, "win", "lose"])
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
    """như atomik_dang.render, thêm mặt nạ cắt."""
    x0, y0, x1, y1 = box
    k = scale * ss
    Wc, Hc = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    acc = np.zeros((Hc, Wc, 4), np.float32)
    tex = img.astype(np.float32) / 255.0
    tex[..., :3] *= tex[..., 3:4]
    mk = []
    for s0, s1, poly in mat_na(J, P):
        m = np.zeros((Hc, Wc), np.float32)
        q = np.clip(np.c_[(poly[:, 0] - x0) * k, (y1 - poly[:, 1]) * k], -1e5, 1e5)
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
            rx, ry, rw, rh = cv2.boundingRect(dst_t)
            if rw <= 0 or rh <= 0:
                continue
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
        for l_ in lam[ok]:
            ti_.append(i)
            bc.append((1 - l_[0] - l_[1], l_[0], l_[1]))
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
def canh(J, P, ai):
    """độ dài mọi cạnh tam giác của hình ai ở tư thế P."""
    V = P.verts(ai)
    t = np.array(J["atts"][ai]["tris"]).reshape(-1, 3)
    return np.hypot(*(V[t] - V[np.roll(t, -1, 1)]).reshape(-1, 2).T)


def goc_ham(J, P):
    """độ há hàm (độ): góc thế giới hàm bone13 so với sọ bone12, trừ ở khung 0 idle (âm = há)."""
    B = A.bi(J)
    g = lambda b: np.degrees(np.arctan2(P.w[B[b], 2], P.w[B[b], 0]))  # noqa: E731
    return (g("bone13") - g("bone12") + 180.0) % 360.0 - 180.0


def do(J, img, clip, fps=60):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    ts = [i / fps for i in range(int(round(D * fps)) + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
    B = A.bi(J)
    S = A.si(J)
    o = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    L = np.array([P.l[:, 2] for P in Ps])
    dl = np.abs(np.diff(L, axis=0))
    i, j = np.unravel_index(int(np.argmax(dl)), dl.shape)
    o["goc_khoa"] = (float(dl.max()), names[j], ts[i])
    Wr = np.array([np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0])) for P in Ps])
    det = np.array([P.w[:, 0] * P.w[:, 3] - P.w[:, 1] * P.w[:, 2] for P in Ps])
    dw = np.abs((np.diff(Wr, axis=0) + 180.0) % 360.0 - 180.0)
    lat = (np.abs(det[1:]) < 0.05) | (np.abs(det[:-1]) < 0.05)
    dw = np.where(lat, 0.0, dw)
    i, j = np.unravel_index(int(np.argmax(dw)), dw.shape)
    o["goc_tg"] = (float(dw.max()), names[j], ts[i])
    best = (0.0, "", 0.0)
    for k in range(len(Ps) - 1):
        a_ = {(s, a): V for s, a, V, al in Ps[k].items() if al > 0.05}
        b_ = {(s, a): V for s, a, V, al in Ps[k + 1].items() if al > 0.05}
        for q in set(a_) & set(b_):
            dd = float(np.hypot(*(a_[q] - b_[q]).T).max())
            if dd > best[0]:
                best = (dd, J["slots"][q[0]]["name"], ts[k])
    o["buoc"] = best
    Pi0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)

    def lech(Pa, Pb):
        da = {(s, a): V for s, a, V, al in Pa.items() if al > 0.05}
        db = {(s, a): V for s, a, V, al in Pb.items() if al > 0.05}
        if set(da) != set(db):
            return float("inf")
        m = max([float(np.hypot(*(da[q] - db[q]).T).max()) for q in da] or [0.0])
        for (_, _, p0), (_, _, p1) in zip(mat_na(J, Pa), mat_na(J, Pb)):
            m = max(m, float(np.hypot(*(p0 - p1).T).max()))
        return m
    o["dau_cuoi"] = lech(Ps[0], Ps[-1])
    o["dau_idle0"] = lech(Ps[0], Pi0)
    # giãn: khúc chuỗi thân (khoảng cách hai gốc xương liền) và cạnh tam giác mảnh thân / đầu, so với khung 0 idle
    seg = lambda P: np.array([np.hypot(*(P.w[B[XICH[q + 1]], 4:] - P.w[B[XICH[q]], 4:])) for q in range(len(XICH) - 1)])  # noqa: E731
    s0 = seg(Pi0)
    r = np.array([seg(P) / s0 for P in Ps])
    o["khuc"] = (float(r.max()), float(r.min()), ts[int(np.argmax(r.max(1)))])
    gian = {}
    for nhom, ds in NHOM.items():
        mx = (0.0, "", 0.0)
        for sn in ds:
            if sn not in S:
                continue
            ai = Pi0.att[S[sn]]
            if ai < 0:
                continue
            e0 = canh(J, Pi0, ai)
            ok = e0 > 4.0
            for P, t in zip(Ps[::3], ts[::3]):
                q = float(np.percentile(canh(J, P, ai)[ok] / e0[ok], 99))
                if q > mx[0]:
                    mx = (q, sn, t)
        gian[nhom] = mx
    o["gian"] = gian
    gh = np.array([goc_ham(J, P) for P in Ps]) - goc_ham(J, Pi0)
    o["ham"] = (float(gh.min()), ts[int(np.argmin(gh))], float(gh.max()), ts[int(np.argmax(gh))])
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = duc_tg(J, img, P)
        if not len(V):                                        # khung trống (appear, die): bỏ
            V = np.zeros((1, 2))
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    Wd = np.array(xs1) - np.array(xs0)
    Hd = np.array(ys1) - np.array(ys0)
    o["ngang"] = (float(Wd.max()), ts[int(np.argmax(Wd))])
    o["ti_ngang"] = float((Wd / Hd).max())
    o["cao"] = (float(max(ys1)), ts[int(np.argmax(ys1))], float(min(ys1)), ts[int(np.argmin(ys1))])
    o["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    o["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, n in o["ev"] if n == "cham_dat"]
    return o


def ham_clip_duyet(J):
    """độ há hàm lớn nhất của các clip đã duyệt (so sánh)."""
    out = {}
    g0 = goc_ham(J, A.Pose(J).at(A.clip(J, "idle"), 0.0))
    for c in ("appear", "attack", "cast", "skill"):
        ci = A.clip(J, c)
        D = J["anims"][ci]["dur"]
        out[c] = min(goc_ham(J, A.Pose(J).at(ci, t)) - g0 for t in np.arange(0, D, 1 / 30))
    return out


# ---------------------------------------------------------------- GIF + tờ khung
def ve(J, img, clip, ten, ra_dir, cao_px=250):
    ci = A.clip(J, clip)
    c = J["anims"][ci]
    D = c["dur"]
    fps = 25
    n = int(round(D * fps))
    ts = [i / fps for i in range(n)]                         # lặp: khung cuối (= khung đầu) bỏ
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    bs = np.array([[V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()] for V in (duc_tg(J, img, P) for P in Ps)])
    h = J["game"]["height"]
    pad = 0.06 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), -0.04 * h) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    f15 = ImageFont.truetype(FONT, 15)
    gy = box[3] * sc
    frames = []
    for t, P in zip(ts, Ps):
        im = render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        d = ImageDraw.Draw(im)
        d.line([(0, gy), (im.width, gy)], fill=(168, 168, 168), width=2)
        txt = f"{ten} {clip} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 3.5 / fps:
                txt += f"  [{nm}]"
        d.text((8, 6), txt, fill=(70, 70, 70), font=f15)
        frames.append(im)
    os.makedirs(ra_dir, exist_ok=True)
    gif = os.path.join(ra_dir, f"{ten}_{clip}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=1000 // fps, loop=0, optimize=False, disposal=1)
    # tờ 12 khung đều trên [0, D); khung gần mỗi sự kiện thay bằng đúng giờ sự kiện; dưới mỗi khung: giờ + sự kiện (như mẫu Tí Tách)
    sel = [i * D / 12.0 for i in range(12)]
    for te, _ in ev:
        k = int(np.argmin([abs(x - te) for x in sel]))
        sel[k] = te
    sel = sorted(sel)
    tw, th0 = frames[0].size
    k = min(1.0, 215.0 / tw)
    tw2, th2 = int(tw * k), int(th0 * k)
    lab = 40
    cot = 6
    sheet = Image.new("RGB", (tw2 * cot, (th2 + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    f13 = ImageFont.truetype(FONT, 13)
    for q, t in enumerate(sel):
        im = render(J, img, A.Pose(J).at(ci, t), box, sc, bg=BG, ss=2).convert("RGB")
        ImageDraw.Draw(im).line([(0, gy), (im.width, gy)], fill=(176, 176, 176), width=2)
        ox, oy = (q % cot) * tw2, (q // cot) * (th2 + lab)
        sheet.paste(im.resize((tw2, th2), Image.LANCZOS), (ox, oy))
        d.text((ox + 4, oy + th2 + 3), f"{clip} {t:.2f}s", fill=(30, 30, 30), font=f13)
        evs = [nm for te, nm in ev if abs(te - t) < 1e-6]
        if evs:
            d.text((ox + 4, oy + th2 + 19), " ".join(evs), fill=(170, 20, 20), font=f13)
    for q in range(1, cot):
        d.line([(q * tw2, 0), (q * tw2, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(ra_dir, f"{ten}_{clip}.png")
    sheet.save(png)
    return gif, png, n


def kiem(d, path, nop, chi_so):
    _DIEM.clear()
    ten = DANG[d]
    J, img, _ = A.load(path)
    G, _, _ = A.load(file_game(ten))
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    # file ghép: mọi thứ ngoài win / lose trùng file game
    giu = all(J[k] == G[k] for k in G if k != "anims") and [c for c in J["anims"] if c["name"] not in ("win", "lose")] == G["anims"]
    print(f"  ngoài win / lose trùng file game: {giu}")
    hd = ham_clip_duyet(J)
    print("  há hàm lớn nhất các clip đã duyệt (độ, âm = há):", {k: round(v, 1) for k, v in hd.items()})
    di = do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; "
          f"giãn khúc {di['khuc'][0]:.3f}; cạnh " + ", ".join(f"{k} {v[0]:.2f}" for k, v in di["gian"].items()))
    for c in ("win", "lose"):
        o = do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else
                                                                     f"; khung đầu cách khung 0 idle {o['dau_idle0']:.0f} (dáng xìu)"))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    giãn khúc chuỗi thân so với khung 0 idle: {o['khuc'][1]:.3f} … {o['khuc'][0]:.3f} (@ {o['khuc'][2]:.2f}s); cạnh tam giác "
              "(phân vị 99, so với khung 0 idle): " + ", ".join(f"{k} {v[0]:.2f} ({v[1]} @ {v[2]:.2f}s)" for k, v in o["gian"].items()))
        print(f"    hàm so với khung 0 idle: há nhất {o['ham'][0]:.1f}° (@ {o['ham'][1]:.2f}s), khép nhất {o['ham'][2]:+.1f}° (@ {o['ham'][3]:.2f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao game (@ {o['ngang'][1]:.2f}s), ngang / cao khung "
              f"≤ {o['ti_ngang']:.2f}; đỉnh y {o['cao'][2]:.0f} … {o['cao'][0]:.0f} (cao nhất @ {o['cao'][1]:.2f}s, thấp nhất @ {o['cao'][3]:.2f}s); "
              f"đáy {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if not chi_so:
            gif, png, nf = ve(J, img, c, ten, os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem"))
            print(f"    {gif} ({nf} khung, 40 ms) | {png}")


def main(a):
    nop = "--nop" in a
    chi_so = "--chi-so" in a
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    ds = [a[1]] if len(a) > 1 and a[1] in DANG else list(DANG)
    if cmd == "dung":
        for d in ds:
            dung(d)
    elif cmd == "ghep":
        for d in ds:
            ghep(d, nop)
    elif cmd == "kiem":
        for d in ds:
            p = a[2] if len(a) > 2 else (os.path.join(TT, "ra", DANG[d] + ".atomik") if nop else os.path.join(DUNG, DANG[d] + "_ghep.atomik"))
            kiem(d, p, nop, chi_so)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
