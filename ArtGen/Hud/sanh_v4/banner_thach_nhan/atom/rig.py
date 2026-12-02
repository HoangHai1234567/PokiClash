# -*- coding: utf-8 -*-
"""Rig AtomSpine banner động "Sọ Thạch phi nước đại" (mã phi_bui): sinh ops/01_rig.ops từ manh.json (chuan_bi.py) rồi chạy
`atom do`; pha 2 ghim đỉnh lưới mép cắt của bụi (ops/02_ghim.ops). Chép ý từ sanh_v4/atom/rig.py (bản mẫu Tí Tách).

Hệ toạ độ: gốc = góc DƯỚI TRÁI cửa sổ banner, x phải, y lên; cửa sổ = [0..1152] x [0..339]. Viền khung game che thêm ~37 px
trên / dưới (chỗ thấy thật y ~37..302).

Cây xương:
  root
  ├ bui_goc: bụi lở (lưới); ghim_trai / ghim_tren / ghim_day giữ ba mép cắt của ảnh (mép trái là mép ảnh, ở x = 0); b1..b7: mép
  │  trước của khối bụi từ dưới lên tới vòm (cuộn tới / phồng); bl1, bl2: hai cụm bụi rời (con b6, b7)
  ├ may1, may2: mây; nui1..3: núi xa (trôi parallax); dai_bang: kền kền
  ├ lan: cụm tảng đá + tướng (lao vào ở intro, nảy khi nhảy) ; lan > da (xoay lăn)
  │  └ chay (điểm chân trên đỉnh đá: nhún phi) > than (hông) > nguc (ngực) > so (sọ) > mat (mí: slot mi, 3 khung)
  │       than > bung (nén giãn lưới thân), duoi, chan_s1, chan_s2 (chân sau) ; nguc > chan_t1, chan_t2 (chân trước), khan > ka1..3 (vạt trên), kb1..2 (vạt dưới)
  └ hạt: k0.. (sỏi / mảnh tinh thể văng từ chân), p0.. (bụi kem bốc sau đá), t0.. (bụi tím tan từ mép khối bụi), d0..d2 (đá lăn
     trong bụi), n0.. (chùm nổ lúc đáp ở intro)

    py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/atom/rig.py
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
INFO = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))
PTS = INFO["pts"]

# ---- xương (toạ độ thế giới) ----
BUI_ROOT = (0, -72)
BUI_CHAIN = [(250, -30), (228, 60), (190, 135), (148, 205), (186, 280), (262, 336), (500, 392)]  # b1..b7 (trong mép trước ~40 px)
BUI_TOP = 339 - INFO["bui"]["top"]  # mép cắt trên (rig y)
BUI_BOT = 339 - (INFO["bui"]["top"] + INFO["bui"]["h"])  # mép cắt dưới
DA = tuple(PTS["da_tam"])
DA_R = PTS["da_r"]
from chuan_bi import rig_pt  # noqa: E402  (điểm concept -> rig, theo cụm tướng đã thu / nâng)


def hp(x, y):
    """điểm trên tướng (toạ độ concept_a) -> rig"""
    return rig_pt(x, y, hero=True)


CHAY = hp(700, 690)  # điểm chân trên đỉnh đá
DA_OFF = PTS.get("da_off", 0.0)  # đỉnh hình đá cao hơn mặt chân đứng
THAN = [hp(610, 590), hp(720, 580), hp(800, 590)]  # than, nguc, mút
DUOI = [hp(574, 563), hp(541.5, 547)]
BUNG = hp(680, 579.5)
SO = hp(700, 575)
MAT = (INFO["mat"]["x"], INFO["mat"]["y"])
KHAN = hp(700, 562)
KA = [hp(685, 548), hp(600, 515), hp(480, 488), hp(330, 462)]
KB = [hp(650, 565), hp(520, 545), hp(380, 540)]
LEGS = {k: PTS[f"chan_{k}"] for k in ("s1", "s2", "t1", "t2")}  # [khớp, bàn chân]
LEG_PAR = {"s1": "than", "s2": "than", "t1": "nguc", "t2": "nguc"}
# nền: chỗ đặt xương (chỗ xuất phát), ảnh
MAY = {"may1": ("may_1", (1100, 262)), "may2": ("may_2", (1100, 214))}
NUI = {"nui1": ("nui_1", (1160, 26)), "nui2": ("nui_2", (1160, 22)), "nui3": ("nui_3", (1160, 25))}
NUI_S = 0.6  # núi xa thu nhỏ (núi lớn ~257 px, cao ~94: thấp hơn sọ tướng)
DAI_BANG = (1210, 240)

# ---- hạt: số slot ----
N_K = 12  # sỏi / mảnh tinh thể văng
N_P = 6  # bụi kem bốc sau đá
N_T = 4  # bụi tím tan từ mép khối bụi
N_D = 3  # đá lăn trong bụi
N_N = 8  # chùm nổ lúc đáp (intro)
K_IMGS = ["soi", "dat", "tt_1", "tt_2"]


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


def fxs(img):
    """cỡ region của ảnh hạt đã thu sẵn: 1 / pre (nhân thêm bằng scale xương)"""
    return round(1.0 / INFO[img]["pre"], 4)


def build():
    L = []
    o = L.append
    o("project.set name=phi_bui fps=30")
    # bụi lở
    o(f"bone.add bui_goc x={BUI_ROOT[0]} y={BUI_ROOT[1]} world=true")
    o(f"bone.add ghim_trai parent=bui_goc x=0 y={BUI_BOT} rot=90 len={BUI_TOP - BUI_BOT} world=true")
    o(f"bone.add ghim_tren parent=bui_goc x=0 y={BUI_TOP} rot=0 len={INFO['bui']['w']} world=true")
    o(f"bone.add ghim_day parent=bui_goc x=0 y={BUI_BOT} rot=0 len={INFO['bui']['w']} world=true")
    # b1..b7: xương độc lập (con bui_goc, không xích: xoay cộng dồn theo xích làm vòm xa văng hàng trăm px), mỗi xương giữ một
    # cụm phồng ở mép trước; chuyển động = dời vòng tròn (cuộn tới / lùi) + phồng (co giãn >= 1)
    for i in range(7):
        o(f"bone.add b{i + 1} parent=bui_goc x={BUI_CHAIN[i][0]} y={BUI_CHAIN[i][1]} len=30 world=true")
    for k in range(1, INFO["n_bui_le"] + 1):
        i_ = INFO[f"bui_le_{k}"]
        cx, cy = i_["left"] + i_["w"] / 2, 339 - (i_["top"] + i_["h"] / 2)
        o(f"bone.add bl{k} parent=bui_goc x={cx:.1f} y={cy:.1f} world=true")
    # nền
    for k, (_, (x, y)) in list(MAY.items()) + list(NUI.items()):
        o(f"bone.add {k} x={x} y={y} world=true")
    o(f"bone.add dai_bang x={DAI_BANG[0]} y={DAI_BANG[1]} world=true")
    # cụm đá + tướng
    o(f"bone.add lan x={DA[0]} y={DA[1]} world=true")
    o(f"bone.add da parent=lan x={DA[0]} y={DA[1]} world=true")
    o(f"bone.add chay parent=lan x={CHAY[0]} y={CHAY[1]} world=true")
    r, ln = seg(THAN[0], THAN[1])
    o(f"bone.add than parent=chay x={THAN[0][0]} y={THAN[0][1]} rot={r} len={ln} world=true")
    r, ln = seg(THAN[1], THAN[2])
    o(f"bone.add nguc parent=than x={THAN[1][0]} y={THAN[1][1]} rot={r} len={ln} world=true")
    # bung: xương nén giãn riêng của lưới thân (không con): co giãn ở than sẽ làm lệch chân / sọ (con thừa hưởng co giãn không đều)
    o(f"bone.add bung parent=than x={BUNG[0]} y={BUNG[1]} rot=0 len=40 world=true")
    r, ln = seg(DUOI[0], DUOI[1])
    o(f"bone.add duoi parent=than x={DUOI[0][0]} y={DUOI[0][1]} rot={r} len={ln} world=true")
    o(f"bone.add so parent=nguc x={SO[0]} y={SO[1]} rot=0 len=60 world=true")
    o(f"bone.add mat parent=so x={MAT[0]} y={MAT[1]} world=true")
    for k, (piv, foot) in LEGS.items():
        r, ln = seg(piv, foot)
        o(f"bone.add chan_{k} parent={LEG_PAR[k]} x={piv[0]} y={piv[1]} rot={r} len={ln} world=true")
    o(f"bone.add khan parent=nguc x={KHAN[0]} y={KHAN[1]} world=true")
    par = "khan"
    for i in range(3):
        r, ln = seg(KA[i], KA[i + 1])
        o(f"bone.add ka{i + 1} parent={par} x={KA[i][0]} y={KA[i][1]} rot={r} len={ln} world=true")
        par = f"ka{i + 1}"
    par = "khan"
    for i in range(2):
        r, ln = seg(KB[i], KB[i + 1])
        o(f"bone.add kb{i + 1} parent={par} x={KB[i][0]} y={KB[i][1]} rot={r} len={ln} world=true")
        par = f"kb{i + 1}"
    # hạt (con của root, toạ độ thế giới do khoá)
    for p, n in (("k", N_K), ("p", N_P), ("t", N_T), ("d", N_D), ("n", N_N)):
        for i in range(n):
            o(f"bone.add {p}{i} x=0 y=0")

    # ---- mảnh, sau ra trước ----
    def part(name, bone, slot=None):
        i = INFO[name]
        extra = f" slot={slot}" if slot else ""
        o(f"part.add {name} path=images/{name}.png at={i['left']},{i['top']} canvas={W},{H} origin=0,{H} bone={bone}{extra}")

    def img(name):
        o(f"image.add {name} path=images/{name}.png")

    part("troi", "root")
    for k, (im_, _) in MAY.items():
        img(im_)
        o(f"slot.add {k} bone={k}")
        o(f"att.region {k} {im_} image={im_}")
    for k, (im_, _) in NUI.items():
        img(im_)
        o(f"slot.add {k} bone={k}")
        # gốc xương = chân trái núi (ảnh đặt lệch để đáy ảnh ngang xương)
        w_, h_ = INFO[im_]["w"] * NUI_S, INFO[im_]["h"] * NUI_S
        o(f"att.region {k} {im_} image={im_} x={w_ / 2:.1f} y={h_ / 2:.1f} sx={NUI_S} sy={NUI_S}")
    for j in range(1, 4):
        img(f"fx_dai_bang_{j}")
    o("slot.add dai_bang bone=dai_bang")
    for j, fr in enumerate(INFO["dai_bang"]["frames"], 1):
        o(f"att.region dai_bang db{j} image=fx_dai_bang_{j} x={fr['ox']} y={fr['oy']} use=false")
    for nm in ("da_1", "da_2", "soi", "dat", "tt_1", "tt_2", "bui_kem", "bui_tim"):
        img(f"fx_{nm}")
    # bụi kem bốc sau đá: sau khối bụi lở? không: trước bụi lở, sau đá
    part("bui", "bui_goc")
    o("att.mesh bui bui from=bui edge=30 inner=56 maxVerts=520")
    for k in range(1, INFO["n_bui_le"] + 1):
        part(f"bui_le_{k}", f"bl{k}")
    for i in range(N_T):
        o(f"slot.add t{i} bone=t{i}")
        o(f"att.region t{i} bui_tim image=fx_bui_tim use=false")
    for i in range(N_D):
        o(f"slot.add d{i} bone=d{i}")
        for nm in ("da_1", "da_2"):
            o(f"att.region d{i} {nm} image=fx_{nm} use=false")
    for i in range(N_P):
        o(f"slot.add p{i} bone=p{i}")
        o(f"att.region p{i} bui_kem image=fx_bui_kem use=false")
    part("da", "da")
    for i in range(N_K):
        o(f"slot.add k{i} bone=k{i}")
        for nm in K_IMGS:
            o(f"att.region k{i} {nm} image=fx_{nm} use=false")
    for i in range(N_N):
        o(f"slot.add n{i} bone=n{i}")
        for nm in K_IMGS + ["bui_kem"]:
            o(f"att.region n{i} {nm} image=fx_{nm} use=false")
    # tướng: chân xa, chân gần (đều sau thân: viền bụng phủ đầu chân), thân, khăn, sọ, mí
    for k in ("s2", "t2", "s1", "t1"):
        part(f"chan_{k}", f"chan_{k}")
    part("than", "than")
    o("att.mesh than than from=than edge=16 inner=28 maxVerts=220")
    part("khan", "khan")
    o("att.mesh khan khan from=khan edge=14 inner=26 maxVerts=260")
    part("so", "so")
    for tag in ("1", "2", "3"):
        i_ = INFO[f"mi_{tag}"]
        o(f"part.add mi_{tag} path=images/mi_{tag}.png at={i_['left']},{i_['top']} canvas={W},{H} origin=0,{H} bone=mat slot=mi")
    o("slot.set mi att=-")

    # ---- trọng số ----
    o("att.weights bui bui bones=ghim_trai,ghim_tren,ghim_day,b1,b2,b3,b4,b5,b6,b7 mode=geodesic max=4")
    o("att.weights.smooth bui bui iterations=1")
    o("att.weights.prune bui bui max=4")
    o("att.weights than than bones=bung,nguc,duoi mode=geodesic max=3")
    o("att.weights khan khan bones=khan,ka1,ka2,ka3,kb1,kb2 mode=geodesic max=3")
    os.makedirs(OPS, exist_ok=True)
    path = os.path.join(OPS, "01_rig.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")
    return path


def vert_world(slot, att):
    """vị trí thế giới (dáng gốc) của các đỉnh lưới: cộng trọng số theo vị trí xương (cong_cu.mts world ở dáng setup)"""
    a = json.loads(atom("q", "att", slot, att, "full", "--json"))
    bones = sorted({w[0] for v in a["weights"] for w in v})
    r = subprocess.run(TSX + ["world", "-", "0", ",".join(bones)], cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=ENV)
    wd = json.loads(r.stdout)["0"]
    pos = []
    for v in a["weights"]:
        px = py = 0.0
        for b, bx, by, w in v:
            X, Y, R = wd[b]
            c, s_ = math.cos(math.radians(R)), math.sin(math.radians(R))
            px += w * (X + c * bx - s_ * by)
            py += w * (Y + s_ * bx + c * by)
        pos.append((px, py))
    return pos


def post():
    """pha 2: đỉnh lưới bụi trên ba mép cắt (trái x ~0, trên, dưới) bám 100 % xương ghim (mép cắt không bao giờ lọt vào cửa sổ);
    nút khăn: đỉnh quanh nút + yếm bám 100 % xương khan"""
    pos = vert_world("bui", "bui")
    left = [k for k, (x, y) in enumerate(pos) if x < 14]
    top = [k for k, (x, y) in enumerate(pos) if y > BUI_TOP - 14 and x >= 14]
    bot = [k for k, (x, y) in enumerate(pos) if y < BUI_BOT + 14 and x >= 14]
    kp = vert_world("khan", "khan")
    knot = [k for k, (x, y) in enumerate(kp) if math.hypot(x - KHAN[0], y - KHAN[1]) < 22 or (x > KHAN[0] - 6 and y < KHAN[1] - 4)]
    lines = []
    if left:
        lines.append(f"att.weight bui bui bone=ghim_trai w=1 i={','.join(map(str, left))} mode=set")
    if top:
        lines.append(f"att.weight bui bui bone=ghim_tren w=1 i={','.join(map(str, top))} mode=set")
    if bot:
        lines.append(f"att.weight bui bui bone=ghim_day w=1 i={','.join(map(str, bot))} mode=set")
    if knot:
        lines.append(f"att.weight khan khan bone=khan w=1 i={','.join(map(str, knot))} mode=set")
    path = os.path.join(OPS, "02_ghim.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(lines) + "\n")
    print(atom("do", "-f", path).strip(), f"ghim trái {len(left)}, trên {len(top)}, dưới {len(bot)}; nút khăn {len(knot)}")


def reset_project():
    j = {"format": 1, "name": "phi_bui", "fps": 30, "ppu": 100,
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
