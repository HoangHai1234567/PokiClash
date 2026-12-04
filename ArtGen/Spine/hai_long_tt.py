# -*- coding: utf-8 -*-
"""Clip thắng / thua ("win", "lose") cho cả ba dạng dòng Hải Long (2026-12-04, đặc tả thang_thua/DAC_TA.md).

Dạng 1, 2 (tm10.py) không dựng lại được trên máy này (inbox/tm10_<k>/rig/khop.json và tm10_2.json nằm trong rig/ không theo git), nên
hai clip viết THẲNG trên rig của file game (đọc xương từ .atomik, sinh timeline cùng định dạng; đặc tả mục 3 cho phép), dùng lại bộ
máy của hai_long.py (Track / ease, dây mềm `rope`, bám trễ `follow`, mí `lids`, nước toé `animate_fx`). Cùng mã chạy được trên rig vừa
dựng bằng script nguồn (`them_vao_rig`, hai_long.rig / tm10.rig gọi) nên dựng lại sau này vẫn còn hai clip.

Dựng lại tham số từng đầu từ dáng giây 0 của idle (xương thế giới): chỗ trồi E và hướng trồi (đoạn cổ chìm thẳng hàng), đường tâm cổ
R (E → các khớp nổi → gáy), góc tới gáy. Mỗi khung chỉ đạo diễn ĐẦU (dời, góc, độ há); cổ 14 đốt giải lại: đường cong = R + (Bezier
mới − Bezier nghỉ) cộng sóng uốn, lần ngược từ gáy mỗi bước đúng một đốt (cổ không giãn, phần thừa trượt xuống dưới mặt nạ nước).
Ở dáng nghỉ đường cong trùng R nên khung đầu / cuối win trùng khung 0 idle của file game; phần lò xo (râu, bờm, hàm thở) hoà về giá
trị idle 0 ở hai đầu clip. Lose lặp kín (mọi dao động tuần hoàn theo độ dài clip, râu chạy đà hai vòng, mép nối hoà về khung 0).

    py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/hai_long_tt.py <1|2|3|all> [--khong-ghep]
        đọc Assets/03 Art/Heroes/Forms/hai_long_<k>/hai_long_<k>.atomik (chỉ đọc), ghi file tạm thang_thua/dung/hai_long_<k>/
        hai_long_<k>_tt.atomik rồi ghép CHỈ hai clip vào thang_thua/ra/hai_long_<k>.atomik (ghep_clip.py)
Soi: hai_long_tt_kiem.py.
"""
import copy
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "mo_xe"))
import hai_long as HL  # noqa: E402

FPS = HL.FPS
NB, WB = HL.NB, HL.WB
EY = HL.CLIPY - 14          # độ cao chỗ trồi E (hai_long.head: E = (ex, CLIPY - 14))
WY = HL.WY                  # mặt nước cho nước toé
TT = os.path.join(HERE, "thang_thua")
ASSETS = os.path.normpath(os.path.join(HERE, "..", "..", "Assets", "03 Art", "Heroes", "Forms"))
KA, KB = 0.52, 0.42
JAW_SHUT = -2.5             # góc hàm khép (idle gốc dao động -23 .. -2; số âm hơn = há rộng hơn)


def diem_cham(H, dang):
    """đầu xoay thêm dang độ: (y đáy hàm = cằm, x của nó, y đáy cả hình đầu) so với gáy; không có hình hàm thì lấy cả đầu."""
    a = math.radians(dang)
    v = H["hj"] if H.get("hj") is not None else H["hv"]
    y = v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a)
    i = int(np.argmin(y))
    return float(y[i]), float(v[i, 0] * math.cos(a) - v[i, 1] * math.sin(a)), day_dau(H, dang)


def giu_duoi(bk, tv, idle0):
    """đuôi / khúc cuộn (con của than, bị mặt nạ nước cắt) không chìm theo thân: than hạ dưới mức idle 0 thì hai xương này bù lại,
    không lộ mép cắt phẳng ở chỗ không có sóng che; thân nhô lên thì đi theo."""
    th0 = float(np.atleast_1d(idle0.get(("than", "translate"), [0.0, 0.0]))[1])
    dy = np.maximum(0.0, th0 - np.asarray(tv, float))
    for nm in ("tail", "coil"):
        if nm not in bk.info["B"]:
            continue
        base = np.atleast_1d(idle0.get((nm, "translate"), [0.0, 0.0])).astype(float)
        bk.put(nm, "translate", np.stack([base[0] + 0 * dy, base[1] + dy], axis=1))


def day_dau(H, dang):
    """đáy (y nhỏ nhất) hình đầu + hàm so với gáy khi đầu xoay thêm dang độ so với dáng idle 0 (H["hv"]: đỉnh hình đầu, hệ thế giới,
    gốc ở gáy, lấy từ idle 0 của file game)."""
    a = math.radians(dang)
    v = H["hv"]
    return float((v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a)).min())
WAVE_K = HL.WAVE_K


# ---------------------------------------------------------------- 1. rig: xương chuẩn hoá, dáng idle 0, tham số từng đầu
def bones_atomik(J):
    return [dict(name=b["name"], parent=b["parent"], x=b["x"], y=b["y"], rot=b["rot"], sx=b["sx"], sy=b["sy"]) for b in J["bones"]]


def bones_sk(sk):
    idx = {b["name"]: i for i, b in enumerate(sk.bones)}
    return [dict(name=b["name"], parent=idx[b["parent"]] if b.get("parent") else -1, x=b.get("x", 0.0), y=b.get("y", 0.0),
                 rot=b.get("rotation", 0.0), sx=b.get("scaleX", 1.0), sy=b.get("scaleY", 1.0)) for b in sk.bones]


def idle0_atomik(J):
    """giá trị khoá giây 0 của clip idle trong file game: {(xương, kiểu): giá trị} (kiểu rotate / translate / scale)."""
    import atomik_dang as A
    c = next(a for a in J["anims"] if a["name"] == "idle")
    out = {}
    for tl in c["tls"]:
        nm = J["bones"][tl["bone"]]["name"]
        if tl["type"] == 0:
            out[(nm, "rotate")] = np.array([A.s1(tl["keys"], 0.0)])
        else:
            out[(nm, ("translate", "scale")[tl["type"] - 1])] = np.array(A.s2(tl["keys"], 0.0))
    alpha = {}
    for k in c.get("sa") or []:
        alpha[J["slots"][k["slot"]]["name"]] = A.s1(k["keys"], 0.0)
    return out, alpha


def idle0_clip(clip):
    """như idle0_atomik cho clip idle vừa nướng bằng hai_long (đường dựng lại)."""
    out = {}
    for b, tl in clip.bones.items():
        for kind, keys in tl.items():
            out[(b, kind)] = np.atleast_1d(np.array(keys[0][1], float))
    alpha = {s: v["alpha"][0][1] for s, v in clip.slots.items() if v.get("alpha")}
    return out, alpha


def world(BN, off=None):
    """ma trận thế giới (a, b, c, d, x, y) từng xương; off = {(tên, kiểu): giá trị} lệch cộng / nhân như AtomikPose.Sample."""
    W = np.zeros((len(BN), 6))
    for i, b in enumerate(BN):
        x, y, r, sx, sy = b["x"], b["y"], b["rot"], b["sx"], b["sy"]
        if off:
            if (b["name"], "rotate") in off:
                r += float(off[(b["name"], "rotate")][0])
            if (b["name"], "translate") in off:
                x += float(off[(b["name"], "translate")][0]); y += float(off[(b["name"], "translate")][1])
            if (b["name"], "scale") in off:
                sx *= float(off[(b["name"], "scale")][0]); sy *= float(off[(b["name"], "scale")][1])
        rad = math.radians(r)
        cs, sn = math.cos(rad), math.sin(rad)
        a, bb, c, d = cs * sx, -sn * sy, sn * sx, cs * sy
        p = b["parent"]
        if p < 0:
            W[i] = (a, bb, c, d, x, y)
            continue
        pa, pb, pc, pd, px, py = W[p]
        W[i] = (pa * a + pb * c, pa * bb + pb * d, pc * a + pd * c, pc * bb + pd * d, pa * x + pb * y + px, pc * x + pd * y + py)
    return W


def ang(Wr):
    return math.degrees(math.atan2(Wr[2], Wr[0]))


def heads_of(BN):
    return sorted({b["name"][1] for b in BN if len(b["name"]) == 3 and b["name"][0] == "n" and b["name"][2] == "0" and b["name"][1].isalpha()})


def dung_info(BN, idle0, height):
    """tham số từng đầu: từ dáng gốc (th0, J0 để tính khoá) và dáng idle 0 (đường tâm cổ, E, gáy, góc đầu: dáng nghỉ của clip)."""
    B = {b["name"]: i for i, b in enumerate(BN)}
    W0 = world(BN)
    Wi = world(BN, idle0)
    assert all(abs(W0[B["than"]][k] - v) < 1e-6 for k, v in enumerate((1, 0, 0, 1, 0, 0))), "xương than phải ở gốc (dời 0, xoay 0)"
    info = {"heads": {}, "height": height, "B": B, "BN": BN, "waves": [], "pieces": {}}
    for b in BN:
        nm = b["name"]
        if len(nm) >= 4 and nm[0] == "w" and nm[-1] in "ab" and nm[1:-1].isdigit() and BN[b["parent"]]["name"] == "song":
            info["waves"].append({"bone": nm})
    for hid in heads_of(BN):
        names = [f"n{hid}{i}" for i in range(NB)]
        hb = "h" + hid
        th0 = [ang(W0[B[n]]) for n in names]
        J0s = W0[B[names[0]]][4:6].copy()
        psi0s = ang(W0[B[hb]])
        Jw = np.array([Wi[B[n]][4:6] for n in names] + [Wi[B[hb]][4:6]])
        seg = float(np.mean(np.hypot(*np.diff(Jw, axis=0).T)))
        m = int(np.sum(Jw[:, 1] < EY))
        u = (Jw[m - 1] - Jw[0]) if m >= 2 else (Jw[1] - Jw[0])
        u = u / np.hypot(*u)
        E = Jw[0] + u * (EY - Jw[0][1]) / u[1]
        R = np.vstack([E[None], Jw[m:]])
        psi = ang(Wi[B[hb]])
        thi13 = ang(Wi[B[names[-1]]])
        Sh = math.hypot(Wi[B[hb]][0], Wi[B[hb]][2])
        wh = {}
        for tag in ("b", "f"):
            r0, r1 = BN[B[f"r{hid}{tag}0"]], BN[B[f"r{hid}{tag}1"]]
            assert BN[r0["parent"]]["name"] == hb
            wh[tag] = dict(lx=r0["x"], ly=r0["y"], rot0=r0["rot"], seg=r1["x"] * r0["sx"] * Sh, rest=r1["rot"])
        info["heads"][hid] = dict(id=hid, names=names, th0=np.array(th0), J0s=J0s, psi0s=psi0s, E=E, uE=u, R=R, H=Jw[-1].copy(), psi=psi,
                                  arr=thi13 - psi, seg=seg, Sh=Sh, wh=wh, below=m)
    return info


# ---------------------------------------------------------------- 2. giải cổ theo đầu
def _bez(E, P1, P2, H, t):
    t = t[:, None]
    return (1 - t) ** 3 * E + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t ** 2 * P2 + t ** 3 * H


def _walk(E, uE, curve, seg, n):
    """lần ngược từ gáy (điểm cuối curve) mỗi bước đúng một đốt; dưới E là đoạn thẳng theo hướng trồi (như hai_long.neck_joints)."""
    L = seg * n
    below = E - uE * np.linspace(L, 0, 80, endpoint=False)[:, None]
    line = np.vstack([below, curve])
    J = [line[-1].copy()]
    i = len(line) - 1
    for _ in range(n):
        p = J[-1]
        while i > 0 and np.hypot(*(line[i - 1] - p)) < seg:
            i -= 1
        if i == 0:
            q = p - uE * seg
        else:
            a, b = line[i], line[i - 1]
            lo, hi = 0.0, 1.0
            for _ in range(18):
                mm = (lo + hi) / 2
                if np.hypot(*(a + (b - a) * mm - p)) < seg:
                    lo = mm
                else:
                    hi = mm
            q = a + (b - a) * lo
        J.append(q)
    return np.array(J[::-1])


class Neck:
    def __init__(self, H):
        self.H = H
        self.t = np.linspace(0, 1, 160)
        R = H["R"]
        dl = np.hypot(*np.diff(R, axis=0).T)
        cum = np.concatenate([[0.0], np.cumsum(dl)])
        u = self.t * cum[-1]
        self.Rd = np.stack([np.interp(u, cum, R[:, 0]), np.interp(u, cum, R[:, 1])], axis=1)
        E, uE, H0 = H["E"], H["uE"], H["H"]
        d0 = float(np.hypot(*(H0 - E)))
        uH0 = np.array([math.cos(math.radians(H["psi"] + H["arr"])), math.sin(math.radians(H["psi"] + H["arr"]))])
        self.B0 = _bez(E, E + uE * d0 * KA, H0 - uH0 * d0 * KB, H0, self.t)

    def p2(self, Hp, psi):
        d = float(np.hypot(*(Hp - self.H["E"])))
        uH = np.array([math.cos(math.radians(psi + self.H["arr"])), math.sin(math.radians(psi + self.H["arr"]))])
        return Hp - uH * d * KB

    def joints(self, Hp, P2, wave=None):
        E, uE = self.H["E"], self.H["uE"]
        d = float(np.hypot(*(Hp - E)))
        B1 = _bez(E, E + uE * d * KA, P2, Hp, self.t)
        curve = self.Rd + B1 - self.B0
        if wave:
            amp, phs = wave
            dC = np.gradient(curve, axis=0)
            nrm = np.stack([-dC[:, 1], dC[:, 0]], axis=1)
            nrm /= np.maximum(1e-6, np.hypot(nrm[:, 0], nrm[:, 1]))[:, None]
            curve = curve + nrm * (amp * np.sin(math.pi * self.t) * np.sin(2 * math.pi * WAVE_K * self.t + phs))[:, None]
        return _walk(E, uE, curve, self.H["seg"], NB)


# ---------------------------------------------------------------- 3. diễn: khoá dày từng kênh rồi hoà mép, lược RDP
class Bake:
    """kênh dày (n khung, 30 khung/giây) của một clip; cuối cùng đổ vào HL.Clip (khoá RDP) để xuất như mọi clip của hai_long."""

    def __init__(self, name, D, info, loop):
        self.c = HL.Clip(name, D, info, loop=loop)
        self.D, self.n, self.ts, self.info, self.loop = D, self.c.n, self.c.ts, info, loop
        self.ch = {}

    def put(self, bone, kind, vals):
        v = np.asarray(vals, float)
        if v.ndim == 1:
            v = v[:, None]
        self.ch[(bone, kind)] = v

    def add(self, bone, kind, vals):
        v = np.asarray(vals, float)
        if v.ndim == 1:
            v = v[:, None]
        if (bone, kind) in self.ch:
            self.ch[(bone, kind)] = self.ch[(bone, kind)] + v
        else:
            self.put(bone, kind, v)

    def blend_edges(self, idle0, t0=0.22, t1=0.36):
        """win: hai đầu clip hoà về giá trị idle 0 của file game (kể cả kênh idle khoá mà clip này không khoá)."""
        keys = set(self.ch) | {k for k in idle0 if k[0] in self.info["B"]}
        ts = self.ts
        w = np.maximum(1 - np.clip(ts / t0, 0, 1), np.clip((ts - (self.D - t1)) / t1, 0, 1))
        w = w * w * (3 - 2 * w)
        for k in keys:
            dflt = np.array([1.0, 1.0]) if k[1] == "scale" else (np.zeros(1) if k[1] == "rotate" else np.zeros(2))
            tgt = np.atleast_1d(idle0.get(k, dflt))
            v = self.ch.get(k)
            if v is None:
                v = np.tile(dflt, (self.n, 1))
            self.ch[k] = v * (1 - w[:, None]) + tgt[None, :] * w[:, None]

    def close_loop(self, tb=0.3):
        """lose: mép cuối hoà về khung 0 của chính nó (vòng lặp kín tuyệt đối)."""
        nb = int(round(tb * FPS))
        for k, v in self.ch.items():
            for i in range(nb):
                f = self.n - nb + i
                w = HL.ease((i + 1) / nb, "io")
                v[f] = v[f] * (1 - w) + v[0] * w

    def finish(self):
        tol = {"rotate": 0.2, "translate": 0.45, "scale": 0.002}
        for (b, kind), v in sorted(self.ch.items()):
            dflt = 1.0 if kind == "scale" else 0.0
            if np.abs(v - dflt).max() < 1e-4:
                continue
            vv = v[:, 0] if v.shape[1] == 1 else v
            self.c.key(b, kind, self.ts, vv, tol[kind])
        return self.c


RATE_WH = 9.0              # độ / khung 30 (mỗi đốt râu)
HN_LIM = 8.0               # độ: đầu được xoay lệch đốt cổ cuối tối đa chừng này so với idle 0, phần dư cổ cong theo


def rate_limit(v, step, loop):
    """mỗi kênh đổi tối đa step mỗi khung; clip lặp: chạy hai vòng, lấy vòng sau (khớp vòng)."""
    v = np.asarray(v, float)
    n = len(v)
    src = np.vstack([v, v]) if loop else v
    out = src.copy()
    for i in range(1, len(src)):
        out[i] = out[i - 1] + np.clip(src[i] - out[i - 1], -step, step)
    return out[n:] if loop else out


def tremble(t, t0, t1, amp):
    """rung hai dáng đổi nhau mỗi 2 khung (giữ chiêu, gầm) trong [t0, t1], vào ra mềm."""
    if t < t0 or t > t1:
        return 0.0
    e = min(1.0, (t - t0) / 0.08, (t1 - t) / 0.08)
    return amp * e * (1 if int(round(t * FPS)) // 2 % 2 == 0 else -1)


def dien_dau(bk, tracks, wave_amp=0.0, sway=None, jaw_base=None, mane0=None, loop=False, hn_lim=None):
    """tracks[hid](t) -> (dx, dy, dgóc, há) của đầu so với dáng nghỉ (hệ xương than); sway(hid, t) -> (dx, dy, dgóc) cộng thêm.
    Ghi kênh: cổ (n<hid>0 dời + xoay, n<hid>1..13 xoay), đầu h<hid>, hàm j<hid>, râu r<hid><b|f>0..5 (dây mềm), bờm b<hid>0..1."""
    info = bk.info
    ts, n = bk.ts, bk.n
    dt = 1.0 / FPS
    out = {}
    for hid, H in info["heads"].items():
        tr = tracks.get(hid)
        vals = np.array([np.array(tr(t), float) if tr else np.zeros(4) for t in ts])
        if vals.shape[1] < 4:
            vals = np.hstack([vals, np.zeros((n, 4 - vals.shape[1]))])
        if sway:
            vals[:, :3] += np.array([sway(hid, t) for t in ts])
        Hp = H["H"] + vals[:, :2]
        psi = H["psi"] + vals[:, 2]
        nk = Neck(H)
        P2 = np.array([nk.p2(Hp[i], psi[i]) for i in range(n)])
        P2 = HL.follow(P2, 0.085, dt, n if loop else 0)
        th_all, J0 = [], []
        for i in range(n):
            wv = None
            if wave_amp:
                env = math.sin(math.pi * ts[i] / bk.D) ** 2
                wv = (wave_amp * env, 2 * math.pi * ts[i] / (2 * HL.TW) + (ord(hid) % 7) * 0.9 + 0.8)
            Jn = nk.joints(Hp[i], P2[i], wv)
            th_all.append([math.atan2(*(Jn[k + 1] - Jn[k])[::-1]) for k in range(NB)])
            J0.append(Jn[0])
        th_all = np.degrees(np.unwrap(np.array(th_all), axis=0))
        th0 = H["th0"]
        th_all += np.round((th0 - th_all[0]) / 360.0) * 360.0
        # đầu lệch so với đốt cổ cuối quá HN_LIM độ (so với dáng nghỉ) thì phần dư dồn vào 6 đốt cổ cuối (cổ cong theo đầu): chỗ nối
        # đầu – cổ của mảnh cắt từ concept không hở mép (lỗi Sa Long); gáy dời chút theo cổ cong
        Jr = nk.joints(H["H"], nk.p2(H["H"], H["psi"]))
        thr = math.degrees(math.atan2(*(Jr[NB] - Jr[NB - 1])[::-1]))
        r = (psi - th_all[:, -1]) - (H["psi"] - thr)
        r = (r + 180.0) % 360.0 - 180.0
        lim = HN_LIM if hn_lim is None else hn_lim
        e = r - np.clip(r, -lim, lim)
        for f, k in zip((0.06, 0.10, 0.14, 0.18, 0.24, 0.28), range(NB - 6, NB)):   # uốn đều 6 đốt cuối, không gập một khớp
            th_all[:, k:] += (e * f)[:, None]
        J0 = np.array(J0)
        names = H["names"]
        bk.put(names[0], "translate", J0 - H["J0s"])
        bk.put(names[0], "rotate", th_all[:, 0] - th0[0])
        for k in range(1, NB):
            bk.put(names[k], "rotate", (th_all[:, k] - th_all[:, k - 1]) - (th0[k] - th0[k - 1]))
        bk.put("h" + hid, "rotate", (psi - th_all[:, -1]) - (H["psi0s"] - th0[-1]))
        jb = jaw_base.get(hid, 0.0) if jaw_base else 0.0
        bk.put("j" + hid, "rotate", jb - vals[:, 3])
        # râu: dây mềm gốc ở mõm, trễ theo góc và vận tốc của đầu (như hai_long.animate_heads)
        cs_, sn_ = np.cos(np.radians(psi)), np.sin(np.radians(psi))
        for tag in ("b", "f"):
            w = H["wh"][tag]
            anc = Hp + np.stack([cs_ * w["lx"] - sn_ * w["ly"], sn_ * w["lx"] + cs_ * w["ly"]], axis=1) * H["Sh"]
            ph0 = (ord(hid) % 5) * 1.3 + (1.3 if tag == "b" else 0.0)
            wind = lambda tsec, i, ph0=ph0: np.array([HL.WIND * (i / WB) ** 1.5 * math.sin(2 * math.pi * tsec / HL.TW + ph0 - i * 0.6), 0.0])
            offs = HL.rope(anc, psi, [w["rot0"]] + [w["rest"]] * (WB - 1), w["seg"], loop, wind=wind)
            offs = rate_limit(offs, RATE_WH, loop)
            for k in range(WB):
                bk.put(f"r{hid}{tag}{k}", "rotate", offs[:, k])
        # bờm: trễ theo góc đầu, nảy theo vận tốc dọc
        vy = np.gradient(Hp[:, 1], dt)
        vx = np.gradient(Hp[:, 0], dt)
        if not loop:
            vy[0] = vx[0] = 0.0
        for k in range(2):
            lag = HL.follow(np.stack([psi, vy, vx], axis=1), 0.09 + 0.07 * k, dt, n if loop else 0)
            r = (lag[:, 0] - psi) * (0.55 + 0.35 * k) + lag[:, 1] * 0.007 * (1 + 0.6 * k)
            r += (2.2 + 1.8 * k) * np.sin(2 * math.pi * ts / (HL.TW / 2) + (ord(hid) % 5) * 1.1 - k * 1.1)
            base = mane0.get((hid, k), 0.0) if mane0 else 0.0
            bk.put(f"b{hid}{k}", "rotate", np.clip(base + r, -20, 20))
        out[hid] = dict(Hp=Hp, psi=psi, vals=vals)
    return out


def K(*rows):
    """khoá đầu: (giờ, dx, dy, dgóc, há, kiểu êm)."""
    return HL.Track([(r[0], tuple(r[1:5]), r[5] if len(r) > 5 else "io") for r in rows])


def K1(*rows):
    return HL.Track([(r[0], r[1], r[2] if len(r) > 2 else "io") for r in rows])


# ---------------------------------------------------------------- 4. biên đạo theo dạng
# Hệ đơn vị: số viết cho dạng 3 (cao 1100); dạng 1, 2 nhân G = cao / 1100 cho phần dời (góc, độ há giữ nguyên).
# Dạng 3: a (sau trái, cao), c (sau phải), b (trước trái, thấp), d (trước phải, thấp), k thủ lĩnh (giữa, cao nhất).
# Dạng 2: a (trái), d (phải, thấp), k thủ lĩnh. Dạng 1: một đầu k (chibi, "cổ" là cả thân).
FORM = {
    3: dict(
        chorus=["d", "b", "c", "a", "k"],                     # thứ tự gầm (dàn đồng ca: thấp trước, thủ lĩnh sau cùng, to nhất)
        roar={"d": 0.70, "b": 0.84, "c": 0.98, "a": 1.12, "k": 1.28},
        up={"d": 58, "b": 52, "c": 66, "a": 66, "k": 80},      # vươn lên (dời dọc, đơn vị dạng 3)
        open={"d": 42, "b": 40, "c": 44, "a": 44, "k": 52},
        slam="d", slam_t=1.60, slam_dy=-32, slam_dx=40, slam_up=56,   # đầu đập nước, giờ chạm; gáy hạ / dời ngang (thế giới, dự phòng khi thiếu hình đầu, số in ra từ lần dựng có hình đầu); vươn lấy đà
        droop={"a": (-10, -240, -32, 0), "c": (-4, -190, -32, 0), "b": (6, -70, -24, 0), "d": (4, -55, -24, 0), "k": (-14, -280, -34, 0)},
        look=("b", "k"),                                      # lose: đầu b ngó lên thủ lĩnh, thủ lĩnh liếc xuống
        than_up=44, than_down=-24,
    ),
    2: dict(
        chorus=["d", "a", "k"], roar={"d": 0.70, "a": 0.90, "k": 1.14},
        up={"d": 60, "a": 66, "k": 82}, open={"d": 42, "a": 44, "k": 52},
        slam="d", slam_t=1.60, slam_dy=-128, slam_dx=-123, slam_up=56,
        droop={"a": (-10, -135, -22, 0), "d": (4, -20, -16, 0), "k": (-14, -200, -24, 0)},   # sóng dạng 2 cao tới y 244: đầu cúi vẫn nhô trên ngọn sóng
        look=("a", "k"),
        than_up=28, than_down=-24,
    ),
    1: dict(
        chorus=["k"], roar={"k": 0.64}, up={"k": 40}, open={"k": 42},
        slam="k", slam_t=1.52, slam_dy=-178, slam_dx=-68, slam_up=24,
        droop={"k": (-10, -190, -30, 0)},
        look=None,
        than_up=12, than_down=-26,
        hn_lim=3.0,     # mảnh đầu dạng 1 (vá tay trong AtomSpine) hở khía dưới cằm khi đầu ngửa lệch thân: idle gốc cũng hở chút ở ~+5°
        tilt=0.6,       # thân dạng 1 là cả "cổ": mảnh thân (cck) chỉ chìm 60 dưới mặt nước, nhô / ngửa nhiều là lộ mép dưới, hở gáy
    ),
}


def form_of(info):
    n = len(info["heads"])
    return {1: 1, 3: 2, 5: 3}[n]


def clip_thang(info, idle0, alpha0=None):
    """win 2,4 s lặp: nén lấy đà (cổ cụp, thân chìm) → thân nhô khỏi mặt nước một nhịp, các đầu vươn lên lệch pha → lần lượt gầm như
    dàn đồng ca (hàm há quanh bản lề, rung hai dáng; thủ lĩnh sau cùng, há to nhất, lắc đầu) → một đầu vươn cao lấy đà rồi đập
    xuống mặt nước (cham_dat, nước toé) → nảy lên, mọi đầu về đúng khung 0 idle."""
    F = FORM[form_of(info)]
    G = info["height"] / 1100.0
    D = 2.4
    bk = Bake("win", D, info, loop=False)
    c = bk.c
    tracks = {}
    heads = list(info["heads"])
    slam, ts_ = F["slam"], F["slam_t"]
    than = K1((0, 0.0), (0.30, -18 * G), (0.66, F["than_up"] * G, "out"), (0.84, (F["than_up"] - 6) * G), (ts_ - 0.02, (F["than_up"] - 2) * G),
              (ts_ + 0.06, (F["than_up"] - 12) * G, "out"), (ts_ + 0.30, (F["than_up"] - 4) * G), (2.22, 0.0), (D, 0.0))
    than_v = np.array([float(than(t)[0]) for t in bk.ts])
    for idx, hid in enumerate(heads):
        H = info["heads"][hid]
        T = F["roar"][hid]
        up = F["up"][hid] * G
        op = F["open"][hid]
        lag = 0.04 * F["chorus"].index(hid)
        big = hid == "k"
        rows = [(0, 0, 0, 0, 0, "lin"), (0.30 + lag * 0.5, -12 * G, -40 * G, -9, 0, "io"),
                (min(0.36 + lag + 0.30, T - 0.14), 10 * G, up, 8, 2, "out")]
        # gầm: rụt nhẹ lấy hơi rồi chồm tới, hàm bung trong 0,1 s; giữ có rung; khép
        hold = 0.46 if (big and hid != slam) else 0.34
        tl_ = F.get("tilt", 1.0)
        rows += [(T - 0.12, -4 * G, up - 6 * G, 4 * tl_, 5, "io"), (T, 22 * G, up + 10 * G, (17 if not big else 20) * tl_, op, "out"),
                 (T + hold, 18 * G, up + 6 * G, (14 if not big else 16) * tl_, op - 4, "lin"), (T + hold + 0.16, 8 * G, up - 6 * G, 6 * tl_, 3, "io")]
        if hid == slam:
            # vươn cao lấy đà (ngửa ra sau), bổ xuống mặt nước trong 3 khung, khựng, nảy lên
            # gáy hạ sao cho đáy hình đầu + hàm chạm đúng mặt nước (lúc chạm) rồi ấn xuống 8 đơn vị (khựng), không lặn
            def low(dang, y_day, t):
                if H.get("hv") is not None:
                    yj, _, ya = diem_cham(H, dang)
                    return max(y_day - yj, y_day - 24 - ya) - float(than(t)[0]) - H["H"][1]
                return F["slam_dy"] - float(than(t)[0])
            dxs = F.get("slam_dx", 40 * G)
            if H.get("hv") is not None and info.get("water_x"):
                _, xo, _ = diem_cham(H, -14)
                wx0, wx1 = info["water_x"]
                mg = 0.10 * info["height"]
                dxs = float(np.clip(H["H"][0] + dxs + xo, wx0 + mg, wx1 - mg)) - H["H"][0] - xo
            slam_dx = dxs
            if H.get("hv") is not None:      # số dự phòng cho đường dựng lại (FORM slam_dy) lấy từ đây
                print(f"  {bk.c.name}: đầu {hid} đập nước, gáy hạ {low(-14, HL.CLIPY + 4, ts_) + float(than(ts_)[0]):.0f} (slam_dy dự phòng), dời ngang {dxs:.0f}")
            su = F["slam_up"] * G
            rows += [(ts_ - 0.30, -24 * G, up + su * 0.85, 24 * tl_, 6, "io"), (ts_ - 0.10, -30 * G, up + su, 28 * tl_, 8, "out"),
                     (ts_, dxs, low(-14, HL.CLIPY + 4, ts_), -14, 10, "in"), (ts_ + 0.12, dxs + 4 * G, low(-16, HL.CLIPY - 6, ts_ + 0.12), -16, 8, "lin"),
                     (ts_ + 0.34, 12 * G, up * 0.5, 6, 2, "out"), (D, 0, 0, 0, 0, "io")]
        else:
            rows += [(min(T + hold + 0.46, D - 0.25), 4 * G, up * 0.4, 3, 1, "io"), (D, 0, 0, 0, 0, "io")]
        rows = sorted(rows, key=lambda r: r[0])
        base = K(*rows)
        Tc = T
        if big:   # thủ lĩnh lắc đầu tự hào trong lúc gầm
            shake = lambda t, T=Tc: (0.0, 0.0, 5.0 * math.sin(2 * math.pi * (t - T - 0.12) / 0.32) * HL.ease((t - T - 0.12) / 0.08, "io") * (1 - HL.ease((t - T - 0.4) / 0.12, "io")), 0.0)
        else:
            shake = lambda t: (0.0, 0.0, 0.0, 0.0)
        tracks[hid] = (lambda t, base=base, Tc=Tc, hold=hold, shake=shake:
                       np.array(base(t), float) + np.array(shake(t)) +
                       np.array([tremble(t, Tc + 0.06, Tc + hold, 3.0 * G), tremble(t, Tc + 0.06, Tc + hold, 2.0 * G),
                                 tremble(t, Tc + 0.06, Tc + hold, 1.2), tremble(t, Tc + 0.06, Tc + hold, 2.5)]))
        c.events.append((T, "gam", hid))
        sk_ = [(0, (1, 1), "lin"), (T - 0.05, (1, 1), "lin"), (T, (1.07, 0.95), "out"), (T + 0.12, (0.98, 1.02), "io"), (T + 0.26, (1, 1), "io")]
        if hid == slam:   # khựng lúc đầu đập nước: dẹt ra rồi nảy
            sk_ += [(ts_ - 0.04, (1, 1), "lin"), (ts_, (1.13, 0.9), "out"), (ts_ + 0.08, (0.96, 1.04), "io"), (ts_ + 0.22, (1, 1), "io")]
        sc = HL.Track(sk_ + [(D, (1, 1), "lin")])
        bk.put("h" + hid, "scale", np.array([sc(t) for t in bk.ts]))
    c.events.append((ts_, "cham_dat", slam))
    sway = lambda hid, t: np.array([7.0 * G * math.sin(2 * math.pi * t / 1.2 + ord(hid)), 5.0 * G * math.sin(2 * math.pi * t / 0.8 + ord(hid) * 0.7),
                                    1.5 * math.sin(2 * math.pi * t / 1.2 + ord(hid) + 1.1)]) * math.sin(math.pi * t / D) ** 2
    jaw0 = {hid: float(idle0.get(("j" + hid, "rotate"), [0.0])[0]) for hid in heads}
    mane0 = {(hid, k): float(idle0.get((f"b{hid}{k}", "rotate"), [0.0])[0]) for hid in heads for k in range(2)}
    dien_dau(bk, {h: tracks[h] for h in heads}, wave_amp=10.0 * G, sway=sway, jaw_base=jaw0, mane0=mane0, loop=False, hn_lim=F.get("hn_lim"))
    bk.put("than", "translate", np.stack([0 * than_v, than_v], axis=1))
    giu_duoi(bk, than_v, idle0)
    if form_of(info) == 1:   # chóp đuôi (cộng lên aura): vẩy lên lúc gầm, quẫy mừng lúc nảy
        T = F["roar"]["k"]
        tl = K1((0, 0.0), (0.3, -4.0), (T, 12.0, "out"), (T + 0.5, 9.0), (ts_, -6.0, "out"), (ts_ + 0.3, 8.0), (2.1, 0.0), (D, 0.0))
        for i, nm in enumerate(["tail"] + [f"tail{k}" for k in range(1, HL.TB)]):
            dl = 0.05 * i
            # gốc đuôi xoay ít (cuống đuôi bị mặt nạ cắt ngoài dải sóng: xoay nhiều thì đường cắt phẳng dài ra), quẫy dồn ra các đốt ngoài
            v = np.array([float(tl(max(0.0, t - dl))[0]) for t in bk.ts]) * (0.25 if i == 0 else 0.7 + 0.12 * i)
            v += (4.0 + 1.5 * i) * np.sin(2 * math.pi * (bk.ts - 1.6) / 0.42 - i * 0.7) * np.array([HL.ease((t - ts_ - 0.15) / 0.1, "io") * (1 - HL.ease((t - 2.0) / 0.25, "io")) for t in bk.ts]) * (i > 0)
            bk.put(nm, "rotate", v)
    bk.blend_edges(idle0)
    c = bk.finish()
    # mắt: đầu đập nước nhắm nghiền lúc chạm; thủ lĩnh chớp một cái lúc về
    sched = {hid: [] for hid in heads}
    sched[slam].append((ts_ - 0.02, ts_ + 0.16))
    sched.setdefault("k", []).append((2.08, 2.18))
    HL.lids(c, {h: v for h, v in sched.items() if v})
    # nước: vũng nước dâng nhẹ lúc thân nhô lên; vòng sóng khi thân trồi, vương miện nước chỗ đầu đập, toé nhỏ chỗ thủ lĩnh gầm
    HL.animate_water(c, grow=lambda t: 1 + 0.06 * HL.ease((t - 0.45) / 0.25, "out") * (1 - HL.ease((t - 1.9) / 0.4, "io")))
    Hs = info["heads"][slam]
    xs = Hs["H"][0] + 120 * G
    if Hs.get("hv") is not None:     # x của cằm lúc chạm (đầu xoay thêm -14°, dời slam_dx)
        xs = Hs["H"][0] + slam_dx + diem_cham(Hs, -14)[1]
    wf = 1.0                         # vòng sóng không loang ra ngoài dải sóng (dạng 1 sóng hẹp)
    if info.get("water_x"):
        wf = float(np.clip((info["water_x"][1] - info["water_x"][0]) / 2 / (0.62 * info["height"]), 0.4, 1.0))
    sz = 1.0 * max(G, 0.75)
    c.fx += [(0.58, 0.0, WY - 30 * G, 1.1 * max(G, 0.7) * wf, "vong"), (ts_ + 0.01, xs, WY, sz * (0.6 + 0.4 * wf), "toe_nho"), (ts_ + 0.02, xs, WY, 0.6 * sz * wf, "vong"),
             (F["roar"]["k"] + 0.02, info["heads"]["k"]["E"][0] + 40 * G, WY, 0.7 * max(G, 0.8), "toe_nho")]
    if form_of(info) > 1:
        c.fx.append((0.62, info["heads"][F["chorus"][0]]["E"][0] + 20 * G, WY, 0.6 * max(G, 0.8), "toe_nho"))
    HL.animate_fx(c)
    return c


def clip_thua(info, idle0, alpha0=None):
    """lose 3,2 s lặp, cả vòng ở dáng xìu: các cổ rũ, đầu cúi sát mặt nước (lệch nhịp, mỗi đầu lắc buồn một pha riêng), hàm trễ; thở dài
    (hít lên, thân nổi lên một chút; thở ra sâu, thân chìm xuống, các đầu gục thêm, nhắm mắt) rồi nổi lại; một đầu ngóc lên ngó thủ
    lĩnh, thủ lĩnh liếc xuống. Dạng 1: thở dài, sụt sịt hai cái, ngước nhìn rồi gục lại, đuôi rũ."""
    fm = form_of(info)
    F = FORM[fm]
    G = info["height"] / 1100.0
    D = 3.2
    bk = Bake("lose", D, info, loop=True)
    c = bk.c
    heads = list(info["heads"])
    tracks = {}
    look = F["look"]
    order = sorted(heads, key=lambda h: (h != "k", h))
    for hid in heads:
        dx, dy, da, _ = F["droop"][hid]
        dr = (dx * G, dy * G, da, 0.0)
        lag = 0.06 * order.index(hid)
        inh = (dr[0] - 4 * G, dr[1] + 42 * G, dr[2] + 9, 7.0)                 # hít vào: ngóc lên chút, hé miệng
        exh = (dr[0] + 4 * G, dr[1] - 32 * G, dr[2] - 7, 2.5)                 # thở ra: gục sâu hơn, phù hơi
        rows = [(0, *dr, "lin"), (0.30 + lag, *dr, "io"), (0.95 + lag, *inh, "io"), (1.15 + lag, *inh, "lin"),
                (1.80 + lag, *exh, "io"), (2.05 + lag, *exh, "lin")]
        if look and hid == look[0]:
            lk = (dr[0] + 8 * G, dr[1] + 70 * G, dr[2] + 40, 0.0)
            rows += [(2.35, *lk, "io"), (2.80, lk[0], lk[1] - 4 * G, lk[2] - 3, 0.0, "lin"), (D, *dr, "io")]
        elif look and hid == look[1]:
            gl = (dr[0] - 16 * G, dr[1] - 10 * G, dr[2] - 7, dr[3])
            rows += [(2.45, *gl, "io"), (2.85, *gl, "lin"), (D, *dr, "io")]
        elif fm == 1:
            sn = (dr[0], dr[1] + 10 * G, dr[2] + 4, 1.5)
            pk = (dr[0] + 4 * G, dr[1] + 48 * G, dr[2] + 16, 0.0)
            rows += [(2.20, *dr, "io"), (2.27, *sn, "out"), (2.36, *dr, "in"), (2.46, *sn, "out"), (2.56, *dr, "in"),
                     (2.80, *pk, "io"), (2.95, pk[0], pk[1] - 4 * G, pk[2] - 2, 0.0, "lin"), (D, *dr, "io")]
        else:
            rows += [(D, *dr, "io")]
        rows = sorted(rows, key=lambda r: r[0])
        tracks[hid] = K(*rows)
    # lắc buồn chậm, mỗi đầu một pha (chu kỳ chia hết độ dài clip: vòng lặp kín)
    sway = lambda hid, t: np.array([6.0 * G * math.sin(2 * math.pi * t / 1.6 + ord(hid) * 1.3), 4.0 * G * math.sin(2 * math.pi * t / 3.2 + ord(hid) * 0.9),
                                    2.0 * math.sin(2 * math.pi * t / 1.6 + ord(hid) * 1.3 + 0.9)])
    jaw0 = {hid: info["heads"][hid].get("jaw_shut", JAW_SHUT) for hid in heads}   # khép miệng (góc khép nhất của idle dạng này)
    mane0 = {(hid, k): float(idle0.get((f"b{hid}{k}", "rotate"), [0.0])[0]) for hid in heads for k in range(2)}
    dien_dau(bk, tracks, wave_amp=6.0 * G, sway=sway, jaw_base=jaw0, mane0=mane0, loop=True, hn_lim=F.get("hn_lim"))
    td = F["than_down"] * G
    than = K1((0, td, "lin"), (0.35, td, "io"), (1.0, td + 14 * G, "io"), (1.2, td + 14 * G), (1.85, td - 22 * G, "io"), (2.1, td - 22 * G),
              (2.75, td, "io"), (D, td, "lin"))
    tv = np.array([float(than(t)[0]) for t in bk.ts])
    bk.put("than", "translate", np.stack([0 * tv, tv], axis=1))
    giu_duoi(bk, tv, idle0)
    if fm == 1:   # đuôi rũ, vẫy yếu một cái lúc ngước nhìn
        for i, nm in enumerate(["tail"] + [f"tail{k}" for k in range(1, HL.TB)]):
            base = -5.0 if i == 0 else -2.0
            v = base + (2.0 + 0.8 * i) * np.sin(2 * math.pi * bk.ts / 1.6 - i * 0.6)
            v = v - 4.0 * np.array([HL.ease((t - 1.3) / 0.5, "io") * (1 - HL.ease((t - 2.1) / 0.6, "io")) for t in bk.ts])
            bk.put(nm, "rotate", v)
    bk.close_loop()
    c = bk.finish()
    # mắt nhắm buồn lúc thở ra (lệch nhau), chớp chậm một lần; đầu ngó thì mở
    sched = {}
    for i, hid in enumerate(order):
        t0 = 1.22 + 0.07 * i
        sp = [(t0, 2.12 + 0.05 * i)]
        if hid in ("a", "c"):
            sp = [(0.0, 0.42 + 0.1 * i)] + sp + [(2.86 + 0.04 * i, D)]
        if fm == 1:      # nhắm suốt lúc thở ra và hai lần sụt sịt, mở lúc ngước nhìn
            sp = [(t0, 2.62)]
        elif look and hid == look[1]:
            sp.insert(0, (0.55, 0.66))
        sched[hid] = sorted(sp)
    HL.lids(c, sched)
    return c


# ---------------------------------------------------------------- 5. xuất: timeline .atomik, ghép vào file game
def to_anim(J, clip):
    """HL.Clip -> mục anims của .atomik (khoá thẳng; kiểu 0), cùng định dạng atomik.convert."""
    bi = {b["name"]: i for i, b in enumerate(J["bones"])}
    si = {s["name"]: i for i, s in enumerate(J["slots"])}
    tls, sal = [], []
    for b, tl in clip.bones.items():
        if b not in bi:
            continue
        for kind, keys in tl.items():
            ks = sorted(keys, key=lambda k: k[0])
            if kind == "rotate":
                flat = []
                for t, v in ks:
                    flat += [round(float(t), 5), round(float(np.atleast_1d(v)[0]), 4), 0, 0, 0, 0, 0]
                tls.append({"bone": bi[b], "type": 0, "keys": flat})
            else:
                flat = []
                for t, v in ks:
                    v = np.atleast_1d(v)
                    flat += [round(float(t), 5), round(float(v[0]), 4), round(float(v[1]), 4), 0] + [0] * 8
                tls.append({"bone": bi[b], "type": 1 if kind == "translate" else 2, "keys": flat})
    for s, tl in clip.slots.items():
        if s not in si:
            continue
        flat = []
        for t, v in sorted(tl["alpha"], key=lambda k: k[0]):
            flat += [round(float(t), 5), round(float(v), 4), 0, 0, 0, 0, 0]
        sal.append({"slot": si[s], "keys": flat})
    evs = [{"t": round(float(t), 5), "name": n, "s": str(s)} for t, n, s in sorted(clip.events)]
    return {"name": clip.name, "dur": round(float(clip.dur), 5), "tls": tls, "sk": [], "sa": sal, "ev": evs}


def them_vao_rig(sk, info_build, clips, height):
    """đường dựng lại (hai_long.rig / tm10.rig gọi): tính win / lose trên rig vừa dựng, idle 0 lấy từ clip idle vừa nướng."""
    idle = next(c for c in clips if c.name == "idle")
    idle0, alpha0 = idle0_clip(idle)
    BN = bones_sk(sk)
    info = dung_info(BN, idle0, height)
    for hid, H in info["heads"].items():
        ks = idle.bones.get("j" + hid, {}).get("rotate")
        if ks:
            H["jaw_shut"] = float(max(np.atleast_1d(v)[0] for _, v in ks))
    return [clip_thang(info, idle0, alpha0), clip_thua(info, idle0, alpha0)]


def lam(k, ghep=True):
    import atomik_dang as A
    src = os.path.join(ASSETS, f"hai_long_{k}", f"hai_long_{k}.atomik")
    J, img, ver = A.load(src)
    idle0, alpha0 = idle0_atomik(J)
    info = dung_info(bones_atomik(J), idle0, J["game"]["height"])
    for hid, H in info["heads"].items():
        print(f"  đầu {hid}: E ({H['E'][0]:.1f}, {H['E'][1]:.1f}) hướng {math.degrees(math.atan2(H['uE'][1], H['uE'][0])):.1f}, gáy ({H['H'][0]:.1f}, "
              f"{H['H'][1]:.1f}) góc {H['psi']:.1f}, tới gáy {H['arr']:.1f}, đốt {H['seg']:.1f}, {H['below']} khớp chìm")
    # tự kiểm: giải cổ ở dáng nghỉ phải ra đúng khớp idle 0
    for hid, H in info["heads"].items():
        nk = Neck(H)
        Jn = nk.joints(H["H"], nk.p2(H["H"], H["psi"]))
        Wi = world(info["BN"], idle0)
        Jt = np.array([Wi[info["B"][n]][4:6] for n in H["names"]] + [Wi[info["B"]["h" + hid]][4:6]])
        err = float(np.hypot(*(Jn - Jt).T).max())
        # đốt cổ dạng 1, 2 dài lệch nhau chút (giải dùng đốt trung bình): lệch < 1,5 đơn vị không thấy; mép clip vẫn hoà đúng idle 0
        print(f"  đầu {hid}: giải cổ ở dáng nghỉ lệch idle 0 {err:.2f}")
        assert err < 1.5, f"đầu {hid}: giải cổ ở dáng nghỉ lệch idle 0 {err:.2f}"
    # hình đầu + hàm (đỉnh lưới ở idle 0, gốc ở gáy) để đặt cú đập nước chạm đúng mặt nước
    P0 = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    import re
    wv = [V for s, a, V, al in P0.items() if re.match(r"^w\d+[ab]$", J["slots"][s]["name"])]
    if wv:
        wv = np.vstack(wv)
        info["water_x"] = (float(wv[:, 0].min()), float(wv[:, 0].max()))
        print(f"  dải sóng x {info['water_x'][0]:.0f} .. {info['water_x'][1]:.0f}")
    idle_c = A.clip(J, "idle")
    for tl in J["anims"][idle_c]["tls"]:
        nm = J["bones"][tl["bone"]]["name"]
        if tl["type"] == 0 and len(nm) == 2 and nm[0] == "j" and nm[1] in info["heads"]:
            info["heads"][nm[1]]["jaw_shut"] = float(max(tl["keys"][1::7]))
    for hid, H in info["heads"].items():
        own = {info["B"]["h" + hid], info["B"]["j" + hid]}
        V = [P0.verts(ai) for ai, at in enumerate(J["atts"]) if J["slots"][at["slot"]]["bone"] in own]
        V = np.vstack([v for v in V if v is not None and len(v)])
        H["hv"] = V - P0.w[info["B"]["h" + hid]][4:6]
        Vj = [P0.verts(ai) for ai, at in enumerate(J["atts"]) if J["slots"][at["slot"]]["bone"] == info["B"]["j" + hid]]
        Vj = [v for v in Vj if v is not None and len(v)]
        if Vj:
            H["hj"] = np.vstack(Vj) - P0.w[info["B"]["h" + hid]][4:6]
        print(f"  đầu {hid}: đáy đầu ở idle 0 y {H['H'][1] + day_dau(H, 0):.1f} (mặt nước {HL.CLIPY})")
    clips = [clip_thang(info, idle0, alpha0), clip_thua(info, idle0, alpha0)]
    J2 = copy.deepcopy(J)
    J2["anims"] = [a for a in J2["anims"] if a["name"] not in ("win", "lose")] + [to_anim(J, c) for c in clips]
    od = os.path.join(TT, "dung", f"hai_long_{k}")
    os.makedirs(od, exist_ok=True)
    tmp = os.path.join(od, f"hai_long_{k}_tt.atomik")
    # ghi giữ nguyên ảnh atlas gốc (byte PNG), chỉ JSON đổi
    import gzip
    import struct
    b = open(src, "rb").read()
    raw = gzip.decompress(b[6:])
    nj = struct.unpack("<i", raw[:4])[0]
    png = raw[4 + nj:]                                        # dài PNG (int32) + PNG, y nguyên
    jb = json.dumps(J2, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    open(tmp, "wb").write(b"ATMK" + struct.pack("<H", ver) + gzip.compress(struct.pack("<i", len(jb)) + jb + png, 9))
    for c in clips:
        nk = sum(len(v) for tl in c.bones.values() for v in tl.values())
        print(f"  {c.name}: {c.dur:.2f} s, {len(c.bones)} xương, {nk} khoá, sự kiện {[(round(t, 2), n, s) for t, n, s in sorted(c.events)]}")
    print("  file tạm:", tmp)
    if ghep:
        ra = os.path.join(TT, "ra", f"hai_long_{k}.atomik")
        r = subprocess.run([sys.executable, "-I", os.path.join(TT, "ghep_clip.py"), src, tmp, ra, "win", "lose"], capture_output=True, text=True, encoding="utf-8")
        print(" ", (r.stdout + r.stderr).strip())
    return tmp


if __name__ == "__main__":
    a = sys.argv[1:]
    ks = [1, 2, 3] if not a or a[0] == "all" else [int(a[0])]
    for k in ks:
        print(f"== hai_long_{k}")
        lam(k, ghep="--khong-ghep" not in a)
