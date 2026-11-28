# Ghép khung do tour Unity "Quay trang xem tướng" (Assets/01 Script/Editor/HeroShowcaseTour.cs) chụp thành video cho trang xem tướng.
# Mỗi dạng khung/<tướng>_<dạng>/ (f_0000.jpg… cả màn 1920 × 1080 nền một màu, meta.json: các đoạn, tiếng theo khung) →
# - web/v/<tướng>_<dạng>.mp4: H.264 960 × 540, 30 hình/giây, khung cắt quanh hai tướng (mặc định theo chỗ sân, nới ra khi có hình
#   vượt ra ngoài: cú nhảy cao, hiệu ứng bay xa); tiếng trộn đúng khung từ file gốc (tieng.json), mỗi tiếng cắt ở cuối đoạn của nó để bấm
#   nút đoạn sau không nghe sót đuôi đoạn trước; khung khoá ở đầu mỗi đoạn để tua nhanh.
# - web/p/<tướng>_<dạng>.jpg: ảnh đại diện vuông quanh tướng (giữa đoạn đứng).
# - web/data.json: danh sách tướng, dạng, đoạn (giây) cho trang.
# py -3 -I ghep_xem_tuong.py [<tướng>|<tướng>_<dạng> ...]   (không truyền thì ghép mọi dạng có khung; --data chỉ viết lại data.json)
import glob, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
KHUNG = os.path.join(HERE, "khung")
WEB = os.path.join(HERE, "web")
W, H = 960, 540
BG = (0x2B, 0x30, 0x3A)  # UltVideoTour.Nen
STEP = 4
CQ = os.environ.get("XEM_CQ", "36")
SEG_ORDER = ["ra_san", "dung", "danh", "chieu", "tuyet", "trung"]


def find_ffmpeg():
    cands = [os.environ.get("FFMPEG"), shutil.which("ffmpeg")]
    cands += sorted(glob.glob(r"C:\Program Files\Lenovo\GamingAI\*\services\editor\ffmpeg.exe"), reverse=True)
    for c in cands:
        if c and os.path.isfile(c):
            return c
    sys.exit("Không tìm thấy ffmpeg (đặt biến FFMPEG trỏ tới ffmpeg.exe)")


def mask_of(path, scale=STEP):
    import numpy as np
    from PIL import Image
    im = Image.open(path)
    im.draft("RGB", (im.width // scale, im.height // scale))
    im = im.convert("RGB")
    sw, sh = im.size
    a = np.asarray(im).astype(np.int16)
    m = np.abs(a - np.array(BG, dtype=np.int16)).sum(2) > 36
    return m, sw, sh


def crop_box(d, meta):
    """khung cắt 16:9 (toạ độ màn): mặc định theo chỗ sân, nới ra để chứa mọi hình có ở ≥ 2 khung"""
    import numpy as np
    frames = sorted(glob.glob(os.path.join(d, "f_*.jpg")))
    sw, sh = meta["screen"]
    x0, y0, x1, y1 = meta["stage"]
    stw, sth = x1 - x0, y1 - y0
    # mặc định = khung "cận" của video chiêu cuối đã duyệt (ArtGen/QuangCao/ChieuCuoi, cùng chỗ sân sau khi dời): tỉ lệ theo chữ nhật sân
    box = [x0 - 0.095 * stw, y0 + 0.096 * sth, x0 + 1.354 * stw, y0 + 1.044 * sth]
    dw = box[2] - box[0]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(mask_of, frames[::2]))
    ms = [m for m, _, _ in res if m.mean() <= 0.30]  # bỏ khung chớp màn phủ kín
    if ms:
        occ = np.sum(ms, axis=0)
        k = sw / res[0][1]
        ys, xs = np.where(occ >= 3)  # hình có ở ≥ 6 khung (đo cách một khung): bỏ đốm lẻ, hạt văng xa một thoáng
        if len(xs):
            pad = 14
            bb = [xs.min() * k - pad, ys.min() * k - pad, (xs.max() + 1) * k + pad, (ys.max() + 1) * k + pad]
            box = [min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3])]
    bw, bh = box[2] - box[0], box[3] - box[1]
    if bw / bh < 16 / 9:
        bw = bh * 16 / 9
    else:
        bh = bw * 9 / 16
    cap = 1.5 * dw  # nới tối đa 1,5 lần: cú nhảy quá cao thì cắt đỉnh, tướng không bé tí
    if bw > cap:
        bw, bh = cap, cap * 9 / 16
    if bw > sw or bh > sh:
        bw, bh = min(sw, sh * 16 / 9), min(sh, sw * 9 / 16)
    w, h = int(bw) // 2 * 2, int(bh) // 2 * 2
    ccx = (box[0] + box[2]) / 2
    x = int(min(max(0, ccx - w / 2), sw - w))
    y = int(min(max(0, box[3] - h), sh - h))  # neo đáy (chân tướng), nới lên trên
    return {"x": x, "y": y, "w": w, "h": h}


def idle_mask(d, meta):
    """mặt nạ (cỡ 1/2) hình có trong 5 khung giữa đoạn đứng"""
    import numpy as np
    seg = next((s for s in meta["segs"] if s["k"] == "dung"), meta["segs"][0])
    picks = [seg["a"] + (seg["b"] - seg["a"]) * i // 6 for i in range(1, 6)]
    files = [os.path.join(d, f"f_{i:04d}.jpg") for i in picks if os.path.exists(os.path.join(d, f"f_{i:04d}.jpg"))]
    ms = [m for m in (mask_of(f, 2)[0] for f in files) if m.mean() <= 0.30]  # bỏ khung bị phủ kín (chớp màn)
    if not ms:
        return files, None
    return files, np.any(ms, axis=0)


def left_blob(m, k=2):
    """khung (toạ độ màn) của khối hình bên trái nhất: từ cột có hình đầu tiên tới khoảng trống ≥ 4 cột"""
    import numpy as np
    cols = m.any(0)
    xs = np.where(cols)[0]
    if not len(xs):
        return None
    a = b = xs[0]
    gap = 0
    for c in range(a, len(cols)):
        if cols[c]:
            b, gap = c, 0
        else:
            gap += 1
            if gap >= 4:
                break
    ys = np.where(m[:, a:b + 1].any(1))[0]
    return [a * k, ys[0] * k, (b + 1) * k, (ys[-1] + 1) * k]


def foe_box(names):
    """con bị đánh (lính ải 3) đứng bên trái, cùng chỗ ở mọi dạng: trung vị khối trái nhất của đoạn đứng qua các dạng"""
    import numpy as np
    boxes = []
    for n in names:
        d = os.path.join(KHUNG, n)
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        _, m = idle_mask(d, meta)
        if m is not None:
            b = left_blob(m)
            if b:
                boxes.append(b)
    if not boxes:
        return None
    med = [int(v) for v in np.median(np.array(boxes), axis=0)]
    # chỉ nhận khối khớp trung vị (tướng to đứng dính con kia thì khối trái phình ra)
    ok = [b for b in boxes if all(abs(b[i] - med[i]) <= 12 for i in range(4))]
    if ok:
        med = [min(b[0] for b in ok), min(b[1] for b in ok), max(b[2] for b in ok), max(b[3] for b in ok)]
    return med


def poster(d, meta, out, foe):
    """ảnh vuông quanh tướng bên ta (đoạn đứng, bỏ vùng con bị đánh)"""
    import numpy as np
    from PIL import Image
    files, m = idle_mask(d, meta)
    if m is None:
        return
    k = 2
    if foe:  # bỏ vùng con bị đánh (đứng yên một chỗ ở mọi dạng), còn lại là tướng
        fx0, fy0, fx1, fy1 = (int(v / k) for v in foe)
        m = m.copy()
        m[max(0, fy0 - 10):fy1 + 10, max(0, fx0 - 10):fx1 + 10] = False
    ys, xs = np.where(m)
    if not len(xs):
        return
    hx0, hx1, hy0, hy1 = xs.min() * k, (xs.max() + 1) * k, ys.min() * k, (ys.max() + 1) * k
    side = int(max(hx1 - hx0, hy1 - hy0) * 1.12)
    cx, cy = (hx0 + hx1) / 2, (hy0 + hy1) / 2
    im = Image.open(files[len(files) // 2]).convert("RGB")
    if foe:  # khung vuông quanh tướng to có thể lấn sang con bị đánh: tô màu nền chỗ đó
        from PIL import ImageDraw
        ImageDraw.Draw(im).rectangle([foe[0] - 20, foe[1] - 20, foe[2] + 20, foe[3] + 20], fill=BG)
    sq = Image.new("RGB", (side, side), BG)
    sq.paste(im.crop((int(cx - side / 2), int(cy - side / 2), int(cx - side / 2) + side, int(cy - side / 2) + side)), (0, 0))
    sq.resize((320, 320), Image.LANCZOS).save(out, quality=86)


def build_one(name, ff, sounds, log):
    d = os.path.join(KHUNG, name)
    meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    fps, total_f = meta["fps"], meta["frames"]
    if total_f <= 0:
        return None
    crop = crop_box(d, meta)
    os.makedirs(os.path.join(WEB, "v"), exist_ok=True)
    segs = meta["segs"]
    total = total_f / fps

    def seg_end(f):
        for s in segs:
            if s["a"] <= f < s["b"]:
                return s["b"] / fps
        return total

    args = [ff, "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", os.path.join(d, "f_%04d.jpg")]
    filt = [f"[0:v]crop={crop['w']}:{crop['h']}:{crop['x']}:{crop['y']},scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p[vout]"]
    labels = []
    missing = set()
    n_in = 1
    for f, snd, vol in meta["sfx"]:
        path = sounds.get(snd)
        if not path or not os.path.isfile(path):
            missing.add(snd)
            continue
        t = f / fps
        dur = max(0.05, seg_end(f) - t)
        ms = int(round(t * 1000))
        args += ["-i", path]
        lab = f"a{n_in}"
        filt.append(f"[{n_in}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=end={dur:.3f},"
                    f"afade=t=out:st={max(0, dur - 0.04):.3f}:d=0.04,volume={vol:.3f},adelay={ms}|{ms}[{lab}]")
        labels.append(f"[{lab}]")
        n_in += 1
    if labels:
        filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest:dropout_transition=0,"
                    f"apad=whole_dur={total:.3f},atrim=end={total:.3f},alimiter=limit=0.95:level=false[aout]")
    else:
        args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        filt.append(f"[{n_in}:a]atrim=end={total:.3f}[aout]")
    keys = ",".join(f"{s['a'] / fps:.3f}" for s in segs)
    out = os.path.join(WEB, "v", name + ".mp4")
    args += ["-filter_complex", ";".join(filt), "-map", "[vout]", "-map", "[aout]",
             "-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-cq", CQ, "-b:v", "0", "-maxrate", "4M", "-bufsize", "8M",
             "-profile:v", "high", "-bf", "3", "-g", str(fps), "-forced-idr", "1", "-force_key_frames", keys,
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-c:a", "aac", "-b:a", "80k", "-ac", "2", "-movflags", "+faststart", "-r", str(fps), "-t", f"{total:.3f}", out]
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        log.append(f"{name}: LỖI ffmpeg {p.stderr[-800:]}")
        return None
    kb = os.path.getsize(out) / 1024
    msg = f"{name}: {total:.1f} s, cắt {crop['w']}x{crop['h']}+{crop['x']}+{crop['y']}, {len(labels)} tiếng, {kb:.0f} KB"
    if missing:
        msg += f", thiếu file tiếng: {', '.join(sorted(missing))}"
    log.append(msg)
    print(msg, flush=True)
    return crop


def write_data():
    heroes = {}
    for mf in sorted(glob.glob(os.path.join(KHUNG, "*", "meta.json"))):
        name = os.path.basename(os.path.dirname(mf))
        if not os.path.exists(os.path.join(WEB, "v", name + ".mp4")):
            continue
        m = json.load(open(mf, encoding="utf-8"))
        fps = m["fps"]
        h = heroes.setdefault(m["id"], {"id": m["id"], "name": m["name"], "title": m["title"], "line": m["line"], "elem": m["elem"],
                                       "rarity": m["rarity"], "forms": []})
        segs = {s["k"]: [round(s["a"] / fps, 3), round(s["b"] / fps, 3)] for s in m["segs"]}
        snd = {}
        for f, s, v in m["sfx"]:
            k = next((x["k"] for x in m["segs"] if x["a"] <= f < x["b"]), "")
            snd.setdefault(k, []).append(s)
        h["forms"].append({"i": m["form"], "name": m["formName"], "star": m["star"], "v": f"v/{name}.mp4", "p": f"p/{name}.jpg",
                           "segs": segs, "sfx": snd, "beam": m.get("beam", False)})
    order_e = {"Kim": 0, "Moc": 1, "Thuy": 2, "Hoa": 3, "Tho": 4}
    order_r = {"Common": 0, "Uncommon": 1, "Rare": 2, "Epic": 3, "Legend": 4}
    hs = sorted(heroes.values(), key=lambda h: (order_e.get(h["elem"], 9), order_r.get(h["rarity"], 9), h["name"]))
    for h in hs:
        h["forms"].sort(key=lambda f: f["i"])
    json.dump({"heroes": hs}, open(os.path.join(WEB, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # bản JS cho trang mở thẳng bằng file trên máy (file:// không fetch được data.json)
    with open(os.path.join(WEB, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.XEM_DATA = " + json.dumps({"heroes": hs}, ensure_ascii=False) + ";\n")
    print(f"data.json: {len(hs)} tướng, {sum(len(h['forms']) for h in hs)} dạng")


def posters(names):
    every = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(KHUNG, "*", "meta.json")))
    foe = foe_box(every)
    print("con bị đánh (vùng bỏ khi làm ảnh đại diện):", foe)
    os.makedirs(os.path.join(WEB, "p"), exist_ok=True)

    def one(n):
        d = os.path.join(KHUNG, n)
        meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        poster(d, meta, os.path.join(WEB, "p", n + ".jpg"), foe)

    with ThreadPoolExecutor(8) as ex:
        list(ex.map(one, names))


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--data" in sys.argv:
        write_data()
        return
    names = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(KHUNG, "*", "meta.json")))
    if argv:
        names = [n for n in names if n in argv or n.rsplit("_", 1)[0] in argv]
    if "--anh" in sys.argv:  # chỉ làm lại ảnh đại diện
        posters(names)
        write_data()
        return
    ff = find_ffmpeg()
    sounds = json.load(open(os.path.join(HERE, "tieng.json"), encoding="utf-8"))
    log = []
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda n: build_one(n, ff, sounds, log), names))
    open(os.path.join(HERE, "nhat_ky_ghep.txt"), "w", encoding="utf-8").write("\n".join(sorted(log)) + "\n")
    posters(names)
    write_data()


if __name__ == "__main__":
    main()
