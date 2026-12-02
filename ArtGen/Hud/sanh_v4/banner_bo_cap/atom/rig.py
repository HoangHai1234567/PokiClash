# -*- coding: utf-8 -*-
"""Rig AtomSpine banner động "Thiết Tinh trộm ngọc" (`trom_ngoc`): sinh ops/01_rig.ops từ manh.json (chuan_bi.py) rồi chạy `atom do`.
Chép khung từ ../../atom/rig.py (bản mẫu Lướt sóng).

Hệ toạ độ: gốc = góc DƯỚI TRÁI cửa sổ banner, x phải, y lên; cửa sổ = [0..1152] x [0..339]. Con rồng là một hình kín (không chạm mép
ảnh), đuôi lấn lên trên cửa sổ; đống vàng che bụng rồng; tướng đứng ở mép dưới.

Cây xương:
  root
  ├ than_rong (gốc thở, dưới bụng rồng): thân rồng phồng xẹp theo hơi thở
  │  ├ duoi_r1 > .. > duoi_r5: đuôi rồng (từ gốc đuôi sang trái, vòng lên ngọn lá)
  │  └ dau_rong (gốc cằm): đầu rồng ngẩng / hạ (lỗ mũi MUI tính theo xương này); canh_rong (cánh nhỏ cạnh đầu)
  ├ doi: con dơi bay ngang
  ├ tinh (gốc tướng, giữa chân): trồi lên ở intro
  │  ├ than > dinh (thân nén giãn, hai xương); dinh > mat (vùng mắt: mí 3 khung), tay > ngoc (tay phải cầm hồng ngọc), v1 v2 v3
  │  │  (3 tinh thể vương miện, 3 mảnh cứng), c_trai c_phai (cánh tinh thể), x_trai x_phai (tinh thể ngọc lam), mo_hoi (giọt mồ hôi);
  │  │  ngoc > ll_ngoc (lấp lánh trên ngọc)
  │  └ duoi_t (đuôi tinh thể tím)
  └ hạt: k0.. (khói ngáy), s0.. (xu trượt), ll0.. (lấp lánh trên vàng / trong hang), n0.. (xu bắn lúc trồi lên), mm0.. (mảnh tinh thể)

    py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/atom/rig.py
"""
import json
import math
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.join(HERE, "ops")
NODE = os.environ.get("NODE") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "nodejs", "node.exe")
ATOM_DIR = os.environ.get("ATOMSPINE_DIR") or os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "..", "AtomSpine"))
if not os.path.isdir(ATOM_DIR):
    ATOM_DIR = "D:/AtomSpine"
os.environ["ATOMSPINE_DIR"] = ATOM_DIR  # cong_cu.mts đọc biến này
ATOM = [NODE, os.path.join(ATOM_DIR, "packages", "cli", "dist", "atom.mjs")]
NAME = "trom_ngoc"

W, H = 1152, 339
INFO = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))


def R(px, py_full):
    """toạ độ ảnh 1536 x 1024 -> rig"""
    k = INFO["scale"]
    return (round(px * k, 1), round((INFO["win_y"][1] - py_full) * k, 1))


# ---- rồng (đo trên lop_rong.png, toạ độ ảnh 1536 x 1024) ----
RONG_GOC = R(900, 760)  # gốc thở: dưới bụng, sau đống vàng
TAIL = [R(600, 430), R(380, 445), R(165, 395), R(150, 260), R(250, 175), R(400, 135)]  # duoi_r1..5 (gốc đuôi -> ngọn lá)
DAU = R(1210, 700)  # gốc cằm (xoay đầu quanh đây)
DAU_TAM = R(1110, 520)  # tâm đầu (vùng trọng số đầu)
DAU_RK = 205  # bán kính vùng đầu (px rig)
MUI = R(910, 592)  # giữa hai lỗ mũi
CANH = (R(1275, 560), R(1425, 440))  # gốc -> ngọn cánh nhỏ
CANH_RK = 70
# ---- tướng (lấy từ manh.json) ----
TH = INFO["than"]
FEET = (round(TH["left"] + TH["w"] / 2, 1), round(339 - (TH["top"] + TH["h"]) + 10, 1))  # giữa đáy thân (dưới mép cửa sổ)
TOP_Y = 339 - TH["top"]  # đỉnh thân
MID = (FEET[0], round((FEET[1] + TOP_Y) / 2 - 10, 1))
MAT = (round((INFO["mi"]["mi_trai"]["cx"] + INFO["mi"]["mi_phai"]["cx"]) / 2, 1),
       round((INFO["mi"]["mi_trai"]["cy"] + INFO["mi"]["mi_phai"]["cy"]) / 2, 1))
TAY = tuple(INFO["tay_tam"])
NGOC = tuple(INFO["ngoc_day"])  # chỗ tay cầm (đáy ngọc)
NGOC_GLINT = (round(INFO["ngoc_tam"][0] + 14, 1), round(INFO["ngoc_tam"][1] + 34, 1))
TINH = INFO["tinh"]


def base_tip(name, toward):
    """xương tinh thể đặt ở chân (gần thân), hướng ra ngọn: chân = tâm lùi về phía `toward` 55 % nửa thân tinh thể"""
    i = INFO[name]
    cx, cy = TINH[name]
    tx, ty = toward
    d = math.hypot(cx - tx, cy - ty) or 1
    half = 0.5 * max(i["w"], i["h"])
    bx, by = cx + (tx - cx) / d * half * 0.55, cy + (ty - cy) / d * half * 0.55
    ex, ey = cx - (tx - cx) / d * half * 0.6, cy - (ty - cy) / d * half * 0.6
    return (round(bx, 1), round(by, 1)), (round(ex, 1), round(ey, 1))


BODY_C = (FEET[0], round((FEET[1] + TOP_Y) / 2, 1))

# ---- hạt: số slot ----
N_KHOI = 4
N_XU = 3
N_LL = 6
N_NO = 10
N_MANH = 4

# cỡ hiện của ảnh hạt (nhân thêm bằng scale xương): ảnh đã thu sẵn về bề ngang lớn nhất (px rig) ở chuan_bi.FX_W
FX_SCALE = {"fx_doi_1": 0.8, "fx_doi_2": 0.8, "fx_xu": 0.75, "fx_xu_nghieng": 0.75, "fx_lap_lanh": 0.5, "fx_manh": 0.75,
            "fx_khoi": 0.7, "fx_mo_hoi": 0.75, "fx_ngoc_vun": 1.0}


def atom(*args, check=True):
    r = subprocess.run(ATOM + list(args), cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        raise SystemExit(f"atom {' '.join(args)} lỗi {r.returncode}")
    return r.stdout


def seg(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return round(math.degrees(math.atan2(dy, dx)), 2), round(math.hypot(dx, dy), 1)


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


CRYSTAL_BONES = {}  # tên xương -> (chân, ngọn)


def build():
    L = []
    o = L.append
    o(f"project.set name={NAME} fps=30")
    # ---- rồng ----
    o(f"bone.add than_rong x={RONG_GOC[0]} y={RONG_GOC[1]} world=true")
    par = "than_rong"
    for i in range(5):
        r, ln = seg(TAIL[i], TAIL[i + 1])
        o(f"bone.add duoi_r{i + 1} parent={par} x={f(TAIL[i][0])} y={f(TAIL[i][1])} rot={r} len={ln} world=true")
        par = f"duoi_r{i + 1}"
    r, ln = seg(DAU, DAU_TAM)
    o(f"bone.add dau_rong parent=than_rong x={DAU[0]} y={DAU[1]} rot={r} len={ln} world=true")
    r, ln = seg(CANH[0], CANH[1])
    o(f"bone.add canh_rong parent=dau_rong x={CANH[0][0]} y={CANH[0][1]} rot={r} len={ln} world=true")
    o(f"bone.add mat_rong parent=dau_rong x={INFO['mat_rong'][0]} y={INFO['mat_rong'][1]} world=true")
    # ---- dơi ----
    o("bone.add doi x=0 y=0")
    # ---- tướng ----
    o(f"bone.add tinh x={FEET[0]} y={FEET[1]} world=true")
    r, ln = seg(FEET, MID)
    o(f"bone.add than parent=tinh x={FEET[0]} y={FEET[1]} rot={r} len={ln} world=true")
    r, ln = seg(MID, (MID[0], TOP_Y))
    o(f"bone.add dinh parent=than x={MID[0]} y={MID[1]} rot={r} len={ln} world=true")
    o(f"bone.add mat parent=dinh x={MAT[0]} y={MAT[1]} world=true")
    o(f"bone.add tay parent=dinh x={TAY[0]} y={TAY[1]} world=true")
    r, ln = seg(NGOC, tuple(INFO["ngoc_dinh"]))
    o(f"bone.add ngoc parent=tay x={NGOC[0]} y={NGOC[1]} rot={r} len={ln} inherit=noScale world=true")
    o(f"bone.add ll_ngoc parent=ngoc x={NGOC_GLINT[0]} y={NGOC_GLINT[1]} world=true")
    for k, e in enumerate(INFO["vm"]):
        tam, dinh_ = e["tam"], e["dinh"]
        # chân = tâm lùi về phía ngược đỉnh 70 % khoảng tâm-đỉnh
        b = (round(tam[0] - (dinh_[0] - tam[0]) * 0.7, 1), round(tam[1] - (dinh_[1] - tam[1]) * 0.7, 1))
        r, ln = seg(b, dinh_)
        o(f"bone.add v{k + 1} parent=dinh x={b[0]} y={b[1]} rot={r} len={ln} inherit=noScale world=true")
        CRYSTAL_BONES[f"v{k + 1}"] = (b, dinh_)
    for nm in ("c_trai", "c_phai", "x_trai", "x_phai"):
        b, e = base_tip(nm, BODY_C)
        r, ln = seg(b, e)
        o(f"bone.add {nm} parent=dinh x={b[0]} y={b[1]} rot={r} len={ln} inherit=noScale world=true")
        CRYSTAL_BONES[nm] = (b, e)
    tx, ty = TINH["duoi"]
    o(f"bone.add duoi_t parent=tinh x={tx - 60} y={ty + 30} rot=-20 len=120 world=true")
    o(f"bone.add mo_hoi parent=dinh x={round(TH['left'] + 26, 1)} y={round(TOP_Y - 52, 1)} world=true")
    # ---- hạt (con của root, toạ độ thế giới do khoá) ----
    for p, n in (("k", N_KHOI), ("s", N_XU), ("ll", N_LL), ("n", N_NO), ("mm", N_MANH)):
        for i in range(n):
            o(f"bone.add {p}{i} x=0 y=0")

    def fxs(img):
        return FX_SCALE[img]

    def part(name, bone, slot=None):
        i = INFO[name]
        o(f"part.add {name} path=images/{name}.png at={i['left']},{i['top']} canvas={W},{H} origin=0,{H} bone={bone}"
          + (f" slot={slot}" if slot else ""))

    for img in ("fx_doi_1", "fx_doi_2", "fx_xu", "fx_xu_nghieng", "fx_lap_lanh", "fx_manh", "fx_khoi", "fx_mo_hoi", "fx_ngoc_vun"):
        o(f"image.add {img} path=images/{img}.png")

    def fx_slot(slot, bone, atts, use=False):
        o(f"slot.add {slot} bone={bone}")
        for an, img in atts:
            s = fxs(img)
            o(f"att.region {slot} {an} image={img} sx={s} sy={s} use={'true' if use else 'false'}")

    # ---- mảnh, sau ra trước ----
    part("hang_trai", "root")
    part("hang_phai", "root")
    part("rong", "than_rong")
    o(f"att.mesh rong rong from=rong edge=30 inner=52 maxVerts=520")
    for v in INFO["mat_rong_ring"]:
        o(f"att.vert.add rong rong x={v[0]} y={v[1]} world=true")
    for tag in ("ti", "nua"):
        i = INFO[f"mat_{tag}"]
        o(f"part.add mat_{tag} path=images/mat_{tag}.png at={i['left']},{i['top']} canvas={W},{H} origin=0,{H} bone=mat_rong slot=mat_rong")
    o("slot.set mat_rong att=-")
    for i in (3, 4, 5):  # bụi lấp lánh lơ lửng trong hang (trước thân rồng)
        fx_slot(f"ll{i}", f"ll{i}", [("lap_lanh", "fx_lap_lanh")])
    fx_slot("doi", "doi", [("doi_1", "fx_doi_1"), ("doi_2", "fx_doi_2")])
    for i in range(N_KHOI):
        fx_slot(f"k{i}", f"k{i}", [("khoi", "fx_khoi")])
    part("vang", "root")
    for i in range(N_XU):
        fx_slot(f"s{i}", f"s{i}", [("xu", "fx_xu"), ("xu_nghieng", "fx_xu_nghieng")])
    for i in (0, 1, 2):  # lấp lánh trên vàng
        fx_slot(f"ll{i}", f"ll{i}", [("lap_lanh", "fx_lap_lanh")])
    # bùng lúc trồi lên: xu + mảnh tinh thể + vụn ngọc, SAU tướng (bay toả ra hai bên, không ngang mặt)
    for i in range(N_NO):
        fx_slot(f"n{i}", f"n{i}", [("xu", "fx_xu"), ("xu_nghieng", "fx_xu_nghieng")])
    for i in range(N_MANH):
        fx_slot(f"mm{i}", f"mm{i}", [("manh", "fx_manh"), ("ngoc_vun", "fx_ngoc_vun")])
    # tướng: tinh thể sau thân
    part("c_phai", "c_phai")
    part("x_phai", "x_phai")
    part("v1", "v1")
    part("v3", "v3")
    part("v2", "v2")
    part("c_trai", "c_trai")
    part("x_trai", "x_trai")
    part("duoi", "duoi_t")
    part("than", "than")
    o("att.mesh than than from=than edge=13 inner=24 maxVerts=320")
    for e in INFO["mi"].values():
        for x, y in e["ring"]:
            o(f"att.vert.add than than x={x} y={y} world=true")
    for x, y in INFO["tay_ring"]:
        o(f"att.vert.add than than x={x} y={y} world=true")
    for nm in ("mi_trai", "mi_phai"):
        for tag in ("1", "2", "3"):
            i_ = INFO[f"{nm}_{tag}"]
            o(f"part.add {nm}_{tag} path=images/{nm}_{tag}.png at={i_['left']},{i_['top']} canvas={W},{H} origin=0,{H} "
              f"bone=mat slot={nm}")
        o(f"slot.set {nm} att=-")
    fx_slot("mo_hoi", "mo_hoi", [("mo_hoi", "fx_mo_hoi")])
    part("ngoc", "ngoc")
    part("tay", "dinh")
    fx_slot("ll_ngoc", "ll_ngoc", [("lap_lanh", "fx_lap_lanh")])

    # ---- trọng số ----
    o("att.weights rong rong bones=than_rong,duoi_r1,duoi_r2,duoi_r3,duoi_r4,duoi_r5 mode=geodesic max=4")
    o(f"att.weight rong rong bone=dau_rong w=1 near={DAU_TAM[0]},{DAU_TAM[1]},{DAU_RK} mode=set")
    o(f"att.weight rong rong bone=canh_rong w=1 near={round((CANH[0][0] + CANH[1][0]) / 2, 1)},{round((CANH[0][1] + CANH[1][1]) / 2, 1)},{CANH_RK} mode=set")
    o("att.weights.smooth rong rong iterations=2")
    o("att.weights.prune rong rong min=0.02 max=4")
    o("att.weights than than bones=than,dinh mode=geodesic max=3")
    os.makedirs(OPS, exist_ok=True)
    path = os.path.join(OPS, "01_rig.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")
    return path


def inside(p, poly):
    x, y = p
    ins = False
    for k in range(len(poly)):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            ins = not ins
    return ins


def vert_pos(slot, att_):
    """vị trí thế giới (dáng gốc) của từng đỉnh lưới có trọng số"""
    a = json.loads(atom("q", "att", slot, att_, "full", "--json"))
    bones = sorted({w[0] for v in a["weights"] for w in v})
    tsx = [NODE, os.path.join(ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs"), "cong_cu.mts"]
    r = subprocess.run(tsx + ["world", "-", "0", ",".join(bones)], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    wd = json.loads(r.stdout)["0"]
    pos = []
    for v in a["weights"]:
        px = py = 0.0
        for b, bx, by, w in v:
            X, Y, Rr = wd[b]
            c, s_ = math.cos(math.radians(Rr)), math.sin(math.radians(Rr))
            px += w * (X + c * bx - s_ * by)
            py += w * (Y + s_ * bx + c * by)
        pos.append((px, py))
    return pos


def post():
    """pha 2: đỉnh lưới thân trong vòng quanh mắt -> bám 100 % xương mat; trong vòng quanh tay -> 100 % dinh (mảnh tay vẽ trước ngọc
    trùng khít); đỉnh lưới rồng trong vòng quanh mắt trái -> 100 % dau_rong (miếng mắt hé / mở khớp)"""
    L = []
    pos = vert_pos("than", "than")

    def pick(pos, rings):
        idx = []
        for k, p in enumerate(pos):
            for ring in rings:
                if inside(p, ring) or min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in ring) < 1.5:
                    idx.append(k)
                    break
        return idx

    im = pick(pos, [e["ring"] for e in INFO["mi"].values()])
    it = pick(pos, [INFO["tay_ring"]])
    L.append(f"att.weight than than bone=mat w=1 i={','.join(map(str, im))} mode=set")
    it = [k for k in it if k not in im]
    if it:
        L.append(f"att.weight than than bone=dinh w=1 i={','.join(map(str, it))} mode=set")
    pr = vert_pos("rong", "rong")
    ir = pick(pr, [INFO["mat_rong_ring"]])
    L.append(f"att.weight rong rong bone=dau_rong w=1 i={','.join(map(str, ir))} mode=set")
    path = os.path.join(OPS, "02_bam.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")
    print(atom("do", "-f", path).strip(), f"mắt {len(im)}, tay {len(it)}, mắt rồng {len(ir)} đỉnh")


def reset_project():
    j = {"format": 1, "name": NAME, "fps": 30, "ppu": 100,
         "bones": [{"name": "root", "parent": None, "x": 0, "y": 0, "rot": 0, "sx": 1, "sy": 1, "len": 0, "inherit": "normal"}],
         "slots": [], "skins": [{"name": "default", "atts": []}], "images": [], "ik": [], "events": [], "anims": []}
    with open(os.path.join(HERE, "atomspine.json"), "w", encoding="utf-8") as fp:
        json.dump(j, fp, indent=2)


if __name__ == "__main__":
    p = build()
    reset_project()
    print(atom("do", "-f", p))
    post()
    print(atom("q", "summary"))
