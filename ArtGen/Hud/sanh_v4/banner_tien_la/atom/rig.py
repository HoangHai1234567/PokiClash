# -*- coding: utf-8 -*-
"""Rig AtomSpine banner động "Cầu Gai cưỡi bọ" (cuoi_bo): sinh ops/01_rig.ops từ manh.json (chuan_bi.py) rồi chạy `atom do`.
Chép khung từ ../../atom/rig.py (bản mẫu Tí Tách).

Hệ toạ độ: gốc = góc DƯỚI TRÁI cửa sổ banner, x phải, y lên; cửa sổ = [0..1152] x [0..339]. Mảnh lấn ra ngoài cửa sổ (thân bọ,
cỏ, chân bọ) để chuyển động không lộ mép cắt; game cắt bằng mặt nạ theo khung.

Cây xương:
  root
  ├ mat_troi (mặt trời, đứng yên) ; may1, may2 (mây trôi sang trái)
  ├ co_ghim (ghim mép cỏ) ; co1..co6 (ngọn cỏ gợn, lưới)
  ├ bo (cả bọ + tướng: nhún theo nhịp phi, lao vào ở intro) > bo_than (chồm / chúi quanh tâm thân)
  │   ├ canh (cánh màng rung) ; chan_gan (chân trước gần, cào)
  │   ├ chan_xa (chân trước xa, gốc trên mảng ngực nguc dưới đầu)
│   ├ bo_dau (khớp cổ: lắc, hất sừng) > mat_bo (slot mí 3 khung), cuong_dau (dây cương ở vòng sừng)
  │   └ tuong (chỗ ngồi: tướng nảy) > than (chân -> đỉnh: nén giãn)
  │        ├ dinh > hoa_goc > hoa_l, hoa_t, hoa_r (vương miện cánh hoa phấp phới, lưới)
  │        ├ mieng > rang_tren, rang_duoi (trượt khép / há), long_mieng
  │        ├ vai_trai > thong_long (thòng lọng quay) ; vai_phai > cuong_tay (đầu dây cương ở nắm đấm)
  └ hạt: la0.. (lá thu bay ngang), cv0.. (cánh hoa rụng), bu0.. (bụi chân bọ), nb0.. (bụi bùng), nl0.. (lá / cánh hoa bùng)

    py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/atom/rig.py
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

W, H = 1152, 339
INFO = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))
P = INFO["pts"]

# ---- điểm (toạ độ thế giới rig) ----
BO = tuple(P["bo_than"])          # tâm thân bọ
NECK = tuple(P["neck"])
HORN = tuple(P["horn"])
RING = tuple(P["ring"])
EYE = (INFO["mat_bo"]["x"], INFO["mat_bo"]["y"])
CANH = [tuple(P["canh"][0]), tuple(P["canh"][1])]
CHAN_GAN = [tuple(P["chan_gan"][0]), tuple(P["chan_gan"][1])]
CHAN_XA = [tuple(P["chan_xa"][0]), tuple(P["chan_xa"][1])]
SEAT = tuple(P["seat"])
FEET = tuple(P["feet"])
TOP = tuple(P["than_top"])
DINH = tuple(P["dinh"])
HOA = [tuple(p) for p in P["hoa"]]  # gốc, ngọn trái, ngọn trên, ngọn phải
MIENG = tuple(P["mieng"])
VAI_T = [tuple(P["tay_trai"][0]), tuple(P["tay_trai"][1])]
VAI_P = [tuple(P["tay_phai"][0]), tuple(P["tay_phai"][1])]
LASSO = [tuple(P["thong_long"][0]), tuple(P["thong_long"][1])]
CUONG = [tuple(P["cuong"][0]), tuple(P["cuong"][1])]
SUN = tuple(INFO["mat_troi"]["at"])
MAY = {"may1": (1250, 292), "may2": (1250, 215)}   # chỗ xuất phát (khuất ngoài mép phải)
MAY_SCALE = {"may1": 0.92, "may2": -0.62}           # âm = lật ngang (đám khác dáng)
CO_X = [0, 230, 460, 690, 920, 1152]                # gốc các xương cỏ (x), y = mép trên dải cỏ ở chỗ đó

# ---- hạt: số slot ----
N_LA = 10
N_CV = 6
N_BU = 8
N_NB = 8
N_NL = 4
LA_IMG = ["la_cam", "la_do", "la_vang", "la_nghieng"]
CV_IMG = ["canh_1", "canh_2", "canh_3", "canh_4"]
BU_IMG = ["bui_1", "bui_2", "bui_3", "bui_4"]
# ảnh hạt đã thu sẵn về cỡ hiện lớn nhất (chuan_bi.HAT_PRE): region scale 1, cỡ từng hạt do scale xương trong clip


def atom(*args, check=True):
    r = subprocess.run(ATOM + list(args), cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=ENV)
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


def co_top(x):
    """mép trên dải cỏ (y rig) ở cột x, đo trên ảnh cỏ"""
    from PIL import Image
    import numpy as np
    i = INFO["co"]
    a = np.asarray(Image.open(os.path.join(HERE, "images", "co.png")))[..., 3] > 100
    c = int(min(max(x - i["left"], 0), a.shape[1] - 1))
    ys = np.nonzero(a[:, c])[0]
    return H - (i["top"] + (ys.min() if len(ys) else 0))


def build():
    L = []
    o = L.append
    o("project.set name=cuoi_bo fps=30")
    # nền
    o(f"bone.add mat_troi x={f(SUN[0])} y={f(SUN[1])} world=true")
    for k, (x, y) in MAY.items():
        o(f"bone.add {k} x={x} y={y} world=true")
    o("bone.add co_ghim x=576 y=-80 world=true")
    for k, x in enumerate(CO_X):
        y = co_top(x)
        o(f"bone.add co{k + 1} parent=co_ghim x={x} y={f(y - 40)} rot=90 len=48 world=true")
    # bọ
    o(f"bone.add bo x={f(BO[0])} y={f(BO[1])} world=true")
    o(f"bone.add bo_than parent=bo x={f(BO[0])} y={f(BO[1])} world=true")
    r, ln = seg(*CANH)
    o(f"bone.add canh parent=bo_than x={f(CANH[0][0])} y={f(CANH[0][1])} rot={r} len={ln} world=true")
    # hai chân trước gắn ngực bọ (thân); mảng ngực "nguc" dưới đầu nối gốc chân xa vào thân khi đầu hất lên
    for nm, (a_, b_) in (("chan_gan", CHAN_GAN), ("chan_xa", CHAN_XA)):
        r, ln = seg(a_, b_)
        o(f"bone.add {nm} parent=bo_than x={f(a_[0])} y={f(a_[1])} rot={r} len={ln} world=true")
    r, ln = seg(NECK, HORN)
    o(f"bone.add bo_dau parent=bo_than x={f(NECK[0])} y={f(NECK[1])} rot={r} len={ln} world=true")
    o(f"bone.add mat_bo parent=bo_dau x={f(EYE[0])} y={f(EYE[1])} world=true")
    o(f"bone.add cuong_dau parent=bo_dau x={f(RING[0])} y={f(RING[1])} world=true")
    # tướng
    o(f"bone.add tuong parent=bo_than x={f(SEAT[0])} y={f(SEAT[1])} world=true")
    r, ln = seg(FEET, TOP)
    o(f"bone.add than parent=tuong x={f(FEET[0])} y={f(FEET[1])} rot={r} len={ln} world=true")
    o(f"bone.add dinh parent=than x={f(DINH[0])} y={f(DINH[1])} world=true")
    o(f"bone.add hoa_goc parent=dinh x={f(HOA[0][0])} y={f(HOA[0][1])} world=true")
    for nm, tip in (("hoa_l", HOA[1]), ("hoa_t", HOA[2]), ("hoa_r", HOA[3])):
        r, ln = seg(HOA[0], tip)
        o(f"bone.add {nm} parent=hoa_goc x={f(HOA[0][0])} y={f(HOA[0][1])} rot={r} len={ln} world=true")
    o(f"bone.add mieng parent=than x={f(MIENG[0])} y={f(MIENG[1])} world=true")
    o(f"bone.add rang_tren parent=mieng x={f(MIENG[0])} y={f(MIENG[1])} world=true")
    o(f"bone.add rang_duoi parent=mieng x={f(MIENG[0])} y={f(MIENG[1])} world=true")
    r, ln = seg(*VAI_T)
    o(f"bone.add vai_trai parent=than x={f(VAI_T[0][0])} y={f(VAI_T[0][1])} rot={r} len={ln} world=true")
    r, ln = seg(*LASSO)
    o(f"bone.add thong_long parent=vai_trai x={f(LASSO[0][0])} y={f(LASSO[0][1])} rot={r} len={ln} world=true")
    r, ln = seg(*VAI_P)
    o(f"bone.add vai_phai parent=than x={f(VAI_P[0][0])} y={f(VAI_P[0][1])} rot={r} len={ln} world=true")
    o(f"bone.add cuong_tay parent=vai_phai x={f(CUONG[0][0])} y={f(CUONG[0][1])} world=true")
    # hạt (con của root, toạ độ thế giới do khoá)
    for p, n in (("la", N_LA), ("cv", N_CV), ("bu", N_BU), ("nb", N_NB), ("nl", N_NL)):
        for i in range(n):
            o(f"bone.add {p}{i} x=0 y=0")

    def part(name, bone):
        i = INFO[name]
        o(f"part.add {name} path=images/{name}.png at={i['left']},{i['top']} canvas={W},{H} origin=0,{H} bone={bone}")

    # ---- mảnh, sau ra trước ----
    part("troi", "root")
    o("image.add mat_troi path=images/mat_troi.png")
    o("slot.add mat_troi bone=mat_troi")
    o("att.region mat_troi mat_troi image=mat_troi")
    o("image.add may path=images/may.png")
    for k in ("may2", "may1"):
        sc = MAY_SCALE[k]
        o(f"slot.add {k} bone={k}")
        o(f"att.region {k} may image=may sx={sc} sy={abs(sc)}")
    part("co", "co_ghim")
    o("att.mesh co co from=co edge=40 inner=70 maxVerts=220")
    for img in BU_IMG + LA_IMG + CV_IMG:
        o(f"image.add fx_{img} path=images/fx_{img}.png")
    for i in range(N_BU):  # bụi chân bọ: sau thân bọ
        o(f"slot.add bu{i} bone=bu{i}")
        for img in BU_IMG:
            o(f"att.region bu{i} {img} image=fx_{img} use=false")
    for i in range(N_NB):  # bụi bùng lúc dậm: sau thân bọ (toả ra hai bên, không che mặt bọ / chân tướng)
        o(f"slot.add nb{i} bone=nb{i}")
        for img in BU_IMG:
            o(f"att.region nb{i} {img} image=fx_{img} use=false")
    part("canh", "canh")
    part("bo_than", "bo_than")
    part("nguc", "bo_than")
    part("chan_xa", "chan_xa")
    part("chan_gan", "chan_gan")
    part("bo_dau", "bo_dau")
    for tag in ("1", "2", "3"):
        i_ = INFO[f"mi_bo_{tag}"]
        o(f"part.add mi_bo_{tag} path=images/mi_bo_{tag}.png at={i_['left']},{i_['top']} canvas={W},{H} origin=0,{H} "
          f"bone=mat_bo slot=mi_bo")
    o("slot.set mi_bo att=-")
    part("cuong", "cuong_tay")
    o("att.mesh cuong cuong from=cuong edge=14 inner=26 maxVerts=120")
    for i in range(N_LA // 2):  # nửa số lá bay sau tướng, trước bọ (đỡ che mặt tướng)
        o(f"slot.add la{i} bone=la{i}")
        for img in LA_IMG:
            o(f"att.region la{i} {img} image=fx_{img} use=false")
    part("thong_long", "thong_long")
    part("hoa", "hoa_goc")
    o("att.mesh hoa hoa from=hoa edge=12 inner=20 maxVerts=140")
    part("long_mieng", "mieng")
    part("rang_tren", "rang_tren")
    part("rang_duoi", "rang_duoi")
    if INFO.get("co_ngam"):  # miệng ngậm: phủ cả lỗ miệng, hiện 2–3 khung lúc khép hẳn
        part("mieng_ngam", "mieng")
        o("slot.set mieng_ngam att=-")
    part("tuong_than", "than")
    part("tay_trai", "vai_trai")
    part("tay_phai", "vai_phai")
    # hạt trước: lá, cánh hoa, bụi bùng, lá bùng
    for i in range(N_LA // 2, N_LA):  # nửa số lá bay trước tướng
        o(f"slot.add la{i} bone=la{i}")
        for img in LA_IMG:
            o(f"att.region la{i} {img} image=fx_{img} use=false")
    for i in range(N_CV):
        o(f"slot.add cv{i} bone=cv{i}")
        for img in CV_IMG:
            o(f"att.region cv{i} {img} image=fx_{img} use=false")
    for i in range(N_NL):
        o(f"slot.add nl{i} bone=nl{i}")
        for img in LA_IMG + CV_IMG:
            o(f"att.region nl{i} {img} image=fx_{img} use=false")

    # ---- trọng số ----
    o("att.weights co co bones=co_ghim," + ",".join(f"co{k + 1}" for k in range(len(CO_X))) + " mode=euclid max=3")
    # mép dưới + hai mép trái / phải của dải cỏ (mép cắt của ảnh) bám ghim
    o(f"att.weight co co bone=co_ghim w=1 near=0,{f(co_top(0) - 120)},160 mode=set")
    o(f"att.weight co co bone=co_ghim w=1 near=1152,{f(co_top(1152) - 120)},160 mode=set")
    o("att.weights cuong cuong bones=cuong_tay,cuong_dau mode=euclid max=2")
    o("att.weights.smooth cuong cuong iterations=2")
    o("att.weights hoa hoa bones=hoa_goc,hoa_l,hoa_t,hoa_r mode=geodesic max=3")
    os.makedirs(OPS, exist_ok=True)
    path = os.path.join(OPS, "01_rig.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")
    return path


def reset_project():
    j = {"format": 1, "name": "cuoi_bo", "fps": 30, "ppu": 100,
         "bones": [{"name": "root", "parent": None, "x": 0, "y": 0, "rot": 0, "sx": 1, "sy": 1, "len": 0, "inherit": "normal"}],
         "slots": [], "skins": [{"name": "default", "atts": []}], "images": [], "ik": [], "events": [], "anims": []}
    with open(os.path.join(HERE, "atomspine.json"), "w", encoding="utf-8") as fp:
        json.dump(j, fp, indent=2)


if __name__ == "__main__":
    p = build()
    reset_project()
    print(atom("do", "-f", p))
    print(atom("q", "summary"))
