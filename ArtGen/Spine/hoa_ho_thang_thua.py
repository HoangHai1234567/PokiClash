# -*- coding: utf-8 -*-
"""(hoa_tinh, 2026-12-04) Clip thắng / thua ("win", "lose") của Bạch Viêm Hổ (hoa_tinh: hoa_ho_non "Viêm Hổ Nhi", hoa_ho_1 "Bạch Viêm
Hổ"), theo ArtGen/Spine/thang_thua/DAC_TA.md. Clip viết trong hoa_ho_rig.py (f_win, f_lose trong lam_clip); script này dựng, ghép vào
bản game, kiểm và xuất GIF + tờ khung. Phần đo / vẽ chép từ rua_lua_thang_thua.py (tư thế đúng như runtime: mo_xe/atomik_dang.py).

Dạng 1 trong game là bản CHIBI (HH_DANG=chibi, không gộp tiến hoá); dạng 2 là bản thường. Rig cần bản quét con gốc monster_3645
(info.json, att_goc.json, att_idle0.json, sample.json) ở <SXS>/scan/monster_3645 (hoa_ho.sxs(); đặt biến SXS nếu để chỗ khác). Bản quét
2026-12-04 dựng lại bằng mo_xe/chay.py (info, att, att "anim=idle_01&t=0", sample mọi clip 30 khung/giây; trước đó máy này thiếu thư
mục này) và chép vào D:/Ripper/SwordxStaff/scan/monster_3645: dựng lại ra đúng từng đỉnh mọi clip cũ của file trong Assets.

    py -3 -I ArtGen/Spine/hoa_ho_thang_thua.py dung [1|2]            dựng rig (qua khoá "nang") → thang_thua/dung/<dạng>/
    py -3 -I ArtGen/Spine/hoa_ho_thang_thua.py ghep [1|2] [--nop]    chép CHỈ win, lose vào file trong Assets → dung/<dạng>_ghep.atomik
                                                                      (--nop: thang_thua/ra/<dạng>.atomik)
    py -3 -I ArtGen/Spine/hoa_ho_thang_thua.py kiem [1|2] [file] [--nop] [--chi-so]
        nối vòng (đầu ↔ cuối; win còn so khung 0 idle của FILE GAME), góc nhảy 360° mọi xương ở 60 khung/giây, bước dời, bề ngang /
        chiều cao, đáy lúc cham_dat, độ há hàm lúc gam; GIF tốc độ thật + tờ 12 khung → dung/xem/ (--nop: thang_thua/xem/<dạng>_win.gif …)
    py -3 -I ArtGen/Spine/hoa_ho_thang_thua.py can [1|2] <clip> <giây,...> <cx,cy,r> [file]   ảnh cận một vùng (soi mép cắt) → dung/xem/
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
    return "hoa_ho_non" if d == 1 else "hoa_ho_1"


def file_game(d):
    return os.path.join(FORMS, ten(d), ten(d) + ".atomik")


# ---------------------------------------------------------------- dựng, ghép
def dung(d):
    ra = os.path.join(DUNG, ten(d))
    env = dict(os.environ, HH_RA=ra, PYTHONHASHSEED="0")
    if d == 1:
        env["HH_DANG"] = "chibi"
    else:
        env.pop("HH_DANG", None)
    lenh = [sys.executable, "-I", os.path.join(HERE, "quai", "khoa.py"), "nang", "--", sys.executable, "-I", os.path.join(HERE, "hoa_ho_rig.py")]
    r = subprocess.run(lenh, env=env, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise SystemExit(f"dựng dạng {d} lỗi ({r.returncode})")


def ghep(d, nop):
    import ghep_clip
    moi = os.path.join(DUNG, ten(d), ten(d) + ".atomik")
    ra = os.path.join(TT, "ra", ten(d) + ".atomik") if nop else os.path.join(DUNG, ten(d) + "_ghep.atomik")
    ghep_clip.main([file_game(d), moi, ra, "win", "lose"])
    return ra


# ---------------------------------------------------------------- vẽ (như atomik_dang.render; rig này không có mặt nạ cắt)
def render(J, img, P, box, scale, bg=None, ss=2):
    x0, y0, x1, y1 = box
    k = scale * ss
    Wc, Hc = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
    acc = np.zeros((Hc, Wc, 4), np.float32)
    tex = img.astype(np.float32) / 255.0
    tex[..., :3] *= tex[..., 3:4]
    for s, a, V, al in P.items():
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
        for l_ in lam[ok]:
            ti_.append(i)
            bc.append((1 - l_[0] - l_[1], l_[0], l_[1]))
        pts = pts[~ok]
    _DIEM[ai] = (tris, np.array(ti_, int), np.array(bc, float).reshape(-1, 3))
    return _DIEM[ai]


def duc_tg(J, img, P):
    res = []
    for s, a, V, al in P.items():
        if al <= 0.05:
            continue
        tris, ti_, bc = diem_duc(J, img, a)
        if len(ti_):
            res.append((V[tris[ti_]] * bc[:, :, None]).sum(1))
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
    lat = (np.abs(det[1:]) < 0.05) | (np.abs(det[:-1]) < 0.05)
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
    bi = A.bi(J)
    if "bone57" in bi:                                     # độ há: góc riêng hàm dưới so với idle khung 0
        j0 = A.Pose(J).at(A.clip(J, "idle"), 0.0).l[bi["bone57"], 2]
        o["ham"] = [(t, float(Ps[int(round(t * fps))].l[bi["bone57"], 2] - j0)) for t, n in o["ev"] if n == "gam"]
        hh = np.array([P.l[bi["bone57"], 2] - j0 for P in Ps])
        o["ham_max"] = (float(hh.min()), ts[int(np.argmin(hh))])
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
    gy = box[3] * sc
    frames = []
    for t, P in zip(ts, Ps):
        im = render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        d = ImageDraw.Draw(im)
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
    sel = [i * n / 12.0 for i in range(12)]
    for te, _ in ev:
        k = int(np.argmin([abs(x - te * fps) for x in sel]))
        sel[k] = te * fps
    sel = sorted(sel)
    tw, th0 = frames[0].width, frames[0].height
    k = min(1.0, 215.0 / tw)
    tw2, th2 = int(tw * k), int(th0 * k)
    lab, cot = 40, 6
    sheet = Image.new("RGB", (tw2 * cot, (th2 + lab) * 2), BG)
    d = ImageDraw.Draw(sheet)
    f13 = ImageFont.truetype(FONT, 13)
    for q, x in enumerate(sel):
        t = x / fps
        P = A.Pose(J).at(ci, t)
        im = render(J, img, P, box, sc, bg=BG, ss=2).convert("RGB")
        ImageDraw.Draw(im).line([(0, gy), (im.width, gy)], fill=(176, 176, 176), width=2)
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
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; thấp nhất y {di['thap'][0]:.1f}")
    for c in ("win", "lose"):
        o = do(J, img, c)
        print(f"  {c}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi']:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0']:.3f}" if c == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), thế giới "
              f"{o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.1f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['cao'][0]:.0f} "
              f"(@ {o['cao'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: "
              f"{[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if "ham" in o:
            print(f"    hàm (góc so idle, âm = há): lúc gam {[(round(t, 2), round(v, 1)) for t, v in o['ham']]}; há nhất {o['ham_max'][0]:.1f}° @ {o['ham_max'][1]:.2f}s")
        if not chi_so:
            gif, png, nf = ve(J, img, c, ten(d), os.path.join(TT, "xem") if nop else os.path.join(DUNG, "xem"))
            print(f"    {gif} ({nf} khung) | {png}")


def can(d, clip, ts, vung, path):
    """ảnh cận: vùng tròn tâm (cx, cy) bán kính r (đơn vị rig), mỗi giây một ô, phóng ~1 px / đơn vị."""
    J, img, _ = A.load(path)
    ci = A.clip(J, clip)
    cx, cy, r = vung
    box = (cx - r, cy - r, cx + r, cy + r)
    sc = min(1.2, 520.0 / (2 * r))
    ims = []
    for t in ts:
        im = render(J, img, A.Pose(J).at(ci, t), box, sc, bg=BG, ss=2).convert("RGB")
        ImageDraw.Draw(im).text((6, 4), f"{clip} {t:.2f}", fill=(0, 0, 0), font=ImageFont.truetype(FONT, 14))
        ims.append(im)
    cot = min(4, len(ims))
    out = Image.new("RGB", (ims[0].width * cot, ims[0].height * ((len(ims) + cot - 1) // cot)), BG)
    for i, im in enumerate(ims):
        out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    os.makedirs(os.path.join(DUNG, "xem"), exist_ok=True)
    p = os.path.join(DUNG, "xem", f"can_{ten(d)}_{clip}.png")
    out.save(p)
    print(p, out.size)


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
    elif cmd == "can":
        d = ds[0]
        p = a[5] if len(a) > 5 else os.path.join(DUNG, ten(d) + "_ghep.atomik")
        can(d, a[2], [float(x) for x in a[3].split(",")], [float(x) for x in a[4].split(",")], p)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
