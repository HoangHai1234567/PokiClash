# -*- coding: utf-8 -*-
"""(so_ngoc / bach_tuoc, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") trên file .atomik ĐÃ GHÉP (bản sẽ vào game), tính tư thế
bằng mo_xe/atomik_dang.py (chép đúng Game/Atomik/AtomikPose.cs):
  - nối vòng: khung đầu so khung cuối từng clip; win còn so khung 0 idle CỦA FILE GAME (đỉnh hình lệch lớn nhất, đơn vị rig);
  - góc nhảy: góc riêng (khoá) và góc thế giới của mọi xương giữa hai mẫu liền ở 60 khung/giây (> 40° là lỗi quay ngược một vòng);
  - bước dời: đỉnh hình đi xa nhất giữa hai mẫu 60 khung/giây (so với bước thường của idle);
  - khung bao: bề ngang lớn nhất / chiều cao game; điểm thấp nhất lúc `cham_dat` (phải ~0 = mặt đất) và thấp nhất cả clip;
  - GIF tốc độ thật (30 khung/giây, nền xám nhạt, vạch đất) + tờ khung 12 khung (giờ + sự kiện dưới mỗi khung, như mẫu Tí Tách)
    → thang_thua/xem/<dạng>_win.gif, _lose.gif, _win.png, _lose.png;
  - --can t1,t2,...: ảnh cận (phóng 2,2 lần) các giây đó của từng clip → scratchpad (soi khớp, mép lưới).

    py -3 -I ArtGen/Spine/bach_tuoc_tt_kiem.py <so_ngoc_1|so_ngoc_2> [file.atomik] [--chi-so] [--ra <thư mục xem>] [--can <clip>:<t,t,..>]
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
BG = (214, 214, 214)
FONT = "C:/Windows/Fonts/arial.ttf"


def an_slot(J):
    """slot của dạng sau trong rig gộp tiến hoá (n_*): bỏ khỏi khung bao và hình vẽ. Slot khác ẩn / hiện theo độ đậm của clip
    (mắt lim dim, mắt nhắm ẩn sẵn ở dáng gốc, clip bật lên; bạch tuộc con, hố ẩn suốt)."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


def mau(J, ci, t):
    return A.Pose(J).at(ci, t)


def dinh(P, bo=()):
    return {(s, a): V for s, a, V, al in P.items() if al > 0.05 and s not in bo}


def lech(Pa, Pb, chung=False, bo=()):
    """đỉnh lệch lớn nhất; chung=True: chỉ so hình hiện ở cả hai (bước dời: mắt đổi hình không tính)."""
    da, db = dinh(Pa, bo), dinh(Pb, bo)
    if set(da) != set(db) and not chung:
        return float("inf"), "hình khác nhau: " + str(sorted(set(da) ^ set(db))[:4])
    best, where = 0.0, ""
    for k in set(da) & set(db):
        d = float(np.hypot(*(da[k] - db[k]).T).max())
        if d > best:
            best, where = d, k
    return best, where


def ten_slot(J, w):
    if not w or not isinstance(w, tuple):
        return w
    return J["slots"][w[0]]["name"]


def goc_tg(P):
    return np.degrees(np.arctan2(P.w[:, 2], P.w[:, 0]))


def do(J, ten, fps=60):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    Ps = [mau(J, ci, t) for t in ts]
    an = an_slot(J)
    out = {"dur": D, "ev": [(e["t"], e["name"]) for e in c.get("ev", [])]}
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
        d, w = lech(Ps[k], Ps[k + 1], chung=True, bo=an)
        if d > best[0]:
            best = (d, ten_slot(J, w), ts[k])
    out["buoc"] = best
    d, w = lech(Ps[0], Ps[-1], bo=an)
    out["dau_cuoi"] = (d, ten_slot(J, w))
    d, w = lech(Ps[0], mau(J, A.clip(J, "idle"), 0.0), bo=an)
    out["dau_idle0"] = (d, ten_slot(J, w))
    xs0, xs1, ys0, ys1 = [], [], [], []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        xs0.append(V[:, 0].min())
        xs1.append(V[:, 0].max())
        ys0.append(V[:, 1].min())
        ys1.append(V[:, 1].max())
    W = np.array(xs1) - np.array(xs0)
    out["ngang"] = (float(W.max()), ts[int(np.argmax(W))])
    out["cao"] = (float(np.max(np.array(ys1) - np.array(ys0))), float(max(ys1)))
    out["thap"] = (float(min(ys0)), ts[int(np.argmin(ys0))])
    out["cham"] = [(t, float(ys0[int(round(t * fps))])) for t, nm in out["ev"] if nm == "cham_dat"]
    return out


def ve_clip(J, img, ten, dang, xem, cao_px=300):
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    fps = 30
    n = int(round(D * fps))
    ts = [i / fps for i in range(n + 1)]
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [mau(J, ci, t) for t in ts]
    bs = []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.08 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = cao_px / h
    font = ImageFont.truetype(FONT, 15)
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    frames = []
    for P in Ps:
        im = A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB")
        d = ImageDraw.Draw(im)
        gy = box[3] * sc                                   # mặt đất y = 0 (ảnh: y xuống, gốc ở box[3])
        d.line([(0, gy), (im.width, gy)], fill=(160, 160, 160), width=2)
        frames.append(im)
    os.makedirs(xem, exist_ok=True)
    gif = os.path.join(xem, f"{dang}_{ten}.gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:-1], duration=int(round(1000 / fps)), loop=0, optimize=False, disposal=1)
    # tờ khung: 12 khung đều, chữ dưới mỗi khung (giờ; sự kiện rơi vào khoảng của khung đó, màu đỏ)
    sel = [int(round(x)) for x in np.linspace(0, n, 13)[:-1]]
    cot = 6
    hang = (len(sel) + cot - 1) // cot
    w0, h0 = frames[0].size
    k = min(1.0, 330.0 / w0)
    tw, th = int(w0 * k), int(h0 * k)
    lab = 44
    sheet = Image.new("RGB", (tw * cot, (th + lab) * hang), BG)
    d = ImageDraw.Draw(sheet)
    gan = {}                                           # sự kiện → khung chọn gần nhất
    for te, nm in ev:
        q = int(np.argmin([abs(ts[i] - te) for i in sel]))
        gan.setdefault(q, []).append(f"{nm} {te:.2f}s")
    for q, idx in enumerate(sel):
        x, y = (q % cot) * tw, (q // cot) * (th + lab)
        sheet.paste(frames[idx].resize((tw, th), Image.LANCZOS), (x, y))
        t = ts[idx]
        d.text((x + 4, y + th + 4), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=font)
        if q in gan:
            d.text((x + 4, y + th + 22), ", ".join(gan[q]), fill=(160, 0, 0), font=font)
    for q in range(1, cot):
        d.line([(q * tw, 0), (q * tw, sheet.height)], fill=(150, 150, 150))
    png = os.path.join(xem, f"{dang}_{ten}.png")
    sheet.save(png)
    return gif, png, len(frames) - 1


def can(J, img, ten, times, ra, phong=2.2):
    """ảnh cận các giây của một clip (cùng khung, phóng to) để soi khớp nối, mép lưới."""
    ci = A.clip(J, ten)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [mau(J, ci, t) for t in times]
    V = np.vstack([np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an]) for P in Ps])
    h = J["game"]["height"]
    box = (V[:, 0].min() - 10, V[:, 1].min() - 10, V[:, 0].max() + 10, V[:, 1].max() + 10)
    sc = phong * 300 / h
    ims = [A.render(J, img, P, box, sc, bg=BG, ss=2, only=only).convert("RGB") for P in Ps]
    font = ImageFont.truetype(FONT, 18)
    out = Image.new("RGB", (ims[0].width * len(ims), ims[0].height), BG)
    for i, (im, t) in enumerate(zip(ims, times)):
        ImageDraw.Draw(im).text((6, 6), f"{ten} {t:.2f}s", fill=(0, 0, 0), font=font)
        out.paste(im, (i * im.width, 0))
    out.save(ra)
    return ra


def main(a):
    dang = a[0]
    rest, i = [], 1
    xem, can_spec = os.path.join(TT, "xem"), []
    while i < len(a):
        if a[i] == "--ra":
            xem = a[i + 1]
            i += 2
        elif a[i] == "--can":
            can_spec.append(a[i + 1])
            i += 2
        elif a[i].startswith("--"):
            i += 1
        else:
            rest.append(a[i])
            i += 1
    path = rest[0] if rest else os.path.join(TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}")
    di = do(J, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f} (60 khung/giây); ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × chiều cao; "
          f"thấp nhất y {di['thap'][0]:.1f}")
    for ten in ("win", "lose"):
        o = do(J, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" + (f"; khung đầu ↔ khung 0 idle (file game) lệch {o['dau_idle0'][0]:.3f}"
                                                                          if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × chiều cao (@ {o['ngang'][1]:.2f}s); cao nhất {o['cao'][0]:.0f}; "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        if "--chi-so" not in a:
            gif, png, nf = ve_clip(J, img, ten, dang, xem)
            print(f"    {gif} ({nf} khung) | {png}")
    for sp in can_spec:
        ten, ts = sp.split(":")
        times = [float(x) for x in ts.split(",")]
        p = os.path.join(xem, f"can_{dang}_{ten}.png")
        print("  cận:", can(J, img, ten, times, p))


if __name__ == "__main__":
    main(sys.argv[1:])
