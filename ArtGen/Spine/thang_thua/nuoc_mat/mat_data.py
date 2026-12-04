# -*- coding: utf-8 -*-
"""Đổi điểm mắt (diem_*.json, toạ độ ảnh mat_tool) sang toạ độ trong xương rig, ghi nuoc_mat.json cho Unity + ảnh soi.
    py -3 -I mat_data.py <ra nuoc_mat.json> [soi]
JSON ra: {"forms": [{"form": "<dạng>", "eyes": [{"bone": "<tên>", "x": .., "y": .., "w": .., "a": ..}]}]}
x, y: điểm mép dưới mắt trong hệ xương (điểm ảnh rig, y lên); w: bề rộng mắt (điểm ảnh rig); a: góc trục x của xương tại điểm
đó ở idle khung 0 (độ, ngược kim đồng hồ) để runtime tính độ nghiêng đầu so với dáng đứng.
"""
import glob, json, math, os, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
META = os.path.join(HERE, "meta")
IMG = os.path.join(HERE, "..", "xem", "mat")  # ảnh nháp (thang_thua/xem: gitignore)
os.makedirs(IMG, exist_ok=True)
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Spine", "mo_xe"))
import atomik_dang as A  # noqa: E402

F = "C:/Windows/Fonts/arial.ttf"


def find(form):
    return glob.glob(os.path.join(PROJ, "Assets", "03 Art", "Heroes", "*", form, form + ".atomik"))[0]


def weights(J, ai):
    """mỗi đỉnh: list (bone, weight)."""
    w = J["atts"][ai]["wInfo"]
    out, k = [], 0
    while k < len(w):
        n = int(w[k]); k += 1
        out.append([(int(w[k + 4 * j]), w[k + 4 * j + 3]) for j in range(n)])
        k += 4 * n
    return out


def bary(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d = v0[0] * v1[1] - v1[0] * v0[1]
    if abs(d) < 1e-9:
        return None
    u = (v2[0] * v1[1] - v1[0] * v2[1]) / d
    v = (v0[0] * v2[1] - v2[0] * v0[1]) / d
    return 1 - u - v, u, v


def bone_at(J, img, P, pt):
    """xương của mảnh vẽ trên cùng phủ điểm pt (rig, y lên); trả (bone, slot)."""
    H, W = img.shape[:2]
    for s, ai, V, al in reversed(P.items()):
        tris = np.array(J["atts"][ai]["tris"]).reshape(-1, 3)
        uv = A.uv_px(J, img, ai)
        for t in tris:
            l = bary(pt, V[t[0]], V[t[1]], V[t[2]])
            if l is None or min(l) < -1e-6:
                continue
            q = l[0] * uv[t[0]] + l[1] * uv[t[1]] + l[2] * uv[t[2]]
            qx, qy = int(min(W - 1, max(0, q[0]))), int(min(H - 1, max(0, q[1])))
            if img[qy, qx, 3] < 80:
                continue
            ws = weights(J, ai)
            acc = {}
            for li, vi in zip(l, t):
                for b, wt in ws[vi]:
                    acc[b] = acc.get(b, 0) + li * wt
            b = max(acc, key=acc.get)
            return b, J["slots"][s]["name"]
    # không mảnh nào phủ: đỉnh gần nhất
    best = None
    for s, ai, V, al in P.items():
        dd = np.hypot(*(V - pt).T)
        i = int(np.argmin(dd))
        if best is None or dd[i] < best[0]:
            ws = weights(J, ai)[i]
            best = (dd[i], max(ws, key=lambda x: x[1])[0], J["slots"][s]["name"])
    return best[1], best[2] + " (gần nhất)"


def local(P, b, p):
    a, bb, c, d, x, y = P.w[b]
    M = np.array([[a, bb], [c, d]])
    return np.linalg.solve(M, p - np.array([x, y]))


def angle(P, b, l):
    p0 = P.bone_pt(b, l[0], l[1])
    p1 = P.bone_pt(b, l[0] + 10, l[1])
    return math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))


def main(out, soi=False):
    diem = {}
    notes = {}
    for p in sorted(glob.glob(os.path.join(HERE, "diem_*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        notes.update(d.pop("_ghi_chu", {}) or {})
        diem.update(d)
    H = json.load(open(os.path.join(PROJ, "Assets", "02 Data", "Json", "heroes.json"), encoding="utf-8"))["heroes"]
    order = [f["aola"] for h in H for f in h["forms"]]
    forms, rows = [], []
    for fm in order:
        if fm not in diem:
            print(f"{fm}: CHƯA CÓ ĐIỂM")
            continue
        eyes = diem[fm] or []
        if not eyes:
            print(f"{fm}: không mắt")
            continue
        meta = json.load(open(os.path.join(META, f"_{fm}.json")))
        box, sc = meta["box"], meta["sc"]
        J, img, _ = A.load(find(fm))
        P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
        ee = []
        for x, y, w in eyes:
            pt = np.array([box[0] + x / sc, box[3] - y / sc])
            b, sl = bone_at(J, img, P, pt)
            l = local(P, b, pt)
            ee.append({"bone": J["bones"][b]["name"], "x": round(float(l[0]), 2), "y": round(float(l[1]), 2),
                       "w": round(w / sc, 2), "a": round(angle(P, b, l), 2)})
            print(f"{fm}: mắt ({x:.0f},{y:.0f}) w {w:.0f} → xương {J['bones'][b]['name']} [{sl}]")
        forms.append({"form": fm, "eyes": ee})
        rows.append((fm, J, img, ee))
    json.dump({"forms": forms}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ghi {out}: {len(forms)} dạng có mắt")
    if soi:
        sheets(rows)


def sheets(rows, per=8, cell=170):
    """mỗi dạng một hàng: 5 khung clip lose (đầu, 1/4, 1/2, 3/4, giữa vòng) + idle 0, chấm đỏ = chỗ nước mắt đọng (theo xương)."""
    f = ImageFont.truetype(F, 12)
    for si in range(0, len(rows), per):
        part = rows[si:si + per]
        sheet = Image.new("RGB", (cell * 6, cell * len(part)), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for r, (fm, J, img, ee) in enumerate(part):
            names = [a["name"] for a in J["anims"]]
            ci = names.index("lose") if "lose" in names else names.index("idle")
            dur = J["anims"][ci]["dur"]
            ts = [("idle", 0.0)] + [(J["anims"][ci]["name"], dur * k / 5) for k in range(5)]
            Ps = [A.Pose(J).at(names.index(c), t) for c, t in ts]
            bi = A.bi(J)
            hgt = (J.get("game") or {}).get("height") or 300
            for c, ((cn, t), P) in enumerate(zip(ts, Ps)):
                # cận quanh các mắt của khung này: nửa cạnh = max(0,2 chiều cao, 2,5 bề rộng mắt)
                pts = np.array([P.bone_pt(bi[e["bone"]], e["x"], e["y"]) for e in ee])
                half = max(0.2 * hgt, 2.5 * max(e["w"] for e in ee), 0.6 * (pts[:, 0].max() - pts[:, 0].min()))
                cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
                x0, y0, x1, y1 = cx - half, cy - half, cx + half, cy + half
                sc = (cell - 8) / (2 * half)
                box = (x0, y0, x1, y1)
                im = A.render(J, img, P, box, sc, bg=(225, 225, 225), ss=1).convert("RGB")
                dd = ImageDraw.Draw(im)
                for e in ee:
                    p = P.bone_pt(bi[e["bone"]], e["x"], e["y"])
                    X, Y = (p[0] - x0) * sc, (y1 - p[1]) * sc
                    hw = e["w"] * sc / 2
                    dd.line([(X - hw, Y), (X + hw, Y)], fill=(255, 0, 0), width=2)
                    dd.ellipse([X - 2.5, Y - 2.5, X + 2.5, Y + 2.5], fill=(255, 0, 0))
                sheet.paste(im, (c * cell + 4, r * cell + 4))
                d.text((c * cell + 6, r * cell + 4), f"{fm} {cn} {t:.1f}" if c else f"{fm} idle", fill=(0, 0, 160), font=f)
        p = os.path.join(IMG, f"soi_{si // per + 1:02d}.png")
        sheet.save(p)
        print(p)


if __name__ == "__main__":
    main(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "soi")
