# -*- coding: utf-8 -*-
"""Đo bước nhảy giữa hai khung liền (60 khung/giây) của mọi xương không phải hạt: góc (độ) và dời (px rig). Bước lớn bất
thường = giật / lật 360°.

    py -3 -I kiem_nhay.py
"""
import json
import math
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig  # noqa: E402

TSX = [rig.NODE, os.path.join(rig.ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs"), "cong_cu.mts"]
HAT = ("la", "cv", "bu", "nb", "nl")


def main():
    proj = json.load(open(os.path.join(HERE, "atomspine.json"), encoding="utf-8"))
    bones = [b["name"] for b in proj["bones"] if not (b["name"].rstrip("0123456789") in HAT and b["name"][-1].isdigit())]
    for an in proj["anims"]:
        dur = an["dur"]
        n = int(round(dur * 60))
        spec = f"0:{dur}:{1 / 60:.6f}"
        r = subprocess.run(TSX + ["world", an["name"], spec, ",".join(bones)], cwd=HERE, capture_output=True, text=True,
                           encoding="utf-8", env=rig.ENV)
        w = json.loads(r.stdout)
        ts = sorted(w, key=float)
        worst = {}
        for a, b in zip(ts, ts[1:]):
            for bn in bones:
                x0, y0, r0 = w[a][bn]
                x1, y1, r1 = w[b][bn]
                dr = abs((r1 - r0 + 180) % 360 - 180)
                dd = math.hypot(x1 - x0, y1 - y0)
                cur = worst.get(bn, (0, 0, 0, 0))
                if dr > cur[0] or dd > cur[2]:
                    worst[bn] = (max(dr, cur[0]), float(a) if dr > cur[0] else cur[1], max(dd, cur[2]), float(a) if dd > cur[2] else cur[3])
        top = sorted(worst.items(), key=lambda kv: -max(kv[1][0] / 6, kv[1][2] / 40))[:8]
        print(an["name"], " ".join(f"{k}: góc {v[0]:.1f}° @{v[1]:.2f} dời {v[2]:.1f} @{v[3]:.2f}" for k, v in top))


if __name__ == "__main__":
    main()
