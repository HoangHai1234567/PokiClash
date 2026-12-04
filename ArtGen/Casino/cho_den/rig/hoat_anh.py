# Clip của lão Quạ (Chợ Đen bản rig, 2026-12-04). Chạy sau dung_rig.py; viết lại mọi clip mỗi lần chạy.
#   idle   4 s lặp  thở (hông nhún, ngực phồng), liếc trái rồi liếc phải kiểu canh chừng (đầu ngó theo), chớp mắt, nhếch mép lúc liếc;
#                   vạt áo đung đưa nhẹ (sóng dọc chuỗi vạt), cà vạt + lông mũ phất
#   talk   1,2 s lặp  miệng mấp máy (đổi hình miệng), gật gù, nhún nhẹ (game lặp trong lúc bóng thoại hiện)
#   ban    1,6 s  bán được: nén lấy đà -> bật lên, hai tay hất vạt, híp mắt cười to -> đáp, rung cười -> về idle (sự kiện "ting")
#   lac_ao 1,3 s  giũ áo khi làm mới hàng: hai tay giật vạt lên xuống, vạt quất trễ theo (lò xo), liếc gian (sự kiện "doi")
#   che    1,4 s  chê (thiếu bi / hết hàng): lắc đầu, mắt chán, nhếch mép, ngả người
#   chao   1,8 s  vào màn: thu người nhắm mắt -> bật dậy hất tung vạt, mắt tròn, cười -> thả về, nghiêng đầu đắc ý (sự kiện "mo_ao")
# Hướng xoay: chuỗi vạt chĩa xuống (xoay dương = gấu sang phải); vai_t chĩa sang trái (xoay ÂM = tay nhấc lên), vai_p chĩa sang
# phải (xoay DƯƠNG = tay nhấc lên); đầu chĩa lên (xoay âm = cúi về phía mỏ).
# Chạy: py -3 -I hoat_anh.py
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ATOM = os.path.join(HERE, "atom")
sys.path.insert(0, HERE)
from atom_cli import CLI  # noqa: E402

CHAIN_T = ["vat_t1", "vat_t2", "vat_t3", "vat_t4"]
CHAIN_P = ["vat_p1", "vat_p2", "vat_p3", "vat_p4"]


def atom(*args, check=True):
    r = subprocess.run(CLI + list(args) + ["-p", ATOM], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout + r.stderr).strip()
    if check and r.returncode != 0:
        print(out[-2000:])
        raise SystemExit(f"atom {' '.join(args[:2])} lỗi")
    return out


def K(anim, target, *pts):
    """key <anim> <target> t:v[:curve] ... ; pts là (t, v) hoặc (t, v, curve)."""
    parts = []
    for p in pts:
        t, v = p[0], p[1]
        vs = f"{v[0]:g},{v[1]:g}" if isinstance(v, tuple) else (v if isinstance(v, str) else f"{v:g}")
        parts.append(f"{t:g}:{vs}" + (f":{p[2]}" if len(p) > 2 else ""))
    return f"key {anim} {target} " + " ".join(parts)


def hang(a, vt, k=0.85):
    """Vạt treo rủ theo trọng lực: đốt vạt đầu xoay ngược k lần góc vai (chuỗi là con của vai), lò xo cộng phần trễ sau.
    vt là khoá của vai_t; vai_p dùng mirror(vt) nên vat_p1 bù bằng +k * vt."""
    return [K(a, "vat_t1.rotate", *[(p[0], -p[1] * k) + tuple(p[2:]) for p in vt]),
            K(a, "vat_p1.rotate", *[(p[0], p[1] * k) + tuple(p[2:]) for p in vt])]


def mirror(pts):
    return [(p[0], -p[1]) + tuple(p[2:]) for p in pts]


def clip_idle():
    a = "idle"
    L = [f"anim.add {a} dur=4 loop=true"]
    L.append(K(a, "hip.translate", (0, (0, 0), "easeInOut"), (1, (0, -4), "easeInOut"), (2, (0, 0), "easeInOut"),
               (3, (0, -4), "easeInOut"), (4, (0, 0))))
    L.append(K(a, "nguc.scale", (0, (1, 1), "easeInOut"), (1, (0.985, 1.015), "easeInOut"), (2, (1, 1), "easeInOut"),
               (3, (0.985, 1.015), "easeInOut"), (4, (1, 1))))
    # liếc trái 1,05–1,85 rồi liếc phải 2,7–3,45: đầu ngó theo
    L.append(K(a, "head.translate", (0, (0, 0)), (0.9, (0, 0), "easeOut"), (1.12, (-6, 1), "easeInOut"), (1.8, (-6, 1), "easeInOut"),
               (2.02, (0, 0)), (2.55, (0, 0), "easeOut"), (2.78, (6, 0), "easeInOut"), (3.4, (6, 0), "easeInOut"), (3.62, (0, 0)),
               (4, (0, 0))))
    L.append(K(a, "head.rotate", (0, 0), (0.9, 0, "easeOut"), (1.12, 3.5, "easeInOut"), (1.8, 3, "easeInOut"), (2.02, 0),
               (2.55, 0, "easeOut"), (2.78, -3, "easeInOut"), (3.4, -2.5, "easeInOut"), (3.62, 0), (4, 0)))
    L.append(K(a, "mu.rotate", (0, 0), (1.0, 0, "easeOut"), (1.22, 1, "easeInOut"), (1.9, 0.6, "easeInOut"), (2.12, 0),
               (2.65, 0, "easeOut"), (2.88, -1, "easeInOut"), (3.5, -0.6, "easeInOut"), (3.72, 0), (4, 0)))
    L.append(K(a, "mat.attachment", (0, "mat_01"), (1.05, "mat_02"), (1.85, "mat_01"), (2.12, "mat_04"), (2.16, "mat_05"),
               (2.22, "mat_04"), (2.26, "mat_01"), (2.7, "mat_03"), (3.45, "mat_01"), (3.78, "mat_04"), (3.82, "mat_05"),
               (3.88, "mat_04"), (3.92, "mat_01")))
    L.append(K(a, "mieng.attachment", (0, "mieng_01"), (2.75, "mieng_08"), (3.42, "mieng_01")))
    # tay nhấc nhẹ theo nhịp thở
    L.append(K(a, "vai_t.rotate", (0, 0, "easeInOut"), (1, -0.8, "easeInOut"), (2, 0, "easeInOut"), (3, -0.8, "easeInOut"), (4, 0)))
    L.append(K(a, "vai_p.rotate", (0, 0, "easeInOut"), (1, 0.8, "easeInOut"), (2, 0, "easeInOut"), (3, 0.8, "easeInOut"), (4, 0)))
    L.append(f"anim.wave {a} bones={','.join(CHAIN_T)} prop=rotate amp=0.5 period=4 lag=0.08 growth=1.35 phase=0")
    L.append(f"anim.wave {a} bones={','.join(CHAIN_P)} prop=rotate amp=0.5 period=4 lag=0.08 growth=1.35 phase=0.35")
    L.append(f"anim.wave {a} bones=long1,long2 prop=rotate amp=2.5 period=2 lag=0.15 growth=1.4")
    L.append(f"anim.wave {a} bones=no prop=rotate amp=1.5 period=2 lag=0 phase=0.2")
    L.append(f"anim.loopfix {a}")
    return L


def clip_talk():
    a = "talk"
    L = [f"anim.add {a} dur=1.2 loop=true"]
    L.append(K(a, "mieng.attachment", (0, "mieng_02"), (0.1, "mieng_03"), (0.2, "mieng_02"), (0.3, "mieng_01"), (0.4, "mieng_03"),
               (0.5, "mieng_04"), (0.62, "mieng_02"), (0.72, "mieng_01"), (0.82, "mieng_03"), (0.95, "mieng_02"), (1.08, "mieng_01")))
    L.append(K(a, "mat.attachment", (0, "mat_01"), (0.84, "mat_04"), (0.88, "mat_05"), (0.93, "mat_04"), (0.97, "mat_01")))
    L.append(K(a, "head.rotate", (0, 0, "easeInOut"), (0.15, -2.5, "easeInOut"), (0.35, 1, "easeInOut"), (0.55, -2, "easeInOut"),
               (0.8, 1.5, "easeInOut"), (1.0, -1, "easeInOut"), (1.2, 0)))
    L.append(K(a, "head.translate", (0, (0, 0), "easeInOut"), (0.15, (2, -2), "easeInOut"), (0.35, (0, 1), "easeInOut"),
               (0.55, (2, -2), "easeInOut"), (0.8, (0, 1), "easeInOut"), (1.0, (1, -1), "easeInOut"), (1.2, (0, 0))))
    L.append(K(a, "hip.translate", (0, (0, 0), "easeInOut"), (0.3, (0, -3), "easeInOut"), (0.6, (0, 0), "easeInOut"),
               (0.9, (0, -3), "easeInOut"), (1.2, (0, 0))))
    L.append(f"anim.wave {a} bones={','.join(CHAIN_T)} prop=rotate amp=0.35 period=1.2 lag=0.08 growth=1.3")
    L.append(f"anim.wave {a} bones={','.join(CHAIN_P)} prop=rotate amp=0.35 period=1.2 lag=0.08 growth=1.3 phase=0.3")
    L.append(f"anim.spring {a} bones=long1,long2 stiffness=0.22 damping=0.45")
    L.append(f"anim.spring {a} bones=no stiffness=0.3 damping=0.5")
    L.append(f"anim.loopfix {a}")
    return L


def springs(a, chain_stiff=0.22, chain_damp=0.55):
    return [f"anim.spring {a} bones={','.join(CHAIN_T)} stiffness={chain_stiff} damping={chain_damp}",
            f"anim.spring {a} bones={','.join(CHAIN_P)} stiffness={chain_stiff} damping={chain_damp}",
            f"anim.spring {a} bones=long1,long2 stiffness=0.2 damping=0.4",
            f"anim.spring {a} bones=no stiffness=0.28 damping=0.45"]


def clip_ban():
    a = "ban"
    L = [f"anim.add {a} dur=1.6 loop=false"]
    L.append(K(a, "hip.translate", (0, (0, 0), "easeOut"), (0.14, (0, -12), "easeIn"), (0.3, (0, 18), "easeOut"),
               (0.46, (0, -6), "easeOut"), (0.62, (0, 2), "easeInOut"), (0.78, (0, -2), "easeInOut"), (0.94, (0, 1), "easeInOut"),
               (1.2, (0, 0))))
    L.append(K(a, "nguc.scale", (0, (1, 1)), (0.14, (0.94, 1.05), "easeIn"), (0.3, (1.06, 0.96), "easeOut"), (0.46, (0.97, 1.03)),
               (0.7, (1, 1))))
    vt = [(0, 0, "easeOut"), (0.14, 2, "easeIn"), (0.3, -8, "easeOut"), (0.5, -3, "easeInOut"), (0.72, -4, "easeInOut"),
          (1.0, -1, "easeInOut"), (1.3, 0)]
    L.append(K(a, "vai_t.rotate", *vt))
    L.append(K(a, "vai_p.rotate", *mirror(vt)))
    L += hang(a, vt)
    L.append(K(a, "head.rotate", (0, 0), (0.14, -3, "easeIn"), (0.3, 4, "easeOut"), (0.55, -2, "easeInOut"), (0.68, 2, "easeInOut"),
               (0.81, -2, "easeInOut"), (0.94, 1, "easeInOut"), (1.2, 0)))
    L.append(K(a, "mat.attachment", (0, "mat_01"), (0.14, "mat_06"), (1.18, "mat_01")))
    L.append(K(a, "mieng.attachment", (0, "mieng_08"), (0.14, "mieng_04"), (0.95, "mieng_02"), (1.2, "mieng_01")))
    L.append("event ban 0.22 ting")
    L += springs(a)
    return L


def clip_lac_ao():
    a = "lac_ao"
    L = [f"anim.add {a} dur=1.3 loop=false"]
    vt = [(0, 0, "easeInOut"), (0.1, 3, "easeInOut"), (0.22, -5, "easeInOut"), (0.34, 4, "easeInOut"), (0.46, -5, "easeInOut"),
          (0.58, 3, "easeInOut"), (0.7, -2, "easeInOut"), (0.84, 1, "easeInOut"), (1.0, 0)]
    L.append(K(a, "vai_t.rotate", *vt))
    L.append(K(a, "vai_p.rotate", *mirror(vt)))
    L += hang(a, vt)
    L.append(K(a, "hip.translate", (0, (0, 0)), (0.1, (0, -3)), (0.22, (0, 3)), (0.34, (0, -3)), (0.46, (0, 3)), (0.58, (0, -2)),
               (0.7, (0, 1)), (0.9, (0, 0))))
    L.append(K(a, "head.rotate", (0, 0, "easeOut"), (0.15, -2, "easeInOut"), (0.75, -2, "easeInOut"), (1.0, 0)))
    L.append(K(a, "mat.attachment", (0, "mat_03"), (0.95, "mat_01")))
    L.append(K(a, "mieng.attachment", (0, "mieng_08"), (0.95, "mieng_01")))
    L.append("event lac_ao 0.45 doi")
    L += springs(a, 0.2, 0.5)
    return L


def clip_che():
    a = "che"
    L = [f"anim.add {a} dur=1.4 loop=false"]
    L.append(K(a, "head.rotate", (0, 0, "easeOut"), (0.15, 4, "easeInOut"), (0.32, -4, "easeInOut"), (0.5, 3.5, "easeInOut"),
               (0.68, -3, "easeInOut"), (0.86, 1.5, "easeInOut"), (1.05, 0)))
    L.append(K(a, "head.translate", (0, (0, 0), "easeOut"), (0.15, (-3, 0), "easeInOut"), (0.32, (3, 0), "easeInOut"),
               (0.5, (-3, 0), "easeInOut"), (0.68, (2, 0), "easeInOut"), (0.86, (-1, 0), "easeInOut"), (1.05, (0, 0))))
    L.append(K(a, "bung.rotate", (0, 0, "easeOut"), (0.2, 2.5, "easeInOut"), (0.95, 2, "easeInOut"), (1.3, 0)))
    L.append(K(a, "mat.attachment", (0, "mat_08"), (1.15, "mat_01")))
    L.append(K(a, "mieng.attachment", (0, "mieng_05"), (0.55, "mieng_07"), (0.9, "mieng_05"), (1.2, "mieng_01")))
    L += springs(a)
    return L


def clip_chao():
    a = "chao"
    L = [f"anim.add {a} dur=1.8 loop=false"]
    L.append(K(a, "hip.translate", (0, (0, 0), "easeOut"), (0.25, (0, -14), "easeIn"), (0.42, (0, 20), "easeOut"),
               (0.6, (0, -5), "easeOut"), (0.8, (0, 1), "easeInOut"), (1.1, (0, 0))))
    L.append(K(a, "nguc.scale", (0, (1, 1)), (0.25, (0.93, 1.06), "easeIn"), (0.42, (1.07, 0.95), "easeOut"), (0.6, (0.98, 1.02)),
               (0.85, (1, 1))))
    vt = [(0, 0, "easeOut"), (0.25, 7, "easeIn"), (0.42, -10, "easeOut"), (0.62, -2, "easeInOut"), (0.85, -3, "easeInOut"), (1.2, 0)]
    L.append(K(a, "vai_t.rotate", *vt))
    L.append(K(a, "vai_p.rotate", *mirror(vt)))
    L += hang(a, vt)
    L.append(K(a, "head.rotate", (0, 0, "easeOut"), (0.25, -4, "easeIn"), (0.42, 3, "easeOut"), (0.7, 0, "easeInOut"),
               (0.95, 5, "easeInOut"), (1.4, 4, "easeInOut"), (1.75, 0)))
    L.append(K(a, "mat.attachment", (0, "mat_01"), (0.08, "mat_05"), (0.36, "mat_07"), (0.75, "mat_01")))
    L.append(K(a, "mieng.attachment", (0, "mieng_08"), (0.36, "mieng_04"), (0.8, "mieng_01")))
    L.append("event chao 0.36 mo_ao")
    L += springs(a, 0.2, 0.5)
    return L


CLIPS = {"idle": clip_idle, "talk": clip_talk, "ban": clip_ban, "lac_ao": clip_lac_ao, "che": clip_che, "chao": clip_chao}


def main():
    names = sys.argv[1:] or list(CLIPS)
    for ev in ("ting", "doi", "mo_ao"):
        atom("do", f"event.add {ev}", check=False)
    for n in names:
        atom("do", f"anim.del {n}", check=False)
        path = os.path.join(ATOM, "ops", f"clip_{n}.ops")
        open(path, "w", encoding="utf-8").write("\n".join(CLIPS[n]()) + "\n")
        out = atom("do", "-f", path)
        print(n, "|", out.splitlines()[-1][:200] if out else "")
    print(atom("lint", check=False)[-400:])


if __name__ == "__main__":
    main()
