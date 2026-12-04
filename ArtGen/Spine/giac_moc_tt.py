# -*- coding: utf-8 -*-
"""(moc_tinh / Giác Mộc, 2026-12-04) Clip thắng / thua ("win", "lose") của giac_moc_1 (rig gộp tiến hoá giac_moc_non) và giac_moc_2
(rig giac_moc_1), theo ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết ở tầng điều khiển của rig gốc monster_3804 (giac_moc_clip.py:
win, lose), runtime Spine thật nướng; script này quét lại dữ liệu con gốc, dựng, ghép vào bản game, kiểm và xuất GIF + tờ khung.

    py -3 -I ArtGen/Spine/giac_moc_tt.py quet <thư mục SXS mới>
        máy không có <SXS>/scan/monster_3804 (máy ổ C): chép bộ rig gốc (monster_3804.skel / atlas / png từ thư mục Sword x Staff thật)
        vào <thư mục SXS mới>/web/assets/Monster/monster_3804/, quét info.json, att_*.json, sample_dk.json (mo_xe/chay.py). Rồi đặt
        biến môi trường SXS=<thư mục SXS mới> cho các lệnh dưới (giac_moc_clip.py / giac_moc_rig.py ghi vào scan/ của thư mục đó).
        Đã thử 2026-12-04: dựng lại từ bản quét này ra giac_moc_2 trùng bản game từng đỉnh mọi clip, giac_moc_1 trùng từng byte.
        Máy ổ D: bản quét cũ D:\RefAnimation\SwordxStaff\scan\monster_3804 (2026-11-13) thiếu stun_01, skill_05 (win / lose cần) →
        quet vào thư mục mới (2026-12-05 dựng lại từ đó: mọi clip trừ lose trùng bản game từng byte JSON).
    py -3 -I ArtGen/Spine/giac_moc_tt.py dung [--nop]
        giac_moc_clip.py mau (lấy mẫu mọi clip, có gm_win, gm_lose) → giac_moc_rig.py (khoá "nang") → thang_thua/dung/giac_moc_2/;
        ghép CHỈ win, lose vào file game dạng 2 (thang_thua/ghep_clip.py) → dung/giac_moc_2_ghep.atomik; dạng 1 = giac_moc_non.py dựng
        trên chính file ghép đó (GMN_SRC: tỉ lệ xương, lá mào la_1..4 đung đưa thêm vào mọi clip, gộp tiến hoá; riêng win / lose:
        than_thang_thua nâng thân cho chân khỏi lún, la_thang_thua cho lá mào gục / rung) → dung/giac_moc_1/,
        ghép win, lose vào file game dạng 1 → dung/giac_moc_1_ghep.atomik. --nop: hai file ghép ghi thẳng thang_thua/ra/<dạng>.atomik.
    py -3 -I ArtGen/Spine/giac_moc_tt.py nhanh <win|lose> <giây,giây,...> [tỉ lệ]
        vòng sửa nhanh dạng 2: chỉ lấy mẫu lại gm_win, gm_lose rồi giac_moc_rig.py soi (cả con) → dung/giac_moc_2/soi_<clip>.png.
    py -3 -I ArtGen/Spine/giac_moc_tt.py kiem <giac_moc_1|giac_moc_2> [file] [--nop] [--chi-so]
        trên file đã ghép (tư thế như runtime: mo_xe/atomik_dang.py chép AtomikPose.cs): nối vòng (đầu ↔ cuối; win còn so khung 0
        idle), góc nhảy 360° mọi xương ở 60 khung/giây (khoá + thế giới), bước dời, bề ngang / chiều cao, điểm thấp nhất (lúc cham_dat),
        độ giãn lưới từng mảnh so với idle (cổ không thành cuống), GIF tốc độ thật + tờ 12 khung → dung/xem/ (--nop: thang_thua/xem/).
    py -3 -I ArtGen/Spine/giac_moc_tt.py soi <giac_moc_1|giac_moc_2> <clip> <giây,giây,...> [x0,y0,x1,y1] [px mỗi đơn vị] [file]
        vẽ vài khung (cận một vùng nếu có hộp) → dung/xem/soi_<dạng>_<clip>.png
"""
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
TT = os.path.join(HERE, "thang_thua")
DUNG = os.path.join(TT, "dung")
XEM_DUNG = os.path.join(DUNG, "xem")
PROJ = os.path.normpath(os.path.join(HERE, "..", ".."))
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
sys.path.insert(0, TT)
import atomik_dang as A  # noqa: E402

MON = "monster_3804"
BG = (210, 210, 210)
FONT = "C:/Windows/Fonts/arial.ttf"
PY = [sys.executable, "-I"]


def file_game(dang):
    return os.path.join(FORMS, dang, dang + ".atomik")


def file_ghep(dang, nop):
    return os.path.join(TT, "ra", dang + ".atomik") if nop else os.path.join(DUNG, dang + "_ghep.atomik")


def chay(lenh, env=None):
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"lỗi ({r.returncode}): {' '.join(lenh)}")


# ---------------------------------------------------------------- quét dữ liệu con gốc
def quet(dich):
    goc = None
    for p in [r"D:\Ripper\SwordxStaff", r"D:\RefAnimation\SwordxStaff", r"E:\Ripper\SwordxStaff"]:
        if os.path.isfile(os.path.join(p, "web", "assets", "Monster", MON, MON + ".skel")):
            goc = p
            break
    if not goc:
        raise SystemExit("không thấy bộ rig gốc monster_3804 (thư mục Sword x Staff)")
    rig = os.path.join(dich, "web", "assets", "Monster", MON)
    scan = os.path.join(dich, "scan", MON)
    os.makedirs(rig, exist_ok=True)
    os.makedirs(scan, exist_ok=True)
    for f in (MON + ".skel", MON + ".atlas", MON + ".png"):
        shutil.copy(os.path.join(goc, "web", "assets", "Monster", MON, f), os.path.join(rig, f))
    c = os.path.join(HERE, "mo_xe", "chay.py")
    chay(PY + [c, "info", rig, MON, os.path.join(scan, "info.json")])
    for ten, q in (("att_goc", ""), ("att_idle0", "anim=idle_01&t=0"), ("att_open", "anim=open_02&t=0.5"),
                   ("att_cui", "anim=skill_02&t=1.45"), ("att_dam", "anim=skill_01_1&t=0.59"), ("att_die", "anim=die_01&t=1")):
        chay(PY + [c, "att", rig, MON, os.path.join(scan, ten + ".json")] + ([q] if q else []))
    clips = ("block_01,die_01,generate_01,hit_01,hit_02,idle_01,open_01,open_02,run_01,skill_01_1,skill_01_3,skill_02,skill_03,"
             "skill_04,skill_05,skill_06,stun_01")
    chay(PY + [c, "sample", rig, MON, os.path.join(scan, "sample_dk.json"), clips, "30"])
    print(f"xong: đặt SXS={dich}")


# ---------------------------------------------------------------- dựng + ghép
def dung(nop):
    if not os.environ.get("SXS") or not os.path.isdir(os.path.join(os.environ["SXS"], "scan", MON)):
        raise SystemExit("đặt biến môi trường SXS trỏ tới thư mục có scan/monster_3804 (lệnh quet)")
    import ghep_clip
    env = dict(os.environ)
    chay(PY + [os.path.join(HERE, "giac_moc_clip.py"), "mau"], env)
    r2 = os.path.join(DUNG, "giac_moc_2")
    env2 = dict(env, GM_RA=r2)
    chay(PY + [os.path.join(HERE, "quai", "khoa.py"), "nang", "--"] + PY + [os.path.join(HERE, "giac_moc_rig.py")], env2)
    g2 = file_ghep("giac_moc_2", nop)
    ghep_clip.main([file_game("giac_moc_2"), os.path.join(r2, "giac_moc_1.atomik"), g2, "win", "lose"])
    r1 = os.path.join(DUNG, "giac_moc_1")
    env1 = dict(env, GMN_SRC=g2, GMN_RA=r1)
    chay(PY + [os.path.join(HERE, "giac_moc_non.py")], env1)
    g1 = file_ghep("giac_moc_1", nop)
    ghep_clip.main([file_game("giac_moc_1"), os.path.join(r1, "giac_moc_non.atomik"), g1, "win", "lose"])
    print("ghép xong:", g2, g1)


# ---------------------------------------------------------------- đo
def an_slot(J):
    """slot ẩn sẵn (dạng 2 gộp trong rig dạng 1, fade 1): bỏ khỏi khung bao và hình vẽ."""
    return {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}


def mau(J, ci, t):
    return A.Pose(J).at(ci, t)


def dinh(P, bo=()):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in bo}


def lech(Pa, Pb, chung=False):
    da, db = dinh(Pa), dinh(Pb)
    if set(da) != set(db) and not chung:
        return float("inf"), "hình khác nhau"
    best, where = 0.0, ""
    for k in set(da) & set(db):
        d = float(np.hypot(*(da[k] - db[k]).T).max())
        if d > best:
            best, where = d, k
    return best, where


def goc_tg(P):
    return np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0]))


def bao(J, P, an):
    V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
    return V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()


def canh(J, ai):
    """các cạnh (i, j) của lưới hình ai."""
    t = np.array(J["atts"][ai]["tris"]).reshape(-1, 3)
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    return np.unique(np.sort(e, axis=1), axis=0)


def _duong_kinh(V):
    d = V[:, None, :] - V[None, :, :]
    return float(np.sqrt((d ** 2).sum(-1)).max())


def _dien_tich(J, a, V):
    t = np.array(J["atts"][a]["tris"]).reshape(-1, 3)
    p0, p1, p2 = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]
    return float(np.abs((p1[:, 0] - p0[:, 0]) * (p2[:, 1] - p0[:, 1]) - (p2[:, 0] - p0[:, 0]) * (p1[:, 1] - p0[:, 1])).sum() / 2)


def gian(J, Ps, P0, an):
    """độ giãn từng slot qua các khung Ps so với P0: (đường kính lớn nhất / ở P0, diện tích lớn nhất / ở P0, nhỏ nhất / ở P0).
    Cổ thành cuống = đường kính tăng mà diện tích không tăng theo."""
    out = {}
    d0 = {}
    for s, a, V, al in P0.items():
        if s not in an:
            d0[(s, a)] = (_duong_kinh(V), _dien_tich(J, a, V))
    for P in Ps:
        for s, a, V, al in P.items():
            if s in an or (s, a) not in d0 or d0[(s, a)][0] < 30:
                continue
            k0, s0 = d0[(s, a)]
            r = _duong_kinh(V) / k0
            q = _dien_tich(J, a, V) / max(s0, 1e-6)
            o = out.get(s, (0.0, 0.0, 9.0))
            out[s] = (max(o[0], r), max(o[1], q), min(o[2], q))
    return out


def do(J, ten, fps=60):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [mau(J, ci, t) for t in ts]
    out = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])], "Ps": Ps, "ts": ts}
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
        d, w = lech(Ps[k], Ps[k + 1], chung=True)
        if d > best[0]:
            best = (d, w, ts[k])
    out["buoc"] = best
    out["dau_cuoi"] = lech(Ps[0], Ps[-1])
    out["dau_idle0"] = lech(Ps[0], mau(J, A.clip(J, "idle"), 0.0))
    an = an_slot(J)
    B = np.array([bao(J, P, an) for P in Ps])
    W = B[:, 2] - B[:, 0]
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    out["cao"] = (float((B[:, 3] - B[:, 1]).max()), float((B[:, 3] - B[:, 1]).min()))
    out["thap"] = (float(B[:, 1].min()), ts[int(np.argmin(B[:, 1]))])
    out["cham"] = [(t, float(B[int(round(t * fps)), 1])) for t, nm in out["ev"] if nm == "cham_dat"]
    return out


# ---------------------------------------------------------------- vẽ
def hop_clip(J, ci, D, an, fps=30):
    bs = np.array([bao(J, mau(J, ci, i / fps), an) for i in range(int(round(D * fps)) + 1)])
    return bs


def ve_clip(J, img, ten, dang, xem, cao_px=300):
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [mau(J, ci, t) for t in ts]
    bs = np.array([bao(J, P, an) for P in Ps])
    h = J["game"]["height"]
    pad = 0.06 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    gy = box[3] * sc
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).line([(0, gy), (im.width, gy)], fill=(165, 165, 165), width=1)
        frames.append(im)
    os.makedirs(xem, exist_ok=True)
    gif = os.path.join(xem, f"{dang}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    sel = [int(round(x)) for x in np.linspace(0, n, 13)[:12]]
    for te, _ in ev:
        k = int(round(te * fps))
        q = int(np.argmin([abs(s - k) for s in sel]))
        sel[q] = k
    sel = sorted(set(sel))
    font = ImageFont.truetype(FONT, 14)
    cot = 6
    hang = (len(sel) + cot - 1) // cot
    w0, h0 = frames[0].size
    k_ = min(1.0, 215.0 / w0)
    tw, th = int(w0 * k_), int(h0 * k_)
    nh = 38
    sheet = Image.new("RGB", (tw * cot, (th + nh) * hang), BG)
    d = ImageDraw.Draw(sheet)
    for q, idx in enumerate(sel):
        x0, y0 = (q % cot) * tw, (q // cot) * (th + nh)
        sheet.paste(frames[idx].resize((tw, th), Image.LANCZOS), (x0, y0))
        t = idx / fps
        d.text((x0 + 4, y0 + th + 2), f"{ten} {t:.2f}s", fill=(30, 30, 30), font=font)
        evs = [nm for te, nm in ev if abs(te - t) < 0.5 / fps + 1e-6]
        if evs:
            d.text((x0 + 4, y0 + th + 19), ", ".join(evs), fill=(170, 20, 20), font=font)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(xem, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def kiem(dang, path, nop, chi_so):
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    an = an_slot(J)
    print(f"{path}: chiều cao game {h:.0f}")
    di = do(J, "idle")
    P0 = mau(J, A.clip(J, "idle"), 0.0)
    g_idle = gian(J, di["Ps"][::4], P0, an)
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; thấp nhất y "
          f"{di['thap'][0]:.1f}")
    for ten in ("win", "lose"):
        o = do(J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" +
              (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}" if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao {o['cao'][1]:.0f}–"
              f"{o['cao'][0]:.0f}; thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s; idle {di['thap'][0]:.1f}); lúc cham_dat: "
              f"{[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        g = gian(J, o["Ps"][::2], P0, an)
        names = [s["name"] for s in J["slots"]]
        gi = lambda s: g_idle.get(s, (1.0, 1.0, 1.0))  # noqa: E731
        vuot = sorted(((r[0], names[s], gi(s)[0], r[1], r[2]) for s, r in g.items() if r[0] > max(1.10, gi(s)[0] + 0.03)), reverse=True)
        sc = names.index("B_bozi_1")
        print(f"    cổ B_bozi_1: đường kính × {g[sc][0]:.3f} (idle × {gi(sc)[0]:.3f}), diện tích × {g[sc][2]:.2f}–{g[sc][1]:.2f}; mảnh dài ra "
              f"quá 1,10 và quá idle + 0,03: {[(n_, round(r, 3), round(ri, 3)) for r, n_, ri, _, _ in vuot[:8]] or 'không'}")
        if not chi_so:
            gif, png, nf = ve_clip(J, img, ten, dang, os.path.join(TT, "xem") if nop else XEM_DUNG)
            print(f"    {gif} ({nf} khung) | {png}")


def soi(dang, clip, ts, hop=None, sc=None, path=None):
    path = path or file_ghep(dang, False)
    J, img, _ = A.load(path)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ci = A.clip(J, clip)
    Ps = [mau(J, ci, t) for t in ts]
    if hop is None:
        bs = np.array([bao(J, P, an) for P in Ps])
        hop = (bs[:, 0].min() - 40, min(bs[:, 1].min(), 0.0) - 40, bs[:, 2].max() + 40, bs[:, 3].max() + 40)
    sc = sc or 260.0 / J["game"]["height"]
    ims = [A.render(J, img, P, hop, sc, bg=BG, ss=2, only=only).convert("RGB") for P in Ps]
    f = ImageFont.truetype(FONT, 14)
    cot = min(6, len(ims))
    hang = (len(ims) + cot - 1) // cot
    W, H = ims[0].size
    o = Image.new("RGB", (W * cot, (H + 18) * hang), BG)
    d = ImageDraw.Draw(o)
    for i, (im, t) in enumerate(zip(ims, ts)):
        x, y = (i % cot) * W, (i // cot) * (H + 18)
        o.paste(im, (x, y))
        if hop[1] < 0 < hop[3]:
            gy = y + int(hop[3] * sc)
            d.line([(x, gy), (x + W, gy)], fill=(160, 160, 160))
        d.text((x + 4, y + H + 1), f"{clip} {t:.2f}s", fill=(0, 0, 0), font=f)
    os.makedirs(XEM_DUNG, exist_ok=True)
    p = os.path.join(XEM_DUNG, f"soi_{dang}_{clip}.png")
    o.save(p)
    print(p, o.size)


def nhanh(clip, ts, sc="0.25"):
    """vòng sửa nhanh: chỉ lấy mẫu lại gm_win, gm_lose (gộp vào sample_moi.json) rồi giac_moc_rig.py soi (hình của mình, rig dựng lại
    trong bộ nhớ) → dung/giac_moc_2/soi_<clip>.png."""
    import json
    sys.path.insert(0, HERE)
    import giac_moc_clip as C
    C.dung()
    tmp = os.path.join(C.SCAN, "_tt_moi.json")
    chay(PY + [os.path.join(HERE, "mo_xe", "chay.py"), "sample", C.LAM, MON, tmp, "gm_win,gm_lose", "30", "gm_extra.json"])
    p = os.path.join(C.SCAN, "sample_moi.json")
    S = json.load(open(p, encoding="utf-8"))
    S.update(json.load(open(tmp, encoding="utf-8")))
    json.dump(S, open(p, "w", encoding="utf-8"))
    env = dict(os.environ, GM_RA=os.path.join(DUNG, "giac_moc_2"))
    chay(PY + [os.path.join(HERE, "giac_moc_rig.py"), "soi", clip, ts, sc], env)


def main(a):
    nop = "--nop" in a
    a2 = [x for x in a if not x.startswith("--")]
    lenh = a2[0] if a2 else ""
    if lenh == "quet":
        quet(a2[1])
    elif lenh == "nhanh":
        nhanh(a2[1], a2[2], a2[3] if len(a2) > 3 else "0.25")
    elif lenh == "dung":
        dung(nop)
    elif lenh == "kiem":
        dang = a2[1]
        kiem(dang, a2[2] if len(a2) > 2 else file_ghep(dang, nop), nop, "--chi-so" in a)
    elif lenh == "soi":
        hop = tuple(float(x) for x in a2[4].split(",")) if len(a2) > 4 and a2[4] not in ("", "-") else None
        sc = float(a2[5]) if len(a2) > 5 and a2[5] not in ("", "-") else None
        soi(a2[1], a2[2], [float(x) for x in a2[3].split(",")], hop, sc, a2[6] if len(a2) > 6 else None)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
