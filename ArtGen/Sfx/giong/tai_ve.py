# Tải tiếng thoại tướng từ Magnific theo ids.tsv và đo từng file.
# Cách chạy: py -3 -I tai_ve.py <thư mục lượt, vd thu_1129>
# ids.tsv mỗi dòng: tướng <TAB> kiểu (A/B/C) <TAB> tình huống <TAB> id <TAB> url
import os, sys, urllib.request, json
import numpy as np, soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
goc = os.path.abspath(sys.argv[1])
raw = os.path.join(goc, "raw")
os.makedirs(raw, exist_ok=True)

dem = {}
ds = []
for dong in open(os.path.join(goc, "ids.tsv"), encoding="utf-8"):
    p = dong.rstrip("\n").split("\t")
    if len(p) < 5:
        continue
    tuong, kieu, tinh, cid, url = p
    khoa = (tuong, kieu, tinh)
    dem[khoa] = dem.get(khoa, 0) + 1
    ten = f"{tuong}_{kieu}_{tinh}_{dem[khoa]}.mp3"
    dich = os.path.join(raw, ten)
    if not os.path.exists(dich):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r, open(dich, "wb") as f:
            f.write(r.read())
    a, sr = sf.read(dich, always_2d=True)
    m = a.mean(axis=1)
    dai = len(m) / sr
    nguong = 10 ** (-40 / 20)
    i = np.flatnonzero(np.abs(m) > nguong)
    tre = (i[0] / sr) if len(i) else dai
    rms = 20 * np.log10(np.sqrt(np.mean(m ** 2)) + 1e-9)
    dinh = 20 * np.log10(np.max(np.abs(m)) + 1e-9)
    ds.append(dict(file=ten, tuong=tuong, kieu=kieu, tinh=tinh, id=cid,
                   dai=round(dai, 2), tre=round(tre, 2), rms=round(rms, 1), dinh=round(dinh, 1)))
    print(f"{ten:28s} dài {dai:4.2f}s  trễ {tre:4.2f}s  RMS {rms:6.1f}  đỉnh {dinh:5.1f}")

json.dump(ds, open(os.path.join(goc, "do.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
