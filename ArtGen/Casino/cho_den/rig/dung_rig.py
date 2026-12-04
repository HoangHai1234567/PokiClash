# Dựng rig lão Quạ (Chợ Đen bản rig, 2026-12-04) trong AtomSpine. Đọc atom/geo.json (chuan_bi.py), sinh atom/ops/*.ops rồi chạy
# `atom do -f`. Toạ độ: px ảnh gốc (1024 x 1536) -> thế giới AtomSpine: x = px − 512, y = OY − py với OY = GROUND + NANG: chân lão đứng ở
# y = NANG (520) chứ không ở 0. DealerRig (lớp trước bỏ viền sticker chỗ lớp sau phủ, chỉ phía TRÊN mép bàn TableY = 500 của rig) dùng
# chung với Lão Mực: nâng cả người lên trên y 500 thì mặt trước túi + bàn tay (lớp trước) không có viền riêng đè lên vạt.
#
# Xương:
#   root > move (mặt đất giữa hai giày) > hip > bung > nguc > neck > head > mu > long1 > long2   (lông vũ 2 đốt, lò xo)
#                                                          head > mat, mieng, mo
#                                       nguc > no (cà vạt), co (cổ áo)
#                                       nguc > vai_t > tay_t (bàn tay trái)   vai_t > vat_t1 > vat_t2 > vat_t3 > vat_t4 (chuỗi vạt,
#                                       gốc mỗi đốt ở khe giữa hai túi: túi nằm trọn một đốt)   vat_t1..3 > tui_0..2 (mốc vành túi, không
#                                       trọng số: game lấy vị trí để món trong túi đi theo)
#                                       (bên phải: vai_p, tay_p, vat_p1..4, tui_3..5)
# Mảnh (sau -> trước): ao_lung, co, vat_t, vat_p, chan_t, chan_p, giay, than, no, dau, mieng, mat, mo, mu, long, ngoc | tui_0..5,
#   ban_tay_t, ban_tay_p (lớp trước của DealerRig: tiền tố "tui_", "ban_tay_").
# Lưới có trọng số tính ở đây: vạt (đỉnh trên: vai / tay theo x; dưới: chuỗi vạt, hoà ±32 px quanh khớp), thân (hip / bung / nguc / neck
#   theo y), chân (hip -> move theo y: hông nhún thì ống chân co giãn, giày đứng yên), lót lưng (nguc -> hip), lông vũ (long1 / long2).
# Chạy: py -3 -I dung_rig.py   (dựng lại từ đầu; clip viết bằng hoat_anh.py)
import json
import math
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ATOM = os.path.join(HERE, "atom")
sys.path.insert(0, HERE)
from atom_cli import CLI  # noqa: E402

geo = json.load(open(os.path.join(ATOM, "geo.json"), encoding="utf-8"))
P, J, TUI = geo["parts"], geo["J"], geo["tui"]
GROUND = geo["ground"]
NANG = 520
OX, OY = 512, GROUND + NANG


def w(p):
    return p[0] - OX, OY - p[1]


def ang(a, b):
    return math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))


def dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def atom(*args, check=True):
    r = subprocess.run(CLI + list(args) + ["-p", ATOM], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip()
    if check and r.returncode != 0:
        print(out[-2000:])
        raise SystemExit(f"atom {' '.join(args[:2])} lỗi")
    return out


def bones_ops():
    L = []

    def add(name, parent, p, rot=0, ln=0):
        x, y = w(p)
        L.append(f"bone.add {name} parent={parent} x={x:.1f} y={y:.1f} rot={rot:.2f} len={ln:.1f} world=true")

    add("move", "root", J["move"])
    add("hip", "move", J["hip"], 90, 105)
    add("bung", "hip", J["bung"], 90, dist(J["bung"], J["nguc"]))
    add("nguc", "bung", J["nguc"], 90, dist(J["nguc"], J["neck"]))
    add("neck", "nguc", J["neck"], 90, dist(J["neck"], J["head"]))
    add("head", "neck", J["head"], 90, 130)
    add("mu", "head", J["mu"], 90, 60)
    add("long1", "mu", J["long1"], ang(J["long1"], J["long2"]), dist(J["long1"], J["long2"]))
    add("long2", "long1", J["long2"], ang(J["long2"], J["long_tip"]), dist(J["long2"], J["long_tip"]))
    for n in ("mat", "mieng", "mo"):
        add(n, "head", J[n])
    add("no", "nguc", J["no"], -90, 110)
    add("co", "nguc", J["co"], 90, 40)
    for s in ("t", "p"):
        vai, tay = J[f"vai_{s}"], J[f"tay_{s}"]
        add(f"vai_{s}", "nguc", vai, ang(vai, tay), dist(vai, tay))
        add(f"tay_{s}", f"vai_{s}", tay, ang(vai, tay), 50)
        prev = f"vai_{s}"
        for k in range(1, 5):
            a = J[f"vat_{s}{k}"]
            b = J[f"vat_{s}{k + 1}"] if k < 4 else J[f"vat_{s}_end"]
            add(f"vat_{s}{k}", prev, a, -90, dist(a, b))
            prev = f"vat_{s}{k}"
    for i, t in enumerate(TUI):
        s = "t" if i < 3 else "p"
        add(f"tui_{i}", f"vat_{s}{i % 3 + 1}", (t["cx"], t["rim"]))
    return L


SLOTS = [("ao_lung", "nguc"), ("co", "co"), ("vat_t", "vai_t"), ("vat_p", "vai_p"), ("chan_t", "hip"), ("chan_p", "hip"),
         ("giay", "move"), ("than", "hip"), ("no", "no"), ("dau", "head"), ("mieng", "mieng"), ("mat", "mat"), ("mo", "mo"),
         ("mu", "mu"), ("long", "long1"), ("ngoc", "mu")]
FRONT = [(f"tui_{i}", f"vat_{'t' if i < 3 else 'p'}{i % 3 + 1}") for i in range(6)] + [("ban_tay_t", "tay_t"), ("ban_tay_p", "tay_p")]
MESHES = {"vat_t": "edge=14 inner=34 maxVerts=900", "vat_p": "edge=14 inner=34 maxVerts=900", "than": "edge=14 inner=30 maxVerts=700",
          "chan_t": "edge=10 inner=26", "chan_p": "edge=10 inner=26", "ao_lung": "edge=16 inner=40", "long": "edge=10 inner=20"}


def parts_ops():
    L = []
    cv = f"canvas=1024,1536 origin={OX},{OY}"
    for name, bone in SLOTS:
        if name in ("mat", "mieng"):
            for k in range(1, 9):
                n = f"{name}_{k:02d}"
                L.append(f"part.add {n} path=images/{n}.png at={P[n]['left']},{P[n]['top']} {cv} bone={bone} slot={name}")
            continue
        L.append(f"part.add {name} path=images/{name}.png at={P[name]['left']},{P[name]['top']} {cv} bone={bone}")
    for name, bone in FRONT:
        L.append(f"part.add {name} path=images/{name}.png at={P[name]['left']},{P[name]['top']} {cv} bone={bone}")
    for name, opt in MESHES.items():
        L.append(f"att.mesh {name} {name} from={name} {opt}")
    L.append("slot.set mat att=mat_01")
    L.append("slot.set mieng att=mieng_01")
    return L


# ---------------- trọng số (hàm của px ảnh gốc) ----------------
def sstep(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def chain_y(y, joints, bones, band=32):
    """Trọng số dọc một chuỗi: đoạn k (giữa joints[k-1] và joints[k]) thuộc bones[k], hoà ±band quanh mỗi khớp."""
    ws = {}
    for k, b in enumerate(bones):
        lo = joints[k - 1] if k > 0 else -1e9
        hi = joints[k] if k < len(joints) else 1e9
        v = sstep(lo - band, lo + band, y) * (1 - sstep(hi - band, hi + band, y))
        if v > 0:
            ws[b] = ws.get(b, 0) + v
    return ws


def w_flap(s):
    vai, tay = J[f"vai_{s}"], J[f"tay_{s}"]
    joints = [J[f"vat_{s}1"][1], J[f"vat_{s}2"][1], J[f"vat_{s}3"][1], J[f"vat_{s}4"][1]]

    def fn(x, y):
        top = chain_y(y, joints, ["_top", f"vat_{s}1", f"vat_{s}2", f"vat_{s}3", f"vat_{s}4"], band=32)
        out = {}
        tw = top.pop("_top", 0)
        if tw > 0:
            # vai -> tay theo x (mép trên của vạt căng giữa vai và bàn tay)
            u = sstep(0, 1, (x - vai[0]) / (tay[0] - vai[0]))
            out[f"tay_{s}"] = tw * u
            out[f"vai_{s}"] = tw * (1 - u)
        out.update(top)
        return out
    return fn


def w_than(x, y):
    return chain_y(y, [J["neck"][1] + 20, J["nguc"][1] + 40, J["bung"][1] + 30], ["neck", "nguc", "bung", "hip"], band=45)


def w_leg(x, y):
    u = sstep(965, 1330, y)
    return {"hip": 1 - u, "move": u}


def w_lung(x, y):
    u = sstep(560, 980, y)
    return {"nguc": 1 - u, "hip": u}


def w_long(x, y):
    # gốc lông (cạnh ngọc) bám mũ, giữa thân long1, ngọn long2
    d1 = math.hypot(x - J["long1"][0], y - J["long1"][1])
    d2 = math.hypot(x - J["long2"][0], y - J["long2"][1])
    if d1 < 26:
        return {"mu": 1}
    t = sstep(-30, 30, d1 - d2 - 0)
    return {"long1": (1 - t) * sstep(20, 50, d1) + 1e-3, "long2": t, "mu": max(0, 1 - sstep(20, 50, d1))}


def setup_px(slot):
    """Đỉnh lưới của mảnh `slot` ở dáng gốc, đổi về px ảnh (đọc atomspine.json, chỉ đọc)."""
    proj = json.load(open(os.path.join(ATOM, "atomspine.json"), encoding="utf-8"))
    sl = next(s for s in proj["slots"] if s["name"] == slot)
    att = None
    for sk in proj["skins"]:
        for a in sk["atts"]:
            if a.get("slot") == slot and a.get("name") == slot:
                att = a
    verts = att["verts"]
    bones = {b["name"]: b for b in proj["bones"]}

    def world(name):
        b = bones[name]
        r = math.radians(b["rot"])
        c, s = math.cos(r), math.sin(r)
        m = (c * b.get("sx", 1), -s * b.get("sy", 1), b["x"], s * b.get("sx", 1), c * b.get("sy", 1), b["y"])
        if b["parent"] is None:
            return m
        p = world(b["parent"])
        return (p[0] * m[0] + p[1] * m[3], p[0] * m[1] + p[1] * m[4], p[0] * m[2] + p[1] * m[5] + p[2],
                p[3] * m[0] + p[4] * m[3], p[3] * m[1] + p[4] * m[4], p[3] * m[2] + p[4] * m[5] + p[5])

    m = world(sl["bone"])
    pts = []
    for i in range(0, len(verts), 2):
        x, y = verts[i], verts[i + 1]
        wx, wy = m[0] * x + m[1] * y + m[2], m[3] * x + m[4] * y + m[5]
        pts.append((wx + OX, OY - wy))
    return pts


def weights_ops(slot, bind, pts, fn):
    L = [f"att.bind {slot} {slot} bone={bind}"]
    steps = {}
    worst = 0
    for i, (x, y) in enumerate(pts):
        ws = fn(x, y)
        ws = {b: v for b, v in ws.items() if v > 1e-4}
        if not ws:
            ws = {bind: 1}
        tot = sum(ws.values())
        ws = {b: round(v / tot * 40) / 40 for b, v in ws.items()}
        ws = {b: v for b, v in ws.items() if v > 0}
        tot = sum(ws.values())
        order = sorted(((b, v / tot) for b, v in ws.items()), key=lambda kv: -kv[1])[:4]
        tot = sum(v for _, v in order)
        order = [(b, v / tot) for b, v in order]
        worst = max(worst, len(order))
        acc = 0.0
        for k, (b, v) in enumerate(order):
            acc += v
            val = 1.0 if k == 0 else v / acc
            if k == 0 and b == bind:
                continue
            steps.setdefault((k, b, round(val, 4)), []).append(i)
    for (k, b, val), idx in sorted(steps.items(), key=lambda kv: kv[0][0]):
        for c in range(0, len(idx), 120):
            L.append(f"att.weight {slot} {slot} bone={b} w={val} i={','.join(map(str, idx[c:c + 120]))} mode=set")
    return L, worst


def run(name, ops):
    path = os.path.join(ATOM, "ops", name + ".ops")
    open(path, "w", encoding="utf-8").write("\n".join(ops) + "\n")
    out = atom("do", "-f", path)
    print(name, "|", out.splitlines()[-1][:160] if out else "")


def main():
    atom("init", ATOM, "--name", "lao_qua", "--force", check=False)
    os.makedirs(os.path.join(ATOM, "ops"), exist_ok=True)
    run("00_project", ["project.set name=lao_qua fps=30"])
    run("01_xuong", bones_ops())
    run("02_manh", parts_ops())
    L = []
    for slot, bind, fn in (("vat_t", "vai_t", w_flap("t")), ("vat_p", "vai_p", w_flap("p")), ("than", "hip", w_than),
                           ("chan_t", "hip", w_leg), ("chan_p", "hip", w_leg), ("ao_lung", "nguc", w_lung), ("long", "long1", w_long)):
        pts = setup_px(slot)
        ops, worst = weights_ops(slot, bind, pts, fn)
        print(f"  {slot}: {len(pts)} đỉnh, {len(ops)} ops, tối đa {worst} xương / đỉnh")
        L += ops
    run("03_trong_so", L)
    print(atom("q", "summary"))
    print(atom("lint", check=False)[-800:])


if __name__ == "__main__":
    main()
