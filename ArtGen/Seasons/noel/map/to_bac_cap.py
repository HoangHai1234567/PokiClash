# Bản tuyết Noel cho ảnh bậc cấp công trình Nhà (home_b_<loại>_t<n>, ArtGen/Home/levels; người dùng 2026-12-04: "các cấp building khác
# nhau cũng phải có hình ảnh khác nhau"). Dựng tờ 1536 x 1024 nền xanh như dung_to.py (dùng lại src / save của nó, chỉ dựng các tờ
# home_lv<k>, không đụng tờ cũ), mỗi tờ tối đa PER ảnh xếp theo loại; ghi file prompt Codex luot_<tờ>.txt (GPT vẽ lại tờ có tuyết, lưu
# gen/<tờ>.png). Sau đó: tach_map.py home_lv1 home_lv2 ... rồi xuat_map.py (đọc mọi to/*.json nên tự nhận ảnh mới).
# py -3 -I to_bac_cap.py            (dựng tờ + prompt)
# py -3 -I ArtGen/Spine/gen.py ArtGen/Seasons/noel/map/luot_home_lv1.txt   (gen từng tờ)
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dung_to  # noqa: E402

PER = 6
ORDER = ["main", "mine", "field", "orchard", "sawmill", "pond", "forge", "kitchen", "storage", "well", "waterwheel", "hotspring"]


def items():
    meta = json.load(open(os.path.join(dung_to.ART, "Home", "home_art.json"), encoding="utf-8"))
    keys = [k[7:] for k in meta if k.startswith("home_b_") and "_t" in k[7:]]
    rank = {d: i for i, d in enumerate(ORDER)}
    keys.sort(key=lambda k: (rank.get(k.rsplit("_t", 1)[0], 99), k))
    return keys


def prompt(sheet, n):
    to = os.path.join(dung_to.OUT, sheet + ".png")
    save = os.path.join(HERE, "gen", sheet + ".png")
    lines = [
        f"image 1 = {to}: sheet 1536 x 1024 with {n} hand-drawn isometric buildings of a cozy island base on a flat plain blue "
        f"background (summer version, no snow)",
        f"SAVE: save it as a PNG to {save} (overwrite this file only; do not edit, move or delete any other file)",
        "",
        "Redraw image 1 as its winter Christmas version: the SAME sheet, same 1536 x 1024 size, every building at exactly the same "
        "position, the same size, the same outlines and the same colours, on the same flat plain blue background. Only ADD snow:",
        "- thick soft white snow caps on every roof, roof ridge, chimney top, tower top, window ledge, fence top, crate, barrel and "
        "tree crown, slightly bulging over the edges;",
        "- the small ground patch of each building covered with snow (white with light blue-grey pencil hatching), paths and water "
        "stay visible (water is not covered);",
        "- a few small icicles under the roof eaves.",
        "Draw the snow in the same hand-drawn style as the buildings: wobbly dark-brown ink outline (#2B2118) around each snow heap, "
        "very light blue-grey coloured-pencil hatching inside, flat, no glow, no glossy highlight.",
        "Do NOT move, resize, rotate, recolour or redraw the buildings; do not add new objects, people, creatures, decorations, "
        "Christmas lights or text; do not draw falling snowflakes; keep the blue background perfectly flat and plain; no shadows "
        "(no drop shadow, no cast shadow on the background).",
        "",
    ]
    path = os.path.join(HERE, f"luot_{sheet}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def main():
    keys = items()
    groups = [keys[i:i + PER] for i in range(0, len(keys), PER)]
    for k, g in enumerate(groups, 1):
        sheet = f"home_lv{k}"
        dung_to.save(sheet, [dung_to.src(f"Home/home_b_{x}.png") for x in g])
        print(" ", ", ".join(g))
        print("  prompt:", prompt(sheet, len(g)))


if __name__ == "__main__":
    main()
