"""Phân tích dải gáy trong mảnh đầu lai_head_k của hai_long_1: toạ độ thế giới (setup) của đỉnh lưới đầu + cổ, vẽ ra ảnh để chọn vùng."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
W = {b["name"]: b for b in json.load(open(os.path.join(D, "world_setup.json")))}


def world(infl):
    x = y = 0.0
    for bn, lx, ly, w in infl:
        b = W[bn]
        r = math.radians(b["rot"])
        c, s = math.cos(r), math.sin(r)
        px = b["x"] + c * lx * b["sx"] - s * ly * b["sy"]
        py = b["y"] + s * lx * b["sx"] + c * ly * b["sy"]
        x += w * px
        y += w * py
    return x, y


def load(name):
    d = json.load(open(os.path.join(D, name)))
    P = [world(v) for v in d["weights"]]
    return d, P


if __name__ == "__main__":
    head, HP = load("head_full.json")
    neck, NP = load("neck_full.json")
    # khung vẽ
    xs = [p[0] for p in HP + NP]
    ys = [p[1] for p in HP + NP]
    x0, x1, y0, y1 = min(xs) - 20, max(xs) + 20, min(ys) - 20, max(ys) + 20
    K = 2.0
    im = Image.new("RGB", (int((x1 - x0) * K), int((y1 - y0) * K)), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    T = lambda p: ((p[0] - x0) * K, (y1 - p[1]) * K)

    def tris(d, P, col):
        t = d["tris"]
        for i in range(0, len(t), 3):
            dr.polygon([T(P[t[i]]), T(P[t[i + 1]]), T(P[t[i + 2]])], outline=col)

    tris(neck, NP, (120, 160, 255))
    tris(head, HP, (255, 150, 120))
    # tô đỉnh đầu theo xương trội
    colb = {"hk": (200, 0, 0), "bk0": (0, 150, 0), "bk1": (0, 90, 0)}
    for v, p in zip(head["weights"], HP):
        top = max(v, key=lambda e: e[3])[0]
        x, y = T(p)
        dr.ellipse([x - 2, y - 2, x + 2, y + 2], fill=colb.get(top, (0, 0, 0)))
    # xương cổ
    for n in ["nk8", "nk9", "nk10", "nk11", "nk12", "nk13", "hk", "bk0", "bk1"]:
        b = W[n]
        x, y = T((b["x"], b["y"]))
        dr.rectangle([x - 4, y - 4, x + 4, y + 4], outline=(0, 0, 0))
        dr.text((x + 6, y - 6), n, fill=(0, 0, 0))
    # lưới toạ độ 50 px
    for gy in range(int(y0) // 50 * 50, int(y1), 50):
        dr.text(T((x0 + 2, gy)), str(gy), fill=(150, 150, 150))
        dr.line([T((x0, gy)), T((x0 + 15, gy))], fill=(150, 150, 150))
    for gx in range(int(x0) // 50 * 50, int(x1), 50):
        dr.text(T((gx, y0 + 12)), str(gx), fill=(150, 150, 150))
    im.save(os.path.join(D, "phan_tich.png"))
    print("bbox", round(x0), round(x1), round(y0), round(y1), "size", im.size)
