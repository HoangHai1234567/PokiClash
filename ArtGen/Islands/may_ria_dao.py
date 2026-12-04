# Mây rìa đảo Đấu Trường + đảo Casino (người dùng 2026-12-04: "làm mây che thêm phần ngoài rìa này ở đảo đấu trường và cả đảo casino").
# Vành mây cũ (HomeSceneMenu.BuildClouds) chỉ một hàng 14 đám tâm cách mép ảnh đảo ~50 px, phủ ra ngoài tới ~300 px; nhưng lớp kéo cho kéo
# dư trên 420 (TopBars.BannerCover: lộ công trình dưới banner) + 150 thanh trên + vùng tai thỏ, nên kéo xuống là lộ biển trống phía trên;
# màn dài (20:9, 21:9) lộ thêm biển phía nam, máy tính bảng lộ thêm hai bên. Script này sinh vành mây dày phủ kín mọi chỗ khung nhìn
# tới được ngoài mép ảnh đảo (cộng một dải 60 px trong mép như vành cũ), né khung công trình như KeepClear của menu dựng màn (vết mây
# 78% khung ảnh, khung công trình nới 24 px) và chừa chỗ tàu đậu ở bến.
# Ra: Assets/03 Art/Islands/may_ria_dao.json {"arena"|"casino": {"w","h","clouds":[[x, y, w, lật, hình 0..3, tông], ...]}} (px ảnh đảo,
# gốc trên trái; đám trắng trước, đám xám sau) + tờ soi ArtGen/Islands/xem_may_ria_dao.jpg (trái: vành đang có trong prefab, phải: mới;
# đỏ = biển trống trong vùng nhìn tới được).
# Rồi trong Unity: menu "PokiClash/Prefab/Sảnh và đảo/Mây rìa: đảo Đấu Trường, Casino" (MayMemMenu.Isles; dựng lại cả màn đảo cũng đọc file này).
# Chạy: py -3 -I may_ria_dao.py [--ghi]   (không --ghi thì chỉ ghi tờ soi)
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ASSETS = os.path.join(ROOT, "Assets")
ISL = os.path.join(ASSETS, "03 Art", "Islands")
OUT = os.path.join(ISL, "may_ria_dao.json")

# khung nhìn tới được, tính theo px ảnh đảo (ảnh đặt dưới thanh trên 150, lớp kéo cao bằng canvas; xem ArenaSceneMenu / CasinoSceneMenu)
BAR = 150          # SceneRoot.BarHeight
PAD_TOP = 420      # TopBars.BannerCover (ArenaScene / CasinoScene gọi HubPan.SetPadTop)
PAD_BOTTOM = 80    # HubPan.SetPads(0, 80)
NOTCH = 150        # NotchBleed: vùng tai thỏ vẽ tràn bản đồ lên mép màn
CANVAS_H = 2520    # canvas cao nhất (21:9, rộng 1080)
SIDE = 240         # máy tính bảng 3:4: NotchBleed nới vùng cắt hai bên 180 / zoom 0,85 = 212
INNER = 0          # dải trong mép ảnh bắt phủ (0: chỉ ngoài mép; đám sát mép vẫn chồm vào trong ~200 px như vành cũ)
OUT_MIN = 40       # tâm đám ở ngoài mép ảnh ít nhất chừng này (vành cũ: 50 ± 50), mây không lấn vào đảo hơn bản cũ
BLOCK_PAD = 24     # khung công trình nới (KeepClear)
FOOT = 0.78        # vết mây so với khung ảnh (KeepClear)
G = 8              # bước lưới soát che (px)

ISLES = {
    "arena": dict(art=os.path.join(ASSETS, "03 Art", "Arena", "arena_art.json"), img=os.path.join(ASSETS, "03 Art", "Arena", "arena_dao.png"),
                  prefab=os.path.join(ASSETS, "04 Prefabs", "Screens", "Arena.prefab"), seed=11),
    "casino": dict(art=os.path.join(ASSETS, "03 Art", "Casino", "casino_art.json"), img=os.path.join(ASSETS, "03 Art", "Casino", "casino_dao.png"),
                   prefab=os.path.join(ASSETS, "04 Prefabs", "Screens", "Casino.prefab"), seed=23,
                   dock=(660, 1395)),  # CasinoSceneMenu.DockPx
}
TONES = [(1.0, 0.45), (0.955, 0.35), (0.91, 0.20)]      # sát đảo: như vành cũ (lớp sau trắng, lớp trước xám)
TONES_FAR = [(1.0, 0.58), (0.955, 0.32), (0.91, 0.10)]  # xa bờ: đám chồng dày, bớt xám cho khỏi nặng


def load_arts():
    return [Image.open(os.path.join(ISL, f"may_mem_{i}.png")).convert("RGBA") for i in range(1, 5)]


def pick_tone(rng, far=False):
    r, acc = rng.random(), 0
    for t, w in (TONES_FAR if far else TONES):
        acc += w
        if r < acc:
            return t
    return TONES[-1][0]


def reach_rect(W, H):
    return (-SIDE, -(BAR + PAD_TOP + NOTCH), W + SIDE, CANVAS_H - BAR + PAD_BOTTOM)


class Isle:
    def __init__(self, key, cfg, arts):
        self.key = key
        meta = json.load(open(cfg["art"], encoding="utf-8"))
        self.W, self.H = int(meta["w"]), int(meta["h"])
        items = meta["items"]
        if key == "casino":
            # lều sự kiện thay cọc bãi khi mở: né cả hai (khung lều cao hơn)
            pass
        self.blocks = [(v["x0"] - BLOCK_PAD, v["y0"] - BLOCK_PAD, v["x1"] + BLOCK_PAD, v["y1"] + BLOCK_PAD) for v in items.values()]
        self.dock = tuple(cfg.get("dock") or meta.get("dock"))
        # chỗ tàu đậu (tàu cỡ 0,9 mũi lên, thân ~260 x 300 phía trên điểm đậu): mây không đè lúc dựng; lúc chạy CloudRing còn toả quanh tàu
        dx, dy = self.dock
        self.blocks.append((dx - 200, dy - 330, dx + 200, dy + 120))
        self.arts = arts
        self.aspects = [im.height / im.width for im in arts]
        self.reach = reach_rect(self.W, self.H)
        x0, y0, x1, y1 = self.reach
        self.ox, self.oy = x0, y0
        self.gw, self.gh = (x1 - x0) // G + 1, (y1 - y0) // G + 1
        ys, xs = np.mgrid[0:self.gh, 0:self.gw]
        self.px = xs * G + x0
        self.py = ys * G + y0
        inside = (self.px >= INNER) & (self.px <= self.W - INNER) & (self.py >= INNER) & (self.py <= self.H - INNER)
        blk = np.zeros_like(inside)
        for bx0, by0, bx1, by1 in self.blocks:
            blk |= (self.px >= bx0) & (self.px <= bx1) & (self.py >= by0) & (self.py <= by1)
        # sát khung công trình (trong 110 px) đám mây không với tới được mà không đè: không bắt phủ
        near = ndimage.binary_dilation(blk, iterations=110 // G)
        self.target = ~inside & ~near
        self.masks = {}
        self.rng = np.random.default_rng(cfg["seed"])

    # vết che của một đám trên lưới soát (alpha > 200)
    def cover(self, c):
        x, y, w, f, a, t = c
        key = (a, int(round(w / 4)), f)
        m = self.masks.get(key)
        if m is None:
            im = self.arts[a]
            gw = max(2, int(round(w / G)))
            gh = max(2, int(round(w * self.aspects[a] / G)))
            al = im.getchannel("A").resize((gw, gh), Image.BILINEAR)
            m = np.asarray(al) > 200
            if f:
                m = m[:, ::-1]
            self.masks[key] = m
        gh, gw = m.shape
        cx, cy = (x - self.ox) / G, (y - self.oy) / G
        ix0, iy0 = int(round(cx - gw / 2)), int(round(cy - gh / 2))
        out = np.zeros((self.gh, self.gw), bool)
        sx0, sy0 = max(0, -ix0), max(0, -iy0)
        sx1, sy1 = min(gw, self.gw - ix0), min(gh, self.gh - iy0)
        if sx0 < sx1 and sy0 < sy1:
            out[iy0 + sy0:iy0 + sy1, ix0 + sx0:ix0 + sx1] = m[sy0:sy1, sx0:sx1]
        return out

    def hits(self, x, y, w, a):
        fw, fh = w * FOOT, w * self.aspects[a] * FOOT
        return any(not (x + fw / 2 <= b[0] or x - fw / 2 >= b[2] or y + fh / 2 <= b[1] or y - fh / 2 >= b[3]) for b in self.blocks)

    # đẩy ra xa tâm đảo từng 20 px tới khi hết đè (như KeepClear), quá 45 bước thì bỏ
    def clear(self, x, y, w, a):
        cx, cy = self.W / 2, self.H / 2
        d = np.array([x - cx, y - cy], float)
        n = np.hypot(*d)
        d = d / n if n > 1 else np.array([0, 1.0])
        for _ in range(46):
            if not self.hits(x, y, w, a):
                return x, y
            x, y = x + d[0] * 20, y + d[1] * 20
        return None

    def new(self, x, y, wlo, whi):
        a = int(self.rng.integers(4))
        w = float(self.rng.uniform(wlo, whi))
        p = self.clear(x, y, w, a)
        if p is None:
            return None
        return [float(p[0]), float(p[1]), w, int(self.rng.random() < 0.5), a, pick_tone(self.rng, self.out(*p) > 260)]

    def inward(self, x, y):
        return -OUT_MIN < x < self.W + OUT_MIN and -OUT_MIN < y < self.H + OUT_MIN

    # điểm sát / trong mép: dời tâm ra mép gần nhất + 50 (như vành cũ)
    def outward(self, x, y):
        if not self.inward(x, y):
            return x, y
        d = [(x + 50, (-50, y)), (self.W + 50 - x, (self.W + 50, y)), (y + 50, (x, -50)), (self.H + 50 - y, (x, self.H + 50))]
        return min(d)[1]

    def out(self, x, y):
        return max(-x, x - self.W, -y, y - self.H, 0)

    def width_for(self, x, y):
        # đám sát mép đảo cỡ như vành cũ (640–820), xa bờ to hơn chút (720–880): ít đám
        return (720, 880) if self.out(x, y) > 260 else (640, 820)

    def build(self):
        x0, y0, x1, y1 = self.reach
        cl = []
        row = 0
        for y in range(int(y0) - 60, int(y1) + 200, 290):
            off = (row % 2) * 250
            row += 1
            for x in range(int(x0) - 160, int(x1) + 260, 500):
                jx, jy = x + off + self.rng.uniform(-50, 50), y + self.rng.uniform(-30, 30)
                if self.inward(jx, jy):
                    continue  # tâm trong / sát mép đảo: không đặt
                c = self.new(jx, jy, *self.width_for(jx, jy))
                if c:
                    cl.append(c)
        covs = [self.cover(c) for c in cl]
        # bỏ đám thừa (vùng cần che vẫn kín khi bỏ), đám ít phần riêng trước
        while True:
            cnt = np.sum(covs, axis=0) if covs else np.zeros((self.gh, self.gw))
            best, bi = None, -1
            for i, cv in enumerate(covs):
                uniq = int((cv & (cnt == 1) & self.target).sum())
                if uniq == 0:
                    tot = int((cv & self.target).sum())
                    if best is None or tot < best:
                        best, bi = tot, i
            if bi < 0:
                break
            cl.pop(bi)
            covs.pop(bi)
        n_grid = len(cl)
        # vá chỗ hở: đặt đám ở điểm hở sâu nhất; không đặt được thì bỏ điểm đó khỏi vùng cần che
        target = self.target.copy()
        for _ in range(80):
            cov = np.any(covs, axis=0) if covs else np.zeros((self.gh, self.gw), bool)
            miss = target & ~cov
            if miss.sum() * G * G < 2500:
                break
            dm = ndimage.distance_transform_edt(miss)
            iy, ix = np.unravel_index(int(np.argmax(dm)), dm.shape)
            x, y = self.outward(float(self.px[iy, ix]), float(self.py[iy, ix]))
            c = self.new(x, y, *self.width_for(x, y))
            if c is None or not (self.cover(c) & miss).any():
                yy, xx = np.ogrid[0:self.gh, 0:self.gw]
                target &= (yy - iy) ** 2 + (xx - ix) ** 2 > (60 / G) ** 2
                continue
            cl.append(c)
            covs.append(self.cover(c))
        cov = np.any(covs, axis=0)
        miss = self.target & ~cov
        print(f"{self.key}: lưới giữ {n_grid}, vá thêm {len(cl) - n_grid}, tổng {len(cl)} đám; còn hở {int(miss.sum()) * G * G} px²")
        self.miss = miss
        return sorted(cl, key=lambda c: (-c[5], c[1]))


def prefab_clouds(path, W, H):
    """Vành mây đang có trong prefab (lớp "may"): [[x, y, w, lật, hình, tông]] px ảnh."""
    txt = open(path, encoding="utf-8").read()
    docs = re.split(r"^--- !u!(\d+) &(-?\d+).*$", txt, flags=re.M)
    names, rts, comps = {}, {}, {}
    for i in range(1, len(docs), 3):
        cls, fid, body = docs[i], docs[i + 1], docs[i + 2]
        if cls == "114":
            g = re.search(r"m_GameObject: \{fileID: (-?\d+)", body)
            if g:
                comps.setdefault(g.group(1), []).append((g.group(1), body))
        if cls == "1":
            m = re.search(r"m_Name: (.*)", body)
            names[fid] = m.group(1).strip() if m else ""
        elif cls == "224":
            g = re.search(r"m_GameObject: \{fileID: (-?\d+)", body)
            if g:
                rts[fid] = (g.group(1), body)
    layer = [f for f, (g, b) in rts.items() if names.get(g) == "may"]
    out = []
    if not layer:
        return out
    body = rts[layer[0]][1]
    kids = re.findall(r"- \{fileID: (-?\d+)\}", body.split("m_Children:")[1].split("m_Father")[0])
    for k in kids:
        if k not in rts:
            continue
        b = rts[k][1]
        pos = re.search(r"m_AnchoredPosition: \{x: ([-\d.e]+), y: ([-\d.e]+)", b)
        size = re.search(r"m_SizeDelta: \{x: ([-\d.e]+), y: ([-\d.e]+)", b)
        sc = re.search(r"m_LocalScale: \{x: ([-\d.e]+)", b)
        x, y = float(pos.group(1)) + W / 2, H / 2 - float(pos.group(2))
        tone = 1.0
        img = [bb for g2, bb in comps.get(rts[k][0], []) if "m_Sprite:" in bb]
        if img:
            m = re.search(r"m_Color: \{r: ([-\d.e]+)", img[0])
            if m:
                tone = float(m.group(1))
        out.append([x, y, float(size.group(1)), int(float(sc.group(1)) < 0), len(out) % 4, tone])
    return out


def island_pic(key, cfg, W, H):
    im = Image.open(cfg["img"]).convert("RGBA")
    if key == "casino":
        meta = json.load(open(cfg["art"], encoding="utf-8"))
        for k, v in meta["items"].items():
            if k.startswith("leu_"):
                continue
            p = os.path.join(ASSETS, "03 Art", "Casino", f"casino_ct_{k}.png")
            if os.path.exists(p):
                ct = Image.open(p).convert("RGBA").resize((int(v["x1"] - v["x0"]), int(v["y1"] - v["y0"])), Image.LANCZOS)
                im.alpha_composite(ct, (int(v["x0"]), max(0, int(v["y0"]))))
    return im


def render(isle, cl, pic, miss=None):
    x0, y0, x1, y1 = isle.reach
    pad = 120
    ox, oy = x0 - pad, y0 - pad
    Wc, Hc = int(x1 - x0 + 2 * pad), int(y1 - y0 + 2 * pad)
    tile = Image.open(os.path.join(ISL, "sanh_bien.png")).convert("RGBA").resize((512, 512))
    base = Image.new("RGBA", (Wc, Hc))
    for ty in range(0, Hc, 512):
        for tx in range(0, Wc, 512):
            base.paste(tile, (tx, ty))
    base.alpha_composite(pic, (int(-ox), int(-oy)))
    for x, y, w, f, a, t in cl:
        im = isle.arts[a].resize((max(2, int(w)), max(2, int(w * isle.aspects[a]))), Image.LANCZOS)
        if f:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        arr = np.asarray(im, np.float32).copy()
        arr[..., :3] *= t
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
        px, py = int(x - im.width / 2 - ox), int(y - im.height / 2 - oy)
        base.alpha_composite(im, (px, py)) if px >= 0 and py >= 0 else base.paste(im, (px, py), im)
    if miss is not None:
        red = np.zeros((isle.gh, isle.gw, 4), np.uint8)
        red[miss] = (255, 40, 40, 150)
        rim = Image.fromarray(red, "RGBA").resize((isle.gw * G, isle.gh * G), Image.NEAREST)
        base.alpha_composite(rim, (int(x0 - ox), int(y0 - oy)))
    d = ImageDraw.Draw(base)
    # ảnh đảo, vùng tới được (máy dài nhất / máy tính bảng), khung màn 18:9 khi kéo hết lên trên
    d.rectangle([-ox, -oy, isle.W - ox, isle.H - oy], outline=(255, 255, 0, 255), width=6)
    d.rectangle([x0 - ox, y0 - oy, x1 - ox, y1 - oy], outline=(255, 0, 255, 255), width=6)
    d.rectangle([0 - ox, -(BAR + PAD_TOP) - oy, isle.W - ox, -(BAR + PAD_TOP) + 2160 - oy], outline=(0, 90, 255, 255), width=4)
    for bx0, by0, bx1, by1 in isle.blocks:
        d.rectangle([bx0 - ox, by0 - oy, bx1 - ox, by1 - oy], outline=(255, 120, 0, 255), width=3)
    dx, dy = isle.dock
    d.ellipse([dx - 30 - ox, dy - 30 - oy, dx + 30 - ox, dy + 30 - oy], fill=(255, 0, 0, 255))
    return base.convert("RGB")


def main():
    ghi = "--ghi" in sys.argv
    arts = load_arts()
    data = {}
    rows = []
    for key, cfg in ISLES.items():
        isle = Isle(key, cfg, arts)
        cl = isle.build()
        pic = island_pic(key, cfg, isle.W, isle.H)
        old = prefab_clouds(cfg["prefab"], isle.W, isle.H)
        oldcov = np.any([isle.cover(c) for c in old], axis=0) if old else np.zeros((isle.gh, isle.gw), bool)
        print(f"  bản đang có: {len(old)} đám, hở {int((isle.target & ~oldcov).sum()) * G * G} px²")
        a = render(isle, old, pic, isle.target & ~oldcov)
        b = render(isle, cl, pic, isle.miss)
        sheet = Image.new("RGB", (a.width * 2 + 40, a.height), (255, 255, 255))
        sheet.paste(a, (0, 0))
        sheet.paste(b, (a.width + 40, 0))
        rows.append(sheet.resize((sheet.width // 4, sheet.height // 4), Image.LANCZOS))
        data[key] = {"w": isle.W, "h": isle.H,
                     "clouds": [[round(x, 1), round(y, 1), round(w, 1), int(f), int(a_), float(t)] for x, y, w, f, a_, t in cl]}
    sh = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + 20 * (len(rows) - 1)), (255, 255, 255))
    y = 0
    for r in rows:
        sh.paste(r, (0, y))
        y += r.height + 20
    sh.save(os.path.join(HERE, "xem_may_ria_dao.jpg"), quality=88)
    print("tờ soi", os.path.join(HERE, "xem_may_ria_dao.jpg"))
    if ghi:
        # mỗi đám một dòng
        parts = []
        for key, d in data.items():
            body = ",\n".join("   " + json.dumps(c) for c in d["clouds"])
            parts.append(f' "{key}": {{"w": {d["w"]}, "h": {d["h"]}, "clouds": [\n{body}\n ]}}')
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("{\n" + ",\n".join(parts) + "\n}\n")
        json.load(open(OUT, encoding="utf-8"))
        print("đã ghi", OUT)


if __name__ == "__main__":
    main()
