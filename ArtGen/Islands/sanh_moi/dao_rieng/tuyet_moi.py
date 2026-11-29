# Tuyết Noel cho 4 đảo sảnh mới (người dùng 2026-11-29: "thay vào đi, đừng quên tuyết"; đảo Kim vốn có tuyết trong tranh, không có lớp).
# Lớp tuyết phải khớp đúng từng nét ảnh đảo (HubSeason đặt tuyet_<hệ> phủ kín ảnh sanh_dao_<hệ>), nên đảo mới phải gen lại lớp tuyết.
# Bước 1 (script này): đệm ảnh đảo mới lên nền biển cho đúng khung GPT gần nhất → ArtGen/Seasons/noel/gen/dem_<hệ>.png, ghi lại các mục
#   của gen/pad_meta.json (giữ casino); sao lưu ảnh GPT cũ gen/tuyet_<hệ>.png, out/tuyet_<hệ>.png vào cu/noel/ một lần.
# Bước 2: GPT 2.6 1k high vẽ lại có tuyết (prompt trong PROMPT dưới đây) → gen/tuyet_<hệ>.png
# Bước 3: ArtGen/Seasons/noel/tach_tuyet.py hoa moc tho thuy → out/; xuat_noel.py → Assets/03 Art/Seasons/Resources/Seasons/noel/
# py -3 -I tuyet_moi.py
import json
import os
import shutil
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art", "Islands")
NOEL = os.path.join(ROOT, "ArtGen", "Seasons", "noel")
ZONES = ["hoa", "moc", "tho", "thuy"]
SEA = (6, 222, 252)
ASPECTS = {"3:2": 1.5, "2:3": 2 / 3, "4:3": 4 / 3, "3:4": 0.75, "1:1": 1.0, "16:9": 16 / 9, "9:16": 9 / 16}

PROMPT = (
    "Image 1 is one island of a game world map on flat turquoise sea. Redraw image 1 EXACTLY: same framing, the island at the same size "
    "and position, every object, outline, colour and detail unchanged, but in snowy winter: add soft layers of fresh white snow lying on "
    "the island: snow caps along the top edges of cliffs and rock ledges, on top of rocks, on the heads and pedestals of statues, on stair "
    "steps, on tree crowns and pine branches, on roofs, and patches of snow covering parts of the grass and sand. Draw the snow in the same "
    "hand-drawn style as the picture: white with light blue-grey crayon shading and a thin dark brown ink outline along its lower edge. "
    "Do NOT put snow on lava, flames, water, waterfalls or the sea. Do not move, add or remove anything else; keep the sea flat and "
    "unchanged, no text."
)


def main():
    cu = os.path.join(HERE, "cu", "noel")
    if not os.path.isdir(cu):
        os.makedirs(cu)
        for z in ZONES:
            for sub in ("gen", "out"):
                p = os.path.join(NOEL, sub, f"tuyet_{z}.png")
                if os.path.exists(p):
                    shutil.copy2(p, os.path.join(cu, f"{sub}_tuyet_{z}.png"))
        shutil.copy2(os.path.join(NOEL, "gen", "pad_meta.json"), os.path.join(cu, "pad_meta.json"))
        print("đã sao lưu lớp tuyết cũ vào", cu)
    mp = os.path.join(NOEL, "gen", "pad_meta.json")
    meta = json.load(open(mp, encoding="utf-8"))
    for z in ZONES:
        isl = Image.open(os.path.join(ART, f"sanh_dao_{z}.png")).convert("RGBA")
        w, h = isl.size
        r = w / h
        asp = min(ASPECTS, key=lambda k: abs(ASPECTS[k] - r) / ASPECTS[k])
        a = ASPECTS[asp]
        W, H = (w, round(w / a)) if w / h >= a else (round(h * a), h)
        x, y = (W - w) // 2, (H - h) // 2
        out = Image.new("RGBA", (W, H), SEA + (255,))
        out.alpha_composite(isl, (x, y))
        out.convert("RGB").save(os.path.join(NOEL, "gen", f"dem_{z}.png"))
        meta[z] = {"W": W, "H": H, "x": x, "y": y, "w": w, "h": h, "asp": asp}
        print(z, "đảo", (w, h), "khung", (W, H), asp)
    json.dump(meta, open(mp, "w", encoding="utf-8"))
    print("đã ghi", mp)


if __name__ == "__main__":
    main()
