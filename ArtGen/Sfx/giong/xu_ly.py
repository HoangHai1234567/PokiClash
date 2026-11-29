# Xử lý tiếng thoại tướng sau khi tải (tai_ve.py): cắt lặng đầu cuối, rút khoảng lặng
# giữa câu, chuẩn âm lượng, mono; thêm biến thể giọng non (+cung) và vang mũ giáp.
# Cách chạy: py -3 -I xu_ly.py <thư mục lượt> ; đọc raw/*.mp3 + bien_the.json, ghi chuan/*.ogg
import os, sys, glob, json
import numpy as np, soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
SR = 44100
KHUNG = 0.02           # giây mỗi khung đo
LANG_TOI_DA = 0.25     # khoảng lặng giữa câu dài hơn thì rút về mức này
RMS_DICH = -18.0       # dBFS trên phần có tiếng


def doc(f):
    a, sr = sf.read(f, always_2d=True)
    m = a.mean(axis=1)
    if sr != SR:
        t = np.arange(int(len(m) * SR / sr)) * sr / SR
        m = np.interp(t, np.arange(len(m)), m)
    return m


def nang_luong(m):
    h = int(SR * KHUNG)
    n = len(m) // h
    e = np.sqrt(np.mean(m[: n * h].reshape(n, h) ** 2, axis=1))
    return 20 * np.log10(e + 1e-9), h


def cat_lang(m, rut_giua):
    db, h = nang_luong(m)
    co = db > db.max() - (35 if rut_giua else 50)  # tiếng thú giữ đuôi vang nhỏ
    if not co.any():
        return m
    i0 = max(0, np.argmax(co) - 2)
    i1 = min(len(co), len(co) - np.argmax(co[::-1]) + 4)
    if not rut_giua:
        return m[i0 * h: i1 * h]
    giu = int(LANG_TOI_DA / KHUNG)
    out, i = [], i0
    while i < i1:
        if co[i]:
            j = i
            while j < i1 and co[j]:
                j += 1
        else:
            j = i
            while j < i1 and not co[j]:
                j += 1
            if j - i > giu:  # khoảng lặng dài: giữ đầu và cuối, bỏ giữa (cắt trong lặng nên không lách tách)
                a, b = i + giu // 2, j - giu // 2
                out.append(m[i * h: a * h])
                i = b
                continue
        out.append(m[i * h: j * h])
        i = j
    return np.concatenate(out)


def len_cung(m, cung):
    r = 2 ** (cung / 12)
    t = np.arange(0, len(m) - 1, r)
    return np.interp(t, np.arange(len(m)), m)


def _stft(x, n=2048, h=512):
    w = np.hanning(n)
    x = np.concatenate([np.zeros(n), x, np.zeros(n)])
    f = [x[i:i + n] * w for i in range(0, len(x) - n, h)]
    return np.fft.rfft(np.array(f), axis=1)


def _istft(S, n=2048, h=512):
    w = np.hanning(n)
    fr = np.fft.irfft(S, n=n, axis=1) * w
    out = np.zeros(h * (len(fr) - 1) + n)
    ws = np.zeros_like(out)
    for i, f in enumerate(fr):
        out[i * h: i * h + n] += f
        ws[i * h: i * h + n] += w ** 2
    out /= np.maximum(ws, 1e-6)
    return out[n:-n] if len(out) > 2 * n else out


def gian_tg(x, he_so, n=2048, h=512):
    """Phase vocoder: đổi độ dài theo he_so (ra = vào × he_so), giữ cao độ."""
    S = _stft(x, n, h)
    buoc = np.arange(0, len(S) - 1, 1.0 / he_so)
    adv = 2 * np.pi * h * np.arange(S.shape[1]) / n
    pha = np.angle(S[0])
    ra = []
    for t in buoc:
        i = int(t); a = t - i
        mag = (1 - a) * np.abs(S[i]) + a * np.abs(S[i + 1])
        ra.append(mag * np.exp(1j * pha))
        d = np.angle(S[i + 1]) - np.angle(S[i]) - adv
        d -= 2 * np.pi * np.round(d / (2 * np.pi))
        pha = pha + adv + d
    return _istft(np.array(ra), n, h)


def doi_cung(m, cung):
    """Đổi cao độ theo cung, giữ nguyên độ dài."""
    r = 2 ** (cung / 12)
    x = gian_tg(m, r)
    t = np.arange(0, len(x) - 1, r)
    y = np.interp(t, np.arange(len(x)), x)
    if len(y) < len(m):
        y = np.concatenate([y, np.zeros(len(m) - len(y))])
    return y[:len(m)]


def giong_thep(m, cung, quang8):
    """Giọng giáp sắt kiểu lãnh chúa: hạ tông + lớp thấp một quãng tám + cộng hưởng kim loại."""
    x = doi_cung(m, cung)
    if quang8:
        x = x + quang8 * doi_cung(m, cung - 12)
    return mu_giap(x)


def mu_giap(m):
    # cộng hưởng kim loại (comb 6 ms) + một tiếng dội ngắn 85 ms
    y = m.copy()
    d = int(SR * 0.006)
    for n in range(d, len(y)):
        y[n] += 0.45 * y[n - d]
    e = int(SR * 0.085)
    z = np.concatenate([y, np.zeros(e * 3)])
    for k, g in ((1, 0.30), (2, 0.12), (3, 0.05)):
        z[k * e: k * e + len(y)] += g * y
    return 0.6 * z + 0.4 * np.concatenate([m, np.zeros(e * 3)])


def chuan(m):
    db, h = nang_luong(m)
    co = db > db.max() - 30
    hien = np.sqrt(np.mean(m[: len(co) * h].reshape(len(co), h)[co] ** 2)) if co.any() else 1e-3
    m = m * (10 ** (RMS_DICH / 20) / (hien + 1e-9))
    m = np.tanh(m * 1.2) / np.tanh(1.2)          # nén mềm
    p = np.max(np.abs(m))
    if p > 0.89:
        m *= 0.89 / p                              # đỉnh <= -1 dB
    f = int(SR * 0.008)
    m[:f] *= np.linspace(0, 1, f)
    m[-f * 4:] *= np.linspace(1, 0, f * 4)
    return m


def cat_doan(m, gop=0.6, ngan=0.25):
    """Tách bản nói nhiều lần (Seed Audio 10 giây, 3 lần) thành từng đoạn: khoảng lặng ngắn hơn `gop` giây thì gộp,
    đoạn ngắn hơn `ngan` giây thì bỏ; mỗi đoạn chừa 80 ms trước, 160 ms sau."""
    db, h = nang_luong(m)
    co = db > db.max() - 30
    doan, s = [], None
    for i, v in enumerate(co):
        if v and s is None:
            s = i
        if not v and s is not None:
            doan.append([s, i]); s = None
    if s is not None:
        doan.append([s, len(co)])
    gopd = []
    for a, b in doan:
        if gopd and (a - gopd[-1][1]) * KHUNG < gop:
            gopd[-1][1] = b
        else:
            gopd.append([a, b])
    ra = []
    for a, b in gopd:
        if (b - a) * KHUNG < ngan:
            continue
        ra.append(m[max(0, a - 4) * h: min(len(co), b + 8) * h])
    if len(ra) <= 1 and len(m) / SR > 4:  # các lần nói dính nhau (nghỉ ngắn, có tiếng nền): cắt ở chỗ trũng
        ra = cat_theo_trung(m)
    tach = []
    for x in ra:  # đoạn còn dài hơn 4 giây: thường là 2 lần nói dính nhau, tách đôi ở chỗ trũng
        tach.extend(cat_theo_trung(x, so_lan=2, cach=1.0) if len(x) / SR > 4 else [x])
    return tach


def cat_theo_trung(m, so_lan=3, cach=1.2):
    """Cắt bản nói `so_lan` lần ở so_lan-1 chỗ âm lượng trũng sâu nhất (cách nhau và cách hai đầu ít nhất `cach` giây),
    rồi gọt lặng đầu cuối từng đoạn."""
    db, h = nang_luong(m)
    k = 5  # làm mượt 100 ms
    mm = np.convolve(db, np.ones(k) / k, mode="same")
    ung = [i for i in range(1, len(mm) - 1) if mm[i] <= mm[i - 1] and mm[i] <= mm[i + 1]]
    ung.sort(key=lambda i: mm[i])
    xa = int(cach / KHUNG)
    chon = []
    for i in ung:
        if i < xa or i > len(mm) - xa or any(abs(i - j) < xa for j in chon):
            continue
        chon.append(i)
        if len(chon) == so_lan - 1:
            break
    moc = [0] + sorted(chon) + [len(mm)]
    return [cat_lang(m[moc[t] * h: moc[t + 1] * h], rut_giua=False) for t in range(len(moc) - 1)]


def khu_nhieu(m, manh=1.5, san=0.06, n=1024, h=256):
    """Khử tiếng nền đều (gió, xì, vang phòng) bằng lọc phổ: lấy phổ nền từ 15 % khung nhỏ nhất (khoảng lặng giữa các lần kêu),
    giảm các ô phổ không vượt nền quá `manh` lần, giữ tối thiểu `san` để không rỗng tiếng; làm mượt mặt nạ theo thời gian
    và tần số cho đỡ tiếng lóc bóc."""
    S = _stft(m, n, h)
    A = np.abs(S)
    nl = A.sum(axis=1)
    nen = np.median(A[nl <= np.percentile(nl, 15)], axis=0) + 1e-9
    mask = np.clip((A - manh * nen) / (A + 1e-9), 0, 1)
    k = np.ones(5) / 5
    mask = np.apply_along_axis(lambda c: np.convolve(c, k, mode="same"), 0, mask)
    mask = np.apply_along_axis(lambda r: np.convolve(r, np.ones(3) / 3, mode="same"), 1, mask)
    mask = np.maximum(mask, san)
    y = _istft(S * mask, n, h)
    if len(y) < len(m):
        y = np.concatenate([y, np.zeros(len(m) - len(y))])
    return y[:len(m)]


def bien_the(m, b):
    """Một biến thể theo bien_the.json; None nếu loại lạ."""
    if b["loai"] == "cung":
        return len_cung(m, b["cung"])
    if b["loai"] == "mu_giap":
        return mu_giap(m)
    if b["loai"] == "doi":  # đổi tông, giữ nhịp nói
        return doi_cung(m, b["cung"])
    if b["loai"] == "thep":
        return giong_thep(m, b.get("cung", -2), b.get("quang8", 0))
    return None


def main(goc):
    ra = os.path.join(goc, "chuan")
    os.makedirs(ra, exist_ok=True)
    bt = json.load(open(os.path.join(goc, "bien_the.json"), encoding="utf-8"))
    for f in sorted(glob.glob(os.path.join(goc, "raw", "*.mp3"))):
        ten = os.path.splitext(os.path.basename(f))[0]
        p = ten.split("_")  # <tướng có thể nhiều đoạn>_<kiểu>_<tình huống>_<số>
        tuong, kieu = "_".join(p[:-3]), p[-3]
        m = cat_lang(doc(f), rut_giua=(kieu not in ("A", "S")))  # S (Seed Audio, nói 3 lần): giữ khoảng lặng để cắt đoạn
        sf.write(os.path.join(ra, ten + ".ogg"), chuan(m), SR, format="OGG", subtype="VORBIS")
        for b in bt.get(tuong, {}).get(kieu, []):
            if b["loai"] == "doan":  # bản nói nhiều lần: mỗi lần một file __d1, __d2...
                for k, x in enumerate(cat_doan(m), 1):
                    sf.write(os.path.join(ra, f"{ten}__d{k}.ogg"), chuan(x), SR, format="OGG", subtype="VORBIS")
                continue
            x = bien_the(m, b)
            if x is not None:
                sf.write(os.path.join(ra, f"{ten}__{b['ma']}.ogg"), chuan(x), SR, format="OGG", subtype="VORBIS")
        print(ten, f"{len(m)/SR:.2f}s")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
