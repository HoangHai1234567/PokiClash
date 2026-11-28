# Cắt nền cầu tàu 3 lớp (người dùng 2026-11-28: "gen lại back 3 phần, làm shader nước cho đẹp, ... làm mặt trời lên xuống theo giờ").
# Nguồn tai_ve/hai_trinh/lop/ (Magnific GPT 2.6 2k, cùng khung 2048 x 3072 như nền cũ):
#   troi_sang|chieu|dem.png  trời trống (không mặt trời, mây, chim); biển che phần dưới chân trời nên chỉ giữ dải trên. Dải trời lấy từ
#                            một khoảng cao hơn của tranh rồi nén dọc vào [0, SKY_V1] để dải sáng / cam của tranh nằm sát chân trời;
#   bien_ngay|dem.png        biển + đảo xa + hải đăng, trên chân trời trong suốt (shader PokiClash/UIPierSea);
#   cau_ngay|dem.png         cầu tàu, trên mép cầu trong suốt;
#   mat_troi.png             lưới 3 x 2: mặt trời trưa, mặt trời lặn, trăng, 3 mây.
# Ra Assets/03 Art/Pachinko/pk_nen_troi_*, pk_nen_bien_*, pk_nen_cau_* (dải ngang, rộng OUT_W), pk_mat_troi, pk_mat_troi_lan,
# pk_mat_trang, pk_may_3..5; số đo v4/refs/lop_do.json (dải v trong ảnh nền 2:3, chân trời, mép cầu, đèn hải đăng). Xoá nền liền cũ
# pk_nen_sang|chieu|dem (danh mục ảnh gom mọi ảnh Pachinko vào bản build).
# Chạy: py -3 -I ArtGen/Pachinko/v4/cat_lop.py
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(PK, "..", ".."))
SRC = os.path.join(PK, "tai_ve", "hai_trinh", "lop")
ART = os.path.join(ROOT, "Assets", "03 Art", "Pachinko")
OUT_W = 1600  # như nền liền cũ 1600 x 2400 (phủ màn 1080 x 1920–2340, máy 1440 gần 1:1)
SKY_V1 = 0.37  # dải trời: [0, SKY_V1] của ảnh nền (chân trời ~0,316)
# khoảng tranh trời nén vào dải trời (v nguồn từ, tới): sáng lấy dải sáng nhạt gần đáy, chiều lấy dải cam, đêm giữ sao nửa trên
SKY_SRC = {"sang": (0.0, 0.56), "chieu": (0.1, 0.64), "dem": (0.0, 0.46)}

spec = importlib.util.spec_from_file_location("cat_dong", os.path.join(HERE, "cat_dong.py"))
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)


def load(n):
    im = Image.open(os.path.join(SRC, n + ".png")).convert("RGBA")
    a = np.array(im)
    a[:, :, 3][a[:, :, 3] >= 250] = 255
    return Image.fromarray(a, "RGBA")


def rows(im):
    a = np.array(im)[:, :, 3] > 128
    first = int(np.argmax(a.any(1)))
    full = int(np.argmax(a.mean(1) > 0.9))
    return first / a.shape[0], full / a.shape[0]


def band(im, v0, v1, name, src=None):
    """dải [v0, v1] của ảnh nền; src = (v nguồn từ, tới) thì lấy khoảng đó của tranh rồi co vào dải"""
    H = im.height
    s0, s1 = src if src else (v0, v1)
    crop = im.crop((0, round(s0 * H), im.width, round(s1 * H)))
    out_h = round((v1 - v0) * OUT_W * 1.5)  # ảnh nền 2:3: cao = 1,5 lần rộng
    crop.resize((OUT_W, out_h), Image.LANCZOS).save(os.path.join(ART, name + ".png"))
    return [round(v0, 4), round(v1, 4)]


def lamp(im, horizon):
    """đèn hải đăng: cụm vàng sáng nhất phía phải trên chân trời (lớp biển đêm)"""
    a = np.array(im).astype(int)
    H, W = a.shape[:2]
    m = (a[:, :, 0] > 230) & (a[:, :, 1] > 190) & (a[:, :, 2] < 170) & (a[:, :, 3] > 200)
    m[int(H * horizon):] = False
    m[:, : W // 2] = False
    ys, xs = np.where(m)
    return [round(float(xs.mean()) / W, 4), round(float(ys.mean()) / H, 4)]


def main():
    bien_ngay, bien_dem = load("bien_ngay"), load("bien_dem")
    cau_ngay, cau_dem = load("cau_ngay"), load("cau_dem")
    top_bien, horizon = rows(bien_ngay)
    top_bien = min(top_bien, rows(bien_dem)[0])
    top_cau, deck = rows(cau_ngay)
    top_cau = min(top_cau, rows(cau_dem)[0])
    do = {"horizon": round(horizon, 4), "deck": round(deck, 4), "lamp": lamp(bien_dem, horizon)}
    for k in ("sang", "chieu", "dem"):
        do["troi"] = band(load("troi_" + k), 0.0, SKY_V1, "pk_nen_troi_" + k, SKY_SRC[k])
    sea = (max(0.0, top_bien - 0.006), min(1.0, deck + 0.05))
    do["bien"] = band(bien_ngay, *sea, "pk_nen_bien_ngay")
    band(bien_dem, *sea, "pk_nen_bien_dem")
    pier = (max(0.0, top_cau - 0.006), 1.0)
    do["cau"] = band(cau_ngay, *pier, "pk_nen_cau_ngay")
    band(cau_dem, *pier, "pk_nen_cau_dem")
    # mặt trời, trăng, mây
    a = cd.clean(np.array(Image.open(os.path.join(SRC, "mat_troi.png")).convert("RGBA")))
    for c, n in zip(cd.cells(a, 3, 2), ["pk_mat_troi", "pk_mat_troi_lan", "pk_mat_trang", "pk_may_3", "pk_may_4", "pk_may_5"]):
        cd.fit(Image.fromarray(c, "RGBA"), 256).save(os.path.join(ART, n + ".png"))
    # bỏ nền liền cũ
    for n in ("pk_nen_sang", "pk_nen_chieu", "pk_nen_dem"):
        for ext in (".png", ".png.meta"):
            p = os.path.join(ART, n + ext)
            if os.path.exists(p):
                os.remove(p)
    os.makedirs(os.path.join(HERE, "refs"), exist_ok=True)
    with open(os.path.join(HERE, "refs", "lop_do.json"), "w", encoding="utf-8") as f:
        json.dump(do, f, ensure_ascii=False, indent=1)
    print("lớp nền:", do)


if __name__ == "__main__":
    main()
