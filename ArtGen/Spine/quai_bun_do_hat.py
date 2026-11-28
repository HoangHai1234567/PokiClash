# -*- coding: utf-8 -*-
"""Đo bộ số hạt HatBun.cs (Bùn Ngoạm, suất ho_kim_cuong) trên rig quái bùn (2026-11-28, khi đưa dạng 1 Bùn Ngoạm Nhi vào game).

Chạy trên dạng 2 (rig trong game, Heroes/Forms/quai_bun_1) để soát cách đo ra lại bảng số dạng 2 đang có trong HatBun.cs (đường xương move
của chiêu cuối, vai tay co giãn, chỗ cắm tay, tâm / bán kính quả bóng, miệng to / thường, cục đất ra sân), rồi trên dạng 1
(inbox/quai_bun_non/rig/quai_bun_non.atomik). Số dạng 1 trong HatBun.BunD1 = số dạng 2 + chênh hai rig (hoặc × tỉ lệ với cỡ: gai, bán kính).
Đơn vị: chiều cao dáng đứng (game.height); x về phía đối thủ, y lên. In ra màn hình và ghi quai_bun_do_hat.json cạnh script.

    py -3 -I ArtGen/Spine/quai_bun_do_hat.py [d2] [d1]
"""
import os, sys, json
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "ArtGen", "Spine", "mo_xe"))
import atomik_dang as A

RIGS = {
    "d2": os.path.join(ROOT, "Assets", "03 Art", "Heroes", "Forms", "quai_bun_1", "quai_bun_1.atomik"),
    "d1": os.path.join(ROOT, "ArtGen", "Spine", "inbox", "quai_bun_non", "rig", "quai_bun_non.atomik"),
}
MOVE_T = [0, 0.20, 0.42, 0.50, 0.56, 0.66, 0.74, 0.80, 0.86, 0.92, 0.99, 1.10, 3.44, 3.47, 3.50, 3.54, 3.65, 3.75, 3.90]


class Rig:
    def __init__(self, p):
        self.J, self.img, _ = A.load(p)
        self.H = self.J["game"]["height"]
        self.b = A.bi(self.J)
        self.s = A.si(self.J)
        self.P = A.Pose(self.J)
        self.sgn = 1.0

    def at(self, clip, t):
        self.P.at(A.clip(self.J, clip), t)
        return self

    def bone(self, name):
        p = self.P.bone_pt(self.b[name])
        return np.array([self.sgn * p[0], p[1]]) / self.H

    def slot_box(self, name):
        si = self.s[name]
        a = self.P.att[si]
        if a < 0:
            return None
        V = self.P.verts(a)
        x = self.sgn * V[:, 0] / self.H
        y = V[:, 1] / self.H
        return np.array([x.min(), y.min(), x.max(), y.max()]), np.c_[x, y]


def do(key):
    R = Rig(RIGS[key])
    # hướng mặt: xương move lúc lao (skill 0,80) phải ở x dương
    R.sgn = 1.0 if R.at("skill", 0.8).bone("move")[0] > 0 else -1.0
    out = {"H": R.H, "sgn": R.sgn}
    mv = []
    for t in MOVE_T:
        m = R.at("skill", t).bone("move")
        mv += [t, round(float(m[0]), 3), round(float(m[1]), 3)]
    out["MoveB"] = mv
    out["MoveMax"] = max(mv[1::3])
    # quả bóng: khung bao slot bong_mat (mặt bóng) ở skill 1,5, so với move
    R.at("skill", 1.5)
    m = R.bone("move")
    bx, _ = R.slot_box("bong_mat")
    c = np.array([(bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2])
    out["Bong_box"] = [round(float(v), 3) for v in (c - m)] + [round(float((bx[2] - bx[0]) / 2), 3), round(float((bx[3] - bx[1]) / 2), 3)]
    out["Bong_bone"] = [round(float(v), 3) for v in (R.bone("bong") - m)]
    # gai: mũi gai (đỉnh xa nhất tâm bóng) ở 2,5 (mọi gai đã trồi), so với tâm khung bóng
    R.at("skill", 2.5)
    m2 = R.bone("move")
    bx, _ = R.slot_box("bong_mat")
    c2 = np.array([(bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2])
    gai = []
    for g in range(22):
        r = R.slot_box(f"gai{g}")
        if r is None:
            gai.append(None)
            continue
        _, V = r
        d = V - c2
        k = int(np.argmax((d ** 2).sum(1)))
        gai.append((round(float(np.degrees(np.arctan2(d[k, 1], d[k, 0]))), 1), round(float(np.hypot(*d[k])), 3)))
    out["gai"] = gai
    # miệng to (xương mieng_to) lúc nhổ 3,47 và lúc há khi lao (0,56..0,92), miệng thường (mieng) lúc ọe 3,12; so với move
    for nm, bn, ts in (("MiengTo", "mieng_to", [3.47]), ("Ham", "mieng_to", [0.56, 0.66, 0.74, 0.80, 0.86]), ("Mieng", "mieng", [3.12])):
        vs = []
        for t in ts:
            R.at("skill", t)
            vs.append(R.bone(bn) - R.bone("move"))
        out[nm] = [[round(float(a), 3), round(float(b), 3)] for a, b in vs]
    # đòn thường: gốc tay co giãn. Thử các xương ứng viên ở attack 0,42 (vươn) và 0,5 (trúng)
    for t in (0.42, 0.5):
        R.at("attack", t)
        out[f"atk_{t}"] = {n: [round(float(v), 3) for v in R.bone(n)] for n in ("fly_tay0", "all2", "bone19", "bone7", "shouL2", "far")}
    # mana: chỗ tay cắm 0,60, nắm đấm khổng lồ lúc trúng 0,84
    R.at("cast", 0.60)
    out["cast_0.6"] = {n: [round(float(v), 3) for v in R.bone(n)] for n in ("fly_tay0", "all2", "bone10", "bone22", "bone19", "bone7")}
    for nm in ("tay_gan", "tay_xa_duoi", "G_shouzhang"):
        r = R.slot_box(nm)
        if r is not None:
            out[f"cast_0.6_{nm}"] = [round(float(v), 3) for v in r[0]]
    for t in (0.74, 0.84, 1.0):
        R.at("cast", t)
        r = R.slot_box("nam_ngam")
        f = R.bone("far")
        out[f"nam_{t}"] = None if r is None else {"far": [round(float(v), 3) for v in f], "box": [round(float(v), 3) for v in r[0]],
                                                 "day_duoi_far": round(float(f[1] - r[0][1]), 3)}
    # ra sân: cục đất (slot bong_dat, xương cuc) lúc nảy 0,36 / 0,76 và bung 0,84
    for t in (0.36, 0.76, 0.84):
        R.at("appear", t)
        r = R.slot_box("bong_dat")
        out[f"cuc_{t}"] = {"bone": [round(float(v), 3) for v in R.bone("cuc")],
                           "box": None if r is None else [round(float(v), 3) for v in r[0]]}
    return out


if __name__ == "__main__":
    res = {k: do(k) for k in sys.argv[1:] or ["d2", "d1"]}
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quai_bun_do_hat.json")
    json.dump(res, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print("=====", k)
        for kk, vv in v.items():
            print(" ", kk, json.dumps(vv, ensure_ascii=False))
