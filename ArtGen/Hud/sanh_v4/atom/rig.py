# -*- coding: utf-8 -*-
"""Rig AtomSpine banner động "Lướt sóng": sinh ops/01_rig.ops từ manh.json (chuan_bi.py) rồi chạy `atom do`.

Hệ toạ độ: gốc = góc DƯỚI TRÁI cửa sổ banner, x phải, y lên; cửa sổ = [0..1152] x [0..339] (ảnh cửa sổ px -> x = px,
y = 339 - py). Mảnh sóng / ván / quạt toé lấn ra ngoài cửa sổ (lề) để chuyển động không lộ mép cắt: cần mặt nạ theo khung.

Cây xương:
  root
  ├ song_goc (1152,-60): gốc sóng ở góc dưới phải (dâng = co giãn quanh mép phải / đáy)
  │  ├ ghim (dọc mép phải), ghim_day (dọc đáy): ghim mép cắt
  │  ├ s1 > s2 > s3 > s4 > s5: sống lưng sóng từ chân lên môi; bot_moi (bọt treo ở môi, con s5)
  │  └ chan1 > chan2: bọt chân sóng
  ├ hai_au: hải âu (bay sau sóng)
  ├ may1, may2, may3: mây trôi chậm sang trái (sau sóng, sau Tí Tách)
  ├ luot (lao vào ở intro + nhún / nghiêng, gốc dưới thân trên ván)
  │  ├ van (ván, mảnh cứng); đuôi ván (chỗ phụt nước) = TAIL tính theo luot
  │  └ than > dinh > bong1, bong2, mat (slot mi_trai / mi_phai: 3 khung mí) ; than > dai1 > dai2 > dai3, than > dai_tren ; dai2 > giot_roi
  ├ toe_goc > toe1 > toe2 > toe3: quạt nước toé (không theo x lao vào, chỉ theo nhún)
  └ hạt: g0..  (giọt), b0.. (bọt), m0.. (bọt rơi từ môi), n0.. (chùm nổ intro), vm1 vm2 (vương miện), ll1..3 (lấp lánh)

    py -3 -I ArtGen/Hud/sanh_v4/atom/rig.py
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
ATOM_DIR = os.environ.get("ATOMSPINE_DIR") or os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "AtomSpine"))
if not os.path.isdir(ATOM_DIR):
    ATOM_DIR = "D:/AtomSpine"
ATOM = [NODE, os.path.join(ATOM_DIR, "packages", "cli", "dist", "atom.mjs")]

W, H = 1152, 339

# ---- xương (toạ độ thế giới) ----
WAVE_ROOT = (1152, -60)
WAVE_CHAIN = [(1010, -50), (900, 120), (830, 250), (720, 335), (590, 330), (470, 290)]  # s1..s5 (điểm đầu .. mũi)
FOOT = [(745, 135), (625, 72), (505, 20)]  # chan1, chan2
BOT_MOI = (525, 262)
LUOT = (360, 30)  # gốc nhún / nghiêng: dưới tâm thân, trên mặt ván
TAIL = (165, 2)  # đuôi ván: chỗ nước phụt
NOSE = (625, 45)
TI = (345, 10)
THAN = [(345, 10), (345, 115), (360, 222)]  # than, dinh
DAI = [(275, 158), (205, 156), (150, 152), (115, 150)]  # dai1..3
DAI_TREN = [(255, 214), (185, 224)]  # ngạnh trên của dải thạch
BONG = {"bong1": (335.5, 268.5), "bong2": (387.5, 245.0)}
GIOT_ROI = (140.5, 201.5)
MAT = (418, 140)
TOE = [(545, -52), (330, -42), (165, 8), (25, 58)]  # toe1..3
GULL_Y = 316
# mây: xương đặt ở chỗ xuất phát (sau thân sóng); ảnh, cỡ
MAY = {"may1": (930, 296), "may2": (900, 196), "may3": (700, 318)}
MAY_IMG = {"may1": "may_1", "may2": "may_2", "may3": "may_1"}
MAY_SCALE = {"may1": 1.0, "may2": 1.0, "may3": 0.62}
SPARKS = [(905, 205), (1010, 95), (790, 60)]  # lấp lánh trên thân sóng

# ---- hạt: số slot ----
N_GIOT = 18
N_BOT = 8
N_MOI = 6
N_NO = 10

# ảnh hạt: cỡ gốc của region (nhân thêm bằng scale xương)
FX_SCALE = {"fx_giot": 0.2, "fx_bot": 0.17, "fx_toe": 0.75, "fx_lap_lanh": 0.2, "fx_hai_au_1": 0.38, "fx_hai_au_2": 0.38}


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


def build():
    info = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))
    L = []
    o = L.append
    o("project.set name=luot_song fps=30")
    # xương sóng
    o(f"bone.add song_goc x={WAVE_ROOT[0]} y={WAVE_ROOT[1]} world=true")
    o(f"bone.add ghim parent=song_goc x=1152 y=-60 rot=90 len=640 world=true")
    o(f"bone.add ghim_day parent=song_goc x=1152 y=-58 rot=180 len=760 world=true")
    par = "song_goc"
    for i in range(5):
        r, ln = seg(WAVE_CHAIN[i], WAVE_CHAIN[i + 1])
        o(f"bone.add s{i + 1} parent={par} x={f(WAVE_CHAIN[i][0])} y={f(WAVE_CHAIN[i][1])} rot={r} len={ln} world=true")
        par = f"s{i + 1}"
    o(f"bone.add bot_moi parent=s5 x={BOT_MOI[0]} y={BOT_MOI[1]} world=true")
    r, ln = seg(FOOT[0], FOOT[1])
    o(f"bone.add chan1 parent=song_goc x={FOOT[0][0]} y={FOOT[0][1]} rot={r} len={ln} world=true")
    r, ln = seg(FOOT[1], FOOT[2])
    o(f"bone.add chan2 parent=chan1 x={FOOT[1][0]} y={FOOT[1][1]} rot={r} len={ln} world=true")
    for k, (x, y) in enumerate(SPARKS):
        o(f"bone.add ll{k + 1} parent={'s2' if k == 0 else 's1'} x={x} y={y} world=true")
    # hải âu
    o(f"bone.add hai_au x=-120 y={GULL_Y} world=true")
    # mây trôi (sau hải âu, sau sóng, sau Tí Tách)
    for k, (x, y) in MAY.items():
        o(f"bone.add {k} x={x} y={y} world=true")
    # Tí Tách + ván (luot: lao vào ở intro + nhún / nghiêng; đuôi ván = TAIL tính từ luot)
    o(f"bone.add luot x={LUOT[0]} y={LUOT[1]} world=true")
    o(f"bone.add van parent=luot x={LUOT[0]} y={LUOT[1]} world=true")
    r, ln = seg(THAN[0], THAN[1])
    o(f"bone.add than parent=luot x={THAN[0][0]} y={THAN[0][1]} rot={r} len={ln} world=true")
    r, ln = seg(THAN[1], THAN[2])
    o(f"bone.add dinh parent=than x={THAN[1][0]} y={THAN[1][1]} rot={r} len={ln} world=true")
    for n, (x, y) in BONG.items():
        o(f"bone.add {n} parent=dinh x={x} y={y} world=true")
    par = "than"
    for i in range(3):
        r, ln = seg(DAI[i], DAI[i + 1])
        o(f"bone.add dai{i + 1} parent={par} x={DAI[i][0]} y={DAI[i][1]} rot={r} len={ln} world=true")
        par = f"dai{i + 1}"
    r, ln = seg(DAI_TREN[0], DAI_TREN[1])
    o(f"bone.add dai_tren parent=than x={DAI_TREN[0][0]} y={DAI_TREN[0][1]} rot={r} len={ln} world=true")
    o(f"bone.add giot_roi parent=dai2 x={GIOT_ROI[0]} y={GIOT_ROI[1]} world=true")
    # mắt: vùng quanh hai mắt bám cứng xương mat (con dinh) để mí (3 khung lật) khớp mắt ở mọi dáng nén giãn
    o(f"bone.add mat parent=dinh x={MAT[0]} y={MAT[1]} world=true")
    # quạt toé
    o(f"bone.add toe_goc x={TOE[0][0]} y={TOE[0][1]} world=true")
    par = "toe_goc"
    for i in range(3):
        r, ln = seg(TOE[i], TOE[i + 1])
        o(f"bone.add toe{i + 1} parent={par} x={TOE[i][0]} y={TOE[i][1]} rot={r} len={ln} world=true")
        par = f"toe{i + 1}"
    # hạt (con của root, toạ độ thế giới do khoá)
    parts = [("g", N_GIOT), ("b", N_BOT), ("m", N_MOI), ("n", N_NO)]
    for p, n in parts:
        for i in range(n):
            o(f"bone.add {p}{i} x=0 y=0")
    o("bone.add vm1 x=0 y=0")
    o("bone.add vm2 x=0 y=0")

    def fxs(img):
        """cỡ region của ảnh hạt (ảnh đã thu sẵn theo info[img]['pre'])"""
        return round(FX_SCALE[img] / info[img]["pre"], 4)

    # ---- mảnh, sau ra trước ----
    def part(name, bone, mesh=False):
        i = info[name]
        o(f"part.add {name} path=images/{name}.png at={i['left']},{i['top']} canvas={W},{H} origin=0,{H} bone={bone}")

    part("troi", "root")
    for k, im_ in MAY_IMG.items():
        o(f"image.add {im_} path=images/{im_}.png")
    for k in ("may3", "may1", "may2"):  # may3 xa nhất (nhỏ, chậm) vẽ trước
        sc = MAY_SCALE[k]
        o(f"slot.add {k} bone={k}")
        o(f"att.region {k} {MAY_IMG[k]} image={MAY_IMG[k]} sx={sc} sy={sc}")
    # hải âu: sau sóng
    for img in ("fx_hai_au_1", "fx_hai_au_2"):
        o(f"image.add {img} path=images/{img}.png")
    o("slot.add hai_au bone=hai_au")
    s = fxs("fx_hai_au_1")
    o(f"att.region hai_au hai_au_1 image=fx_hai_au_1 sx={s} sy={s} use=false")
    s = fxs("fx_hai_au_2")
    o(f"att.region hai_au hai_au_2 image=fx_hai_au_2 sx={s} sy={s} use=false")
    part("song", "song_goc")
    o("att.mesh song song from=song edge=26 inner=46 maxVerts=640")
    for img in ("fx_giot", "fx_bot", "fx_toe", "fx_lap_lanh"):
        o(f"image.add {img} path=images/{img}.png")
    for k in range(3):
        o(f"slot.add ll{k + 1} bone=ll{k + 1}")
        s = fxs("fx_lap_lanh")
        o(f"att.region ll{k + 1} lap_lanh image=fx_lap_lanh sx={s} sy={s} use=false")
    for i in range(N_MOI):
        o(f"slot.add m{i} bone=m{i}")
        s = fxs("fx_bot")
        o(f"att.region m{i} bot image=fx_bot sx={s} sy={s} use=false")
    part("toe_quat", "toe_goc")
    o("att.mesh toe_quat toe_quat from=toe_quat edge=20 inner=34 maxVerts=260")
    for i in range(N_BOT):
        o(f"slot.add b{i} bone=b{i}")
        s = fxs("fx_bot")
        o(f"att.region b{i} bot image=fx_bot sx={s} sy={s} use=false")
    for i in range(N_GIOT):
        o(f"slot.add g{i} bone=g{i}")
        s = fxs("fx_giot")
        o(f"att.region g{i} giot image=fx_giot sx={s} sy={s} use=false")
    part("van", "van")
    for k in (1, 2):
        o(f"slot.add vm{k} bone=vm{k}")
        s = fxs("fx_toe")
        o(f"att.region vm{k} toe image=fx_toe sx={s} sy={s} y={round(info['fx_toe']['h'] * s * 0.5)} use=false")
    # chùm giọt bùng lúc chạm: trước ván, sau thân (không che mặt)
    for i in range(N_NO):
        o(f"slot.add n{i} bone=n{i}")
        s = fxs("fx_giot")
        o(f"att.region n{i} giot image=fx_giot sx={s} sy={s} use=false")
    part("giot_roi", "giot_roi")
    part("than", "than")
    o("att.mesh than than from=than edge=13 inner=24 maxVerts=320")
    for e in info["mi"].values():
        for x, y in e["ring"]:
            o(f"att.vert.add than than x={x} y={y} world=true")
    for nm in info["mi"]:
        for tag in ("1", "2", "3"):
            i_ = info[f"{nm}_{tag}"]
            o(f"part.add {nm}_{tag} path=images/{nm}_{tag}.png at={i_['left']},{i_['top']} canvas={W},{H} origin=0,{H} "
              f"bone=mat slot={nm}")
        o(f"slot.set {nm} att=-")
    part("bong_1", "bong1")
    part("bong_2", "bong2")

    # ---- trọng số ----
    o("att.weights song song bones=ghim,ghim_day,s1,s2,s3,s4,s5,chan1,chan2 mode=geodesic max=4")
    # bọt treo ở môi đi theo bot_moi (sôi riêng)
    o(f"att.weight song song bone=bot_moi w=1 near={BOT_MOI[0]},{BOT_MOI[1]},40 mode=set")
    o("att.weights.smooth song song iterations=1")
    o("att.weights than than bones=than,dinh,dai1,dai2,dai3,dai_tren mode=geodesic max=4")
    o("att.weights toe_quat toe_quat bones=toe1,toe2,toe3 mode=geodesic max=3")
    os.makedirs(OPS, exist_ok=True)
    path = os.path.join(OPS, "01_rig.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(L) + "\n")
    return path


def post():
    """pha 2: đỉnh lưới thân nằm trong vòng quanh mắt -> bám 100 % xương mat"""
    info = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))
    att = json.loads(atom("q", "att", "than", "than", "full", "--json"))
    bones = sorted({w[0] for v in att["weights"] for w in v})
    tsx = [NODE, os.path.join(ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs"), "cong_cu.mts"]
    r = subprocess.run(tsx + ["world", "-", "0", ",".join(bones)], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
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

    def inside(p, poly):
        x, y = p
        ins = False
        for k in range(len(poly)):
            x1, y1 = poly[k]
            x2, y2 = poly[(k + 1) % len(poly)]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                ins = not ins
        return ins

    idx = []
    for k, p in enumerate(pos):
        for e in info["mi"].values():
            ring = e["ring"]
            if inside(p, ring) or min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in ring) < 1.5:
                idx.append(k)
                break
    path = os.path.join(OPS, "02_mat.ops")
    with open(path, "w", encoding="utf-8") as fp:
        fp.write(f"att.weight than than bone=mat w=1 i={','.join(map(str, idx))} mode=set" + "\n")
    print(atom("do", "-f", path).strip(), len(idx), "đỉnh bám mat")


def reset_project():
    """dựng lại từ đầu: xoá atomspine.json về rỗng (giữ images/)"""
    j = {"format": 1, "name": "luot_song", "fps": 30, "ppu": 100,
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
