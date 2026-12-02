# -*- coding: utf-8 -*-
"""Soát chỗ nối: cuối intro = đầu loop, đầu loop = cuối loop (mọi xương; xương hạt chỉ tính khi slot đang hiện).

    py -3 -I kiem_noi.py
"""
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig  # noqa: E402

TSX = [rig.NODE, os.path.join(rig.ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs"), "cong_cu.mts"]


def world(anim, ts, bones):
    r = subprocess.run(TSX + ["world", anim, ts, ",".join(bones)], cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=rig.ENV)
    return json.loads(r.stdout)


def main():
    proj = json.load(open(os.path.join(HERE, "atomspine.json"), encoding="utf-8"))
    L = [a for a in proj["anims"] if a["name"] == "loop"][0]["dur"]
    D = [a for a in proj["anims"] if a["name"] == "intro"][0]["dur"]
    bones = [b["name"] for b in proj["bones"]]
    a = world("intro", str(D), bones)[str(D) if str(D) in world("intro", str(D), bones[:1]) else list(world("intro", str(D), bones[:1]))[0]]
    b = world("loop", f"0,{L}", bones)
    l0, l1 = b["0"], b[list(b)[1]]
    slot_of = {}
    for s in proj["slots"]:
        slot_of.setdefault(s["bone"], s["name"])

    def att_at(anim, slot, t):
        an = [x for x in proj["anims"] if x["name"] == anim][0]
        st = an.get("slots", {}).get(slot, {}).get("attachment")
        cur = [x for x in proj["slots"] if x["name"] == slot][0].get("att")
        for k in st or []:
            if k["t"] <= t + 1e-6:
                cur = k["name"]
        return cur

    bad = 0
    for k in bones:
        d1 = max(abs(x - y) for x, y in zip(a[k], l0[k]))
        d2 = max(abs(x - y) for x, y in zip(l0[k], l1[k]))
        s = slot_of.get(k)
        vis = [att_at("intro", s, D), att_at("loop", s, 0), att_at("loop", s, L)] if s else None
        if vis and vis[0] != vis[1]:
            print("slot", s, "hiện khác nhau ở cuối intro / đầu loop", vis)
            bad += 1
        if vis and vis[1] != vis[2]:
            print("slot", s, "hiện khác nhau ở đầu / cuối loop", vis)
            bad += 1
        if d1 > 0.3 or d2 > 0.3:
            if vis and all(v is None for v in vis):
                continue
            print(f"{k}: cuối intro - đầu loop {d1:.2f}, đầu - cuối loop {d2:.2f}", vis)
            bad += 1
    print("chỗ lệch thấy được:", bad)


if __name__ == "__main__":
    main()
