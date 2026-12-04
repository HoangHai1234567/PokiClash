# -*- coding: utf-8 -*-
"""(chien_sat / Thiết Vệ, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") trên file .atomik ĐÃ GHÉP (thang_thua/ra/<dạng>.atomik,
bản sẽ vào game), tư thế tính bằng mo_xe/atomik_dang.py (chép đúng AtomikPose.cs). Dùng lại phép đo + GIF / tờ khung của
tinh_sat_tt_kiem.py (nối vòng, góc nhảy 60 khung/giây, bước dời, khung bao, điểm thấp lúc cham_dat), đo thêm cho tướng cầm giáo:
  - ĐUÔI GIÁO: điểm thấp nhất của hình giáo (slot wuqi_01) ở mỗi khung `cham_dat` và thấp nhất cả clip (đuôi chạm đất ~0, không lún);
  - NẮM TAY CẦM GIÁO: phần trăm hình nắm tay (slot sizhi_01) còn thấy, thấp nhất cả clip (tay bị mũ / khiên che hết là mất "cầm");
  - KHÉP TAY: nắm tay vẫn ôm cán giáo (tâm nắm tay cách trục giáo bao nhiêu, đơn vị rig) ở mọi khung.

    py -3 -I ArtGen/Spine/chien_sat_tt_kiem.py <dạng: chien_sat_1|chien_sat_2> [file.atomik] [--chi-so]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402
import tinh_sat_tt_kiem as K  # noqa: E402  (chỉ dùng lại hàm đo / vẽ, không sửa)


def slot_i(J, ten):
    return [s["name"] for s in J["slots"]].index(ten)


def lo_nam(J, img, P, s_nam, box, sc=0.6):
    """phần trăm điểm đục của nắm tay còn thấy: vẽ cả hình, vẽ bỏ nắm tay, so ở chỗ nắm tay đục."""
    an = K.an_slot(J)
    tat = [i for i in range(len(J["slots"])) if i not in an]
    a = np.asarray(A.render(J, img, P, box, sc, bg=(0, 0, 0), ss=1, only=tat).convert("RGB"), float)
    b = np.asarray(A.render(J, img, P, box, sc, bg=(0, 0, 0), ss=1, only=[i for i in tat if i != s_nam]).convert("RGB"), float)
    c = np.asarray(A.render(J, img, P, box, sc, bg=None, ss=1, only=[s_nam]))[..., 3] > 128
    thay = (np.abs(a - b).sum(-1) > 12) & c
    return float(thay.sum()) / max(1, int(c.sum()))


def do_giao(J, img, ten, fps=30):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    s_g, s_n = slot_i(J, "wuqi_01"), slot_i(J, "sizhi_01")
    ys, lo, ke = [], [], []
    h = J["game"]["height"]
    for i in range(n + 1):
        P = K.mau(J, ci, i / fps)
        it = {s: (a, V, al) for s, a, V, al in P.items()}
        if s_g in it and it[s_g][2] > 0.05:
            V = K.duc_tg(J, img, P, bo=[k for k in range(len(J["slots"])) if k != s_g])
            ys.append(float(V[:, 1].min()))
            # trục giáo: hai đầu xa nhất của các điểm đục giáo (giáo dài, mảnh)
            Vc = V - V.mean(0)
            u = np.linalg.svd(Vc, full_matrices=False)[2][0]
            if s_n in it:
                Vn = it[s_n][1].mean(0)
                d = Vn - V.mean(0)
                ke.append(float(abs(d[0] * u[1] - d[1] * u[0])))
        else:
            ys.append(float("nan"))
        if i % 2 == 0:
            B = A.bounds(P)
            lo.append((lo_nam(J, img, P, s_n, (B[0] - 10, B[1] - 10, B[2] + 10, B[3] + 10)), i / fps))
    cham = [(e["t"], ys[int(round(e["t"] * fps))]) for e in c.get("ev", []) if e["name"] == "cham_dat"]
    return dict(thap=(np.nanmin(ys), int(np.nanargmin(ys)) / fps), cham=cham, lo=min(lo), ke=max(ke) if ke else float("nan"), cao=h)


def to_khung(J, img, ten, dang, n=12, cot=6, fh=300):
    """tờ 12 khung kiểu mẫu Tí Tách (soi.to_khung): khung đều từ 0 tới hết clip (clip lặp bỏ khung cuối trùng khung 0), khung nhìn
    chung, vạch đất, giờ ghi dưới mỗi khung, sự kiện (đỏ) dưới giờ nếu rơi trong ± nửa khoảng cách hai khung. Vẽ bằng runtime thật."""
    ci = A.clip(J, ten)
    D = J["anims"][ci]["dur"]
    ev = [(e["t"], e["name"]) for e in J["anims"][ci].get("ev", [])]
    ts = np.linspace(0, D, n + 1)[:n]
    an = K.an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    Ps = [K.mau(J, ci, t) for t in ts]
    bs = []
    for P in Ps:
        V = np.vstack([V for s, a, V, al in P.items() if al > 0.05 and s not in an])
        bs.append((V[:, 0].min(), V[:, 1].min(), V[:, 0].max(), V[:, 1].max()))
    bs = np.array(bs)
    h = J["game"]["height"]
    pad = 0.05 * h
    box = (bs[:, 0].min() - pad, min(bs[:, 1].min(), 0.0) - pad, bs[:, 2].max() + pad, bs[:, 3].max() + pad)
    sc = fh / (box[3] - box[1])
    tw = int(round((box[2] - box[0]) * sc))
    lab = 36
    rows = (n + cot - 1) // cot
    sheet = Image.new("RGB", (cot * tw, rows * (fh + lab)), K.BG)
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(K.FONT, 14)
    for k, (t, P) in enumerate(zip(ts, Ps)):
        im = A.render(J, img, P, box, sc, bg=K.BG, ss=2, only=only).convert("RGB")
        x, y = (k % cot) * tw, (k // cot) * (fh + lab)
        sheet.paste(im, (x, y))
        gy = y + int(round(box[3] * sc))
        d.line([(x, gy), (x + tw, gy)], fill=(160, 160, 160), width=1)
        d.text((x + 4, y + fh + 2), f"{ten} {t:.2f}s", fill=(20, 20, 20), font=f)
        evs = [nm for te, nm in ev if abs(te - t) <= D / (2 * n) + 1e-6]
        if evs:
            d.text((x + 4, y + fh + 18), " ".join(evs), fill=(150, 20, 20), font=f)
        d.line([(x + tw - 1, y), (x + tw - 1, y + fh + lab)], fill=(150, 150, 150))
    png = os.path.join(K.XEM, f"{dang}_{ten}.png")
    sheet.save(png)
    return png


def main(a):
    dang = a[0]
    rest = [x for x in a[1:] if not x.startswith("--")]
    path = rest[0] if rest else os.path.join(K.TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}; slot ẩn sẵn (dạng gộp) {len(K.an_slot(J))}")
    di = K.do(J, img, "idle")
    gi = do_giao(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f} (60 khung/giây); ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; "
          f"thấp nhất y {di['thap'][0]:.1f}; nắm tay còn thấy ít nhất {100 * gi['lo'][0]:.0f} %; tâm nắm tay cách trục giáo {gi['ke']:.1f}")
    for ten in ("win", "lose"):
        o = K.do(J, img, ten)
        g = do_giao(J, img, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" + (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}"
                                                                          if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); thấp nhất y "
              f"{o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); điểm thấp lúc cham_dat: {[(round(t, 2), round(y, 1)) for t, y in o['cham']]}")
        print(f"    đuôi giáo: thấp nhất y {g['thap'][0]:.1f} (@ {g['thap'][1]:.2f}s); lúc cham_dat "
              f"{[(round(t, 2), round(y, 1)) for t, y in g['cham']]}")
        print(f"    nắm tay còn thấy ít nhất {100 * g['lo'][0]:.0f} % (@ {g['lo'][1]:.2f}s); tâm nắm tay cách trục giáo tối đa {g['ke']:.1f}")
        if "--chi-so" not in a:
            gif, png, nf = K.ve_clip(J, img, ten, dang)          # GIF tốc độ thật (+ tờ khung kiểu tinh_sat, ghi đè ngay dưới)
            png = to_khung(J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


if __name__ == "__main__":
    main(sys.argv[1:])
