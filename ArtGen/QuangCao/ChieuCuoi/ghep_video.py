# Ghép khung PNG do tour Unity "Quay video chiêu cuối" (Assets/01 Script/Editor/UltVideoTour.cs) chụp thành MP4 cho video quảng cáo.
# Mỗi mục <thư mục>/khung/f_0000.png… (chụp cả màn, nền một màu BG) → hai bản H.264 1920 × 1080, 60 hình/giây, màu BT.709:
# - video/<thư mục>.mp4 (cận): khung cố định CAN_W × CAN_H quanh "lõi" (vùng có hình ở ≥ 20% số khung: hai tướng đứng), chừa trên nhiều
#   hơn dưới. Mọi clip cùng cỡ nên con bị đánh to bằng nhau khi dựng liền; cú nhảy vọt cao có thể ra khỏi mép trên rồi đáp xuống như trong game.
# - video/rong/<thư mục>.mp4 (rộng): ôm trọn mọi hình qua mọi khung (bỏ khung chớp màn phủ kín, bỏ đốm lẻ < 3 khung), thêm lề, nới 16:9.
# Kèm <bản>/<thư mục>_xem.jpg (tờ soi 8 khung trải đều) và <thư mục>/khung_cat.json (hai vùng cắt).
# py -3 -I ghep_video.py [mục ...]   (không truyền thì ghép mọi mục có khung)
# ffmpeg: biến môi trường FFMPEG, hoặc ffmpeg trong PATH, hoặc bản của Lenovo GamingAI trên máy ổ C.
import glob, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "video")
W, H, FPS = 1920, 1080, 60
BG = (0x2B, 0x30, 0x3A)  # UltVideoTour.Nen
MIN_W = 1440  # bản rộng hẹp nhất (điểm ảnh màn chụp): phóng lên 1920 tối đa 1,33 lần
CAN_W, CAN_H = 1760, 990  # bản cận (điểm ảnh màn chụp 3840 × 2160)
CAN_TREN = 0.65  # phần dư của bản cận (ngoài lõi) dồn 65% lên trên: hiệu ứng bay lên, tướng nhảy
STEP = 4  # đo trên ảnh thu nhỏ 1/4


def measure(path):
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGB")
    small = im.resize((im.width // STEP, im.height // STEP), Image.BOX)
    a = np.asarray(small).astype(np.int16)
    m = np.abs(a - np.array(BG, dtype=np.int16)).sum(2) > 30
    return m, im.size


def fit(cx, cy, bw, bh, sw, sh):
    if bw > sw or bh > sh:
        bw, bh = min(sw, sh * 16 / 9), min(sh, sw * 9 / 16)
    w, h = int(bw) // 2 * 2, int(bh) // 2 * 2
    x = int(min(max(0, cx - w / 2), sw - w))
    y = int(min(max(0, cy - h / 2), sh - h))
    return {"x": x, "y": y, "w": w, "h": h}


def crop_boxes(frames):
    import numpy as np
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(measure, frames))
    sw, sh = res[0][1]
    ms = [m for m, _ in res if m.mean() <= 0.30]  # bỏ khung chớp màn phủ kín
    occ = np.sum(ms, axis=0)
    used = len(ms)
    # rộng: mọi hình có ở ít nhất 3 khung (bỏ đốm lẻ)
    ys, xs = np.where(occ >= 3)
    x0, x1, y0, y1 = xs.min() * STEP, (xs.max() + 1) * STEP, ys.min() * STEP, (ys.max() + 1) * STEP
    edge = [n for n, v in (("trái", x0 <= STEP), ("phải", x1 >= sw - STEP), ("trên", y0 <= STEP), ("dưới", y1 >= sh - STEP)) if v]
    bw = max((x1 - x0) * 1.12, (y1 - y0) * 1.16 * 16 / 9, MIN_W)
    rong = fit((x0 + x1) / 2, (y0 + y1) / 2, bw, bw * 9 / 16, sw, sh)
    rong.update({"hinh": [int(x0), int(y0), int(x1), int(y1)], "cham_mep": edge})
    # cận: lõi = có hình ở ≥ 20% số khung (hai tướng đứng)
    ys, xs = np.where(occ >= 0.2 * used)
    c0, c1, r0, r1 = xs.min() * STEP, (xs.max() + 1) * STEP, ys.min() * STEP, (ys.max() + 1) * STEP
    du = max(0, CAN_H - (r1 - r0))
    top = r0 - du * CAN_TREN
    can = fit((c0 + c1) / 2, top + CAN_H / 2, CAN_W, CAN_H, sw, sh)
    can["loi"] = [int(c0), int(r0), int(c1), int(r1)]
    return {"can": can, "rong": rong, "khung_do": used, "man": [sw, sh]}


def find_ffmpeg():
    cands = [os.environ.get("FFMPEG"), shutil.which("ffmpeg")]
    cands += sorted(glob.glob(r"C:\Program Files\Lenovo\GamingAI\*\services\editor\ffmpeg.exe"), reverse=True)
    for c in cands:
        if c and os.path.isfile(c):
            return c
    sys.exit("Không tìm thấy ffmpeg (đặt biến FFMPEG trỏ tới ffmpeg.exe)")


# bộ mã hoá thử lần lượt: NVENC (card NVIDIA), Quick Sync, Media Foundation
ENCODERS = [
    ["-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-maxrate", "60M", "-bufsize", "120M", "-profile:v", "high"],
    ["-c:v", "h264_qsv", "-preset", "veryslow", "-global_quality", "16", "-profile:v", "high"],
    ["-c:v", "h264_mf", "-b:v", "35M"],
]


def encode(ff, src_dir, dst, box):
    vf = f"crop={box['w']}:{box['h']}:{box['x']}:{box['y']},scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p"
    base = [ff, "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(src_dir, "f_%04d.png"), "-vf", vf]
    tail = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS), "-movflags", "+faststart", dst]
    for enc in ENCODERS:
        p = subprocess.run(base + enc + tail, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode == 0 and os.path.isfile(dst) and os.path.getsize(dst) > 0:
            return enc[1]
    raise RuntimeError(p.stderr[-800:])


def sheet(frames, dst, box):
    from PIL import Image
    n = 8
    pick = [frames[round(i * (len(frames) - 1) / (n - 1))] for i in range(n)]
    c = (box["x"], box["y"], box["x"] + box["w"], box["y"] + box["h"])
    ims = [Image.open(f).convert("RGB").crop(c) for f in pick]
    tw = 640
    th = round(tw * ims[0].height / ims[0].width)
    out = Image.new("RGB", (tw * 4, th * 2))
    for k, im in enumerate(ims):
        out.paste(im.resize((tw, th), Image.LANCZOS), ((k % 4) * tw, (k // 4) * th))
    out.save(dst, quality=88)


def main():
    # Unity gọi script không có console UTF-8: in "→" / chữ Việt ra cp1252 là văng giữa chừng
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ff = find_ffmpeg()
    os.makedirs(OUT, exist_ok=True)
    want = sys.argv[1:]
    for d in sorted(os.listdir(HERE)):
        src = os.path.join(HERE, d, "khung")
        if not os.path.isdir(src) or (want and d not in want):
            continue
        frames = sorted(glob.glob(os.path.join(src, "f_*.png")))
        if not frames:
            continue
        boxes = crop_boxes(frames)
        with open(os.path.join(HERE, d, "khung_cat.json"), "w", encoding="utf-8") as f:
            json.dump(boxes, f, ensure_ascii=False)
        for kind, out in (("can", OUT), ("rong", os.path.join(OUT, "rong"))):
            os.makedirs(out, exist_ok=True)
            box = boxes[kind]
            dst = os.path.join(out, d + ".mp4")
            enc = encode(ff, src, dst, box)
            sheet(frames, os.path.join(out, d + "_xem.jpg"), box)
            warn = f" CHẠM MÉP {','.join(box['cham_mep'])}" if box.get("cham_mep") else ""
            print(f"{d} [{kind}]: {len(frames)} khung ({len(frames) / FPS:.2f} s), cắt {box['w']}x{box['h']}+{box['x']}+{box['y']}{warn} → {dst} [{enc}, {os.path.getsize(dst) / 1e6:.1f} MB]")

if __name__ == "__main__":
    main()
