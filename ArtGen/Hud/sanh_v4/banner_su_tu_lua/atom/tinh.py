# -*- coding: utf-8 -*-
"""Ảnh tĩnh + soát cuối cho banner "Tiểu Quỷ múa rồng" (mua_rong):

    py -3 -I tinh.py anh [t]     -> export/mua_rong_tinh.png 1020 x 300 (khung loop lúc cảnh sạch, ghép lên trời đủ, không che viền)
    py -3 -I tinh.py soat        -> đếm viền hồng sen sót qua mọi 0,5 s của intro + loop; tờ phóng to chỗ nối export/xem_cho_noi.png
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig  # noqa: E402
import xem  # noqa: E402

T_TINH = 2.0  # loop: pháo hoa / khói đã tan, mắt mở, rồng nghỉ


def anh(t=T_TINH):
    tmp = os.path.join(tempfile.gettempdir(), "mua_rong_tinh_raw.png")
    r = subprocess.run(rig.TSX + ["framet", "loop", str(t), "2304", "678", tmp], cwd=HERE, capture_output=True, text=True,
                       encoding="utf-8", env=rig.ENV)
    if r.returncode:
        print(r.stderr)
        raise SystemExit("framet lỗi")
    fg = Image.open(tmp).convert("RGBA")
    sky = Image.open(os.path.join(HERE, "troi_day_du.png")).convert("RGBA").resize(fg.size, Image.LANCZOS)
    sky.alpha_composite(fg)
    out = sky.convert("RGB").resize((1020, 300), Image.LANCZOS)
    p = os.path.join(HERE, "export", "mua_rong_tinh.png")
    out.save(p, optimize=True)
    print(p, out.size, os.path.getsize(p) // 1024, "KB")


def soat():
    bad_total = 0
    for anim, dur in (("intro", 2.4), ("loop", 12.0)):
        ims = xem.frames(anim, 2, 1152, 339)
        for k, im in enumerate(ims):
            a = np.asarray(im).astype(int)
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            mag = (r > 170) & (b > 170) & (g < 100) & (r - g > 110) & (b - g > 110)
            n = int(mag.sum())
            bad_total += n
            if n > 3:
                ys, xs = np.nonzero(mag)
                print(f"{anim} t={k / 2:.1f}: {n} điểm hồng sen quanh ({xs.mean():.0f}, {339 - ys.mean():.0f})")
    print("tổng điểm hồng sen:", bad_total)
    # chỗ nối: cuối intro / đầu loop / cuối loop, phóng to vùng Tiểu Quỷ + quả cầu và đầu rồng
    rows = []
    for anim, t in (("intro", 2.4 - 1 / 30), ("loop", 0.0), ("loop", 12.0 - 1 / 30)):
        im = xem.frames(anim, 30, 1152, 339, t, t + 1 / 30)[0]
        rows.append((f"{anim} t={t:.3f}", im))
    W, H = 1152, 339
    s = Image.new("RGB", (W, (H + 18) * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(s)
    for k, (lab, im) in enumerate(rows):
        s.paste(im, (0, k * (H + 18) + 18))
        d.text((4, k * (H + 18) + 3), lab, fill=(255, 255, 255))
    p = os.path.join(HERE, "export", "xem_cho_noi.png")
    s.save(p)
    a0 = np.asarray(rows[0][1]).astype(int)
    a1 = np.asarray(rows[1][1]).astype(int)
    a2 = np.asarray(rows[2][1]).astype(int)
    print("lệch điểm ảnh cuối intro -> đầu loop:", round(float(np.abs(a0 - a1).mean()), 2), "/ 255 (khung trước mốc 1/30 s)")
    print("lệch điểm ảnh cuối loop -> đầu loop:", round(float(np.abs(a2 - a1).mean()), 2), "/ 255 (khung trước mốc 1/30 s)")
    print(p)


if __name__ == "__main__":
    if sys.argv[1] == "anh":
        anh(float(sys.argv[2]) if len(sys.argv) > 2 else T_TINH)
    else:
        soat()
