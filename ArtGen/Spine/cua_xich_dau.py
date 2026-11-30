# -*- coding: utf-8 -*-
"""Thiết Cưa: SỬA ĐẦU cho cả hai dạng (người dùng 2026-11-30, ảnh màn chi tiết dạng 2: "đầu lỗi, tai bên kia cũng không hợp lý, dạng 1
cũng vậy, nên sửa cho cả 2 dạng, cần thì bỏ khối đá ở giữa của cả 2 dạng đi").

Lỗi thấy khi vẽ lại khung idle (scratchpad dau_to.py): tai xa (slot youerduo) là bản LẬT của (mai sau + sừng) lấp kín bao lồi → một mảng sẫm
hình cung to ôm sau cụm quặng, kẹp với cột quặng giữa thành khe kín (viền sticker tô trắng); tai xa bám xương tai bone9 nên lúc cúi đầu (idle
1,6–2,3 s) đung đưa văng xuống ngang mõm như cái móc. Dạng 2 thêm: nửa dưới sừng gần lòi ra mép trái đầu.

Sửa:
- quặng: bỏ cột giữa (cao nhất) ở cả hai dạng: gen lại tờ R5 "bỏ cột giữa, vẽ đủ các cột còn lại" (M_R5_2.png mỗi dạng) rồi cắt như cũ;
- tai xa: CHỈ là sừng gần lật ngang (không còn dải mai sau), tối 0,9, ghi đè manh/tai_xa.png + moi.json; rig gắn nó theo lưới MẶT (to_01,
  xương đầu) thay vì lưới tai bone9 (cua_xich_rig.py DOI) → đi cứng theo đầu, gốc luôn nấp sau đầu / quặng;
- dạng 2: sừng gần dời lên + sang phải cho gốc nằm trong vòm đầu (cua_xich_da2.DOI2).
Bản trước khi sửa: inbox/cua_xich_<1|2>/manh/_truoc_1130/ (quang.png, tai_xa.png, moi.json).

    py -3 -I ArtGen/Spine/cua_xich_dau.py quang <1|2>     cắt tờ quặng mới nhất (M_R5*) vào manh/ của dạng đó
    py -3 -I ArtGen/Spine/cua_xich_dau.py tai <1|2>       dựng tai xa = sừng gần lật ngang
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cua_xich as G  # noqa: E402
import cua_xich_manh as M  # noqa: E402

# trục lật của tai xa (px concept dạng 1): dạng 1 như cũ (883: tâm sừng gần → tâm tai xa của họ); dạng 2 cùng trục (rig chỉnh thêm CHINH_R)
TRUC = {"1": 883.0, "2": 883.0}
TOI = 0.9


def thu_muc(dang):
    base = os.path.join(HERE, "inbox", f"cua_xich_{dang}")
    return os.path.join(base, "manh"), os.path.join(base, "tai_ve")


def quang(dang):
    manh, tai = thu_muc(dang)
    M.MANH = manh
    G.TAI = tai
    M.R = {"R5": [("quang", "tofa", "")]}
    M.tai_xa = lambda *a, **k: None
    M.cat_r()


def tai(dang):
    manh, _ = thu_muc(dang)
    _, Ti, spx = M.phep_can()
    pj = os.path.join(manh, "moi.json")
    moi = json.load(open(pj))
    h = moi["sung"]["hop"]
    # 4 góc khung ảnh sừng trên concept (TL, TR, BR, BL); sừng dạng 2 đã dời / co / xoay trong moi.json (cua_xich_da2.DOI2: goc_px)
    P = np.array(moi["sung"].get("goc_px") or [[h[0], h[1]], [h[2], h[1]], [h[2], h[3]], [h[0], h[3]]], float)
    im = Image.open(os.path.join(manh, "sung.png")).convert("RGBA")
    A = np.asarray(im.transpose(Image.FLIP_LEFT_RIGHT)).astype(np.float32)
    lum = A[..., :3].mean(2, keepdims=True)
    A[..., :3] = np.where(lum > 45, A[..., :3] * TOI, A[..., :3])   # tối phần tô (mặt xa), giữ nét mực
    Image.fromarray(A.astype(np.uint8), "RGBA").save(os.path.join(manh, "tai_xa.png"))
    tx = TRUC[dang]
    lat = lambda q: np.array([2 * tx - q[0], q[1]])               # noqa: E731
    Q = np.array([lat(P[1]), lat(P[0]), lat(P[3]), lat(P[2])])     # ảnh lật ngang: góc trái trên mới = góc phải trên cũ lật qua trục
    moi["tai_xa"] = dict(slot="youerduo", hop=[round(Q[:, 0].min(), 2), round(Q[:, 1].min(), 2), round(Q[:, 0].max(), 2),
                                               round(Q[:, 1].max(), 2)], goc_px=Q.round(2).tolist(), the_gioi=Ti(Q).tolist(),
                         to="lật sừng gần (2026-11-30: bỏ dải mai sau)")
    json.dump(moi, open(pj, "w"), indent=1)
    print(f"  dạng {dang} tai_xa: lật sừng quanh x {tx:.0f} → hộp {moi['tai_xa']['hop']}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "quang":
        quang(a[1])
    elif len(a) >= 2 and a[0] == "tai":
        tai(a[1])
    else:
        print(__doc__)
