# -*- coding: utf-8 -*-
"""Soi banner "Cầu Gai cưỡi bọ" bằng runtime AtomSpine (cong_cu.mts): tờ khung + GIF xem trước.

    py -3 -I xem.py sheet <anim> <fps> [cols] [t0] [t1]    -> export/<anim>_to_khung.png (khung 1152x339 thu nhỏ, có nhãn giờ)
    py -3 -I xem.py gif [kiem]                              -> xem_cuoi_bo.gif (intro rồi 1 vòng loop, 680x200, 15 khung/giây;
                                                               kiem = dựng từ .atomik đã nén nhập ngược)
    py -3 -I xem.py so <t...>                               -> export/so_nen.png (trái dự án, phải .atomik đã nén; t âm = intro)
    py -3 -I xem.py zoom <anim> <t> <x0> <y0> <x1> <y1> <out.png> [mesh|bones]
    py -3 -I xem.py khung <anim> <fps> [cols] [t0] [t1]   -> export/<anim>_to_khung_game.png (trong khung game, từ .atomik nén)
    py -3 -I xem.py gifkhung                               -> xem_cuoi_bo_khung.gif (GIF trong khung game, từ .atomik nén)
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig  # noqa: E402

TSX = [rig.NODE, os.path.join(rig.ATOM_DIR, "node_modules", "tsx", "dist", "cli.mjs"), "cong_cu.mts"]


ENV = dict(os.environ, ATOMSPINE_DIR=rig.ATOM_DIR)
KIEM = os.path.join(HERE, ".atomspine", "kiem_xuat")  # bản nhập ngược của .atomik đã nén (xuat.py)


def frames(anim, fps, w, h, t0=None, t1=None, proj=HERE):
    d = tempfile.mkdtemp(prefix="cuoi_bo_")
    args = TSX + ["frames", anim, str(fps), str(w), str(h), d]
    if t0 is not None:
        args += [str(t0), str(t1)]
    r = subprocess.run(args, cwd=proj, capture_output=True, text=True, encoding="utf-8", env=ENV)
    if r.returncode:
        print(r.stderr)
        raise SystemExit("frames lỗi")
    fs = sorted(glob.glob(os.path.join(d, "f*.png")))
    ims = [Image.open(f).convert("RGB") for f in fs]
    shutil.rmtree(d, ignore_errors=True)
    return ims


def sheet(anim, fps, cols=4, t0=None, t1=None):
    ims = frames(anim, fps, 576, 170, t0, t1)
    base = t0 or 0.0
    rows = (len(ims) + cols - 1) // cols
    cw, ch = 576, 170
    s = Image.new("RGB", (cols * (cw + 4), rows * (ch + 4)), (20, 20, 20))
    d = ImageDraw.Draw(s)
    for k, im in enumerate(ims):
        x, y = (k % cols) * (cw + 4), (k // cols) * (ch + 4)
        s.paste(im, (x, y))
        d.rectangle([x, y, x + 58, y + 12], fill=(255, 255, 255))
        d.text((x + 2, y + 1), f"t={base + k / fps:.2f}", fill=(0, 0, 0))
    out = os.path.join(HERE, "export", f"{anim}_to_khung.png")
    s.save(out)
    print(out, len(ims), "khung")


GIF_FPS = 15  # loop 12,6 s: 30 khung/giây ra GIF ~35 MB (vân chì đổi mọi khung); 15 khung/giây ~17 MB


def gif(proj=HERE):
    a = frames("intro", GIF_FPS, 680, 200, proj=proj)
    b = frames("loop", GIF_FPS, 680, 200, proj=proj)
    allf = a + b
    # một bảng màu chung (lấy từ vài khung) -> chỗ tĩnh trùng điểm ảnh giữa các khung, GIF chỉ ghi phần đổi
    pick = allf[::max(1, len(allf) // 8)]
    strip = Image.new("RGB", (allf[0].width, allf[0].height * len(pick)))
    for k, im in enumerate(pick):
        strip.paste(im, (0, allf[0].height * k))
    pal = strip.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    ims = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in allf]
    out = os.path.join(HERE, "xem_cuoi_bo.gif")
    ims[0].save(out, save_all=True, append_images=ims[1:], duration=round(1000 / GIF_FPS), loop=0, optimize=True, disposal=1)
    print(out, len(a), "+", len(b), "khung")


def so(times):
    """so ở cỡ banner 680x200: trái = dự án (ảnh gốc RGBA), phải = .atomik đã nén nhập ngược; in sai số trung bình"""
    import numpy as np
    rows = []
    for anim, t in [("intro", x) if x < 0 else ("loop", x) for x in times]:
        t = abs(t)
        a = frames(anim, 30, 680, 200, t, t + 1 / 30)[0]
        b = frames(anim, 30, 680, 200, t, t + 1 / 30, proj=KIEM)[0]
        e = np.abs(np.asarray(a).astype(float) - np.asarray(b).astype(float)).mean()
        print(f"{anim} t={t:.2f}: lệch trung bình {e:.2f} / 255")
        rows.append((a, b))
    s = Image.new("RGB", (680 * 2 + 8, len(rows) * 204), (0, 0, 0))
    for k, (a, b) in enumerate(rows):
        s.paste(a, (0, k * 204))
        s.paste(b, (688, k * 204))
    out = os.path.join(HERE, "export", "so_nen.png")
    s.save(out)
    print(out)


def zoom(anim, t, x0, y0, x1, y1, out, flag=""):
    w = int((float(x1) - float(x0)) * 2)
    h = int((float(y1) - float(y0)) * 2)
    args = TSX + ["frame", anim, str(t), str(w), str(h), out, x0, y0, x1, y1] + ([flag] if flag else [])
    r = subprocess.run(args, cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        print(r.stderr)
    print(out)


PROJ_ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
KHUNG = os.path.join(PROJ_ROOT, "Assets", "03 Art", "Hud", "v4", "khung_xien.png")
MAT = os.path.join(PROJ_ROOT, "Assets", "03 Art", "Hud", "v4", "mat_xien.png")


def in_frame(ims):
    """đặt khung vào khung game (mặt nạ hình thang + viền mực của sảnh, chỉ đọc ảnh)"""
    w, h = ims[0].size
    mat = Image.open(MAT).convert("RGBA").resize((w, h)).getchannel("A")
    kh = Image.open(KHUNG).convert("RGBA").resize((w, h))
    out = []
    for im in ims:
        o = Image.new("RGBA", (w, h), (30, 30, 30, 255))
        o.paste(im, (0, 0), mat)
        o.alpha_composite(kh)
        out.append(o.convert("RGB"))
    return out


def sheet_khung(anim, fps, cols=4, t0=None, t1=None, proj=HERE):
    ims = in_frame(frames(anim, fps, 680, 200, t0, t1, proj=proj))
    base = t0 or 0.0
    rows = (len(ims) + cols - 1) // cols
    cw, ch = 680, 200
    s = Image.new("RGB", (cols * (cw + 4), rows * (ch + 4)), (20, 20, 20))
    d = ImageDraw.Draw(s)
    for k, im in enumerate(ims):
        x, y = (k % cols) * (cw + 4), (k // cols) * (ch + 4)
        s.paste(im, (x, y))
        d.rectangle([x + 40, y + 2, x + 98, y + 14], fill=(255, 255, 255))
        d.text((x + 42, y + 3), f"t={base + k / fps:.2f}", fill=(0, 0, 0))
    out = os.path.join(HERE, "export", f"{anim}_to_khung_game.png")
    s.save(out)
    print(out, len(ims), "khung")


def gif_khung(proj=HERE):
    a = in_frame(frames("intro", GIF_FPS, 680, 200, proj=proj))
    b = in_frame(frames("loop", GIF_FPS, 680, 200, proj=proj))
    allf = a + b
    pick = allf[::max(1, len(allf) // 8)]
    strip = Image.new("RGB", (allf[0].width, allf[0].height * len(pick)))
    for k, im in enumerate(pick):
        strip.paste(im, (0, allf[0].height * k))
    pal = strip.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    ims = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in allf]
    out = os.path.join(HERE, "xem_cuoi_bo_khung.gif")
    ims[0].save(out, save_all=True, append_images=ims[1:], duration=round(1000 / GIF_FPS), loop=0, optimize=True, disposal=1)
    print(out, len(a), "+", len(b), "khung")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sheet":
        anim, fps = sys.argv[2], float(sys.argv[3])
        cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        t0 = float(sys.argv[5]) if len(sys.argv) > 5 else None
        t1 = float(sys.argv[6]) if len(sys.argv) > 6 else None
        sheet(anim, fps, cols, t0, t1)
    elif cmd == "gif":
        gif(KIEM if len(sys.argv) > 2 and sys.argv[2] == "kiem" else HERE)
    elif cmd == "khung":  # khung <anim> <fps> [cols] [t0] [t1]: tờ khung đặt trong khung game, từ .atomik đã nén
        anim, fps = sys.argv[2], float(sys.argv[3])
        cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
        t0 = float(sys.argv[5]) if len(sys.argv) > 5 else None
        t1 = float(sys.argv[6]) if len(sys.argv) > 6 else None
        sheet_khung(anim, fps, cols, t0, t1, proj=KIEM)
    elif cmd == "gifkhung":
        gif_khung(KIEM)
    elif cmd == "so":
        so([float(x) for x in sys.argv[2:]])
    elif cmd == "zoom":
        zoom(*sys.argv[2:])
