# -*- coding: utf-8 -*-
"""(soi_giap / Sói Giáp, 2026-12-04) Kiểm hai clip thắng / thua ("win", "lose") trên file .atomik ĐÃ GHÉP (thang_thua/ra/<dạng>.atomik,
bản sẽ vào game), tư thế tính bằng mo_xe/atomik_dang.py (chép đúng AtomikPose.cs). Dùng lại phép đo + GIF của tinh_sat_tt_kiem.py (nối
vòng, góc nhảy 60 khung/giây, bước dời, khung bao, điểm thấp lúc cham_dat) và tờ 12 khung của chien_sat_tt_kiem.py (chỉ gọi, không sửa);
đo thêm cho tướng khiên búa:
  - BÚA: đáy hình búa (slot W_futou) thấp nhất cả clip và ở mỗi khung `cham_dat`, so với mặt đất (đáy bàn chân khung 0 idle);
  - KHIÊN: đáy khiên thấp nhất (không lún đất);
  - CẦM THẬT / KHÔNG KÉO GIÃN: lệch dời riêng (so với dáng gốc) của xương búa W_futou (con nắm tay), khiên W_dunpai3 (con cẳng tay), đầu
    P_tou2, cổ P_shenti8, nắm tay P_shouR31 = 0 nghĩa là búa / khiên gắn cứng vào tay, đầu không rời cổ; góc búa so với nắm tay = 0 (búa
    một mảnh liền đầu + cán nên luôn thẳng hàng); tỉ lệ xương lệch 1 lớn nhất (giãn mảnh);
  - MẶT: khung nào bật mặt há (mat_ha) / mắt nhắm (P_yanjin2, mat_nham).

    py -3 -I ArtGen/Spine/soi_giap_tt_kiem.py <dạng: soi_giap_1|soi_giap_2> [file.atomik] [--chi-so] [--ra <thư mục GIF / tờ khung>]
    py -3 -I ArtGen/Spine/soi_giap_tt_kiem.py can <file.atomik> <clip> <giây,..> <xương tâm> <bán kính> <ảnh ra>   (ảnh cận runtime)
"""
import math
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
import chien_sat_tt_kiem as CS  # noqa: E402  (tờ 12 khung kiểu Tí Tách)

GAN = ("W_futou", "W_dunpai3", "P_tou2", "P_shenti8", "P_shouR31")


def an_slot(J):
    """slot của dạng sau trong rig gộp tiến hoá (n_*): bỏ khỏi khung bao và hình. K.an_slot bỏ MỌI slot ẩn sẵn (fade 1), mà mặt đổi hình
    của dạng non (mat_ha, mat_nham) cũng ẩn sẵn rồi clip mới bật lên → GIF / tờ khung mất mặt; ở đây chỉ bỏ n_*."""
    return {i for i, s in enumerate(J["slots"]) if s["name"].startswith("n_")}


K.an_slot = an_slot  # K.ve_clip, CS.to_khung, can() đều tra K.an_slot lúc gọi


def si(J, ten):
    return [s["name"] for s in J["slots"]].index(ten)


def bi(J, ten):
    return [b["name"] for b in J["bones"]].index(ten)


def day(J, img, P, slot):
    """y thấp nhất của điểm đục hình trong slot (nan nếu tắt)."""
    s = si(J, slot)
    if not any(x[0] == s for x in P.items()):
        return float("nan")
    V = K.duc_tg(J, img, P, bo=[k for k in range(len(J["slots"])) if k != s])
    return float(V[:, 1].min())


def do_them(J, img, ten, fps=30):
    ci = A.clip(J, ten)
    c = J["anims"][ci]
    D = c["dur"]
    n = int(round(D * fps))
    P0 = K.mau(J, A.clip(J, "idle"), 0.0)
    dat = min(day(J, img, P0, "P_tuiL3"), day(J, img, P0, "P_tuiR3"))
    setup = {b: (J["bones"][bi(J, b)]["x"], J["bones"][bi(J, b)]["y"]) for b in GAN}
    ib_f, ib_n = bi(J, "W_futou"), bi(J, "P_shouR31")
    ys_b, ys_k, gan, goc_bua, ti = [], [], {b: 0.0 for b in GAN}, 0.0, (0.0, "")
    mat = {}
    names = [b["name"] for b in J["bones"]]
    for i in range(n + 1):
        t = i / fps
        P = K.mau(J, ci, t)
        ys_b.append(day(J, img, P, "W_futou"))
        ys_k.append(day(J, img, P, "W_dunpai1"))
        for b in GAN:
            k = bi(J, b)
            gan[b] = max(gan[b], float(np.hypot(P.l[k, 0] - setup[b][0], P.l[k, 1] - setup[b][1])))
        goc_bua = max(goc_bua, abs(P.l[ib_f, 2] - J["bones"][ib_f]["rot"]))
        for k, b in enumerate(names):
            if b in ("move", "bone", "root"):
                continue
            d = max(abs(P.l[k, 3] / (J["bones"][k]["sx"] or 1) - 1), abs(P.l[k, 4] / (J["bones"][k]["sy"] or 1) - 1))
            if d > ti[0]:
                ti = (float(d), f"{b} @ {t:.2f}s")
        vis = {J["slots"][s]["name"] for s, a, V, al in P.items()}
        for m in ("mat_ha", "P_yanjin2", "mat_nham"):
            if m in vis:
                mat.setdefault(m, []).append(i)
    cham = [(e["t"], ys_b[int(round(e["t"] * fps))]) for e in c.get("ev", []) if e["name"] == "cham_dat"]

    def khoang(ix):
        if not ix:
            return []
        out, a = [], ix[0]
        for p, q in zip(ix, ix[1:] + [None]):
            if q != p + 1:
                out.append(f"{a / fps:.2f}–{p / fps:.2f}s")
                a = q
        return out
    return dict(dat=dat, bua=(np.nanmin(ys_b), int(np.nanargmin(ys_b)) / fps), khien=(np.nanmin(ys_k), int(np.nanargmin(ys_k)) / fps),
                cham=cham, gan=gan, goc_bua=goc_bua, ti=ti, mat={m: khoang(v) for m, v in mat.items()})


def can(path, ten, ts, xuong, r, ra, sc=2.0):
    """ảnh cận runtime quanh xương `xuong` (bán kính r đơn vị rig) ở các giây ts."""
    J, img, _ = A.load(path)
    ci = A.clip(J, ten)
    an = an_slot(J)
    only = [i for i in range(len(J["slots"])) if i not in an]
    ims = []
    f = ImageFont.truetype(K.FONT, 16)
    for t in ts:
        P = K.mau(J, ci, t)
        c = P.bone_pt(bi(J, xuong))
        im = A.render(J, img, P, (c[0] - r, c[1] - r, c[0] + r, c[1] + r), sc, bg=K.BG, ss=2, only=only).convert("RGB")
        ImageDraw.Draw(im).text((6, 4), f"{ten} {t:.2f}s", fill=(30, 30, 30), font=f)
        ims.append(im)
    out = Image.new("RGB", (sum(i.width for i in ims), ims[0].height), K.BG)
    x = 0
    for im in ims:
        out.paste(im, (x, 0))
        x += im.width
    out.save(ra)
    print(ra, out.size)


def main(a):
    if a[:1] == ["can"]:
        can(a[1], a[2], [float(x) for x in a[3].split(",")], a[4], float(a[5]), a[6])
        return
    dang = a[0]
    rest, i = [], 1
    while i < len(a):
        if a[i] == "--ra":
            K.XEM = a[i + 1]
            i += 2
            continue
        if not a[i].startswith("--"):
            rest.append(a[i])
        i += 1
    path = rest[0] if rest else os.path.join(K.TT, "ra", dang + ".atomik")
    J, img, _ = A.load(path)
    h = J["game"]["height"]
    print(f"{path}: chiều cao game {h:.0f}; clip {[c['name'] for c in J['anims']]}")
    di = K.do(J, img, "idle")
    print(f"  idle: bước dời lớn nhất {di['buoc'][0]:.2f} (60 khung/giây); ngang {di['ngang'][0]:.0f} = {di['ngang'][0] / h:.2f} × cao; "
          f"thấp nhất y {di['thap'][0]:.1f}")
    for ten in ("win", "lose"):
        o = K.do(J, img, ten)
        g = do_them(J, img, ten)
        print(f"  {ten}: {o['dur']:.2f} s, sự kiện {[(round(t, 3), n) for t, n in o['ev']]}")
        print(f"    nối vòng: khung đầu ↔ cuối lệch {o['dau_cuoi'][0]:.3f}" + (f"; khung đầu ↔ khung 0 idle lệch {o['dau_idle0'][0]:.3f}"
                                                                          if ten == "win" else ""))
        print(f"    góc nhảy 60 khung/giây: khoá {o['goc_khoa'][0]:.1f}° ({o['goc_khoa'][1]} @ {o['goc_khoa'][2]:.3f}s), "
              f"thế giới {o['goc_tg'][0]:.1f}° ({o['goc_tg'][1]} @ {o['goc_tg'][2]:.3f}s)")
        print(f"    bước dời lớn nhất {o['buoc'][0]:.2f} ({o['buoc'][1]} @ {o['buoc'][2]:.3f}s)")
        print(f"    ngang lớn nhất {o['ngang'][0]:.0f} = {o['ngang'][0] / h:.2f} × cao (@ {o['ngang'][1]:.2f}s); cao nhất y {o['box'][3]:.0f}; "
              f"thấp nhất y {o['thap'][0]:.1f} (@ {o['thap'][1]:.2f}s); mặt đất (đáy chân idle) y {g['dat']:.1f}")
        print(f"    búa: đáy thấp nhất y {g['bua'][0]:.1f} (@ {g['bua'][1]:.2f}s); lúc cham_dat {[(round(t, 2), round(y, 1)) for t, y in g['cham']]}"
              f" | khiên: đáy thấp nhất y {g['khien'][0]:.1f} (@ {g['khien'][1]:.2f}s)")
        print(f"    gắn cứng (lệch dời riêng lớn nhất): " + ", ".join(f"{b} {v:.3f}" for b, v in g["gan"].items()) +
              f"; góc búa so với nắm tay lệch {g['goc_bua']:.3f}°; tỉ lệ xương lệch 1 lớn nhất {g['ti'][0]:.3f} ({g['ti'][1]})")
        print(f"    mặt: {g['mat']}")
        if "--chi-so" not in a:
            gif, png, nf = K.ve_clip(J, img, ten, dang)
            png = CS.to_khung(J, img, ten, dang)
            print(f"    {gif} ({nf} khung) | {png}")


if __name__ == "__main__":
    main(sys.argv[1:])
