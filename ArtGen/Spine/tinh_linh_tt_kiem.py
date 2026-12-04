# -*- coding: utf-8 -*-
"""(Mầm Ú / tinh_linh, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") trên file .atomik ĐÃ GHÉP (bản sẽ vào game), tính tư
thế bằng mo_xe/atomik_dang.py (chép đúng Game/Atomik/AtomikPose.cs):
  - nối vòng: khung đầu ↔ khung cuối; win còn so khung 0 idle (đỉnh hình lệch lớn nhất, đơn vị rig);
  - góc nhảy: góc riêng và góc thế giới mọi xương giữa hai mẫu liền ở 60 khung/giây (> 40° là quay ngược một vòng);
  - bước dời: đỉnh hình đi xa nhất giữa hai mẫu liền (so bước thường của idle); khung bao: ngang / chiều cao game, điểm thấp nhất,
    điểm thấp nhất lúc cham_dat (~0 = mặt đất); clip có đổi thứ tự lớp không;
  - GIF tốc độ thật (30 khung/giây, nền xám nhạt, vạch đất) + tờ khung 12 khung (giờ + sự kiện dưới mỗi khung, như mẫu Tí Tách)
    → thang_thua/xem/<dạng>_win.gif, _lose.gif, _win.png, _lose.png.

    py -3 -I ArtGen/Spine/tinh_linh_tt_kiem.py <dạng: mam_u_1|mam_u_2|mam_u_3> [file.atomik] [--chi-so]
    (mặc định file thang_thua/ra/<dạng>.atomik; --chi-so: chỉ in số đo, không vẽ)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402

TT = os.path.join(HERE, "thang_thua")
XEM = os.path.join(TT, "xem")
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"


def an_slot(J):
    """slot của dạng gộp tiến hoá (n_*, chỉ hiện trong evolve): bỏ khỏi khung bao và hình vẽ. Mắt / mồm đổi hình cũng ẩn sẵn (fade 1)
    rồi hiện bằng khoá độ đậm nên KHÔNG lọc theo fade."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


def mau(J, ci, t):
    return A.Pose(J).at(ci, t)


def dinh(P, an=()):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in an}


def lech(Pa, Pb, an=(), chung=False):
    da, db = dinh(Pa, an), dinh(Pb, an)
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


def do(J, ten, fps=60):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    an = an_slot(J)
    ts = [i / fps for i in range(int(round(D * fps)) + 1)]
    Ps = [mau(J, ci, t) for t in ts]
    out = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])], "khoa_khac": sorted(set(c) - {"name", "dur", "tls", "sk", "sa", "ev"})}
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
        d, w = lech(Ps[k], Ps[k + 1], an, chung=True)
        if d > best[0]:
            best = (d, w, ts[k])
    out["buoc"] = best
    out["dau_cuoi"] = lech(Ps[0], Ps[-1], an)
    out["dau_idle0"] = lech(Ps[0], mau(J, A.clip(J, "idle"), 0.0), an)
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        xs0.append(V[:, 0].min()); xs1.append(V[:, 0].max()); ys0.append(V[:, 1].min()); ys1.append(V[:, 1].max())
    W = np.array(xs1) - np.array(xs0)
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    out["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    out["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in out["ev"] if nm == "cham_dat"]
    return out


def ve_clip(J, img, ten, dang, cao_px=300):
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ev = sorted((e["t"], e["name"]) for e in J["anims"][ci].get("ev", []))
    # tờ khung: 12 khung đều trong một vòng, khung gần sự kiện nhất dời đúng giờ sự kiện (thấy dáng chạm đất / reo)
    tk = [D * i / 12 for i in range(12)]
    nhan = [[] for _ in tk]
    da = set()
    for te, nm in ev:
        order = sorted(range(12), key=lambda i: abs(tk[i] - te))
        i = next((i for i in order if i not in da and abs(tk[i] - te) <= D / 12 * 0.75), order[0])
        if i not in da and i != 0:
            tk[i] = te
            da.add(i)
        nhan[i].append(nm)
    Ps = [mau(J, ci, t) for t in ts]
    Pk = [mau(J, ci, t) for t in tk]
    bs = []
    for P in Ps + Pk:
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.08 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    font = ImageFont.truetype(FONT, 15)
    gy = box[3] * sc

    def ve(P):
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).line([(0, gy), (im.width, gy)], fill=(150, 150, 150), width=2)
        return im

    frames = []
    for t, P in zip(ts, Ps):
        im = ve(P)
        txt = f"{dang} {ten} {t:.2f}s"
        for te, nm in ev:
            if te - 0.5 / fps <= t < te + 2.5 / fps:
                txt += f"  [{nm}]"
        ImageDraw.Draw(im).text((8, 6), txt, fill=(60, 60, 60), font=font)
        frames.append(im)
    os.makedirs(XEM, exist_ok=True)
    gif = os.path.join(XEM, f"{dang}_{ten}.gif")
    # GIF tính giờ theo 10 ms: 33 ms bị làm tròn 30 ms (nhanh 10 %) → giờ mỗi khung lấy theo mốc cộng dồn (30 / 40 ms xen kẽ)
    dur = [int(round((i + 1) * 100 / fps) * 10 - round(i * 100 / fps) * 10) for i in range(len(frames) - 1)]
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=dur, loop=0, optimize=False)
    # tờ khung kiểu Tí Tách: 6 cột x 2 hàng, dưới mỗi khung "<clip> <giờ>s" + sự kiện (đỏ)
    k = 0.62
    w0, h0 = frames[0].size
    tw, th = int(w0 * k), int(h0 * k)
    lh = 40
    sheet = Image.new("RGB", (tw * 6, (th + lh) * 2), BG)
    d = ImageDraw.Draw(sheet)
    for q, (t, P) in enumerate(zip(tk, Pk)):
        x0, y0 = (q % 6) * tw, (q // 6) * (th + lh)
        sheet.paste(ve(P).resize((tw, th), Image.LANCZOS), (x0, y0))
        d.text((x0 + 4, y0 + th + 2), f"{ten} {t:.2f}s", fill=(0, 0, 0), font=font)
        if nhan[q]:
            d.text((x0 + 4, y0 + th + 20), ", ".join(nhan[q]), fill=(170, 0, 0), font=font)
    for q in range(1, 6):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def main(a):
    dang = a[0]
    rest = [x for x in a[1:] if not x.startswith("--")]
    path = rest[0] if rest else os.path.join(TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = do(J, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f}; ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; thấp nhất y {di['thap'][0]:.1f}")
    for ten in ("win", "lose"):
        o = do(J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}; khoá khác trong clip: {o['khoa_khac'] or 'không'}")
        print(f"    nối vòng: đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" + (f"; đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}" if ten == "win" else ""))
        print(f"    góc nhảy (60 khung/giây): riêng {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); thấp nhất y {o['thap'][0]:.1f} "
              f"(@ {o['thap'][1]:.2f}s); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if "--chi-so" not in a:
            gif, png, nf = ve_clip(J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


if __name__ == "__main__":
    main(sys.argv[1:])
