# -*- coding: utf-8 -*-
"""Rig AtomSpine banner động "Tiểu Quỷ múa rồng" (mua_rong): sinh ops/01_rig.ops từ manh.json (chuan_bi.py) rồi chạy `atom do`.
Chép cách làm của bản mẫu sanh_v4/atom/rig.py.

Hệ toạ độ: gốc = góc DƯỚI TRÁI cửa sổ banner, x phải, y lên; cửa sổ = [0..1152] x [0..339]. Khung game: ~7 % trái khuất, mép
phải xiên từ (1152, 339) xuống (852, 0), viền mực che ~37 px trên / dưới.

Cây xương:
  root
  ├ sao1, sao2 (lấp lánh), phao0..2 (pháo hoa nở), den0..3 (đèn trời bay lên)      — sau cùng
  ├ rong (gốc thân rồng ở mép phải, đứng yên) ├ ghim_r (ghim mép cắt phải)
  │  └ r1 > r2 > r3 > r4 > r5: sống thân rồng từ mép phải tới cổ (sóng uốn chạy dọc thân)
  │       └ dau_r (đầu rồng: lưới đầu + bờm) ├ bom1, bom2 (bờm) ├ ham (hàm dưới) ├ rt1 > rt2 (râu trên) ├ rd1 > rd2 > rd3 (râu dưới)
  ├ day (dây đèn lồng) > dl1..dl5 (đoạn dây + lồng đèn đung đưa)
  ├ quy (gốc Tiểu Quỷ, giữa hai chân) > than > dau > mat (mí) ; dau > toc1 > toc2 > toc3 ; dau > toc_p (lưỡi lửa phải)
  │                                     than > tay (2 nắm đấm + gậy, xoay quanh giữa hai nắm) > ngoc (quả cầu lửa) > lua1 > lua2
  └ hạt: tl0.. (tia lửa), cl0.. (cánh lửa), th0.. (than hồng), n0.. (chùm bùng intro), kh0, kh1 (khói)

    py -3 -I ArtGen/Hud/sanh_v4/banner_su_tu_lua/atom/rig.py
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
ATOM = [NODE, os.path.join(ATOM_DIR, "packages", "cli", "dist", "atom.mjs")]
ENV = dict(os.environ, ATOMSPINE_DIR=ATOM_DIR)
TSX = [NODE, os.path.join(ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs"), "cong_cu.mts"]

W, H = 1152, 339
INFO = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "manh.json")) else {}
P = json.load(open(os.path.join(HERE, "diem.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "diem.json")) else {}

# ---- hạt: số slot ----
N_TL = 10  # tia lửa từ quả cầu
N_CL = 6  # cánh lửa quanh quả cầu
N_TH = 5  # than hồng bốc từ tóc
N_NO = 8  # chùm tia bùng lúc quả cầu bốc cháy (intro)
N_KH = 3  # khói: kh0 miệng rồng lúc ngoạm, kh1 quả cầu lúc giật, kh2 lúc bốc cháy (intro)
N_PH = 3  # pháo hoa
N_DEN = 4  # đèn trời
N_SAO = 2  # sao lấp lánh

# cỡ hiện của ảnh hạt (so với ảnh gốc trên tờ fx; nhân thêm bằng scale xương)
FX_SCALE = {"fx_tia": 0.16, "fx_canh": 0.17, "fx_than_hong": 0.1, "fx_khoi": 0.3, "fx_phao": 0.5, "fx_sao": 0.12}
DEN_SCALE = [0.62, 0.7, 0.55, 0.66]
DEN_IMG = ["den_1", "den_2", "den_1", "den_2"]


def atom(*args, check=True):
    r = subprocess.run(ATOM + list(args), cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=ENV)
    if check and r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        raise SystemExit(f"atom {' '.join(args)[:200]} lỗi {r.returncode}")
    return r.stdout


def seg(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return round(math.degrees(math.atan2(dy, dx)), 2), round(math.hypot(dx, dy), 1)


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def chain(o, names, pts, parent):
    par = parent
    for i, n in enumerate(names):
        r, ln = seg(pts[i], pts[i + 1])
        o(f"bone.add {n} parent={par} x={f(pts[i][0])} y={f(pts[i][1])} rot={r} len={ln} world=true")
        par = n


def build():
    info = INFO
    L = []
    o = L.append
    o("project.set name=mua_rong fps=30")
    # nền xa: sao lấp lánh, pháo hoa, đèn trời (con của root, toạ độ do khoá)
    for k in range(N_SAO):
        o(f"bone.add sao{k + 1} x=0 y=0")
    for k in range(N_PH):
        o(f"bone.add phao{k} x=0 y=0")
    for k in range(N_DEN):
        o(f"bone.add den{k} x=0 y=0")
    # rồng
    RC = P["rong_chain"]  # [mép phải .. cổ], 6 điểm
    o(f"bone.add rong x={f(RC[0][0])} y={f(RC[0][1])} world=true")
    o(f"bone.add ghim_r parent=rong x={f(RC[0][0] - 120)} y={f(P['rong_cut_y'])} rot=0 len=240 world=true")
    chain(o, ["r1", "r2", "r3", "r4", "r5"], RC, "rong")
    DH = P["dau_r"]  # [gốc (cổ), mũi]
    r, ln = seg(DH[0], DH[1])
    # đầu rồng không làm con thân: thân uốn sóng rõ mà đầu không bị lắc theo; đầu cổ của thân luôn nằm sau bờm
    o(f"bone.add dau_r parent=rong x={f(DH[0][0])} y={f(DH[0][1])} rot={r} len={ln} world=true")
    for k, (x, y) in enumerate(P["bom"]):
        o(f"bone.add bom{k + 1} parent=dau_r x={f(x)} y={f(y)} world=true")
    HM = P["ham"]  # [bản lề, chóp hàm]
    r, ln = seg(HM[0], HM[1])
    o(f"bone.add ham parent=dau_r x={f(HM[0][0])} y={f(HM[0][1])} rot={r} len={ln} world=true")
    chain(o, ["rt1", "rt2"], P["rau_tren"], "dau_r")
    chain(o, ["rd1", "rd2", "rd3"], P["rau_duoi"], "dau_r")
    # dây đèn lồng
    o(f"bone.add day x=576 y={f(P['day_y'])} world=true")
    for k, (x, y) in enumerate(P["dl"]):
        o(f"bone.add dl{k + 1} parent=day x={f(x)} y={f(y)} rot=-90 len=40 world=true")
    # Tiểu Quỷ
    Q = P["quy"]
    o(f"bone.add quy x={f(Q[0])} y={f(Q[1])} world=true")
    TH = P["than"]  # [chân, giữa, đỉnh đầu]
    r, ln = seg(TH[0], TH[1])
    o(f"bone.add than parent=quy x={f(TH[0][0])} y={f(TH[0][1])} rot={r} len={ln} world=true")
    r, ln = seg(TH[1], TH[2])
    o(f"bone.add dau parent=than x={f(TH[1][0])} y={f(TH[1][1])} rot={r} len={ln} world=true")
    o(f"bone.add mat parent=dau x={f(P['mat'][0])} y={f(P['mat'][1])} world=true")
    chain(o, ["toc1", "toc2", "toc3"], P["toc"], "dau")
    r, ln = seg(P["toc_p"][0], P["toc_p"][1])
    o(f"bone.add toc_p parent=dau x={f(P['toc_p'][0][0])} y={f(P['toc_p'][0][1])} rot={r} len={ln} world=true")
    TY = P["tay"]  # [trục xoay giữa 2 nắm, tâm quả cầu]
    r, ln = seg(TY[0], TY[1])
    # gậy + nắm đấm không nén giãn theo thân (inherit noScale): gậy cứng, không xô lệch khi thân nhún
    o(f"bone.add tay parent=than x={f(TY[0][0])} y={f(TY[0][1])} rot={r} len={ln} inherit=noScale world=true")
    o(f"bone.add ngoc parent=tay x={f(TY[1][0])} y={f(TY[1][1])} world=true")
    chain(o, ["lua1", "lua2"], P["lua"], "ngoc")
    # hạt (con của root)
    for p, n in (("tl", N_TL), ("cl", N_CL), ("th", N_TH), ("n", N_NO), ("kh", N_KH)):
        for i in range(n):
            o(f"bone.add {p}{i} x=0 y=0")

    def fxs(img):
        return round(FX_SCALE[img] / info[img]["pre"], 4)

    def part(name, bone):
        i = info[name]
        o(f"part.add {name} path=images/{name}.png at={i['left']},{i['top']} canvas={W},{H} origin=0,{H} bone={bone}")

    # ---- mảnh, sau ra trước ----
    part("troi", "root")
    for img in ("fx_tia", "fx_canh", "fx_than_hong", "fx_khoi", "fx_phao", "fx_sao", "den_1", "den_2"):
        o(f"image.add {img} path=images/{img}.png")
    for k in range(N_SAO):
        o(f"slot.add sao{k + 1} bone=sao{k + 1}")
        s = fxs("fx_sao")
        o(f"att.region sao{k + 1} sao image=fx_sao sx={s} sy={s} use=false")
    for k in range(N_PH):
        o(f"slot.add phao{k} bone=phao{k}")
        s = fxs("fx_phao")
        o(f"att.region phao{k} phao image=fx_phao sx={s} sy={s} use=false")
    for k in range(N_DEN):
        o(f"slot.add den{k} bone=den{k}")
        s = DEN_SCALE[k]
        o(f"att.region den{k} den image={DEN_IMG[k]} sx={s} sy={s} use=false")
    # dây đèn lồng SAU thân rồng (đầu dây cắt giấu sau thân)
    part("day_den", "day")
    o("att.mesh day_den day_den from=day_den edge=18 inner=40 maxVerts=300")
    part("rong_than", "rong")
    o("att.mesh rong_than rong_than from=rong_than edge=18 inner=30 maxVerts=420")
    part("rong_dau", "dau_r")
    o("att.mesh rong_dau rong_dau from=rong_dau edge=16 inner=30 maxVerts=320")
    # khung ngoạm: đầu khép miệng + mắt nhắm (cùng slot, lật lúc ngoạm / lúc ngủ đầu intro)
    i_ = info["rong_dau_khep"]
    o(f"part.add rong_dau_khep path=images/rong_dau_khep.png at={i_['left']},{i_['top']} canvas={W},{H} origin=0,{H} bone=dau_r "
      f"slot=rong_dau")
    o("att.mesh rong_dau rong_dau_khep from=rong_dau_khep edge=16 inner=30 maxVerts=320")
    o("slot.set rong_dau att=rong_dau")
    # mí mắt rồng: 3 khung lật trên xương đầu (vùng mắt bám cứng dau_r)
    for nm in info["mi_rong"]:
        for tag in ("1", "2", "3"):
            i_ = info[f"{nm}_{tag}"]
            o(f"part.add {nm}_{tag} path=images/{nm}_{tag}.png at={i_['left']},{i_['top']} canvas={W},{H} origin=0,{H} "
              f"bone=dau_r slot={nm}")
        o(f"slot.set {nm} att=-")
    part("rong_ham", "ham")
    part("rau_tren", "rt1")
    o("att.mesh rau_tren rau_tren from=rau_tren edge=8 inner=24 maxVerts=120")
    part("rau_duoi", "rd1")
    o("att.mesh rau_duoi rau_duoi from=rau_duoi edge=8 inner=24 maxVerts=160")
    part("san", "root")
    for i in range(N_KH):
        o(f"slot.add kh{i} bone=kh{i}")
        s = fxs("fx_khoi")
        o(f"att.region kh{i} khoi image=fx_khoi sx={s} sy={s} use=false")
    part("quy_toc", "toc1")
    o("att.mesh quy_toc quy_toc from=quy_toc edge=12 inner=24 maxVerts=300")
    for i in range(N_TH):
        o(f"slot.add th{i} bone=th{i}")
        s = fxs("fx_than_hong")
        o(f"att.region th{i} than_hong image=fx_than_hong sx={s} sy={s} use=false")
    part("quy_than", "than")
    o("att.mesh quy_than quy_than from=quy_than edge=13 inner=24 maxVerts=360")
    for e in info["mi"].values():
        for x, y in e["ring"]:
            o(f"att.vert.add quy_than quy_than x={x} y={y} world=true")
    for nm in info["mi"]:
        for tag in ("1", "2", "3"):
            i_ = info[f"{nm}_{tag}"]
            o(f"part.add {nm}_{tag} path=images/{nm}_{tag}.png at={i_['left']},{i_['top']} canvas={W},{H} origin=0,{H} "
              f"bone=mat slot={nm}")
        o(f"slot.set {nm} att=-")
    for i in range(N_CL):
        o(f"slot.add cl{i} bone=cl{i}")
        s = fxs("fx_canh")
        o(f"att.region cl{i} canh image=fx_canh sx={s} sy={s} use=false")
    # quả cầu nằm SAU gậy: đầu gậy (bịt đồng) đè lên mép quả cầu như concept
    part("ngoc", "ngoc")
    o("att.mesh ngoc ngoc from=ngoc edge=12 inner=22 maxVerts=220")
    part("tay", "tay")
    for i in range(N_TL):
        o(f"slot.add tl{i} bone=tl{i}")
        s = fxs("fx_tia")
        o(f"att.region tl{i} tia image=fx_tia sx={s} sy={s} use=false")
    for i in range(N_NO):
        o(f"slot.add n{i} bone=n{i}")
        s = fxs("fx_tia")
        o(f"att.region n{i} tia image=fx_tia sx={s} sy={s} use=false")

    # ---- trọng số ----
    o("att.weights rong_than rong_than bones=ghim_r,r1,r2,r3,r4,r5 mode=geodesic max=3")
    o("att.weights.smooth rong_than rong_than iterations=2")
    o(f"att.weights day_den day_den bones={','.join(f'dl{k + 1}' for k in range(len(P['dl'])))} mode=geodesic max=2")
    o("att.weights.smooth day_den day_den iterations=2")
    o("att.weights rong_dau rong_dau bones=dau_r,bom1,bom2 mode=geodesic max=3")
    o("att.weights rong_dau rong_dau_khep bones=dau_r,bom1,bom2 mode=geodesic max=3")
    o("att.weights rau_tren rau_tren bones=rt1,rt2 mode=geodesic max=2")
    o("att.weights rau_duoi rau_duoi bones=rd1,rd2,rd3 mode=geodesic max=2")
    o("att.weights quy_toc quy_toc bones=toc1,toc2,toc3,toc_p mode=geodesic max=3")
    o("att.weights.smooth quy_toc quy_toc iterations=1")
    o("att.weights quy_than quy_than bones=than,dau mode=geodesic max=2")
    o("att.weights.smooth quy_than quy_than iterations=2")
    o("att.weights ngoc ngoc bones=ngoc,lua1,lua2 mode=geodesic max=3")
    os.makedirs(OPS, exist_ok=True)
    path = os.path.join(OPS, "01_rig.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")
    return path


def mesh_world(slot, att_name=None):
    """vị trí thế giới (dáng gốc) của đỉnh lưới slot/att"""
    att = json.loads(atom("q", "att", slot, att_name or slot, "full", "--json"))
    bones = sorted({w[0] for v in att["weights"] for w in v})
    r = subprocess.run(TSX + ["world", "-", "0", ",".join(bones)], cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=ENV)
    wd = json.loads(r.stdout)["0"]
    pos = []
    for v in att["weights"]:
        px = py = 0.0
        for b, bx, by, w in v:
            X, Y, R = wd[b]
            c, s_ = math.cos(math.radians(R)), math.sin(math.radians(R))
            px += w * (X + c * bx - s_ * by)
            py += w * (Y + s_ * bx + c * by)
        pos.append((px, py))
    return pos


def inside(p, poly):
    x, y = p
    ins = False
    for k in range(len(poly)):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            ins = not ins
    return ins


def post():
    """pha 2: (1) đỉnh lưới thân quanh mắt bám 100 % xương mat; (2) lưới đầu rồng: chỉ đỉnh trong vùng bờm (xanh ngọc) theo
    bom1/bom2, còn lại 100 % dau_r; (3) mép cắt phải của thân rồng bám 100 % ghim_r"""
    lines = []
    pos = mesh_world("quy_than")
    idx = []
    for k, p in enumerate(pos):
        for e in INFO["mi"].values():
            ring = e["ring"]
            if inside(p, ring) or min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in ring) < 1.5:
                idx.append(k)
                break
    lines.append(f"att.weight quy_than quy_than bone=mat w=1 i={','.join(map(str, idx))} mode=set")
    # đầu rồng (2 khung): bờm = màu xanh ngọc trên ảnh đầu
    for an in ("rong_dau", "rong_dau_khep"):
        lines += head_weights(an)
    # thân rồng: đỉnh ở mép cắt trên (y >= mép - 6) bám ghim_r
    pos = mesh_world("rong_than")
    edge = [k for k, (x, y) in enumerate(pos) if y >= P["rong_cut_y"] - 6]
    if edge:
        lines.append(f"att.weight rong_than rong_than bone=ghim_r w=1 i={','.join(map(str, edge))} mode=set")
    lines.append("att.weights.prune rong_than rong_than min=0.01 max=4")
    path = os.path.join(OPS, "02_trong_so.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(lines) + "\n")
    print(atom("do", "-f", path).strip(), len(idx), "đỉnh bám mat;", len(edge), "đỉnh ghim mép thân rồng")


def head_weights(an):
    from PIL import Image
    import numpy as np
    lines = []
    e = INFO[an]
    im = np.asarray(Image.open(os.path.join(HERE, "images", an + ".png")).convert("RGBA")).astype(int)
    pos = mesh_world("rong_dau", an)
    rigid, mane = [], []
    for k, (x, y) in enumerate(pos):
        px, py = int(round(x - e["left"])), int(round(H - y - e["top"]))
        px, py = min(max(px, 0), im.shape[1] - 1), min(max(py, 0), im.shape[0] - 1)
        y0, y1, x0, x1 = max(0, py - 4), py + 5, max(0, px - 4), px + 5
        win = im[y0:y1, x0:x1]
        sel = win[..., 3] > 100
        teal = False
        if sel.any():
            c = np.median(win[sel][:, :3], axis=0)
            teal = c[2] > 120 and c[1] > 150 and c[0] < 140 and c[2] > c[0] + 40
        # bờm: xanh ngọc và phía sau (phải) của mắt
        (mane if teal and x > P["mat_rong_x"] else rigid).append(k)
    lines.append(f"att.weight rong_dau {an} bone=dau_r w=1 i={','.join(map(str, rigid))} mode=set")
    lines.append(f"att.weights.smooth rong_dau {an} iterations=1")
    lines.append(f"att.weight rong_dau {an} bone=dau_r w=1 i={','.join(map(str, rigid))} mode=set")
    print(an, len(mane), "đỉnh bờm")
    return lines


def reset_project():
    j = {"format": 1, "name": "mua_rong", "fps": 30, "ppu": 100,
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
