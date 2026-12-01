# -*- coding: utf-8 -*-
"""Clip TIẾN HOÁ Sơn Viên Nhi (quy_nui_non, rig 3421) → Sơn Viên (quy_nui_1, rig 3612), như quai/doi_tho5_dang2.th(): gộp bản nhẹ dạng 2 vào
rig dạng 1 + clip `evolve` (dạng 1 gồng rung rồi mờ, dạng 2 hiện, lớn dần, dừng đúng khung 0 idle dạng 2); slot ẩn sẵn của hai rig giữ ẩn
suốt clip. Chỉ ĐỌC rig dạng 2 (mặc định bản đang chạy trong game: Assets/03 Art/Heroes/Forms/quy_nui_1/quy_nui_1.atomik), chỉ GHI vào
inbox/quy_nui_non/rig/ (quy_nui_non_th.atomik + khung_evolve.png). Không đụng heroes.json, Resources, Forms.

    py -3 -I ArtGen/Spine/quy_nui_non_th.py [cỡ dạng 1] [cỡ dạng 2] [rig dạng 2]
       cỡ = `size` của form trong heroes.json (mặc định 0,71 / 0,91: hai số đang có). Đổi cỡ thì chạy lại (tỉ lệ dạng 2 trong rig gộp = cỡ2 / cỡ1
       × cao1 / cao2).
"""
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import atomik_dang as A  # noqa: E402

PROJ = os.path.dirname(os.path.dirname(HERE))
RIG1 = os.path.join(HERE, "inbox", "quy_nui_non", "rig")
RIG2_GAME = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", "quy_nui_1", "quy_nui_1.atomik")


def th(co1=0.71, co2=0.91, rig2=RIG2_GAME):
    J, img, ver = A.load(os.path.join(RIG1, "quy_nui_non.atomik"))
    JB, imgB, _ = A.load(rig2)
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1}
    nA_s = len(J["slots"])
    hA, hB = J["game"]["height"], JB["game"]["height"]
    k_B = co2 / co1 * hA / hB
    bi = A.bi(J)
    than = next((i for i, b in enumerate(J["bones"]) if b["parent"] == bi.get("tam")), bi.get("all", bi.get("bone")))
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=than)
    ev = J["anims"][-1]
    n = 0
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
            n += 1
    p = os.path.join(RIG1, "quy_nui_non_th.atomik")
    kq = A.save(p, J, img, ver)
    print(f"{p}: {os.path.getsize(p) // 1024} KB; cỡ {co1} → {co2}; dạng 2 × {k_B:.3f} trong rig gộp; xương rung {J['bones'][than]['name']}; "
          f"{n} slot ẩn giữ ẩn; {kq}")
    ci = A.clip(J, "evolve")
    ts = [0.0, 0.5, 0.9, 1.05, 1.2, 1.35, 1.5, 1.8, 2.2, 2.6, 3.0]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    bs = np.array([A.bounds(P) for P in Ps])
    box = (bs[:, 0].min() - 20, bs[:, 1].min() - 20, bs[:, 2].max() + 20, bs[:, 3].max() + 20)
    sc = 300.0 / max(1.0, box[3] - box[1])
    ims = [A.render(J, img, A.Pose(J).at(ci, t), box, sc, bg=(150, 150, 150)).convert("RGB") for t in ts]
    cot = 6
    out = Image.new("RGB", (cot * ims[0].width, ((len(ims) + cot - 1) // cot) * ims[0].height), (150, 150, 150))
    for i, im in enumerate(ims):
        out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    q = os.path.join(RIG1, "khung_evolve.png")
    out.save(q)
    print(q, out.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    th(float(a[0]) if a else 0.71, float(a[1]) if len(a) > 1 else 0.91, a[2] if len(a) > 2 else RIG2_GAME)
