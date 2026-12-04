# Mây phủ vùng boss chưa mở trên đảo vùng đất nhường vùng đã mở (người dùng 2026-12-04: "khi unlock từng section trong 1 đảo
# kim/mộc/... đảm bảo phần mây phải clear toàn bộ ở phần đó, kể cả các mây rìa để không che các mốc đánh").
# Vùng mở theo thứ tự 0, 1, 2...: lúc vùng j còn khoá thì mọi vùng < j có thể đã mở, nên mây của vùng j không được đè lên:
#   - đất các vùng < j (trường vùng của shader phác chì, Assets/03 Art/Baked/Islands/land_<hệ>_vung.png: R = vùng x 25, G = đất);
#   - mốc ải của các vùng < j (chấm trên đường từ bệ trước tới bệ của vùng) và thân tướng ở bệ các vùng đó.
# Đám phạm thì thu nhỏ / dời ra xa chỗ cấm (giữ hình, lật, tông), không còn chỗ thì bỏ; rồi vá chỗ hở mà mây cũ từng che (không
# lấp khe lộ rương bí ẩn, ghi chú bút chì). Vành mây quanh đảo (IslandAnim.Frame) chỉ đo, báo nếu che mốc.
# Ra tờ soi xem_may_vung_<hệ>.png cạnh file này: hàng trên trước, hàng dưới sau, mỗi ô một trạng thái "mở n vùng"; đỏ = đất / mốc
# vùng đã mở bị mây che.
# Chạy: py -3 -I may_vung_nhuong.py [--ghi] [--zone kim]; ghi xong trong Unity chạy menu "PokiClash/Nhập dữ liệu".
# Dựng lại mây vùng (may_mem_dao.py) thì chạy lại file này.
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from may_mem_dao import land_block_span  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ART = os.path.join(ROOT, "Assets", "03 Art", "Islands")
BAKED = os.path.join(ROOT, "Assets", "03 Art", "Baked", "Islands")
ZONES = os.path.join(ROOT, "Assets", "02 Data", "Json", "zones.json")
ANIM = os.path.join(ART, "island_anim.json")
ZONES_ALL = ["thuy", "hoa", "kim", "moc", "tho"]
K = 0.2            # px khung 1080 -> px tính
A_TOUCH = 0.2      # alpha mây từ đây coi là đè (chỗ cấm phải sạch tới mức này)
A_COVER = 0.5      # alpha mây từ đây coi là che kín
CHEST_W = 150      # ZoneSceneEggs.ChestW
TONES = [1.0, 0.955, 0.91]


def hero_h(size):
    return 480 if size >= 4 else 360  # ZoneSceneLand.LandHeroH


def zone_list(data):
    return data if isinstance(data, list) else data.get("zones", list(data.values()))


def flat4(c):
    if c and isinstance(c[0], list):
        return [list(x) for x in c]
    return [list(c[q:q + 4]) for q in range(0, len(c) - 3, 4)]


class Art:
    def __init__(self, names):
        self.ims = [Image.open(os.path.join(ART, n + ".png")).convert("RGBA") for n in names]
        self.cache = {}

    def patch(self, c, W, H):
        """alpha (mảng) và góc trên trái (px tính) của một đám [x, y, w, code]"""
        code = int(round(c[3]))
        ai = min((code >> 1) & 3, len(self.ims) - 1)
        w = max(2, int(round(c[2] * W * K)))
        key = (ai, w, code & 1)
        if key not in self.cache:
            im = self.ims[ai]
            r = im.resize((w, max(2, int(round(w * im.height / im.width)))), Image.BILINEAR)
            if code & 1:
                r = r.transpose(Image.FLIP_LEFT_RIGHT)
            self.cache[key] = (np.asarray(r, np.float32)[..., 3] / 255, r)
        a, r = self.cache[key]
        X, Y = int(round(c[0] * W * K - a.shape[1] / 2)), int(round(c[1] * H * K - a.shape[0] / 2))
        return a, X, Y, r


def clip(a, X, Y, shape):
    """phần patch nằm trong khung: (lát khung, lát patch) hoặc None"""
    sx0, sy0 = max(0, -X), max(0, -Y)
    sx1, sy1 = min(a.shape[1], shape[1] - X), min(a.shape[0], shape[0] - Y)
    if sx0 >= sx1 or sy0 >= sy1:
        return None
    return (slice(Y + sy0, Y + sy1), slice(X + sx0, X + sx1)), (slice(sy0, sy1), slice(sx0, sx1))


def paint_max(dst, a, X, Y):
    cl = clip(a, X, Y, dst.shape)
    if cl:
        np.maximum(dst[cl[0]], a[cl[1]], out=dst[cl[0]])


def rc(c):
    """đám mây đúng số sẽ ghi (làm tròn 4 chữ số), soát chỗ cấm trên chính số này"""
    return [round(float(c[0]), 4), round(float(c[1]), 4), round(float(c[2]), 4), int(c[3])]


def path_marks(land):
    """điểm trên đường theo vùng (px khung 1080, mỗi 30 px; vùng k = đoạn từ bệ k-1 tới bệ k như ZoneSceneLand.LandLayout) và khung
    thân tướng ở từng bệ"""
    W, H = land["size"]
    P = [(p[0] * W, p[1] * H) for p in land["path"]]
    d = [0.0]
    for i in range(1, len(P)):
        d.append(d[-1] + math.dist(P[i], P[i - 1]))
    L = d[-1]

    def at(s):
        for i in range(1, len(P)):
            if d[i] >= s:
                t = (s - d[i - 1]) / max(1e-6, d[i] - d[i - 1])
                return (P[i - 1][0] + (P[i][0] - P[i - 1][0]) * t, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * t)
        return P[-1]

    n = int(L / 2)
    Q = np.array([at(i * 2.0) for i in range(n)])
    along = []
    for h in land["habs"]:
        ax, ay = (h["road"][0] * W, h["road"][1] * H) if h.get("road") else (h["at"][0] * W, h["at"][1] * H)
        along.append(float(np.argmin((Q[:, 0] - ax) ** 2 + (Q[:, 1] - ay) ** 2)) * 2.0)
    pts = [[] for _ in land["habs"]]
    s = 0.0
    while s <= L:
        k = next((j for j, a in enumerate(along) if s <= a), len(along) - 1)
        pts[k].append(at(s))
        s += 30.0
    bodies = []
    for h in land["habs"]:
        hh = hero_h(h.get("size", 3))
        cx, cy = h["at"][0] * W, h["at"][1] * H
        bodies.append((cx - 0.27 * hh, cy - 0.9 * hh, cx + 0.27 * hh, cy + 0.08 * hh))
        # bảng tên cạnh bệ (ZoneNode, rộng 270; UnstackPlates có thể đổi bên nên tính cả hai bên)
        bodies.append((cx - 0.25 * hh - 300, cy - 90, cx + 0.25 * hh + 300, cy + 50))
    return pts, bodies


class Zone:
    def __init__(self, zid, land):
        self.zid, self.land = zid, land
        self.W, self.H = land["size"]
        self.shape = (int(self.H * K), int(self.W * K))
        base = land.get("cloud") or "may_mem_1"
        self.art = Art([f"may_mem_{i}" for i in range(1, 5)] if base.startswith("may_mem") else [base])
        fi = Image.open(os.path.join(BAKED, f"land_{zid}_vung.png")).convert("RGBA").resize(self.shape[::-1], Image.BILINEAR)
        fa = np.asarray(fi).astype(np.float32)
        # vùng của từng điểm đất (ngưỡng giữa dải mềm của shader: v < n - 0,5 là đã mở khi mở n vùng); biển -1
        self.sec = np.where(fa[..., 1] > 128, np.floor(fa[..., 0] / 25 + 0.5), -1).astype(np.int16)
        self.pts, self.bodies = path_marks(land)
        pp = land.get("pip", [104])
        self.pip = pp[0]
        self.pip_now = pp[1] if len(pp) > 1 else pp[0] * 1.25
        self.ns = len(land["secs"])
        yy, xx = np.mgrid[0:self.shape[0], 0:self.shape[1]]
        self.yy, self.xx = yy, xx

    def disc(self, m, x, y, r):
        X, Y, R = x * K, y * K, r * K
        y0, y1 = max(0, int(Y - R) - 1), min(self.shape[0], int(Y + R) + 2)
        x0, x1 = max(0, int(X - R) - 1), min(self.shape[1], int(X + R) + 2)
        if y0 < y1 and x0 < x1:
            m[y0:y1, x0:x1] |= (self.xx[y0:y1, x0:x1] - X) ** 2 + (self.yy[y0:y1, x0:x1] - Y) ** 2 <= R * R

    def marks_mask(self, upto):
        """mốc đường + thân tướng của các vùng < upto"""
        m = np.zeros(self.shape, bool)
        for i in range(min(upto, len(self.pts))):
            for x, y in self.pts[i]:
                x0, y0, x1, y1 = [int(v * K) for v in self.flag_box(x, y)]
                m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
            for b in self.bodies[2 * i:2 * i + 2]:
                x0, y0, x1, y1 = [int(v * K) for v in b]
                m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
        return m

    def forbid(self, j):
        return ((self.sec >= 0) & (self.sec < j)) | self.marks_mask(j)

    def eggs_mask(self):
        """khe lộ rương bí ẩn, ghi chú bút chì (dưới mây) của mọi vùng: mây sửa / vá không được lấp"""
        m = np.zeros(self.shape, bool)
        for s in self.land["secs"]:
            ch = s.get("chest")
            if ch and len(ch) >= 2 and ch[0] >= 0:
                self.disc(m, ch[0] * self.W, ch[1] * self.H, CHEST_W * 0.55)
            nt = s.get("note")
            if isinstance(nt, dict) and nt.get("w"):
                self.disc(m, nt["x"] * self.W, nt["y"] * self.H, nt["w"] * self.W * 0.45)
        return m

    def cover(self, secs_clouds, n):
        cov = np.zeros(self.shape, np.float32)
        for j in range(n, self.ns):
            for c in secs_clouds[j]:
                a, X, Y, _ = self.art.patch(c, self.W, self.H)
                paint_max(cov, a, X, Y)
        return cov

    def frame_cfg(self):
        anim = json.load(open(ANIM, encoding="utf-8"))
        return (anim.get("land_" + self.zid) or {}).get("frame")

    def frame_list(self, push=None, bob=False):
        """vành mây như IslandAnim.Frame.Tick (Unity: gốc dưới trái, y lên; băm float32 như Mathf), đổi ra toạ độ ảnh (y xuống):
        [(x, y, w, hình, tông, lật, cạnh)] px khung 1080. push: lùi thêm từng cạnh (trên, dưới, trái, phải; lần bề ngang mây);
        bob: dời mỗi đám vào trong hết biên độ nhấp nhô (0,03 / 0,02 bề ngang mây) để soát lúc mây trôi vào sâu nhất"""
        fr = self.frame_cfg()
        if not fr:
            return []
        push = push or fr.get("push") or [0, 0, 0, 0]
        L, H = float(self.W), float(self.H)
        cw = fr.get("s", 0.15) * L
        rows = fr.get("rows", [5, 2])
        per = fr.get("n", [16, 16])
        gap = fr.get("gap", 0.36)
        tones = fr.get("t") or [1.0]
        f32 = np.float32

        def hsh(seed, i):
            v = f32(math.sin(float(f32(f32(seed) * f32(12.9898)) + f32(f32(i) * f32(78.233)))))
            v = f32(v * f32(43758.547))
            return float(v - f32(math.floor(v)))

        out = []
        n = 0
        for row in range(max(rows[0], rows[1])):
            for side in range(4):
                if row >= (rows[0] if side < 2 else rows[1]):
                    continue
                count = per[0] if side < 2 else per[1]
                for k in range(count):
                    jx, jy = hsh(n, 1) - 0.5, hsh(n, 2) - 0.5
                    scale, flip = 0.85 + hsh(n, 3) * 0.3, hsh(n, 4) > 0.5
                    horiz = side < 2
                    span = (L if horiz else H) + 2 * cw
                    step = span / max(1, count - 1)
                    along = -cw + k * step + jx * step * 0.5
                    off = (0.04 + row * gap + push[side]) * cw + jy * cw * 0.12
                    if side == 0:
                        x, y = along, -off
                    elif side == 1:
                        x, y = along, H + off
                    elif side == 2:
                        x, y = -off, H - along
                    else:
                        x, y = L + off, H - along
                    if bob:
                        x += (0.03 * cw if side == 2 else -0.03 * cw if side == 3 else 0)
                        y += (0.02 * cw if side == 0 else -0.02 * cw if side == 1 else 0)
                    w = cw * scale * (1 + row * 0.12)
                    out.append((x, y, w, n % 4, tones[min(row, len(tones) - 1)], flip, side))
                    n += 1
        return out

    def frame_cover(self, push=None, bob=True, sides=(0, 1, 2, 3)):
        cov = np.zeros(self.shape, np.float32)
        for x, y, w, ai, t, flip, side in self.frame_list(push, bob):
            if side not in sides:
                continue
            a, X, Y, _ = self.art.patch([x / self.W, y / self.H, w / self.W, int(flip) + 2 * ai], self.W, self.H)
            paint_max(cov, a, X, Y)
        return cov

    def find_push(self):
        """lùi thêm ít nhất cho từng cạnh để vành mây (lúc trôi vào sâu nhất) không đè mốc ải, thân tướng nào"""
        old = list((self.frame_cfg() or {}).get("push") or [0, 0, 0, 0])
        res = []
        for side in range(4):
            got = None
            for v in [i * 0.02 for i in range(16)]:
                pu = list(old)
                pu[side] = v
                if self.marks_hidden(self.frame_cover(pu, True, (side,)), self.ns)[0] == 0:
                    got = round(v, 2)
                    break
            res.append(got if got is not None else 0.3)
        return res

    def overlap(self, c, F):
        a, X, Y, _ = self.art.patch(c, self.W, self.H)
        cl = clip(a, X, Y, self.shape)
        if not cl:
            return 0, None
        hit = (a[cl[1]] >= A_TOUCH) & F[cl[0]]
        return int(hit.sum()), (a, X, Y, cl, hit)

    def gain(self, c, T):
        a, X, Y, _ = self.art.patch(c, self.W, self.H)
        cl = clip(a, X, Y, self.shape)
        return 0 if not cl else int(((a[cl[1]] >= A_COVER) & T[cl[0]]).sum())

    def fix(self):
        """sửa mây từ vùng cuối về vùng 1; trả mây mới theo vùng và thống kê"""
        old = [flat4(s["clouds"]) for s in self.land["secs"]]
        new = [list(map(list, cs)) for cs in old]
        eggs = self.eggs_mask()
        stat = []
        for j in range(self.ns - 1, 0, -1):
            F0 = self.forbid(j)
            F = ndimage.binary_dilation(F0, iterations=1)  # chừa 1 px tính (5 px khung) để làm tròn số không lấn
            Fe = F | eggs
            dist_free = ndimage.distance_transform_edt(~F)  # khoảng cách tới chỗ cấm (px tính)
            gy, gx = np.gradient(dist_free)
            oldcov = self.cover(old, j)
            T = (oldcov >= A_COVER) & ~F
            ws = sorted(c[2] for c in old[j]) or [0.05]
            wmed = ws[len(ws) // 2]
            keep, moved, dropped, added = [], 0, 0, 0
            for c in new[j]:
                n_hit, info = self.overlap(c, F)
                if n_hit == 0:
                    keep.append(c)
                    continue
                a, X, Y, cl, hit = info
                hy, hx = np.nonzero(hit)
                cx, cy = c[0] * self.W * K, c[1] * self.H * K
                ox, oy = hx.mean() + X + cl[1][1].start, hy.mean() + Y + cl[1][0].start
                vx, vy = cx - ox, cy - oy
                if vx * vx + vy * vy < 1:
                    iy, ix = int(min(self.shape[0] - 1, max(0, cy))), int(min(self.shape[1] - 1, max(0, cx)))
                    vx, vy = gx[iy, ix], gy[iy, ix]
                ln = math.hypot(vx, vy) or 1.0
                vx, vy = vx / ln, vy / ln
                best, bscore = None, -1
                Wpx = c[2] * self.W * K
                for sc in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.42):
                    for d in (0.0, 0.08, 0.16, 0.25, 0.35, 0.5):
                        for rot in ((0.0,) if d == 0 else (0.0, 0.5, -0.5)):
                            ux = vx * math.cos(rot) - vy * math.sin(rot)
                            uy = vx * math.sin(rot) + vy * math.cos(rot)
                            nc = rc([(cx + ux * d * Wpx) / (self.W * K), (cy + uy * d * Wpx) / (self.H * K), c[2] * sc, c[3]])
                            if self.overlap(nc, Fe)[0]:
                                continue
                            score = self.gain(nc, T) * (1 - 0.15 * d)
                            if score > bscore:
                                best, bscore = nc, score
                if best is not None and bscore > 0.02 * (Wpx * Wpx * 0.3):
                    keep.append(best)
                    moved += 1
                else:
                    dropped += 1
            new[j] = keep
            # vá chỗ hở mây cũ từng che (lúc mở j vùng: mây các vùng >= j)
            newcov = self.cover(new, j)
            unc = T & (newcov < A_COVER)
            total = max(1, int(T.sum()))
            rng = np.random.default_rng(7 + 31 * j + ZONES_ALL.index(self.zid))
            tones = [int(c[3]) >> 3 for c in old[j]] or [0]
            for _ in range(60):
                if unc.sum() <= 0.004 * total:
                    break
                dm = ndimage.distance_transform_edt(unc)
                iy, ix = np.unravel_index(int(np.argmax(dm)), dm.shape)
                if dm[iy, ix] < 0.05 * wmed * self.W * K:
                    break
                x, y = ix / (self.W * K), iy / (self.H * K)
                ai = int(rng.integers(len(self.art.ims)))
                code = int(rng.random() < 0.5) + 2 * ai + 8 * int(rng.choice(tones))
                put = None
                for f in (1.2, 1.0, 0.8, 0.64, 0.5, 0.4, 0.32):
                    nc = rc([x, y, wmed * f, code])
                    if not self.overlap(nc, Fe)[0]:
                        put = nc
                        break
                if put is None:
                    r = max(2, int(dm[iy, ix]))
                    unc[max(0, iy - r):iy + r, max(0, ix - r):ix + r] = False
                    continue
                a, X, Y, _ = self.art.patch(put, self.W, self.H)
                cl = clip(a, X, Y, self.shape)
                if not cl or not (unc[cl[0]] & (a[cl[1]] >= A_COVER)).any():
                    r = max(2, int(dm[iy, ix]))
                    unc[max(0, iy - r):iy + r, max(0, ix - r):ix + r] = False
                    continue
                new[j].append(put)
                unc[cl[0]] &= ~(a[cl[1]] >= A_COVER)
                added += 1
            new[j].sort(key=lambda c: (int(c[3]) >> 3, c[1]))  # tông trắng (lớp sau) vẽ trước
            stat.append((j, len(old[j]), len(new[j]), moved, dropped, added, unc.sum() / total))
        return new, stat[::-1]

    def measure(self, secs_clouds, frame):
        """theo trạng thái mở n vùng (1..ns-1): px đất mở bị che, mốc bị che / tổng mốc; cuối: frame che mốc"""
        rows = []
        for n in range(1, self.ns):
            cov = np.maximum(self.cover(secs_clouds, n), frame)
            opened = (self.sec >= 0) & (self.sec < n)
            hid = int(((cov >= A_COVER) & opened).sum())
            mh, mt = self.marks_hidden(cov, n)
            rows.append((n, hid, int(opened.sum()), mh, mt))
        return rows

    def marks_hidden(self, cov, n):
        mh = mt = 0
        for i in range(n):
            for x, y in self.pts[i]:
                X, Y = int(x * K), int(y * K)
                if 0 <= Y < self.shape[0] and 0 <= X < self.shape[1]:
                    mt += 1
                    if self.mark_hit(cov, x, y):
                        mh += 1
            for b in self.bodies[2 * i:2 * i + 2]:
                x0, y0, x1, y1 = [int(v * K) for v in b]
                sub = cov[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
                mt += 1
                if sub.size and (sub >= 0.35).mean() > 0.02:
                    mh += 1
        return mh, mt

    def flag_box(self, x, y):
        """khung cờ ải đứng ở chân (x, y) px khung 1080 (LandFlag: chân lệch 0,3 / 0,14, khung 1,6 x 1,75 cỡ cờ; cỡ cờ đang đánh
        pipNow), thu vào chút cho sát hình cán + vải"""
        s = self.pip_now
        return (x - 0.42 * s, y - 1.48 * s, x + 1.05 * s, y + 0.22 * s)

    def mark_hit(self, cov, x, y):
        """cờ ải bị mây đè (alpha >= 0,35 trong khung cờ)"""
        x0, y0, x1, y1 = [int(v * K) for v in self.flag_box(x, y)]
        sub = cov[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
        return bool(sub.size and sub.max() >= 0.35)

    def tile(self, secs_clouds, n, frame_rgba, row):
        mp = Image.open(os.path.join(ART, self.land["art"] + ".png")).convert("RGBA").resize(self.shape[::-1], Image.BILINEAR)
        arr = np.asarray(mp).copy()
        lk = self.sec >= n
        g = arr[..., :3].mean(-1, keepdims=True)
        arr[lk, :3] = (g[lk] * 0.55 + 100).clip(0, 255).astype(np.uint8)
        im = Image.fromarray(arr, "RGBA")
        cov = np.zeros(self.shape, np.float32)
        for j in range(n, self.ns):
            for c in secs_clouds[j]:
                a, X, Y, r = self.art.patch(c, self.W, self.H)
                t = TONES[min(2, int(c[3]) >> 3)]
                rr = np.asarray(r, np.float32).copy()
                rr[..., :3] *= t
                im.alpha_composite(Image.fromarray(rr.clip(0, 255).astype(np.uint8), "RGBA"), (max(0, X), max(0, Y)),
                                   (max(0, -X), max(0, -Y)))
                paint_max(cov, a, X, Y)
        im.alpha_composite(frame_rgba[0])
        cov = np.maximum(cov, frame_rgba[1])
        opened = (self.sec >= 0) & (self.sec < n)
        hid = (cov >= A_COVER) & opened
        arr = np.asarray(im).copy()
        arr[hid] = (arr[hid] * 0.35 + np.array([255, 0, 0, 255]) * 0.65).astype(np.uint8)
        im = Image.fromarray(arr, "RGBA")
        dr = ImageDraw.Draw(im)
        r = self.pip * 0.5 * K
        for i in range(n):
            for x, y in self.pts[i]:
                X, Y = x * K, y * K
                h = 0 <= Y < self.shape[0] and 0 <= X < self.shape[1] and self.mark_hit(cov, x, y)
                dr.ellipse((X - 3, Y - 3, X + 3, Y + 3), fill=(255, 0, 0) if h else (0, 140, 255))
            x0, y0, x1, y1 = [v * K for v in self.bodies[2 * i]]
            dr.rectangle((x0, y0, x1, y1), outline=(0, 190, 0), width=2)
        dr.rectangle((0, 0, 360, 24), fill=(255, 255, 255))
        dr.text((5, 6), f"{self.zid} {'sau' if row else 'truoc'}: mo {n} vung", fill=(0, 0, 0))
        return im

    def frame_rgba(self, push=None):
        im = Image.new("RGBA", self.shape[::-1], (0, 0, 0, 0))
        cov = np.zeros(self.shape, np.float32)
        for x, y, w, ai, t, flip, side in self.frame_list(push, True):
            a, X, Y, r = self.art.patch([x / self.W, y / self.H, w / self.W, int(flip) + 2 * ai], self.W, self.H)
            if clip(a, X, Y, self.shape):
                rr = np.asarray(r, np.float32).copy()
                rr[..., :3] *= t
                im.alpha_composite(Image.fromarray(rr.clip(0, 255).astype(np.uint8), "RGBA"), (max(0, X), max(0, Y)),
                                   (max(0, -X), max(0, -Y)))
                paint_max(cov, a, X, Y)
        return im, cov

    def sheet(self, old, new, states, push_old, push_new):
        frs = [self.frame_rgba(push_old), self.frame_rgba(push_new)]
        tiles = []
        for row, sc in enumerate((old, new)):
            for n in states:
                t = self.tile(sc, n, frs[row], row)
                tiles.append(t.resize((t.width // 2, t.height // 2), Image.BILINEAR))
        cols = len(states)
        tw, th = tiles[0].size
        out = Image.new("RGB", (cols * tw + (cols - 1) * 6, 2 * th + 10), (255, 255, 255))
        for i, t in enumerate(tiles):
            out.paste(t.convert("RGB"), ((i % cols) * (tw + 6), (i // cols) * (th + 10)))
        p = os.path.join(HERE, f"xem_may_vung_{self.zid}.png")
        out.save(p)
        return p

    def sheet_all(self, secs_clouds, tag, push):
        fr = self.frame_rgba(push)
        tiles = []
        for n in range(1, self.ns):
            t = self.tile(secs_clouds, n, fr, 1)
            tiles.append(t.resize((t.width // 2, t.height // 2), Image.BILINEAR))
        cols = 3
        tw, th = tiles[0].size
        out = Image.new("RGB", (cols * tw + (cols - 1) * 6, math.ceil(len(tiles) / cols) * (th + 6)), (255, 255, 255))
        for i, t in enumerate(tiles):
            out.paste(t.convert("RGB"), ((i % cols) * (tw + 6), (i // cols) * (th + 6)))
        p = os.path.join(HERE, f"xem_may_vung_{self.zid}_{tag}.png")
        out.save(p)
        return p


def main():
    ghi = "--ghi" in sys.argv
    only = sys.argv[sys.argv.index("--zone") + 1] if "--zone" in sys.argv else None
    zones = [only] if only else ZONES_ALL
    txt = open(ZONES, encoding="utf-8").read()
    data = json.loads(txt)
    byid = {z.get("id"): z for z in zone_list(data) if isinstance(z, dict)}
    pushes = {}
    for zid in zones:
        land = byid[zid]["land"]
        z = Zone(zid, land)
        old = [flat4(s["clouds"]) for s in land["secs"]]
        push_old = list((z.frame_cfg() or {}).get("push") or [0, 0, 0, 0])
        push_new = z.find_push()
        frame_old, frame = z.frame_cover(push_old), z.frame_cover(push_new)
        before = z.measure(old, frame_old)
        new, stat = z.fix()
        after = z.measure(new, frame)
        print(f"== {zid}")
        for (j, no, nn, mv, dr, ad, left) in stat:
            print(f"  vùng {j}: {no} -> {nn} đám (sửa {mv}, bỏ {dr}, vá {ad}; chỗ mây cũ che còn hở {left * 100:.1f}%)")
        for b, a in zip(before, after):
            n = b[0]
            print(f"  mở {n} vùng: đất mở bị che {100 * b[1] / max(1, b[2]):5.2f}% -> {100 * a[1] / max(1, a[2]):5.2f}%;"
                  f" mốc bị che {b[3]}/{b[4]} -> {a[3]}/{a[4]}")
        # hiệu ứng rò qua mây (đom đóm, mắt boss...) của vùng j phải còn nằm trên mây lúc mở j vùng
        lost = []
        for j in range(1, z.ns):
            co, cn = z.cover(old, j), z.cover(new, j)
            for t in land["secs"][j].get("tease", []):
                X, Y = int(t["x"] * z.W * K), int(t["y"] * z.H * K)
                if 0 <= Y < z.shape[0] and 0 <= X < z.shape[1] and co[Y, X] >= A_COVER and cn[Y, X] < A_COVER:
                    lost.append((j, t.get("k"), round(t["x"], 3), round(t["y"], 3)))
        print(f"  hiệu ứng rò qua mây lộ ra khỏi mây: {lost}")
        fo, fm = z.marks_hidden(frame_old, z.ns), z.marks_hidden(frame, z.ns)
        print(f"  vành mây quanh đảo (lúc trôi vào sâu nhất) che mốc khi mở hết: {fo[0]}/{fo[1]} -> {fm[0]}/{fm[1]};"
              f" lùi thêm (trên, dưới, trái, phải) {push_old} -> {push_new}")
        print("  tờ soi:", z.sheet(old, new, [1, 2, 3, 5, 7, 9], push_old, push_new))
        if "--tung" in sys.argv:
            print("  từng trạng thái:", z.sheet_all(new, "sau", push_new))
        pushes[zid] = push_new
        if ghi:
            for s, cs in zip(land["secs"], new):
                if isinstance(s["clouds"], list) and s["clouds"] and not isinstance(s["clouds"][0], list):
                    s["clouds"] = [v for c in cs for v in c]
                else:
                    s["clouds"] = cs
            span = land_block_span(txt, zid)
            block = json.dumps(land, ensure_ascii=False, separators=(", ", ": "))
            txt = txt[:span[0]] + block + txt[span[1]:]
    if ghi:
        json.loads(txt)
        open(ZONES, "w", encoding="utf-8", newline="").write(txt)
        # vành mây: khoá frame.push của land_<hệ> (IslandAnim.Frame đọc); không cạnh nào phải lùi thì bỏ khoá
        raw = open(ANIM, "rb").read()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        anim = json.loads(raw.decode("utf-8"))
        for zid, pu in pushes.items():
            fr = (anim.get("land_" + zid) or {}).get("frame")
            if fr is None:
                continue
            if any(pu):
                fr["push"] = pu
            else:
                fr.pop("push", None)
        out = json.dumps(anim, ensure_ascii=False, indent=1)
        if out.replace("\n", nl) != raw.decode("utf-8"):
            open(ANIM, "w", encoding="utf-8", newline=nl).write(out)
        print("đã ghi zones.json (mây vùng), island_anim.json (frame.push); trong Unity chạy menu PokiClash/Nhập dữ liệu")


if __name__ == "__main__":
    main()
