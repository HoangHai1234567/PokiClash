# Đổi bộ sakuga sang theme của game (người dùng 2026-11-28: "làm các hiệu ứng này sang theme của mình"): giữ dáng, chuyển động của repo,
# đổi lớp áo: mực nâu #2B2118, giấy kem, màu sáp của bảng Theme, vân sáp sáng chéo (như shader Kit: chu kỳ 18 đơn vị UI, góc -55°).
# 1) chữ tượng thanh: bóng chữ gen/chu_den_v2.png (dáng chữ cọ của repo) -> ruột màu sáp + vân, viền mực nâu, viền giấy kem ngoài cùng
#    -> Assets/03 Art/Kit/Resources/Sakuga/chu_*.png
# 2) 43 khung công tắc của repo (toggle/frames.webp, MIT): xoá chữ カチッ!, đổi màu từng màu nguồn sang màu theme (gán mềm theo khoảng
#    cách màu), vân sáp lên phần tô, dán CLICK! theme -> Assets/03 Art/Baked/Sakuga/cong_tac_khung.png
# Bản giống repo cất ở repo_style/ (bake_chu.py dựng lại được).
# py -3 -I bake_theme.py <đường dẫn repo sakuga-vfx>
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bake_chu as B  # words(), toggle_frames() phần xoá chữ dùng lại

PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT_WORDS = os.path.join(PROJ, "Assets", "03 Art", "Kit", "Resources", "Sakuga")
OUT_FRAMES = os.path.join(PROJ, "Assets", "03 Art", "Baked", "Sakuga")

INK = (0x2b, 0x21, 0x18)
INK2 = (0x5a, 0x46, 0x36)
CREAM = (0xff, 0xfa, 0xf0)
WORD_FILL = {
    "bam": (0xf7, 0xc9, 0x48),     # vàng (Theme.Yellow)
    "click": (0xf3, 0x9a, 0x2d),   # cam (Theme.Orange)
    "pop": (0xf0, 0x7f, 0xa6),     # hồng (Theme.Pink)
    "whoosh": (0x8c, 0xc4, 0xef),  # lam nhạt
    "rumble": (0x9a, 0x6a, 0xd6),  # tím (Theme.Purple)
    "skid": None,                  # chấm lưới nâu trên kem
}

# màu nguồn của khung repo (k-means) -> màu theme
FRAME_MAP = [
    ((188, 194, 213), (230, 212, 168)),  # lòng rãnh xám -> giấy sẫm (Paper3)
    ((15, 20, 94), INK),                 # mực tím than -> mực nâu
    ((143, 152, 248), (74, 144, 217)),   # nước giữa -> lam (Theme.Blue)
    ((253, 253, 253), CREAM),            # trắng -> kem
    ((247, 249, 252), (252, 246, 232)),
    ((166, 167, 248), (112, 172, 228)),  # nước nhạt
    ((65, 61, 138), INK2),               # nét tím, vạch tốc độ -> mực nâu nhạt
    ((241, 97, 169), (232, 85, 63)),     # hồng nhấn -> đỏ cam (Theme.Red)
    ((109, 111, 197), (47, 102, 168)),   # nước đậm -> lam đậm (BlueD)
    ((184, 188, 235), (186, 208, 228)),  # bóng núm / nước sáng
    ((231, 233, 253), (246, 240, 226)),
    ((207, 209, 248), (168, 204, 236)),
]
INK_KEYS = {1, 6}  # nét: không phủ vân


def hatch(h, w, period, off=0.0):
    """vân sáp sáng như shader Kit: vệt chéo -55° (ảnh y xuống), sáng 33 % chu kỳ"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = ((xx * 0.574 - yy * 0.819) / period + off) % 1.0
    return (s < 0.33).astype(np.float32)


def bake_theme(al, fill, e_ink=0.032, e_rim=0.022, dotted=False, period=24):
    W = al.shape[1]
    e1, e2 = W * e_ink, W * (e_ink + e_rim)
    pad = int(e2 + 6)
    al = np.pad(al, pad)
    h, w = al.shape
    d = ndimage.distance_transform_edt(al < 0.5)
    rim_a = np.maximum(np.clip(e2 + 0.5 - d, 0, 1), al)
    ink_a = np.maximum(np.clip(e1 + 0.5 - d, 0, 1), al)
    rgb = np.zeros((h, w, 3), np.float32)
    rgb[:] = CREAM
    rgb = rgb * (1 - ink_a[..., None]) + np.array(INK, np.float32) * ink_a[..., None]
    if dotted:
        s = W / 520.0
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        px, py = (xx / s) % 22, (yy / s) % 44
        dist = np.full((h, w), 1e9, np.float32)
        for cx, cy in [(0, 0), (22, 0), (0, 44), (22, 44), (11, 22)]:
            dist = np.minimum(dist, np.hypot(px - cx, py - cy))
        dot = np.clip(5.2 + 0.5 - dist, 0, 1)[..., None]
        fill_rgb = np.array(CREAM, np.float32) * (1 - dot) + np.array(INK, np.float32) * dot
    else:
        f = np.array(fill, np.float32)
        hv = hatch(h, w, period)[..., None]
        fill_rgb = f[None, None, :] * (1 - hv * 0.22) + 255 * hv * 0.22  # vệt sáng 22 % như shader Kit
    k = al[..., None]
    rgb = rgb * (1 - k) + fill_rgb * k
    return np.dstack([rgb, rim_a * 255]).clip(0, 255).astype(np.uint8)


def recolor_frames(f):
    """f: RGBA float khung repo (đã xoá chữ). Mô hình nét mực + một màu tô: mỗi điểm = trộn giữa mực tím than và màu tô nguồn gần nhất
    (chiếu lên đoạn mực → màu tô), rồi thay bằng trộn mực nâu → màu tô theme cùng tỉ lệ; vân sáp chỉ trên phần tô."""
    h, w = f.shape[:2]
    p = f[..., :3].reshape(-1, 3)
    ink_s = np.array(FRAME_MAP[1][0], np.float32)
    ink_t = np.array(FRAME_MAP[1][1], np.float32)
    keys = [i for i in range(len(FRAME_MAP)) if i != 1]
    best_d = np.full(len(p), 1e18, np.float32)
    best_t = np.zeros(len(p), np.float32)
    best_j = np.zeros(len(p), np.int32)
    for j in keys:
        v = np.array(FRAME_MAP[j][0], np.float32) - ink_s
        t = np.clip(((p - ink_s) @ v) / (v @ v), 0, 1)
        d = ((p - (ink_s + t[:, None] * v)) ** 2).sum(-1)
        upd = d < best_d
        best_d[upd], best_t[upd], best_j[upd] = d[upd], t[upd], j
    # điểm gần một màu tô (vân giấy, vân màu nước) là tô thuần: không gỡ mực, không thì vân sáng bị pha nâu thành loang lổ
    fills = np.array([FRAME_MAP[j][0] for j in keys], np.float32)
    near = (((p[:, None, :] - fills[None]) ** 2).sum(-1).min(-1)) < 34 ** 2
    best_t = np.where(near, 1.0, best_t).astype(np.float32)
    # màu tô gỡ khỏi mực: F = mực + (p - mực) / t; đổi F liên tục theo độ xanh và độ sáng (không gán cứng, vân giấy không loang)
    t = np.maximum(best_t, 0.05)[:, None]
    F = np.clip(ink_s + (p - ink_s) / t, 0, 255)
    L = F @ np.array([0.3, 0.55, 0.15], np.float32)
    blue = F[:, 2] - (F[:, 0] + F[:, 1]) / 2
    pink = F[:, 0] - F[:, 1]

    def ramp(x, pts):
        xs = np.array([a for a, _ in pts], np.float32)
        cs = np.array([c for _, c in pts], np.float32)
        return np.stack([np.interp(x, xs, cs[:, k]) for k in range(3)], -1)

    paper = ramp(L, [(150, (214, 196, 152)), (210, (232, 214, 172)), (238, (237, 222, 185)), (248, (250, 243, 226)), (255, CREAM)])
    water = ramp(L, [(110, (47, 102, 168)), (155, (74, 144, 217)), (178, (112, 172, 228)), (215, (168, 204, 236)), (245, (220, 236, 246))])
    sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    wb = sm(blue, 42, 76)[:, None]
    fill = paper * (1 - wb) + water * wb
    wp = sm(pink, 70, 130)[:, None]
    fill = fill * (1 - wp) + np.array((232, 85, 63), np.float32) * wp
    dark = (L < 105)[:, None]  # nét tím, vạch tốc độ -> mực nâu nhạt
    fill = np.where(dark, ink_t + (np.array(INK2, np.float32) - ink_t) * np.clip(L / 105, 0, 1)[:, None], fill)
    out = ink_t[None] * (1 - best_t[:, None]) + fill * best_t[:, None]
    fillw = best_t * (~dark[:, 0]).astype(np.float32)
    out = out.reshape(h, w, 3)
    hv = hatch(h, w, 22.5)[..., None] * fillw.reshape(h, w, 1)
    out = out * (1 - hv * 0.2) + 255 * hv * 0.2
    return np.dstack([out, f[..., 3]])


def main():
    repo = sys.argv[1]
    al = B.words(os.path.join(HERE, "gen", "chu_den_v2.png"))
    os.makedirs(OUT_WORDS, exist_ok=True)
    words = {}
    for name in B.ORDER:
        rgba = bake_theme(al[name], WORD_FILL[name], dotted=WORD_FILL[name] is None)
        words[name] = rgba
        print(name, B.save_word(name, rgba))

    # khung công tắc: xoá chữ cũ (cách của bake_chu), đổi màu, dán CLICK! theme
    src = Image.open(os.path.join(repo, "toggle", "frames.webp")).convert("RGBA")
    sh = np.array(src).astype(np.float32)
    FW, FH, C = 300, 325, 8
    wim = Image.fromarray(bake_theme(al["click"], WORD_FILL["click"], e_ink=0.034, e_rim=0.024, period=40), "RGBA")
    boxes = {}
    for i in range(19, 31):
        y0, x0 = (i // C) * FH, (i % C) * FW
        f = sh[y0:y0 + FH, x0:x0 + FW]
        r, g, b, a = [f[..., k] for k in range(4)]
        pk = (a > 100) & (r > 200) & (g < 140) & (b > 110) & (b < 220)
        lab, n = ndimage.label(a > 20)
        rm = np.zeros_like(pk)
        for k, sl in enumerate(ndimage.find_objects(lab)):
            if sl is None or sl[0].start > 150:
                continue
            m = lab[sl] == k + 1
            if (pk[sl] & m).any():
                rm[sl] |= m
        if not rm.any():
            continue
        ys, xs = np.nonzero(rm)
        boxes[i] = (xs.min(), xs.max(), ys.min(), ys.max())
        clear = ndimage.binary_dilation(rm, iterations=2)
        clear[160:] = False
        f[clear] = 0
    rows, cols = sh.shape[0] // FH, sh.shape[1] // FW
    for i in range(rows * cols):
        y0, x0 = (i // C) * FH, (i % C) * FW
        sh[y0:y0 + FH, x0:x0 + FW] = recolor_frames(sh[y0:y0 + FH, x0:x0 + FW])
    for i, (bx0, bx1, by0, by1) in boxes.items():
        y0, x0 = (i // C) * FH, (i % C) * FW
        hh = by1 - by0 + 1
        s = min(hh * 0.92 / wim.height, (bx1 - bx0 + 1) * 1.5 / wim.width)
        ww, hw = max(1, round(wim.width * s)), max(1, round(wim.height * s))
        wi = wim.resize((ww, hw), Image.LANCZOS)
        fim = Image.fromarray(sh[y0:y0 + FH, x0:x0 + FW].clip(0, 255).astype(np.uint8), "RGBA")
        fim.alpha_composite(wi, (int(round((bx0 + bx1) / 2 - ww / 2)), int(round((by0 + by1) / 2 - hw / 2))))
        sh[y0:y0 + FH, x0:x0 + FW] = np.array(fim).astype(np.float32)
    os.makedirs(OUT_FRAMES, exist_ok=True)
    Image.fromarray(sh.clip(0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT_FRAMES, "cong_tac_khung.png"))
    print("khung cong tac theme:", len(boxes), "khung co chu")


if __name__ == "__main__":
    main()
