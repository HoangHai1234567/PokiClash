# -*- coding: utf-8 -*-
"""(Hàn Ngạc / han_ngac, rig rong_vay, 2026-12-04) Clip thắng / thua "win", "lose" cho hai dạng han_ngac_1 (rong_vay_non, rig GỘP TIẾN
HÓA có xương n_*), han_ngac_2 (rong_vay_1). Đặc tả: thang_thua/DAC_TA.md. Hai clip viết ở tầng điều khiển của rig gốc trong
rong_vay_clip.py (win, lose) như các clip rv_* khác; runtime Spine thật nướng ra <scan>/sample_moi.json; rong_vay_rig.py dùng như clip
của họ (CLIPS: ("win", "rv_win"), ("lose", "rv_lose")).

    py -3 -I ArtGen/Spine/han_ngac_tt.py dung      nướng (rong_vay_clip.py mau, khoá chrome) rồi dựng hai dạng → thang_thua/dung/<dạng>/
                                                  (RV_RA; dạng 1 dựng bằng RV_DANG=non: script tự gộp dạng 2 bản nhẹ + clip evolve)
    py -3 -I ArtGen/Spine/han_ngac_tt.py ghep      ghép CHỈ win + lose vào file đang dùng trong Assets → thang_thua/ra/<dạng>.atomik
    py -3 -I ArtGen/Spine/han_ngac_tt.py kiem [dạng ...] [--chi-so]
        trên file ĐÃ GHÉP (tư thế tính bằng mo_xe/atomik_dang.py = chép AtomikPose.cs; slot n_* ẩn): nối vòng (khung đầu / cuối, win so
        khung 0 idle), góc nhảy 60 khung/giây (khoá + thế giới), bước dời, khung bao theo điểm đục (ngang / cao so với cao game), điểm
        thấp nhất lúc cham_dat, độ giãn cạnh lưới từng mảnh so với mức lớn nhất của các clip sẵn có, mỏ dưới dính bản lề (gốc xương
        bone11 trong hệ đầu); GIF tốc độ thật 25 khung/giây + tờ 12 khung → thang_thua/xem/<dạng>_win|lose.gif|png
    py -3 -I ArtGen/Spine/han_ngac_tt.py het       dung + ghep + kiem
    thêm --thu: ghép / GIF / tờ khung ghi vào thang_thua/dung/_thu_han_ngac (bản thử, không đè bản nộp trong ra/, xem/)
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402

PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
TT = os.path.join(HERE, "thang_thua")
DUNG = os.path.join(TT, "dung")
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
# dạng → (RV_DANG, tên file dựng)
DANG = {"han_ngac_1": ("non", "rong_vay_non"), "han_ngac_2": ("", "rong_vay_1")}
BG_GIF = (214, 214, 214)
BG_TO = (204, 204, 204)
FONT = "C:/Windows/Fonts/arial.ttf"
FPS = 25
THU = "--thu" in sys.argv


def assets(d):
    return os.path.join(FORMS, d, d + ".atomik")


def ra_dir():
    return os.path.join(DUNG, "_thu_han_ngac") if THU else os.path.join(TT, "ra")


def xem_dir():
    return os.path.join(DUNG, "_thu_han_ngac") if THU else os.path.join(TT, "xem")


def dung():
    py = ["py", "-3", "-I"]
    khoa = os.path.join(HERE, "quai", "khoa.py")
    print("== nướng rv_* (runtime Spine thật)", flush=True)
    subprocess.run(py + [khoa, "chrome", "--"] + py + [os.path.join(HERE, "rong_vay_clip.py"), "mau"], check=True)
    for d, (dg, _) in DANG.items():
        env = dict(os.environ)
        env["RV_RA"] = os.path.join(DUNG, d)
        env["RV_DANG"] = dg
        os.makedirs(env["RV_RA"], exist_ok=True)
        print(f"== dựng {d}", flush=True)
        with open(os.path.join(env["RV_RA"], "log.txt"), "w", encoding="utf-8") as lg:
            subprocess.run(py + [khoa, "nang", "--"] + py + [os.path.join(HERE, "rong_vay_rig.py")], env=env, check=True,
                           stdout=lg, stderr=subprocess.STDOUT)
        for ln in open(os.path.join(env["RV_RA"], "log.txt"), encoding="utf-8"):
            if "nối win" in ln or "nối lose" in ln or "dung lượng" in ln:
                print(ln.rstrip())


def ghep():
    os.makedirs(ra_dir(), exist_ok=True)
    for d, (_, f) in DANG.items():
        subprocess.run(["py", "-3", "-I", os.path.join(TT, "ghep_clip.py"), assets(d), os.path.join(DUNG, d, f + ".atomik"),
                        os.path.join(ra_dir(), d + ".atomik"), "win", "lose"], check=True)


# ---------------------------------------------------------------- đo
def an_slot(J):
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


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
    k = (id(J), ai)
    if k in _DIEM:
        return _DIEM[k]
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
    _DIEM[k] = (tris, np.array(ti_, int), np.array(bc_, float).reshape(-1, 3))
    return _DIEM[k]


def duc_tg(J, img, P, bo=()):
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05 or s in bo:
            continue
        tris, ti, bc = diem_duc(J, img, a)
        if len(ti) == 0:
            continue
        res.append((V[tris[ti]] * bc[:, :, None]).sum(1))
    return np.vstack(res)


def gian(J, P, bo):
    """độ giãn cạnh lưới lớn nhất của từng slot so với dáng gốc của hình (đỉnh dáng gốc = tư thế không clip)."""
    if not hasattr(gian, "goc"):
        gian.goc = {}
    if id(J) not in gian.goc:
        P0 = A.Pose(J).at(-1, 0.0)
        gian.goc[id(J)] = {(s, a): V for s, a, V, al in P0.items()}
    G = gian.goc[id(J)]
    out = {}
    for s, a, V, al in P.items():
        if al <= 0.05 or s in bo or (s, a) not in G:
            continue
        tris = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
        e = np.r_[tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]
        V0 = G[(s, a)]
        l0 = np.hypot(*(V0[e[:, 0]] - V0[e[:, 1]]).T)
        l1 = np.hypot(*(V[e[:, 0]] - V[e[:, 1]]).T)
        ok = l0 > 2.0
        out[s] = float((l1[ok] / l0[ok]).max()) if ok.any() else 1.0
    return out


def goc_tg(P):
    return np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0]))


def ban_le(J, P):
    """gốc xương mỏ dưới (bone11) và mỏ trên (bone10) trong hệ xương đầu (tou): bản lề phải đứng yên."""
    bi = A.bi(J)
    a, b, c, d, x, y = P.w[bi["tou"]]
    M = np.linalg.inv(np.array([[a, b, x], [c, d, y], [0, 0, 1.0]]))
    return [tuple((M @ np.array([P.w[bi[n]][4], P.w[bi[n]][5], 1.0]))[:2]) for n in ("bone11", "bone10")]


def do(J, img, ten, fps=60):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    an = an_slot(J)
    out = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
    names = [b["name"] for b in J["bones"]]
    lrot = np.array([P.l[:, 2] for P in Ps])
    wrot = np.array([goc_tg(P) for P in Ps])
    dl = np.abs(np.diff(lrot, axis=0))
    dw = np.abs((np.diff(wrot, axis=0) + 180.0) % 360.0 - 180.0)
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
    out["dau_idle0"] = lech(Ps[0], A.Pose(J).at(A.clip(J, "idle"), 0.0), bo=an)
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps[::2]:
        V = duc_tg(J, img, P, an)
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    W = np.array(xs1) - np.array(xs0)
    H = np.array(ys1) - np.array(ys0)
    out["ngang"] = (float(W.max()), ts[2 * int(np.argmax(W))])
    out["cao"] = (float(np.array(ys1).max()), ts[2 * int(np.argmax(ys1))])
    out["ti_ngang_cao"] = float((W / np.maximum(H, 1)).max())
    out["thap"] = (float(min(ys0)), ts[2 * int(np.argmin(ys0))])
    out["cham"] = []
    for t, nm in out["ev"]:
        if nm == "cham_dat":
            V = duc_tg(J, img, A.Pose(J).at(ci, t), an)
            out["cham"].append((t, float(V[:, 1].min())))
    gg = {}
    for P in Ps[::3]:
        for s, v in gian(J, P, an).items():
            gg[s] = max(gg.get(s, 0.0), v)
    out["gian"] = gg
    bl = np.array([sum(ban_le(J, P), ()) for P in Ps])
    out["ban_le"] = float(np.abs(bl - bl[0]).max())
    return out


def gian_san(J):
    """độ giãn lớn nhất mỗi slot qua các clip SẴN CÓ của file (mốc so)."""
    an = an_slot(J)
    gg = {}
    for c in J["anims"]:
        if c["name"] in ("win", "lose", "evolve", "die", "appear"):
            continue
        ci = A.clip(J, c["name"])
        for t in np.linspace(0, c["dur"], 16):
            for s, v in gian(J, A.Pose(J).at(ci, t), an).items():
                gg[s] = max(gg.get(s, 0.0), v)
    return gg


# ---------------------------------------------------------------- GIF + tờ khung (như rong_cat_tt_xem.py, mẫu Tí Tách)
def cat_chung(ims, bg, le):
    x0 = y0 = 10 ** 9
    x1 = y1 = -1
    for im in ims:
        a = np.abs(np.asarray(im, np.int16) - np.array(bg, np.int16)).sum(2) > 12
        ys, xs = np.nonzero(a)
        if len(xs):
            x0, x1, y0, y1 = min(x0, xs.min()), max(x1, xs.max()), min(y0, ys.min()), max(y1, ys.max())
    W, H = ims[0].size
    b = (max(0, x0 - le), max(0, y0 - le), min(W, x1 + le + 1), min(H, y1 + le + 1))
    return [im.crop(b) for im in ims]


def ve(J, img, ten, dang, cao_gif=300, cao_to=230):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    n = int(round(D * FPS))
    ts = [i / FPS for i in range(n)]                     # lặp: bỏ khung cuối (trùng khung đầu)
    t12 = [i * D / 12 for i in range(12)]
    Ps = {t: A.Pose(J).at(ci, t) for t in ts + t12}
    bs = []
    for P in Ps.values():
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.04 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_gif / h
    frames = [A.render(J, img, Ps[t], box, sc, bg=BG_GIF, ss=2, only=only).convert("RGB") for t in ts]
    frames = cat_chung(frames, BG_GIF, 10)
    os.makedirs(xem_dir(), exist_ok=True)
    gif = os.path.join(xem_dir(), f"{dang}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=1000 // FPS, loop=0, optimize=False, disposal=1)
    sc2 = cao_to / h
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    cells = [A.render(J, img, Ps[t], box, sc2, bg=BG_TO, ss=2, only=only).convert("RGB") for t in t12]
    cells = cat_chung(cells, BG_TO, 8)
    cw, chh = cells[0].size
    lab = 44
    font = ImageFont.truetype(FONT, 13)
    sheet = Image.new("RGB", (cw * 6, (chh + lab) * 2), BG_TO)
    d = ImageDraw.Draw(sheet)
    gan = {}
    for te, e in ev:
        q = min(range(12), key=lambda i: abs(t12[i] - te))
        gan.setdefault(q, []).append(f"{e} {te:.2f}s")
    for q, (t, im) in enumerate(zip(t12, cells)):
        x, y = (q % 6) * cw, (q // 6) * (chh + lab)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + chh + 4), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=font)
        if q in gan:
            d.text((x + 4, y + chh + 21), ", ".join(gan[q]), fill=(170, 0, 0), font=font)
    for q in range(1, 6):
        d.line([(q * cw, 0), (q * cw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(xem_dir(), f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames)


def kiem(dangs, chi_so=False):
    for d in dangs:
        J, img, _ = A.load(os.path.join(ra_dir(), d + ".atomik"))
        h = J["game"]["height"]
        san = gian_san(J)
        print(f"== {d} (cao game {h:.0f})")
        for ten in ("win", "lose"):
            o = do(J, img, ten)
            print(f"  {ten} {o['dur']:.2f} s, sự kiện {[(round(t, 2), n) for t, n in o['ev']]}")
            print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" + (
                f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}" if ten == "win" else ""))
            print(f"    góc nhảy (60 k/s): khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.2f}s), "
                  f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.2f}s)")
            print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.2f}s) = {o['buoc'][0] / h * 100:.1f}% cao")
            print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} cao (@ {o['ngang'][1]:.2f}s); đỉnh cao nhất "
                  f"{o['cao'][0]:.0f} = {o['cao'][0] / h:.2f} cao (@ {o['cao'][1]:.2f}s); thấp nhất {o['thap'][0]:.0f} (@ {o['thap'][1]:.2f}s)")
            for t, y in o["cham"]:
                print(f"    cham_dat @ {t:.2f}s: điểm thấp nhất {y:.0f} (đất = 0)")
            vuot = [(s, v, san.get(s, 1.0)) for s, v in o["gian"].items() if v > san.get(s, 1.0) * 1.10 and v > 1.10]
            sl = J["slots"]
            print(f"    giãn lưới: lớn nhất {max(o['gian'].values()):.2f} ({sl[max(o['gian'], key=o['gian'].get)]['name']}); "
                  + ("vượt clip sẵn có > 10 %: " + ", ".join(f"{sl[s]['name']} {v:.2f} (sẵn {m:.2f})" for s, v, m in vuot) if vuot
                     else "không mảnh nào giãn quá clip sẵn có 10 %"))
            print(f"    bản lề mỏ (gốc bone10 / bone11 trong hệ đầu) xê dịch tối đa {o['ban_le']:.4f}")
            if not chi_so:
                gif, png, nf = ve(J, img, ten, d)
                print(f"    {gif} ({nf} khung, {1000 // FPS} ms) | {png}")


def main(a):
    a = [x for x in a if x != "--thu"]
    lenh = a[0] if a else "het"
    rest = [x for x in a[1:] if not x.startswith("--")]
    if lenh in ("dung", "het"):
        dung()
    if lenh in ("ghep", "het"):
        ghep()
    if lenh in ("kiem", "het"):
        kiem(rest or list(DANG), chi_so="--chi-so" in a)


if __name__ == "__main__":
    main(sys.argv[1:])
