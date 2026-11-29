# -*- coding: utf-8 -*-
"""QUỶ ĐÁ: ảnh động (GIF 25 khung/giây) từng clip của hai bản .atomik + trang xem, vẽ bằng atomik_dang (không Chrome).

    py -3 -I ArtGen/Spine/quy_da/quy_da_xem.py     out/quy_da_1.atomik, out/quy_da_2.atomik → xem/d<dạng>_<clip>.gif + xem/index.html

Mỗi GIF cùng một khung cho cả clip (chân ở cùng chỗ), chừa sẵn ±520 px quanh gốc để thấy nắm đấm bay. Dạng 1 có clip evolve (dạng 2 hiện
lúc 1,1 s). Tờ khung AtomSpine `xem/k<dạng>_<clip>.png` dựng riêng bằng `atom sheet`.
"""
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "mo_xe"))
import atomik_dang as A  # noqa: E402

XEM = os.path.join(HERE, "xem")
FPS = 25
BG = (236, 226, 204)
SC = 0.3
LOOP = {"idle", "walk"}


def form(f):
    J, img, ver = A.load(os.path.join(HERE, "out", f"quy_da_{f}.atomik"))
    g = J.get("game") or {}
    rows = []
    for an in J["anims"]:
        name, dur = an["name"], an["dur"]
        ci = A.clip(J, name)
        n = max(2, round(dur * FPS))
        ts = [dur * i / n for i in range(n + (0 if name in LOOP else 1))]
        poses = [A.Pose(J).at(ci, t) for t in ts]
        bs = []
        for P in poses:
            try:
                bs.append(A.bounds(P))
            except ValueError:       # khung trống (appear khung đầu, die cuối)
                pass
        bs = np.array(bs)
        pad = 30
        box = (min(bs[:, 0].min(), -560) - pad, min(bs[:, 1].min(), 0) - pad, max(bs[:, 2].max(), 560) + pad, bs[:, 3].max() + pad)
        frames = [A.render(J, img, P, box, SC, bg=BG, ss=1).convert("RGB") for P in poses]
        p = os.path.join(XEM, f"d{f}_{name}.gif")
        frames[0].save(p, save_all=True, append_images=frames[1:], duration=int(1000 / FPS), loop=0, disposal=2)
        hit = ""
        if name in (g.get("hitClips") or []):
            hit = f" · trúng {g['hitTimes'][g['hitClips'].index(name)]} s"
        rows.append(f"<figure><img src='d{f}_{name}.gif'><figcaption>{name} · {dur:.2f} s{hit}</figcaption></figure>")
        print(f"{p}: {len(frames)} khung")
    head = (f"<h2>Dạng {f} · cao {g.get('height')} · far {g.get('far')} · stay {g.get('stay')} · muzzle {g.get('muzzle')}</h2>")
    return head + "<div class='hang'>" + "".join(rows) + "</div>"


def main():
    os.makedirs(XEM, exist_ok=True)
    body = form("1") + form("2")
    html = ("<!doctype html><meta charset='utf-8'><title>Quỷ đá</title><style>body{background:#2b303a;color:#eee;font:14px sans-serif;"
            "padding:12px}h2{font-size:15px;margin:18px 0 8px}.hang{display:flex;flex-wrap:wrap;gap:12px}figure{margin:0;background:#3a404c;"
            "padding:6px;border-radius:6px}img{display:block;max-width:420px}</style><h1 style='font-size:18px'>Quỷ đá (suất thach_nhan) · "
            "animation chưa viền</h1>" + body)
    open(os.path.join(XEM, "index.html"), "w", encoding="utf-8").write(html)
    print(os.path.join(XEM, "index.html"))


if __name__ == "__main__":
    main()
