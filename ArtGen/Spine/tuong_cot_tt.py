# -*- coding: utf-8 -*-
"""(Cổ Vương / hat_de, 2026-12-04) Clip thắng / thua "win", "lose" cho hai dạng hat_de_1 (Cổ Vương Nhi, rig tuong_cot_non) và hat_de_2
(Cổ Vương, rig tuong_cot_1) (đặc tả: thang_thua/DAC_TA.md). Hai clip viết trong tuong_cot_non_rig.py (dạng 1) và tuong_cot_rig.py
(dạng 2) như mọi clip khác (f_win, f_lose). Script này dựng ra thư mục riêng, gộp tiến hoá, ghép vào bản game, kiểm và xuất GIF + tờ
khung (theo mẫu thu_da_tt.py). Không ghi Assets, không ghi inbox.

    py -3 -I ArtGen/Spine/tuong_cot_tt.py dung [dạng]     dựng lại → thang_thua/dung/<dạng>/
    py -3 -I ArtGen/Spine/tuong_cot_tt.py gop             dạng 1: gộp bản dạng 2 TRONG ASSETS vào bản dạng 1 vừa dựng + clip evolve như
                                                         quai/doi_co_vuong.th() (file trong Assets là bản _th đã gộp, có n_*)
                                                         → thang_thua/dung/hat_de_1/tuong_cot_non_th.atomik
    py -3 -I ArtGen/Spine/tuong_cot_tt.py ghep [dạng]     ghép CHỈ win + lose vào file đang dùng trong Assets → thang_thua/ra/<dạng>.atomik
    py -3 -I ArtGen/Spine/tuong_cot_tt.py kiem [dạng] [--chi-so]
        kiểm trên file đã ghép (tư thế bằng mo_xe/atomik_dang.py = chép AtomikPose.cs): nối vòng, góc nhảy 60 khung/giây (khoá + thế
        giới), bước dời, khung bao, đáy điểm đục lúc cham_dat, (dạng 2) trụ xoay / trượt trong nắm tay xa so với idle, chân trụ lúc cắm;
        GIF tốc độ thật + tờ 12 khung → thang_thua/xem/<dạng>_win|lose.gif|png
    py -3 -I ArtGen/Spine/tuong_cot_tt.py het [dạng]      dung + gop + ghep + kiem
    thêm --thu: ghép / GIF / tờ khung ghi vào thang_thua/dung/hat_de_thu (bản thử, không đè bản nộp trong ra/, xem/)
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
RA = os.path.join(TT, "ra")
XEM = os.path.join(TT, "xem")
FORMS = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms")
# dạng → (script, biến thư mục ra, tên rig)
DANG = {"hat_de_1": ("tuong_cot_non_rig.py", "TCN_RA", "tuong_cot_non"), "hat_de_2": ("tuong_cot_rig.py", "TC_RA", "tuong_cot_1")}
CO1, CO2 = 0.88, 1.1                                     # cỡ hai dạng (quai/doi_co_vuong.CO1, CO2)
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"


def assets(d):
    return os.path.join(FORMS, d, d + ".atomik")


def dung(ds):
    for d in ds:
        scr, bien, _ = DANG[d]
        env = dict(os.environ)
        env[bien] = os.path.join(DUNG, d)
        env["PYTHONHASHSEED"] = "0"
        os.makedirs(env[bien], exist_ok=True)
        print(f"== dựng {d}", flush=True)
        subprocess.run(["py", "-3", "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", "py", "-3", "-I",
                        os.path.join(HERE, scr)], env=env, check=True)


def gop():
    """như quai/doi_co_vuong.th() nhưng dạng 2 lấy đúng file trong Assets và ghi vào thang_thua/dung."""
    J, img, ver = A.load(os.path.join(DUNG, "hat_de_1", "tuong_cot_non.atomik"))
    JB, imgB, _ = A.load(assets("hat_de_2"))
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1}
    nA_s = len(J["slots"])
    k_B = CO2 / CO1 * J["game"]["height"] / JB["game"]["height"]
    bi = A.bi(J)
    than = bi.get("bone2", bi.get("xy"))
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=than)
    ev = J["anims"][A.clip(J, "evolve")]
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
    p = os.path.join(DUNG, "hat_de_1", "tuong_cot_non_th.atomik")
    A.save(p, J, img, ver)
    print(f"{p}: dạng 2 × {k_B:.3f}, xương rung {J['bones'][than]['name']}")
    # soát với bản trong Assets: mọi xương, slot giống hệt (hình chỉ khác toạ độ atlas)
    Jg, _, _ = A.load(assets("hat_de_1"))
    for k in ("bones", "slots"):
        lech = [i for i, (a, b) in enumerate(zip(Jg[k], J[k])) if a != b]
        print(f"  {k}: {len(Jg[k])} / {len(J[k])}, khác {len(lech)}" + (f" (vd {[J[k][i]['name'] for i in lech[:4]]})" if lech else ""))
    la = [i for i, (a, b) in enumerate(zip(Jg["atts"], J["atts"])) if {x: y for x, y in a.items() if x != "uvs"} != {x: y for x, y in b.items() if x != "uvs"}]
    print(f"  atts: {len(Jg['atts'])} / {len(J['atts'])}, khác ngoài uvs {len(la)}")


def ghep(ds):
    os.makedirs(RA, exist_ok=True)
    for d in ds:
        ten = DANG[d][2]
        moi = os.path.join(DUNG, d, (ten + "_th.atomik") if d == "hat_de_1" else (ten + ".atomik"))
        subprocess.run(["py", "-3", "-I", os.path.join(TT, "ghep_clip.py"), assets(d), moi, os.path.join(RA, d + ".atomik"), "win", "lose"],
                       check=True)


# ---------------------------------------------------------------- kiểm (tư thế bằng atomik_dang = AtomikPose.cs)
def an_slot(J):
    """slot ẩn sẵn (dạng gộp tiến hoá n_*, mắt nhắm, quả cầu): bỏ khỏi khung bao khi chúng ẩn."""
    return {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}


def dinh(P):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05}


def lech(Pa, Pb, chung=False):
    da, db = dinh(Pa), dinh(Pb)
    if set(da) != set(db) and not chung:
        return float("inf"), "hình khác nhau: " + str(sorted(set(da) ^ set(db))[:4])
    best, where = 0.0, ""
    for k in set(da) & set(db):
        d = float(np.hypot(*(da[k] - db[k]).T).max())
        if d > best:
            best, where = d, k
    return best, where


def goc_tg(P):
    return np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0]))


def hien(P):
    return [(s, a, V, al) for s, a, V, al in P.items() if al > 0.05]


def thap_duc(J, img, P):
    """y thế giới thấp nhất của điểm ảnh ĐỤC (alpha > 128) ở tư thế P: chỗ chạm đất thật, không tính lề trong suốt của lưới."""
    V = np.vstack([V for s, a, V, al in hien(P)])
    box = (V[:, 0].min() - 2, V[:, 1].min() - 2, V[:, 0].max() + 2, V[:, 1].max() + 2)
    sc = 0.5
    im = np.asarray(A.render(J, img, P, box, sc, bg=None, ss=1))[..., 3]
    rows = np.nonzero((im > 128).any(axis=1))[0]
    return box[3] - (rows.max() + 0.5) / sc


def do(J, ten, fps=60, img=None):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    ts = [i / fps for i in range(int(round(D * fps)) + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    names = [b["name"] for b in J["bones"]]
    sl = [s["name"] for s in J["slots"]]
    out = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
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
        d, w = lech(Ps[k], Ps[k + 1], chung=True)
        if d > best[0]:
            best = (d, sl[w[0]] if w else "", ts[k])
    out["buoc"] = best
    out["dau_cuoi"] = lech(Ps[0], Ps[-1])
    out["dau_idle0"] = lech(Ps[0], A.Pose(J).at(A.clip(J, "idle"), 0.0))
    bs = []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in hien(P)])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    W = bs[:, 2] - bs[:, 0]
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    out["thap"] = (float(bs[:, 1].min()), ts[int(np.argmin(bs[:, 1]))])
    if img is not None:                                      # đáy điểm ảnh đục: mỗi 1/15 s + đúng lúc cham_dat
        ys = [(t, thap_duc(J, img, P)) for t, P in list(zip(ts, Ps))[::4]]
        out["duc_thap"] = min(ys, key=lambda q: q[1])
        out["duc_cao"] = max(ys, key=lambda q: q[1])
        out["duc_cham"] = [(t, thap_duc(J, img, A.Pose(J).at(ci, t))) for t, nm in out["ev"] if nm == "cham_dat"]
    return out


def ve(J, img, ten, dang, cao_px=280):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    bs = []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in hien(P)])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.08 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - 0.05 * h, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    font = ImageFont.truetype(FONT, 15)
    ev = [(e["t"], e["name"]) for e in c.get("ev", [])]
    gy = box[3] * sc                                         # y = 0: mặt đất
    frames = []
    for t, P in zip(ts, Ps):
        im = A.render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        d = ImageDraw.Draw(im)
        d.line([(0, gy), (im.width, gy)], fill=(170, 170, 170), width=2)
        txt = f"{dang} {ten} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 3.5 / fps:
                txt += f"  [{nm}]"
        d.text((8, 6), txt, fill=(70, 70, 70), font=font)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False)
    # tờ 12 khung (như mẫu Tí Tách): giờ đều D·i/12, khung gần mỗi sự kiện dời về đúng giờ sự kiện; giờ + sự kiện ghi DƯỚI khung
    sel = [i * D / 12 for i in range(12)]
    evs = {}
    for te, nm in ev:                                        # mỗi sự kiện một khung riêng (khung gần nhất còn trống; trùng giờ thì gộp nhãn)
        dung_gio = [k for k in evs if abs(sel[k] - te) < 1e-6]
        if dung_gio:
            evs[dung_gio[0]].append(nm)
            continue
        k = min((k for k in range(12) if k not in evs and k > 0), key=lambda k: abs(sel[k] - te))
        sel[k] = te
        evs[k] = [nm]
    order = sorted(range(12), key=lambda k: sel[k])
    sel = [sel[k] for k in order]
    evs = {order.index(k): v for k, v in evs.items()}
    w0, h0 = frames[0].size
    k_ = 0.6
    tw, th = int(w0 * k_), int(h0 * k_)
    nhan = 36
    cot = 6
    sheet = Image.new("RGB", (tw * cot, (th + nhan) * 2), BG)
    d = ImageDraw.Draw(sheet)
    font2 = ImageFont.truetype(FONT, 14)
    for q, t in enumerate(sel):
        P = A.Pose(J).at(ci, t)
        im = A.render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        ImageDraw.Draw(im).line([(0, gy), (im.width, gy)], fill=(170, 170, 170), width=2)
        x0, y0 = (q % cot) * tw, (q // cot) * (th + nhan)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x0, y0))
        d.text((x0 + 4, y0 + th + 2), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=font2)
        if q in evs:
            d.text((x0 + 4, y0 + th + 18), " ".join(evs[q]), fill=(170, 0, 0), font=font2)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def tru_trong_tay(J, ten, fps=60):
    """dạng 2: trụ (m_cot) so với nắm tay xa (bone21): lệch góc và trượt (hệ nắm tay) tối đa so với khung 0 idle."""
    bi = A.bi(J)
    i21, ic = bi["bone21"], bi["m_cot"]

    def rel(P):
        w = P.w
        M = np.array([[w[i21, 0], w[i21, 1]], [w[i21, 2], w[i21, 3]]])
        d = np.linalg.solve(M, w[ic, 4:6] - w[i21, 4:6])
        a = np.degrees(np.arctan2(w[ic, 2], w[ic, 0]) - np.arctan2(w[i21, 2], w[i21, 0]))
        return d, a

    d0, a0 = rel(A.Pose(J).at(A.clip(J, "idle"), 0.0))
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    ga, gd = 0.0, 0.0
    for i in range(int(round(D * fps)) + 1):
        d, a = rel(A.Pose(J).at(ci, i / fps))
        ga = max(ga, abs((a - a0 + 180.0) % 360.0 - 180.0))
        gd = max(gd, float(np.hypot(*(d - d0))))
    return ga, gd


def kiem(dangs, ve_hinh=True):
    for dang in dangs:
        path = os.path.join(RA, dang + ".atomik")
        J, img, _ = A.load(path)
        h = J["game"]["height"]
        print(f"{path}: chiều cao game {h:.0f}")
        di = do(J, "idle")
        day0 = thap_duc(J, img, A.Pose(J).at(A.clip(J, "idle"), 0.0))
        print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f} / 60 khung/giây; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; "
              f"đáy điểm đục khung 0 y = {day0:.1f}")
        for ten in ("win", "lose"):
            o = do(J, ten, img=img)
            print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
            print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}; đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.2f}")
            print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
                  f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
            print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s) = {o['buoc'][0] / h:.3f} × cao")
            print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); thấp nhất y "
                  f"{o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s) [đỉnh lưới]")
            print(f"    đáy điểm đục so với idle 0: thấp nhất {o['duc_thap'][1] - day0:+.1f} (@ {o['duc_thap'][0]:.2f}s), cao nhất "
                  f"{o['duc_cao'][1] - day0:+.1f} (@ {o['duc_cao'][0]:.2f}s); lúc cham_dat "
                  f"{[(round(t, 2), round(y - day0, 1)) for t, y in o['duc_cham']]}")
            if dang == "hat_de_2":
                ga, gd = tru_trong_tay(J, ten)
                print(f"    trụ trong nắm tay xa so với idle: lệch góc tối đa {ga:.2f}°, trượt tối đa {gd:.2f}")
            if ve_hinh:
                gif, png, nf = ve(J, img, ten, dang)
                print(f"    {gif} ({nf} khung) | {png}")


def main(a):
    global RA, XEM
    if "--thu" in a:                                       # bản thử: ra / xem trong thang_thua/dung/hat_de_thu (khỏi đè bản nộp)
        RA = XEM = os.path.join(DUNG, "hat_de_thu")
    rest = [x for x in a[1:] if not x.startswith("--")]
    ds = rest or list(DANG)
    if a[:1] == ["dung"]:
        dung(ds)
    elif a[:1] == ["gop"]:
        gop()
    elif a[:1] == ["ghep"]:
        ghep(ds)
    elif a[:1] == ["kiem"]:
        kiem(ds, "--chi-so" not in a)
    elif a[:1] == ["het"]:
        dung(ds)
        if "hat_de_1" in ds:
            gop()
        ghep(ds)
        kiem(ds)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
