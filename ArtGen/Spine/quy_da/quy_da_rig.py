# -*- coding: utf-8 -*-
"""QUỶ ĐÁ: sinh lệnh AtomSpine dựng rig từ mảnh đã cắt (quy_da_cat.py) → quy_da_<dạng>/rig.ops. Hai dạng chung khuôn xương, chung tên.

    py -3 -I ArtGen/Spine/quy_da/quy_da_rig.py 1     # rồi: atom do -f rig.ops -p ArtGen/Spine/quy_da/quy_da_1
    py -3 -I ArtGen/Spine/quy_da/quy_da_rig.py 2

Tay chân bay rời (kiểu spirit): mọi mảnh cứng, mỗi mảnh một xương, không lưới. Điểm xương suy từ hộp / tâm mảnh trong parts.json (toạ độ
thế giới x = px - OX, y = OY - py, y lên).
- Nắm đấm GẦN là xương `fly_nam` con của root: đòn đánh thường phóng nắm đấm bay như tên lửa; trong game (AolaActor.FarAtomik, clip khai
  `far`) xương fly* dời theo phần quãng đã bay từ chỗ xuất phát tới xương `far` (đặt chỗ đối thủ mặc định, 0,98 chiều cao trước mặt) →
  nắm đấm tới đúng đối thủ thật. Vì là con của root nên các clip khác tự khoá nhấp nhô.
- Nắm đấm xa, chân, đá vụn: con của `move`. Đầu con của thân. Dạng 2: hai giáp vai `vai_xa` / `vai_gan` con của thân (lắc trễ bằng
  anim.spring). `mieng` miệng, `vo` mặt trước nắm đấm gần (điểm va chạm đòn thường), `dat` đất trước mặt.
- Dạng 1: thêm 4 slot nứt sáng `nut_*` (quy_da_nut.py) ẩn sẵn (không attachment ở dáng gốc) cho clip tiến hóa.
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
FORM = sys.argv[1] if len(sys.argv) > 1 else "1"
D = os.path.join(HERE, f"quy_da_{FORM}")
P = json.load(open(os.path.join(D, "parts.json"), encoding="utf-8"))
OX, OY = P["origin"]
CW, CH = P["canvas"]
PT = {p["name"]: p for p in P["parts"]}


def geo():
    """điểm xương (px trên concept) suy từ mảnh"""
    h = PT["dau"]["bbox"]
    hw, hh = h[2] - h[0], h[3] - h[1]
    H = OY - h[1]
    c = lambda n: tuple(PT[n]["c"])  # noqa: E731
    ng = PT["nam_gan"]["bbox"]
    g = {
        "move": ((OX, OY), (OX, OY)),
        "than": (c("than"), (c("than")[0], c("than")[1] - 120)),
        "dau": (((h[0] + h[2]) / 2, h[3] - 0.075 * hh), ((h[0] + h[2]) / 2, h[3] - 0.075 * hh - 260)),
        "mieng": ((h[0] + 0.656 * hw, h[1] + 0.81 * hh), (h[0] + 0.656 * hw + 30, h[1] + 0.81 * hh)),
        "nam_xa": (c("nam_xa"), (c("nam_xa")[0] + 70, c("nam_xa")[1])),
        "chan_xa": (c("chan_xa"), (c("chan_xa")[0] + 60, c("chan_xa")[1])),
        "chan_gan": (c("chan_gan"), (c("chan_gan")[0] + 60, c("chan_gan")[1])),
        "dat": ((OX + 0.23 * H, OY), (OX + 0.23 * H + 40, OY)),
        "fly_nam": (c("nam_gan"), (c("nam_gan")[0] + 90, c("nam_gan")[1])),
        "vo": ((ng[2] - 16, c("nam_gan")[1]), (ng[2] + 24, c("nam_gan")[1])),
        "far": ((OX + 0.98 * H, OY), (OX + 0.98 * H + 40, OY)),
    }
    for n in PT:
        if n.startswith("da") and n[2:].isdigit():
            g[n] = (c(n), (c(n)[0] + 25, c(n)[1]))
        if n.startswith("vai"):
            g[n] = (c(n), (c(n)[0], c(n)[1] - 60))
    return g


PARENT = {"move": "root", "than": "move", "dau": "than", "mieng": "dau", "nam_xa": "move", "chan_xa": "move", "chan_gan": "move",
          "dat": "move", "fly_nam": "root", "vo": "fly_nam", "far": "root", "vai_xa": "than", "vai_gan": "than"}
ORDER = {"1": ["nam_xa", "da1", "chan_xa", "chan_gan", "than", "dau", "da3", "da2", "nam_gan"],
         "2": ["nam_xa", "da1", "vai_xa", "chan_xa", "chan_gan", "than", "dau", "vai_gan", "da3", "da2", "nam_gan"]}
SLOT_BONE = {"nam_gan": "fly_nam"}
NUT = ["dau", "than", "nam_gan", "nam_xa"]


def main():
    import math
    g = geo()
    names = ["move", "than", "dau", "mieng", "nam_xa", "chan_xa", "chan_gan"] + sorted(n for n in g if n.startswith("da") and n[2:].isdigit()) \
        + sorted(n for n in g if n.startswith("vai")) + ["dat", "fly_nam", "vo", "far"]
    out = [f"# rig quỷ đá dạng {FORM} — sinh bởi ArtGen/Spine/quy_da/quy_da_rig.py"]
    for name in names:
        a, b = g[name]
        x, y = a[0] - OX, OY - a[1]
        bx, by = b[0] - OX, OY - b[1]
        ln = math.hypot(bx - x, by - y)
        rot = math.degrees(math.atan2(by - y, bx - x)) if ln > 0.5 else 0
        out.append(f"bone.add {name} parent={PARENT.get(name, 'move')} x={x:.1f} y={y:.1f} rot={rot:.2f} len={max(ln, 1):.1f} world=true")
    for nm in ORDER[FORM]:
        p = PT[nm]
        out.append(f"part.add {nm} path=images/{nm}.png at={p['at'][0]},{p['at'][1]} canvas={CW},{CH} origin={OX},{OY} "
                   f"bone={SLOT_BONE.get(nm, nm)} mesh=false")
    if FORM == "1":
        for nm in NUT:
            p = PT[nm]
            out.append(f"part.add nut_{nm} path=images/nut_{nm}.png at={p['at'][0]},{p['at'][1]} canvas={CW},{CH} origin={OX},{OY} "
                       f"bone={SLOT_BONE.get(nm, nm)} mesh=false")
            out.append(f"slot.order nut_{nm} to=after:{nm}")
            out.append(f"slot.set nut_{nm} att=-")          # ẩn sẵn: không có hình ở dáng gốc, clip evolve bật bằng khoá attachment
    path = os.path.join(D, "rig.ops")
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"{len(out)} dòng -> {path}")


if __name__ == "__main__":
    main()
