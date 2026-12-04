# Nén atlas trong .atomik của lão Quạ: PNG màu thật (vân sáp nén kém, 4,5 MB) -> PNG bảng 256 màu có alpha (định dạng .atomik nhận PNG
# mọi kiểu màu: ATMK + uint16 + gzip(uint32 jsonLen, JSON, uint32 pngLen, PNG)). Ghi đè file vào chỗ ra (mặc định atom/export/lao_qua_nen.atomik)
# và ảnh so atlas trước / sau ở soi/atlas_so.png.
# Chạy: py -3 -I nen_atlas.py [vào.atomik] [ra.atomik]
import gzip
import io
import os
import struct
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "atom", "export", "lao_qua.atomik")
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "atom", "export", "lao_qua_nen.atomik")

raw = open(src, "rb").read()
assert raw[:4] == b"ATMK", "không phải .atomik"
ver = raw[4:6]
body = gzip.decompress(raw[6:])
jl = struct.unpack_from("<I", body, 0)[0]
js = body[4:4 + jl]
pl = struct.unpack_from("<I", body, 4 + jl)[0]
png = body[8 + jl:8 + jl + pl]
im = Image.open(io.BytesIO(png)).convert("RGBA")
q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
buf = io.BytesIO()
q.save(buf, "PNG", optimize=True)
png2 = buf.getvalue()
back = np.asarray(q.convert("RGBA")).astype(int)
orig = np.asarray(im).astype(int)
vis = orig[..., 3] > 128
err = np.abs(back[..., :3] - orig[..., :3])[vis].mean()
aerr = np.abs(back[..., 3] - orig[..., 3]).mean()
body2 = struct.pack("<I", jl) + js + struct.pack("<I", len(png2)) + png2
out = b"ATMK" + ver + gzip.compress(body2, 9, mtime=0)
open(dst, "wb").write(out)
print(f"atlas {im.size}: PNG {len(png) / 1024:.0f} KB -> {len(png2) / 1024:.0f} KB; sai màu trung bình {err:.1f}/255, alpha {aerr:.2f}")
print(f"{os.path.basename(src)} {len(raw) / 1024:.0f} KB -> {os.path.basename(dst)} {len(out) / 1024:.0f} KB")
# ảnh so: một góc atlas trước / sau phóng x2
w, h = im.size
box = (0, 0, min(w, 400), min(h, 300))
a = im.crop(box).resize((box[2] * 2, box[3] * 2), Image.NEAREST)
b = q.convert("RGBA").crop(box).resize((box[2] * 2, box[3] * 2), Image.NEAREST)
so = Image.new("RGBA", (a.width * 2 + 10, a.height), (255, 0, 255, 255))
so.alpha_composite(a, (0, 0))
so.alpha_composite(b, (a.width + 10, 0))
so.convert("RGB").save(os.path.join(HERE, "soi", "atlas_so.png"))
