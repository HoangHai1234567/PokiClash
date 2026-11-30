# -*- coding: utf-8 -*-
"""Tuyết phủ mùa Noel cho đảo Đấu Trường (người dùng 2026-11-30: "làm luôn tuyết Noel cho đảo đấu trường"), cùng cách đảo Casino
(ArtGen/Seasons/noel/README.md mục "Màn Nhà và đảo Casino"): GPT vẽ lại ảnh đảo có tuyết, tách tuyết rồi ghép lên ảnh gốc đúng cỡ.

    py -3 -I ArtGen/Arena/dao_dong/tuyet_noel.py to     -> tuyet/to_arena_dao.png (1536 x 1024, nền xanh của tờ Noel) + .json
    (gen: Magnific GPT 2.6 1k high, project PokiWar, prompt PROMPT bên dưới, ảnh mẫu = tờ trên)  -> tuyet/gen_arena_dao.png
    py -3 -I ArtGen/Arena/dao_dong/tuyet_noel.py tach   -> Assets/03 Art/Seasons/Resources/Seasons/noel/map/arena_dao.png (2048 x 1365)
                                                          + arena_va_<i>.png (miếng vá dưới đuốc, vá lại trên nền có tuyết)
                                                          + tuyet/xem_arena_dao.jpg (gốc | có tuyết | GPT)

Tách bằng tach_map.one (ECC affine, điểm tuyết sáng ít màu, viền mực của đống tuyết, không phủ nước; base = True). SeasonSkin đổi sprite
theo tên texture gốc khi mùa Noel bật (MapSeason gắn vào ArenaScene), nên bản tuyết phải đúng cỡ texture gốc.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art")
SRC = os.path.join(ART, "Arena", "arena_dao.png")
DAO = os.path.join(ART, "Arena", "dao")
NOEL = os.path.join(ART, "Seasons", "Resources", "Seasons", "noel", "map")
T = os.path.join(HERE, "tuyet")
sys.path.insert(0, os.path.join(ROOT, "ArtGen", "Seasons", "noel", "map"))

W, H = 1536, 1024
BG = (62, 118, 168, 255)  # nền tờ Noel (tach_map.BG)

PROMPT = (
    "Image 1 is a hand-drawn game map of one small island (an arena island) on a flat blue background. Redraw image 1 EXACTLY: same "
    "framing, the island at the same size and position, every building, object, outline, colour and detail unchanged, but in snowy "
    "winter: add soft layers of fresh white snow lying on the island: snow caps along the top edges of the grey cliffs and on top of "
    "rocks, on the battlements and the top rim of the round stone arena, on the stone ledges above its arched windows, on the arena "
    "seating steps, on the roof of the gate and the entrance stairs, on the top of the big stone tablet and of the arch with the trophy "
    "podium, on the striped market awning, on crates and barrels, on the wooden fences, posts and the wooden pier, on the palm tree "
    "crowns, on bushes, and patches of snow covering parts of the grass, the sand paths and the arena sand floor. Draw the snow in the "
    "same hand-drawn style as the picture: white with light blue-grey crayon shading and a thin dark brown ink outline along its lower "
    "edge. Do NOT put snow on the flames of the torches, on the flags, banners or ribbons, on the golden trophy, or on the background. "
    "Do not move, add or remove anything else; keep the flat blue background unchanged, no text."
)


def to():
    os.makedirs(T, exist_ok=True)
    im = Image.open(SRC).convert("RGBA")
    s = min(W / im.width, H / im.height)
    w, h = round(im.width * s), round(im.height * s)
    x, y = (W - w) // 2, (H - h) // 2
    sheet = Image.new("RGBA", (W, H), BG)
    sheet.alpha_composite(im.resize((w, h), Image.LANCZOS), (x, y))
    sheet.convert("RGB").save(os.path.join(T, "to_arena_dao.png"), optimize=True)
    meta = {"sheet": "arena_dao", "W": W, "H": H, "items": [{"name": "arena_dao", "src": "Arena/arena_dao.png",
                                                           "crop": [0, 0, im.width, im.height], "dst": [x, y, w, h], "scale": s}]}
    json.dump(meta, open(os.path.join(T, "to_arena_dao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(T, "prompt.txt"), "w", encoding="utf-8").write(PROMPT + "\n")
    print(f"tờ {W} x {H}, đảo {w} x {h} ở ({x}, {y}), thu {s:.3f} -> {os.path.relpath(os.path.join(T, 'to_arena_dao.png'), ROOT)}")


def tach():
    import tach_map  # noqa: E402  (ArtGen/Seasons/noel/map)
    meta = json.load(open(os.path.join(T, "to_arena_dao.json"), encoding="utf-8"))
    it = meta["items"][0]
    gpt = np.array(Image.open(os.path.join(T, "gen_arena_dao.png")).convert("RGB").resize((W, H), Image.LANCZOS))
    orig = np.array(Image.open(SRC).convert("RGBA"))
    out, pct, cc = tach_map.one(it["name"], orig, it["dst"], gpt, True)
    print(f"  arena_dao ECC {cc:.3f}  tuyết {pct:.0f}%")
    os.makedirs(NOEL, exist_ok=True)
    Image.fromarray(out).save(os.path.join(NOEL, "arena_dao.png"), optimize=True)
    print("  ->", os.path.relpath(os.path.join(NOEL, "arena_dao.png"), ROOT), out.shape[1::-1])

    # miếng vá dưới đuốc trên nền có tuyết: cùng khung, cùng vùng phủ với bản thường (alpha của arena_va_<i>.png), lấp vùng lửa bằng inpaint
    # của ảnh có tuyết
    dd = json.load(open(os.path.join(DAO, "arena_dong.json"), encoding="utf-8"))
    rgb = np.ascontiguousarray(out[..., :3])
    for f in dd["flames"]:
        i, x0, y0, x1, y1 = f["i"], f["x0"], f["y0"], f["x1"], f["y1"]
        va = np.array(Image.open(os.path.join(DAO, f"arena_va_{i}.png")).convert("RGBA"))
        fl = np.array(Image.open(os.path.join(DAO, f"arena_lua_{i}.png")).convert("RGBA"))
        hole = np.zeros(rgb.shape[:2], np.uint8)
        hole[y0:y1, x0:x1] = ndimage.binary_dilation(fl[..., 3] > 8, iterations=3)
        fix = cv2.inpaint(rgb, hole * 255, 7, cv2.INPAINT_TELEA)
        nv = np.dstack([fix[y0:y1, x0:x1], va[..., 3]]).astype(np.uint8)
        Image.fromarray(nv).save(os.path.join(NOEL, f"arena_va_{i}.png"), optimize=True)
        print("  ->", os.path.relpath(os.path.join(NOEL, f"arena_va_{i}.png"), ROOT), nv.shape[1::-1])

    x, y, w, h = it["dst"]
    sheet = Image.open(os.path.join(T, "to_arena_dao.png")).convert("RGB")
    comp = Image.new("RGBA", (W, H), BG)
    comp.alpha_composite(Image.fromarray(out).resize((w, h), Image.LANCZOS), (x, y))
    view = Image.new("RGB", (W * 3 + 40, H), (40, 40, 40))
    view.paste(sheet, (0, 0))
    view.paste(comp.convert("RGB"), (W + 20, 0))
    view.paste(Image.fromarray(gpt), (2 * W + 40, 0))
    view.thumbnail((3000, 3000))
    view.save(os.path.join(T, "xem_arena_dao.jpg"), quality=85)
    big = Image.new("RGBA", out.shape[1::-1], BG)
    big.alpha_composite(Image.fromarray(out))
    big.convert("RGB").save(os.path.join(T, "ghep_arena_dao.jpg"), quality=90)
    print("  ->", os.path.relpath(os.path.join(T, "xem_arena_dao.jpg"), ROOT))


if __name__ == "__main__":
    {"to": to, "tach": tach}[sys.argv[1] if len(sys.argv) > 1 else "to"]()
