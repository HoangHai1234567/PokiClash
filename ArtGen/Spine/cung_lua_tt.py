# -*- coding: utf-8 -*-
"""Hỏa Cung (cung_lua / suất kim_su): ảnh mảnh rig cho LỚP HẠT của game vẽ lại mũi tên đang bay (2026-12-01, HatCung.cs).

Người dùng thử ở màn thử chiêu: mũi tên bay chậm, tĩnh, chếch chéo → mũi tên thôi bay trong rig, lớp hạt sinh lại ĐÚNG ảnh mũi tên của rig ở
chỗ nó trên dây lúc buông rồi lái bay. AolaImport nhập ảnh tên có "_tt_" thành sprite (tâm giữa ảnh).
  - <dạng>_tt_ten.png: mũi tên thường (manh/jian.png) xoay cho trục đuôi → mũi nằm NGANG, đuôi sát mép trái, mũi sát mép phải, trục ở giữa
    chiều cao (game đặt tâm ảnh ở giữa đuôi và mũi, rộng = quãng đuôi → mũi).
  - <dạng>_tt_ten_lua.png: mũi tên lửa (manh/ten_lua.png) thu nửa; chỗ tì dây ở 21,06 % bề ngang tính từ trái, mũi ở mép phải, trục ở 51,4 %
    chiều cao từ trên (hằng số CgLuaNock, CgLuaTruc trong HatCung.cs).
Ra ArtGen/Spine/inbox/cung_lua_1/vao_game/<dạng>/ (KHÔNG ghi vào Assets; chép tay sang Assets/03 Art/Heroes/Forms/<dạng>/).

    py -3 -I ArtGen/Spine/cung_lua_tt.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "inbox", "cung_lua_1")
RA = os.path.join(BASE, "vao_game")


def ten_thuong():
    im = Image.open(os.path.join(BASE, "manh", "jian.png")).convert("RGBA")
    a = np.asarray(im)[..., 3] > 100
    ys, xs = np.nonzero(a)
    duoi = np.array([xs.min(), ys[xs == xs.min()].mean()], float)      # như cung_lua_rig.dung: đuôi = cột trái nhất, mũi = cột phải nhất
    mui = np.array([xs.max(), ys[xs == xs.max()].mean()], float)
    goc = math.degrees(math.atan2(mui[1] - duoi[1], mui[0] - duoi[0]))  # ảnh y xuống: dương = mũi chúc xuống
    pad = 8
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    c = np.array([big.width / 2, big.height / 2])
    r = big.rotate(goc, resample=Image.BICUBIC, expand=True)           # PIL xoay ngược kim: mũi chúc xuống xoay lên cho nằm ngang
    c2 = np.array([r.width / 2, r.height / 2])
    th = math.radians(goc)

    def tf(p):
        v = p + pad - c
        return c2 + np.array([v[0] * math.cos(th) + v[1] * math.sin(th), -v[0] * math.sin(th) + v[1] * math.cos(th)])

    d2, m2 = tf(duoi), tf(mui)
    al = np.asarray(r)[..., 3] > 8
    ys2, _ = np.nonzero(al)
    y_truc = (d2[1] + m2[1]) / 2
    nua = max(y_truc - ys2.min(), ys2.max() - y_truc) + 2               # nửa chiều cao, cân quanh trục
    box = (int(round(d2[0])), int(math.floor(y_truc - nua)), int(round(m2[0])) + 1, int(math.ceil(y_truc + nua)))
    out = r.crop(box)
    return out, {"duoi_mui_px": round(float(m2[0] - d2[0]), 1), "co": out.size}


def ten_lua():
    im = Image.open(os.path.join(BASE, "manh", "ten_lua.png")).convert("RGBA")
    mt = json.load(open(os.path.join(BASE, "manh", "ten_lua.json")))
    out = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    return out, {"nock_u": round(mt["nock"][0] / im.width, 4), "truc_v": round(mt["nock"][1] / im.height, 4), "co": out.size}


def main():
    a, ia = ten_thuong()
    b, ib = ten_lua()
    for dang in ("kim_su_1", "kim_su_2"):
        d = os.path.join(RA, dang)
        os.makedirs(d, exist_ok=True)
        a.save(os.path.join(d, f"{dang}_tt_ten.png"), optimize=True)
        b.save(os.path.join(d, f"{dang}_tt_ten_lua.png"), optimize=True)
    print("mũi tên:", ia, "| mũi tên lửa:", ib, "->", RA)


if __name__ == "__main__":
    main()
