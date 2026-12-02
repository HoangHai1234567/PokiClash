# -*- coding: utf-8 -*-
"""Xuất export/mua_rong.atomik gọn (sau hoat_anh.py):

1. ảnh trời: phần không bao giờ lộ (luôn bị sóng che, đo bằng runtime qua mọi khung của intro + loop) cho trong suốt (nở 10 px);
2. `atom export atomik --atlas-cap CAP` (atlas thu đều theo CAP / chiều cao rig);
3. atlas RGBA -> PNG 8 bit bảng màu 256 màu + tRNS (bang_mau.py), ghi lại .atomik (gzip, mtime 0);
4. bản kiểm (atlas bảng màu đã bung về RGBA) nhập ngược vào thư mục tạm để dựng khung so trước / sau.

    py -3 -I xuat.py [CAP]          (mặc định CAP = 352: atlas x0,81, 872x872, RAM RGBA 2,97 MB)
"""
import gzip
import io
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig  # noqa: E402
from bang_mau import png_bytes, quantize_rgba  # noqa: E402

TSX = [rig.NODE, os.path.join(rig.ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs"), "cong_cu.mts"]
OUT = os.path.join(HERE, "export", "mua_rong.atomik")
KIEM = os.path.join(HERE, ".atomspine", "kiem_xuat")


def read_atomik(path):
    b = open(path, "rb").read()
    assert b[:4] == b"ATMK", path
    ver = struct.unpack("<H", b[4:6])[0]
    body = gzip.decompress(b[6:])
    jl = struct.unpack("<I", body[:4])[0]
    js = body[4:4 + jl]
    pl = struct.unpack("<I", body[4 + jl:8 + jl])[0]
    png = body[8 + jl:8 + jl + pl]
    return ver, js, png


def write_atomik(path, ver, js, png):
    body = struct.pack("<I", len(js)) + js + struct.pack("<I", len(png)) + png
    bio = io.BytesIO()
    with gzip.GzipFile(fileobj=bio, mode="wb", compresslevel=9, mtime=0) as gz:
        gz.write(body)
    with open(path, "wb") as fp:
        fp.write(b"ATMK" + struct.pack("<H", ver) + bio.getvalue())


def mask_sky():
    tmp = os.path.join(tempfile.gettempdir(), "mua_rong_vis_troi.png")
    r = subprocess.run(TSX + ["vis", "troi", tmp, "15"], cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=rig.ENV)
    if r.returncode:
        print(r.stderr)
        raise SystemExit("vis lỗi")
    vis = np.asarray(Image.open(tmp).convert("L")) > 128
    vis = ndimage.binary_dilation(vis, iterations=10)
    p = os.path.join(HERE, "images", "troi.png")
    a = np.asarray(Image.open(p).convert("RGBA")).copy()
    import json
    e = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))["troi"]  # ảnh trời đã cắt theo khung: lấy đúng ô
    vis = vis[e["top"]:e["top"] + e["h"], e["left"]:e["left"] + e["w"]]
    assert a.shape[:2] == vis.shape, (a.shape, vis.shape)
    a[..., 3] = np.where(vis, a[..., 3], 0)
    Image.fromarray(a, "RGBA").save(p, optimize=True)
    print(f"trời: giữ {vis.mean() * 100:.0f} % (phần còn lại luôn bị sàn / viền khung che -> trong suốt)")


def main():
    cap = sys.argv[1] if len(sys.argv) > 1 else "352"  # khung dựng cao 435 -> atlas x0,81 (cửa sổ ~932 px ngang), atlas 872x872 = 2,97 MB RGBA
    mask_sky()
    print(rig.atom("export", "atomik", "-o", OUT, "--atlas-cap", cap).strip())
    ver, js, png = read_atomik(OUT)
    n0 = os.path.getsize(OUT)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    q = quantize_rgba(im)
    pq = png_bytes(q)
    write_atomik(OUT, ver, js, pq)
    n1 = os.path.getsize(OUT)
    print(f"atlas {im.size[0]}x{im.size[1]}: PNG RGBA {len(png) // 1024} KB -> bảng màu {len(pq) // 1024} KB; "
          f"JSON {len(js) // 1024} KB (gzip {len(gzip.compress(js, 9)) // 1024} KB); .atomik {n0 // 1024} KB -> {n1 // 1024} KB")
    # bản kiểm: nhập ngược file đã nén (bộ đọc PNG của AtomSpine đọc được bảng màu) để dựng khung y như game sẽ thấy
    shutil.rmtree(KIEM, ignore_errors=True)
    print(rig.atom("import", "atomik", OUT, KIEM).strip())
    shutil.copy(os.path.join(HERE, "cong_cu.mts"), os.path.join(KIEM, "cong_cu.mts"))


if __name__ == "__main__":
    main()
