# -*- coding: utf-8 -*-
"""Xuất export/trom_ngoc.atomik gọn (chép từ ../../atom/xuat.py) (sau hoat_anh.py):

1. ảnh nền hang: phần không bao giờ lộ (luôn bị rồng + đống vàng che, đo bằng runtime qua mọi khung của intro + loop) cho trong suốt (nở 10 px);
2. `atom export atomik --atlas-cap CAP` (atlas thu đều theo CAP / chiều cao rig);
3. atlas RGBA -> PNG 8 bit bảng màu 256 màu + tRNS (bang_mau.py), ghi lại .atomik (gzip, mtime 0);
4. bản kiểm (atlas bảng màu đã bung về RGBA) nhập ngược vào thư mục tạm để dựng khung so trước / sau.

    py -3 -I xuat.py [CAP]          (mặc định CAP = 450: atlas 912 x 832, RGBA ~3 MB; chạy sau chuan_bi.py + hoat_anh.py)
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
OUT = os.path.join(HERE, "export", "trom_ngoc.atomik")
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


MASK = {"hang_trai": 10, "hang_phai": 10, "vang": 6, "rong": 18}  # mảnh -> lề nở (px): rồng biến dạng (thở, đuôi, đầu) nên nở rộng hơn


def mask_pieces():
    """phần ảnh không bao giờ lộ trong cửa sổ (bị che hoặc ngoài cửa sổ, đo bằng runtime qua mọi khung của intro + loop) cho trong suốt.
    Điểm màn đổi về điểm ảnh theo chỗ đặt ở dáng gốc (left / top trong manh.json); mảnh biến dạng thì nở lề rộng hơn độ dời lớn nhất"""
    import json
    info = json.load(open(os.path.join(HERE, "manh.json"), encoding="utf-8"))
    for name, grow in MASK.items():
        tmp = os.path.join(tempfile.gettempdir(), f"trom_ngoc_vis_{name}.png")
        r = subprocess.run(TSX + ["vis", name, tmp, "15"], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            print(r.stderr)
            raise SystemExit("vis lỗi")
        vis = np.asarray(Image.open(tmp).convert("L")) > 128
        vis = ndimage.binary_dilation(vis, iterations=grow)
        p = os.path.join(HERE, "images", name + ".png")
        a = np.asarray(Image.open(p).convert("RGBA")).copy()
        i = info[name]
        h, w = a.shape[:2]
        keep = np.zeros((h, w), bool)
        # ô cửa sổ phủ lên ảnh: ảnh (u, v) <-> cửa sổ (left + u, top + v)
        x0, y0 = i["left"], i["top"]
        u0, v0 = max(0, -x0), max(0, -y0)
        u1, v1 = min(w, vis.shape[1] - x0), min(h, vis.shape[0] - y0)
        keep[v0:v1, u0:u1] = vis[y0 + v0:y0 + v1, x0 + u0:x0 + u1]
        a[..., 3] = np.where(keep, a[..., 3], 0)
        Image.fromarray(a, "RGBA").save(p, optimize=True)
        print(f"{name}: giữ {keep.mean() * 100:.0f} % ảnh (phần còn lại không bao giờ lộ -> trong suốt)")


DA_CHE = os.path.join(HERE, "images", ".da_che")  # dấu: ảnh đã che phần khuất (che lần hai làm lưới rig lần sau co lại, atlasCap lệch)


def main():
    cap = sys.argv[1] if len(sys.argv) > 1 else "450"
    if os.path.exists(DA_CHE):
        raise SystemExit("ảnh đã che phần khuất ở lần xuất trước: chạy lại chuan_bi.py rồi hoat_anh.py trước khi xuất")
    mask_pieces()
    open(DA_CHE, "w").write("1")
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
