# Đưa thoại tướng đã chốt (chot.json) vào Unity, thư mục Assets/03 Art/Audio/Voice:
#   "file": một đoạn                          → voice_<mã>.ogg
#   "chon": nhiều đoạn (game phát ngẫu nhiên)  → voice_<mã>.ogg, voice_<mã>_b.ogg, voice_<mã>_c.ogg...
#   "noi":  nhiều đoạn ghép thành một câu      → voice_<mã>.ogg (nghỉ 0,12 giây giữa các đoạn)
#   "dang1": {"cung": n} bản riêng cho dạng đầu (đổi tông giữ nhịp, chỉ khi có một đoạn) → voice_<mã>_1.ogg
# Sau đó trong Unity chạy menu "PokiClash/Âm thanh/Nạp nhạc và tiếng" (AudioImportMenu.ImportVoices, HeroVoice).
# Cách chạy: py -3 -I xuat_giong.py            (ghi thật)
#            py -3 -I xuat_giong.py --kiem     (chỉ in việc sẽ làm, không ghi)
import os, sys, json, glob, string
import numpy as np
import soundfile as sf

GOC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, GOC)  # -I bỏ thư mục script khỏi sys.path
import xu_ly  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
DICH = os.path.normpath(os.path.join(GOC, "..", "..", "..", "Assets", "03 Art", "Audio", "Voice"))
CHU = string.ascii_lowercase[1:]  # b, c, d... cho các đoạn thêm
kiem = "--kiem" in sys.argv[1:]
la = [a for a in sys.argv[1:] if a != "--kiem"]
if la:
    sys.exit(f"Đối số lạ: {la}. Chỉ nhận --kiem.")


def ghi(ten, m):
    print(("sẽ ghi " if kiem else "ghi ") + ten)
    if not kiem:
        sf.write(os.path.join(DICH, ten), m, xu_ly.SR, format="OGG", subtype="VORBIS")


chot = json.load(open(os.path.join(GOC, "chot.json"), encoding="utf-8"))
if not kiem:
    os.makedirs(DICH, exist_ok=True)
ghi_ra = set()
for hid, c in chot.items():
    if hid.startswith("_"):
        continue
    nguon = c.get("noi") or c.get("chon") or [c["file"]]
    thieu = [p for p in nguon if not os.path.exists(os.path.join(GOC, p))]
    if thieu:
        print("THIẾU", hid, thieu)
        continue
    doc = [xu_ly.doc(os.path.join(GOC, p)) for p in nguon]
    if "noi" in c:
        lang = np.zeros(int(0.12 * xu_ly.SR))
        parts = []
        for i, m in enumerate(doc):
            parts += ([lang] if i else []) + [m]
        ds = [xu_ly.chuan(np.concatenate(parts))]
    else:
        ds = doc  # các file đã chuẩn âm lượng ở xu_ly, giữ nguyên
    for i, m in enumerate(ds):
        ten = f"voice_{hid}.ogg" if i == 0 else f"voice_{hid}_{CHU[i - 1]}.ogg"
        ghi(ten, m)
        ghi_ra.add(ten)
    if "dang1" in c and len(ds) == 1:
        ten = f"voice_{hid}_1.ogg"
        ghi(ten, xu_ly.chuan(xu_ly.doi_cung(ds[0], c["dang1"]["cung"])))
        ghi_ra.add(ten)

# file cũ không còn trong chot.json (vd. bớt số đoạn): chỉ báo, không xoá
for f in sorted(glob.glob(os.path.join(DICH, "voice_*.ogg"))):
    if os.path.basename(f) not in ghi_ra:
        print("CŨ (không còn trong chot.json, nên xoá tay):", os.path.basename(f))
