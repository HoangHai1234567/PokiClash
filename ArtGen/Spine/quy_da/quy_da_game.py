# -*- coding: utf-8 -*-
"""QUỶ ĐÁ: khối `game` + chân dung cho bản xuất AtomSpine hai dạng; dạng 1 gộp thêm dạng 2 + clip `evolve`.

    py -3 -I ArtGen/Spine/quy_da/quy_da_game.py
        quy_da_2/export/quy_da_2.atomik -> out/quy_da_2.atomik + out/quy_da_2_portrait.png
        quy_da_1/export/quy_da_1.atomik (+ dạng 2) -> out/quy_da_1.atomik (có evolve) + out/quy_da_1_portrait.png

KHÔNG chép vào Assets (phiên chính làm khi vào game). Khối game như quai_npc_game.game nhưng cho tướng:
- attack: nắm đấm gần là xương `fly_nam` bay tới xương `far` → khai far + stay (tướng đứng yên, nắm đấm bay tới đối thủ thật).
- cast, skill: đứng tại chỗ (stay); hiệu ứng chiêu do lớp hạt trên sân vẽ. muzzle = mặt trước nắm đấm gần (`vo`) ở khung trúng cast.
Tiến hóa (khuôn game như quy_lava_1 / tinh_sat_1): atomik_dang.gop_tien_hoa thêm dạng 2 bản nhẹ (xương / slot `n_*`, ẩn sẵn) + clip
`evolve` 3,0 s (dạng 2 hiện lúc 1,1); phần dạng 1 của clip thay bằng clip `evolve_a` dựng trong AtomSpine (run dần, nứt sáng, vỡ vỏ văng
mảnh, hạt đá), rồi bỏ `evolve_a`. Cỡ dạng 2 trong rig gộp k_B = size2 / size1 × cao1 / cao2 (size trong heroes.json của suất thach_nhan).
"""
import copy
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SPINE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SPINE, "mo_xe"))
import atomik_dang as A  # noqa: E402

OUT = os.path.join(HERE, "out")
HIT = {"attack": 0.5, "cast": 0.8, "skill": 1.3}
IMPACT = {"1": {"attack": [0.06, 0.32, 0.08, ""], "cast": [0.07, 0.45, 0.07, ""], "skill": [0.12, 0.8, 0.14, ""]},
          "2": {"attack": [0.07, 0.4, 0.1, ""], "cast": [0.08, 0.55, 0.09, ""], "skill": [0.14, 0.95, 0.16, ""]}}
SIZE = {"1": 0.77, "2": 0.95}       # heroes.json thach_nhan (cong_da_1 / cong_da_2) lúc làm; đổi cỡ thì chạy lại
TB0, DUR = 1.1, 3.0


def src(f):
    return os.path.join(HERE, f"quy_da_{f}", "export", f"quy_da_{f}.atomik")


def height(J):
    return float(A.bounds(A.Pose(J).at(A.clip(J, "idle"), 0.0))[3])


def game_block(J, f):
    P = A.Pose(J).at(A.clip(J, "idle"), 0.0)
    B = A.bounds(P)
    clips = list(HIT)
    pt = A.Pose(J).at(A.clip(J, "cast"), HIT["cast"]).bone_pt(A.bi(J)["vo"])
    imp = IMPACT[f]
    J["game"] = {
        "fps": 25, "height": round(float(B[3]), 2), "hitClips": clips, "hitTimes": [HIT[c] for c in clips],
        "lunge": [], "stay": ["attack", "cast", "skill"], "far": ["attack"], "muzzle": [round(float(pt[0]), 1), round(float(pt[1]), 1)],
        "beam": 1.0, "beamStyle": "", "move": "move", "shadow": "shadow",
        "impactClips": clips, "impactStop": [imp[c][0] for c in clips], "impactShake": [imp[c][1] for c in clips],
        "impactPush": [imp[c][2] for c in clips], "impactFlash": [imp[c][3] for c in clips], "span": 0,
    }
    return P, B


def portrait(J, img, P, B, path):
    le = 0.06
    side = max(B[2] - B[0], B[3] - B[1]) * (1 + 2 * le)
    cx, cy = (B[0] + B[2]) / 2, (B[1] + B[3]) / 2
    box = (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
    A.render(J, img, P, box, 512 / side, ss=2).save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    # ---- dạng 2
    JB, imgB, verB = A.load(src("2"))
    P, B = game_block(JB, "2")
    p2 = os.path.join(OUT, "quy_da_2.atomik")
    A.save(p2, JB, imgB, max(verB, 3))
    portrait(JB, imgB, P, B, os.path.join(OUT, "quy_da_2_portrait.png"))
    print(f"{p2}: {os.path.getsize(p2) // 1024} KB, cao {B[3]:.0f}, game {json.dumps(JB['game'], ensure_ascii=False)}")
    # ---- dạng 1 + tiến hóa
    JA, imgA, verA = A.load(src("1"))
    hA, hB = height(JA), height(JB)
    kB = SIZE["2"] / SIZE["1"] * hA / hB
    nA_b, nA_s = len(JA["bones"]), len(JA["slots"])
    evA = copy.deepcopy(JA["anims"][A.clip(JA, "evolve_a")])
    img2 = A.gop_tien_hoa(JA, imgA, JB, imgB, kB, dur=DUR, tB0=TB0, nhe=0.6, than_A=None)
    ev = JA["anims"][A.clip(JA, "evolve")]
    ev["tls"] = evA["tls"] + [tl for tl in ev["tls"] if tl["bone"] >= nA_b]
    own = {x["slot"] for x in evA.get("sa") or []}
    ev["sa"] = [x for x in ev["sa"] if x["slot"] not in own] + evA.get("sa", [])
    ev["sk"] = (evA.get("sk") or []) + (ev.get("sk") or [])
    del JA["anims"][A.clip(JA, "evolve_a")]
    P, B = game_block(JA, "1")
    p1 = os.path.join(OUT, "quy_da_1.atomik")
    A.save(p1, JA, img2, max(verA, 3))
    portrait(JA, img2, P, B, os.path.join(OUT, "quy_da_1_portrait.png"))
    print(f"{p1}: {os.path.getsize(p1) // 1024} KB, cao {B[3]:.0f}, k_B {kB:.3f} (cao dạng 2 {hB:.0f}), "
          f"clip {[a['name'] for a in JA['anims']]}, atlas {img2.shape[1]}x{img2.shape[0]}")
    print(f"  game {json.dumps(JA['game'], ensure_ascii=False)}")


if __name__ == "__main__":
    main()
