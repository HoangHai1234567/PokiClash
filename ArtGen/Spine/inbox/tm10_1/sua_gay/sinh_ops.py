"""Sinh fix_gay.ops: dải gáy của lưới đầu (hk/lai_head_k) đi theo chuỗi xương cổ thay vì xương đầu.

Đỉnh lưới đầu nằm bên trái (x < XCUT) và thấp hơn Y1 (toạ độ thế giới, dáng setup) lấy trọng số của lưới cổ (cck/lai_neck_k) tại
chỗ đó (nội suy nghịch đảo khoảng cách từ K đỉnh cổ gần nhất), trộn với trọng số cũ theo t: t=1 khi y <= Y0, t=0 khi y >= Y1.
Vector trọng số đích đặt bằng chuỗi `att.weight mode=set`: xương đầu w=1, mỗi xương sau w_j / S_j (S_j = tổng j xương đầu).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phan_tich import load  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
XCUT = float(os.environ.get("XCUT", -35))
Y0 = float(os.environ.get("Y0", 395))
Y1 = float(os.environ.get("Y1", 440))
MODE = os.environ.get("MODE", "y")
CX, CY, SL = (float(os.environ.get(k, v)) for k, v in (("CX", -40), ("CY", 395), ("SL", 0.2875)))
D0, D1 = float(os.environ.get("D0", -10)), float(os.environ.get("D1", 40))
XA, XB = float(os.environ.get("XA", -45)), float(os.environ.get("XB", 20))
K = 8
MAXN = 3     # số xương cổ giữ lại sau nội suy
MAXALL = 4   # số xương tối đa mỗi đỉnh sau trộn


def smooth(e0, e1, x):
    if e1 == e0:
        return 0.0 if x < e0 else 1.0
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def top(wmap, n):
    it = sorted(wmap.items(), key=lambda kv: -kv[1])[:n]
    s = sum(w for _, w in it)
    return [(b, w / s) for b, w in it]


def main():
    head, HP = load("head_full.json")
    neck, NP = load("neck_full.json")
    nw = [{b: w for b, _, _, w in v} for v in neck["weights"]]
    targets = {}
    for i, (v, (x, y)) in enumerate(zip(head["weights"], HP)):
        if MODE == "line":
            # đường ranh xiên qua góc cằm (CX, CY) với độ dốc SL; d > 0 là phía đầu/bờm
            d = y - (CY + SL * (x - CX))
            t = (1.0 - smooth(D0, D1, d)) * (1.0 - smooth(XA, XB, x))
        else:
            if x >= XCUT or y >= Y1:
                continue
            t = 1.0 - smooth(Y0, Y1, y)
        if t <= 0.001:
            continue
        # nội suy từ K đỉnh cổ gần nhất
        dists = sorted(((x - px) ** 2 + (y - py) ** 2, j) for j, (px, py) in enumerate(NP))[:K]
        acc = {}
        tot = 0.0
        for d2, j in dists:
            k = 1.0 / (d2 + 1.0)
            tot += k
            for b, w in nw[j].items():
                acc[b] = acc.get(b, 0.0) + k * w
        neckv = top({b: w / tot for b, w in acc.items()}, MAXN)
        mix = {}
        for b, _, _, w in v:
            mix[b] = mix.get(b, 0.0) + (1 - t) * w
        for b, w in neckv:
            mix[b] = mix.get(b, 0.0) + t * w
        mix = {b: w for b, w in mix.items() if w >= 0.01}
        targets[i] = top(mix, MAXALL)

    # gom op theo (xương, giá trị) để một dòng phủ nhiều đỉnh
    steps = {}
    order = []
    for i, vec in targets.items():
        s = 0.0
        for j, (b, w) in enumerate(vec):
            s += w
            val = 1.0 if j == 0 else w / s
            key = (j, b, round(val, 4))
            if key not in steps:
                steps[key] = []
                order.append(key)
            steps[key].append(i)
    order.sort(key=lambda k: k[0])  # bước 0 (đặt w=1) trước, rồi bước 1, 2, ...
    lines = ["# hai_long_1: dải gáy trong lưới đầu bám chuỗi xương cổ (sinh bởi sinh_ops.py)",
             f"# MODE={MODE} XCUT={XCUT} Y0={Y0} Y1={Y1} CX={CX} CY={CY} SL={SL} D0={D0} D1={D1} XA={XA} XB={XB} K={K}; {len(targets)} đỉnh"]
    for key in order:
        j, b, val = key
        idx = ",".join(str(i) for i in sorted(steps[key]))
        lines.append(f"att.weight hk lai_head_k bone={b} w={val} i={idx} mode=set")
    out = os.path.join(D, "fix_gay.ops")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"{len(targets)} đỉnh, {len(order)} dòng -> {out}")
    json.dump({str(k): v for k, v in targets.items()}, open(os.path.join(D, "targets.json"), "w"))


if __name__ == "__main__":
    main()
