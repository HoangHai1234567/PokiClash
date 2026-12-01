# -*- coding: utf-8 -*-
"""Nhật Vương (suất kim_nghe, rig vua_may_1 / vua_may_2), chiêu mana "Tam Tinh Quang Pháo": PHÓNG TO Mặt Trời, ba hành tinh khi đã xếp cột trên
đầu đối thủ và cột tia giáng xuống (người dùng 2026-12-01, thử ở màn thử chiêu: "phóng to mặt trời và các hành tinh khi chúng ở trên đầu địch,
tia năng lượng bắn xuống to hơn"). Vá THẲNG trên .atomik (như vua_may_non.py dựng dạng 1 bằng atomik_dang), chỉ clip `cast`:
- bản sao Mặt Trời `s_bay`: tỉ lệ × K_S, vào dần trong lúc bay lên đỉnh cột (0,60 → 0,95 s), giữ, về 1 lúc bay về trượng (1,60 → 1,85 s);
- bản sao hành tinh `p0..2` (Thủy / Hỏa / Trái Đất): × K_P, vào dần trong lúc bay tới cột (mỗi hành tinh một quãng), về 1 lúc bay về;
- đoạn tia `tia0..13`: bề DÀY (trục y cục bộ, tia xoay −90° nên y là bề ngang trên màn) × K_T ở mọi khoá.
Không dời chỗ nào (cột, đỉnh, giờ giữ nguyên: HatVua.cs / HatVuaBang.cs không phải đo lại). Mọi khoá tỉ lệ của các xương trên được lấy mẫu lại
30 khung / giây (khoá gốc cũng 30 / giây, tuyến tính) rồi nhân hệ số theo giờ.

    py -3 -I vua_may_cot_to.py <thư mục ra> [--soi]      → <ra>/vua_may_1.atomik, <ra>/vua_may_2.atomik (+ soi_cot_to.png nếu --soi)

Nguồn: Assets/03 Art/Heroes/Forms/vua_may_<k>/vua_may_<k>.atomik (chỉ đọc). Chép kết quả đè lên đó để vào game (Unity tự nhập lại).
CHỈ CHẠY MỘT LẦN trên bản CHƯA vá (đã áp vào Forms ngày 2026-12-01): chạy lại trên bản đã vá thì to gấp đôi. Dựng lại rig bằng
vua_may_rig.py / vua_may_non.py (Forms về bản chưa vá) thì chạy lại script này rồi mới chép.
Đường dẫn tính từ chỗ đặt script nếu đặt trong ArtGen/Spine; đặt POKI_PROJ để chỉ project khác."""
import gzip
import json
import math
import os
import struct
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get("POKI_PROJ") or os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "ArtGen", "Spine", "mo_xe"))
import atomik_dang as A  # noqa: E402

K_S, K_P, K_T = 1.3, 1.4, 1.4
VE = (1.60, 1.85)                                    # bay về trượng: hệ số về 1
VAO = {"s_bay": (0.60, 0.95), "p0": (0.35, 0.60), "p1": (0.45, 0.72), "p2": (0.50, 0.82)}   # bay lên cột: hệ số vào dần
TIA = [f"tia{i}" for i in range(14)]
FPS = 30.0


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def he_so(ten, t):
    k = K_S if ten == "s_bay" else K_P
    a, b = VAO[ten]
    return 1 + (k - 1) * smooth(a, b, t) * (1 - smooth(VE[0], VE[1], t))


def lay_mau(keys, dur, fx, fy):
    """khoá tỉ lệ (12 số / khoá) → lấy mẫu 30 / giây + giờ khoá gốc, nhân fx(t), fy(t); khoá tuyến tính."""
    n = len(keys) // 12
    ts = sorted(set([round(i / FPS, 5) for i in range(int(math.floor(dur * FPS)) + 1)] + [round(dur, 5)] +
                    [round(keys[i * 12], 5) for i in range(n)]))
    out = []
    for t in ts:
        vx, vy = A.s2(keys, t)
        out += [t, vx * fx(t), vy * fy(t), 0.0] + [0.0] * 8
    return out


def va(J):
    B = A.bi(J)
    names = [b["name"] for b in J["bones"]]
    ci = A.clip(J, "cast")
    c = J["anims"][ci]
    dur = c["dur"]
    co = set()
    for tl in c["tls"]:
        if tl["type"] != 2:
            continue
        nm = names[tl["bone"]]
        if nm in VAO:
            tl["keys"] = lay_mau(tl["keys"], dur, lambda t, nm=nm: he_so(nm, t), lambda t, nm=nm: he_so(nm, t))
            co.add(nm)
        elif nm in TIA:
            tl["keys"] = lay_mau(tl["keys"], dur, lambda t: 1.0, lambda t: K_T)
            co.add(nm)
    # xương chưa có khoá tỉ lệ trong cast: thêm timeline tỉ lệ (gốc 1)
    for nm in list(VAO):
        if nm not in co:
            c["tls"].append({"bone": B[nm], "type": 2, "keys": lay_mau([0.0, 1.0, 1.0, 0.0] + [0.0] * 8, dur, lambda t, nm=nm: he_so(nm, t),
                                                                       lambda t, nm=nm: he_so(nm, t))})
            co.add(nm)
    thieu = [nm for nm in list(VAO) + TIA if nm not in co]
    return sorted(co), thieu


def doc_tho(path):
    """.atomik → (J, byte PNG atlas NGUYÊN BẢN, phiên bản): ghi lại giữ nguyên atlas (atomik_dang.save lượng tử lại ảnh)."""
    b = open(path, "rb").read()
    assert b[:4] == b"ATMK"
    ver = struct.unpack("<H", b[4:6])[0]
    d = gzip.decompress(b[6:])
    n = struct.unpack("<I", d[:4])[0]
    J = json.loads(d[4:4 + n].decode("utf-8"))
    m = struct.unpack("<I", d[4 + n:8 + n])[0]
    return J, d[8 + n:8 + n + m], ver


def ghi_tho(path, J, png, ver):
    js = json.dumps(J, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    body = struct.pack("<I", len(js)) + js + struct.pack("<I", len(png)) + png
    out = b"ATMK" + struct.pack("<H", ver) + gzip.compress(body, 9)
    open(path, "wb").write(out)
    return len(out)


def soi(cap, ra):
    """tờ so: trên bản gốc, dưới bản vá; clip cast ở vài giờ, khung cố định quanh cột (far ở dáng gốc)."""
    from PIL import Image, ImageDraw
    rows = []
    for k, (J0, img0, J1, img1) in cap.items():
        H = J0["game"]["height"]
        far = (J0["bones"][A.bi(J0)["far"]]["x"], J0["bones"][A.bi(J0)["far"]]["y"])
        box = (far[0] - 0.75 * H, -0.05 * H, far[0] + 0.75 * H, far[1] + 1.85 * H)
        sc = 330 / (box[3] - box[1])
        for lab, J, img in (("goc", J0, img0), ("va", J1, img1)):
            P = A.Pose(J)
            ci = A.clip(J, "cast")
            tiles = []
            for t in (0.5, 0.8, 1.0, 1.2, 1.4, 1.7, 1.85):
                P.at(ci, t)
                im = A.render(J, img, P, box, sc, bg=(150, 190, 225), ss=1).convert("RGB")
                ImageDraw.Draw(im).text((4, 4), f"d{k} {lab} t={t}", fill=(0, 0, 0))
                tiles.append(im)
            rows.append(tiles)
    w, h = rows[0][0].size
    out = Image.new("RGB", (w * len(rows[0]), h * len(rows)), (255, 255, 255))
    for j, row in enumerate(rows):
        for i, im in enumerate(row):
            out.paste(im, (i * w, j * h))
    p = os.path.join(ra, "soi_cot_to.png")
    out.save(p)
    print(p, out.size)


def main(a):
    if not a:
        raise SystemExit(__doc__)
    ra = a[0]
    os.makedirs(ra, exist_ok=True)
    cap = {}
    for k in (1, 2):
        src = os.path.join(PROJ, "Assets", "03 Art", "Heroes", "Forms", f"vua_may_{k}", f"vua_may_{k}.atomik")
        J0, img0, _ = A.load(src)
        J, png, ver = doc_tho(src)
        co, thieu = va(J)
        dst = os.path.join(ra, f"vua_may_{k}.atomik")
        size = ghi_tho(dst, J, png, ver)
        J1, img1, _ = A.load(dst)
        assert (img1 == img0).all()
        cap[k] = (J0, img0, J1, img1)
        print(f"vua_may_{k}: vá {len(co)} xương, thiếu {thieu}; {os.path.getsize(src)} → {size} byte → {dst}")
    if "--soi" in a:
        soi(cap, ra)


if __name__ == "__main__":
    main(sys.argv[1:])
