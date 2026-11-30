# Đưa ảnh màn Đền Huy Hiệu bản sân khấu (2026-11-30) vào Unity: Assets/03 Art/Den/.
# - den_nen_<hệ>.jpg: 5 nền đền (nen_<hệ>_2k.jpg = Magnific GPT 2.6 1k high 9:16, phóng classic 2k preset Art subtle), 1144 x 2048,
#   ArtImporter nhập 2048 (luật "/Den/den_nen");
# - den_huy_hieu_<1..10>.png: 10 khung huy hiệu theo bậc cắt từ huy_hieu_10_bac_1k.png (nền trong suốt, lưới 5 x 2, đọc trái sang
#   phải, hàng trên trước), lòng kem để trống: game đặt biểu tượng hệ vào đó;
# - den.json: số đo (ảnh 2k, px, gốc trên trái) bảng đá trống, lòng hốc tròn, mặt sân, màu đỉnh / đáy từng đền (do_nen.json x 1144/752);
#   lòng kem từng huy hiệu (tâm, bán kính theo tỉ lệ ảnh huy hiệu) cho Editor/BadgeTempleMenu.cs.
# Gen lại nền thì chạy do_nen.py trước rồi script này, rồi menu Unity "PokiClash/Prefab/Nhà và side meta/Đền Huy Hiệu: dựng sân khấu".
# Chạy: py -3 -I dua_vao_unity.py
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(PROJECT, "Assets", "03 Art", "Den")
os.makedirs(OUT, exist_ok=True)
ZONES = ["thuy", "hoa", "kim", "moc", "tho"]
K2 = 1144 / 752
MEDAL_H = 320  # cao tối đa ảnh huy hiệu (px): hốc tròn trên màn ~340 đơn vị


def medals():
    im = np.asarray(Image.open(os.path.join(HERE, "huy_hieu_10_bac_1k.png")).convert("RGBA"))
    a = im[..., 3]
    solid = (a > 40).astype(np.uint8)
    solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(solid, connectivity=8)
    big = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] > 4000]
    assert len(big) == 10, [st[k, cv2.CC_STAT_AREA] for k in range(1, n)]
    big.sort(key=lambda k: (0 if cen[k][1] < im.shape[0] / 2 else 1, cen[k][0]))
    info = []
    for t, k in enumerate(big, 1):
        x, y, w, h = st[k, :4]
        pad = 6
        x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(im.shape[1], x + w + pad), min(im.shape[0], y + h + pad)
        piece = im[y0:y1, x0:x1].copy()
        keep = (lab[y0:y1, x0:x1] == k) | (lab[y0:y1, x0:x1] == 0)  # bỏ mảnh huy hiệu cạnh lấn vào khung
        piece[..., 3] = np.where(keep, piece[..., 3], 0)
        # lòng kem: khối sáng ấm liền lớn nhất trong vòng 45 % quanh tâm phần tròn (bỏ dải nơ dưới: tâm dò ở 40 % chiều cao)
        rgb = piece[..., :3].astype(np.int16)
        cream = (rgb[..., 0] > 215) & (rgb[..., 1] > 200) & (rgb[..., 2] > 160) & (rgb[..., 0] - rgb[..., 2] < 70) & (piece[..., 3] > 200)
        cream = cv2.morphologyEx(cream.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        cn, cl, cs, cc = cv2.connectedComponentsWithStats(cream, connectivity=8)
        cand = [j for j in range(1, cn) if cs[j, cv2.CC_STAT_AREA] > 2000]
        j = max(cand, key=lambda j: cs[j, cv2.CC_STAT_AREA])
        cx, cy = cc[j]
        r = np.sqrt(cs[j, cv2.CC_STAT_AREA] / np.pi)
        ph, pw = piece.shape[:2]
        s = min(1.0, MEDAL_H / ph)
        img = Image.fromarray(piece, "RGBA")
        if s < 1:
            img = img.resize((round(pw * s), round(ph * s)), Image.LANCZOS)
        img.save(os.path.join(OUT, f"den_huy_hieu_{t}.png"), optimize=True)
        # tâm lòng kem theo tỉ lệ ảnh (x từ trái, y từ DƯỚI như pivot Unity), bán kính theo bề cao ảnh
        e = {"cx": round(cx / pw, 4), "cy": round(1 - cy / ph, 4), "r": round(r / ph, 4), "aspect": round(pw / ph, 4)}
        info.append(e)
        print("huy hiệu", t, img.size, e)
    return info


def main():
    do = json.load(open(os.path.join(HERE, "do_nen.json"), encoding="utf-8"))
    M = {"size": [1144, 2048], "zones": {}}
    for z in ZONES:
        src = Image.open(os.path.join(HERE, f"nen_{z}_2k.jpg")).convert("RGB")
        assert src.size == (1144, 2048), src.size
        src.save(os.path.join(OUT, f"den_nen_{z}.jpg"), quality=90)
        d = do[z]
        M["zones"][z] = {
            "sign": [round(v * K2) for v in d["sign"]],
            "disc": [round(v * K2, 1) for v in d["disc"]],
            "platform": [round(v * K2) for v in d["platform"]],
            "top": d["top_color"], "bottom": d["bottom_color"],
        }
    M["medals"] = medals()
    json.dump(M, open(os.path.join(OUT, "den.json"), "w", encoding="utf-8"), indent=1)
    print("xong:", OUT, sorted(f for f in os.listdir(OUT) if not f.endswith(".meta")))


if __name__ == "__main__":
    main()
