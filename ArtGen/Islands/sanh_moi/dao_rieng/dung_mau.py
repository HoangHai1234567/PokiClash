# Ảnh mẫu gen lại đảo sảnh thành đảo rời, ít chi tiết (người dùng 2026-11-29: "các đảo ở màn home concept ổn nhưng quá nhiều chi tiết
# gây loạn mắt ... gen lại 5 đảo tách biệt vẫn style đó và concept đó nhưng ít chi tiết hơn").
# Bản 2 (cùng ngày, người dùng chê bản 1 quá đơn giản, dáng giống nhau, xếp xa nhau): giữ bố cục gốc, GPT vẽ lại tại chỗ từng đảo nên
# phải biết đảo cũ nằm đâu trong khung để khớp ảnh mới về toạ độ cũ: ghi mau/mau_meta.json (cỡ khung, tỉ lệ thu, chỗ đặt).
# Đặt ảnh đảo hiện tại (Assets/03 Art/Islands/sanh_dao_<hệ>.png, cắt từ bản đồ liền) lên nền biển phẳng, đệm cho đúng khung GPT.
# py -3 -I dung_mau.py <hệ> <tỉ lệ rộng:cao> [hậu tố]   -> mau/mau_<hệ>[_hậu tố].png
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ISL = os.path.join(ROOT, "Assets", "03 Art", "Islands")
SEA = (6, 222, 252)  # trung vị màu sanh_bien.png
FILL = 0.82  # đảo chiếm tối đa chừng này khung


def main(zone, ratio, tag=""):
    rw, rh = (int(x) for x in ratio.split(":"))
    isl = Image.open(os.path.join(ISL, f"sanh_dao_{zone}.png")).convert("RGBA")
    W = 1536 if rw >= rh else round(1536 * rw / rh)
    H = round(W * rh / rw)
    k = min(W * FILL / isl.width, H * FILL / isl.height)
    src = isl.size
    isl = isl.resize((round(isl.width * k), round(isl.height * k)), Image.LANCZOS)
    at = ((W - isl.width) // 2, (H - isl.height) // 2)
    out = Image.new("RGBA", (W, H), SEA + (255,))
    out.alpha_composite(isl, at)
    os.makedirs(os.path.join(HERE, "mau"), exist_ok=True)
    name = f"mau_{zone}" + (f"_{tag}" if tag else "")
    p = os.path.join(HERE, "mau", name + ".png")
    out.convert("RGB").save(p)
    mp = os.path.join(HERE, "mau", "mau_meta.json")
    meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
    meta[name] = {"frame": [W, H], "src": list(src), "scale": k, "at": list(at), "size": list(isl.size)}
    json.dump(meta, open(mp, "w", encoding="utf-8"), indent=1)
    print(p, out.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
