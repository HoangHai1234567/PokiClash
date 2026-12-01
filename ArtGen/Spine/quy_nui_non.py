# -*- coding: utf-8 -*-
"""Sơn Viên NHI (dạng 1 mới của `phu_van`, 2026-12-01). Người dùng: "làm dạng mới" (hai dạng đang chung rig quy_nui_1, chỉ khác cỡ), chọn
con gốc `monster_3421` (golem đá sừng, cùng họ 3612; tờ inbox/quy_nui_non_ung_vien.png) và tên "Sơn Viên Nhi / Sơn Viên". Dựng trên
tho5_dang2.py (nhánh dạng nhỏ như Sa Long Nhi): thư mục inbox/quy_nui_non/, gói gui_gpt/quy_nui_non/.
Xương, lưới, chuyển động gốc là của nhà phát hành game đó: chỉ dùng nội bộ, không đăng công khai.

    quy_nui_non.py ca_con            hình con gốc 3421 khung 0 idle → inbox/quy_nui_non/mau/goc_ca_con.png
    quy_nui_non.py slot              bảng slot
    quy_nui_non.py concept           gói concept lượt 1 (hai hướng A, B) → gui_gpt/quy_nui_non/luot_1_concept_<A|B>.txt + HUONG_DAN.md
    quy_nui_non.py so_goc <A|B>      chồng viền hình bóng con gốc lên concept, in IoU
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tho5 as T  # noqa: E402
import tho5_dang2 as D2  # noqa: E402

CODE = "quy_nui"
D2.NON[CODE] = dict(
    mon="monster_3421", ten="Sơn Viên",
    goc_en=("the original creature of the skeleton (a game reference), 1536x1024, white background: a squat stone golem seen from the front, "
            "a big round boulder body with a carved chest plate, a small dome head with two small red horns and one red eye, two huge dark "
            "curved horns rising from the shoulders, two arms made of separate floating stone RINGS (segments) ending in blocky fists held "
            "low at the left and the right, short stubby legs"),
    goc_vi=("Con gốc 3421 khung 0 idle: golem đá thấp mập nhìn thẳng, thân tảng đá tròn có tấm ngực khắc, đầu vòm nhỏ hai sừng đỏ một mắt đỏ, "
            "hai sừng đen cong lớn mọc trên vai, hai tay là các KHOANH ĐÁ RỜI xếp nối tới nắm đấm khối buông thấp hai bên, chân ngắn mập"),
)


def ca_con():
    return D2._voi_dat_non(T.ca_con, CODE)


def slot():
    return D2._voi_dat_non(T.slot, CODE)


CHUNG = [
    "THE CREATURE (from image 2, but YOUNG): the SAME species as image 2: a young STONE GORILLA built from big ROUNDED ROCK BLOCKS, the same "
    "warm beige-brown stone as image 2 (lighter on the faces turned to the viewer, darker brown on the faces turned away), dark brown earth "
    "#4E3B2C in the joints between the blocks, thick dark-brown ink outlines. NO red, NO purple, NO dark metal, NO carved signs, NO red spikes "
    "anywhere (all the red cones and red balls of image 1 are removed; the joints are plain dark brown earth).",
    "HEAD (in the place of the small dome head of image 1, a little BIGGER for a young one): NEW SHAPE: a young GORILLA face like image 2: a heavy "
    "rock brow ledge, two fierce narrow AMBER eyes #F6C443 (dark pupil, one small white dot each), a short broad muzzle, two TINY stone tusks "
    "pointing up from the lower jaw; on top a SMALL stone crown of three short blunt spikes (the young version of the crown of image 2). No dome, "
    "no red horns, no single red eye.",
    "ARMS: each arm is a short chain of ROUNDED STONE BLOCKS in the places of the rings of image 1, the blocks TOUCHING and overlapping a little so "
    "the arm reads as ONE solid stone arm (no floating rings, no gaps), ending in a big blocky stone FIST with chunky knuckles (like image 2, "
    "smaller), held low at the left and the right as in image 1.",
    "LEGS: short stubby stone legs with small round stone feet, in the places of image 1.",
]

HUONG = {
    "A": ("vai thành tảng đá tròn mọc mầm pha lê hổ phách; ngực mạch hổ phách mảnh chéo; khố da nhỏ",
          CHUNG + [
              "SHOULDERS: NEW SHAPE: the two big dark curved horns of image 1 are REMOVED; in their place each shoulder is a big ROUNDED BOULDER cap "
              "with TWO or THREE short stubby AMBER CRYSTAL BUDS #EFA330 (flat crystal faces with straight edges, one lighter face #FFD27A) growing "
              "up from it (young crystals that will grow into the amber vein of image 2). This is the accent of this design.",
              "BODY: the big round body is one smooth rounded boulder; the carved chest plate of image 1 becomes plain stone with ONE thin diagonal "
              "AMBER crystal vein #EFA330 across the chest (a thinner, shorter version of the vein of image 2). No glow.",
              "WAIST: the red spike under the body of image 1 becomes a small hanging flap of brown hide #8A5326 (the start of the loincloth of image 2).",
          ]),
    "B": ("vai thành sống đá lởm chởm như dãy núi nhỏ; ngực một mảnh pha lê hổ phách hình tim; không khố",
          CHUNG + [
              "SHOULDERS: NEW SHAPE: the two big dark curved horns of image 1 are REMOVED; in their place each shoulder carries a small jagged ROCK "
              "RIDGE of three short blunt stone peaks like a tiny mountain range (the same motif as the crown, rising up and a little outward). "
              "This is the accent of this design.",
              "BODY: the big round body is one rounded boulder; the carved chest plate of image 1 becomes plain stone with ONE big AMBER CRYSTAL "
              "chip #EFA330 set in the middle of the chest like a heart (flat crystal faces with straight edges, one lighter face #FFD27A), framed "
              "by a ring of darker stone. No glow.",
              "WAIST: the red spike under the body of image 1 becomes a small blunt stone knob (dark brown earth), no cloth.",
          ]),
}


def concept():
    from tho5_huong import REF, CON as HG
    c = D2.NON[CODE]
    G = D2.dat_non(CODE)
    gui = os.path.join(HERE, "gui_gpt", f"{CODE}_non")
    mau = os.path.join(G.MAU, "goc_ca_con.png")
    d2 = os.path.join(HERE, "inbox", f"{CODE}_1", "tai_ve", "L1_duyet.png")
    R = [(mau, c["goc_en"] + ". It is painted in a smooth digital cel style. Use it ONLY for the pose and the body plan; do NOT copy its "
          "shapes, its face, the outlines of its pieces, its details or its colours.", c["goc_vi"] + " (chỉ lấy DÁNG và chỗ các chi)"),
         (d2, "our APPROVED FINAL FORM of this hero (1536x1024, white background): a huge four-armed stone gorilla titan with a gorilla face, amber "
          "eyes, a three-spike stone crown and an amber crystal vein across the chest. The young form must be the SAME CHARACTER, younger and "
          "smaller, with TWO arms only: keep its species, its face, its colours and its materials. Do NOT copy its pose, its four arms or its "
          "body plan: those come from image 1.", "Sơn Viên dạng cuối đã duyệt (quy_nui_1/tai_ve/L1_duyet.png): giữ loài, mặt, màu, chất liệu")]
    R += [REF[k] for k in HG[CODE]["refs"]]
    plan = ("BODY PLAN (from image 1): a squat young golem seen from the FRONT, a big round body in the middle, the head on top in the middle, "
            "the two shoulders high at the left and the right, two arms hanging down beside the body with the fists low at the left and the "
            "right (the left fist a little lower), two short legs under the body.")
    hd = [f"# Gói GPT: Sơn Viên NHI (dạng 1 mới của `phu_van`), rig `{c['mon']}`", "",
          f"Con gốc của rig: `{c['mon']}` (game tham khảo, golem đá sừng cùng họ 3612). Ảnh mẫu 1 là hình con gốc: chỉ dùng trong máy, không "
          "đăng công khai.", "", "## Lượt 1: concept dạng nhỏ (2026-12-01)", "",
          "Người dùng: \"làm dạng mới\" (hai dạng Sơn Viên đang chung rig quy_nui_1, chỉ khác cỡ), chọn con gốc 3421 và tên \"Sơn Viên Nhi / "
          "Sơn Viên\". Claude đề xuất hai hướng, người dùng chọn.", "",
          "| Ảnh mẫu | Đường dẫn | Trông như thế nào |", "|---|---|---|"]
    hd += [f"| {i} | `{T.Wp(r)}` | {vi} |" for i, (r, _, vi) in enumerate(R, 1)]
    hd += [""]
    for k, (vi, design) in HUONG.items():
        out = os.path.join(G.TAI, f"L1_{k}.png")
        p = os.path.join(gui, f"luot_1_concept_{k}.txt")
        t = ["IMAGES (attached in this order; open each from its path):"]
        t += [f"image {i} = {T.Wp(r)}: {e}" for i, (r, e, _) in enumerate(R, 1)]
        t += ["", f"SAVE: save it as a PNG to {T.Wp(out)}",
              f"If a file with that name already exists, save as L1_{k}_2.png, L1_{k}_3.png ... in the same folder. Do not edit, move or delete "
              "any other file.", "",
              D2.task_non("the YOUNG FIRST FORM of our stone gorilla hero (image 2): a small, sturdy, fierce young stone gorilla that will one day "
                          "grow into the four-armed titan of image 2"), "", plan, "", "VERY SIMPLE DESIGN, FEW DETAILS: each piece one flat "
              "colour with at most one line of detail; no cracks, no pebbles, no moss, no runes.", "", "DESIGN:"] + [f"- {d}" for d in design]
        t += ["", T.style().replace("(images 2 and 3)", f"(images 2 to {len(R)})"), "",
              "MOOD: a cute but BATTLE-READY young pet creature in the style of a creature-collecting game (chunky, big eyes, few details): a "
              "determined, fierce little gorilla face, a ready-to-fight stance; not scary, not a smiling mascot.", "",
              "CANVAS: landscape 1536x1024, pure-white background (#FFFFFF), no ground line, no cast shadow; the character at about the same "
              "place and size as in image 1. No sparkles, no glints, no dust, no glow, no aura round the character, no smoke, no speed lines, "
              "no labels, no frame."]
        T.ghi(p, t)
        hd += [f"## Hướng {k}: {vi}", "", f"- File prompt: `{T.Wp(p)}`", f"- Ảnh lưu: `{T.Wp(out)}`", ""]
        print(p)
    hd += ["Gen: `py -3 -I ArtGen/Spine/gen.py <file prompt>` (Codex; hết hạn mức thì gen_magnific.py). Bản được chọn chép thành "
           "`L1_duyet.png`.", "", "Kiểm: cùng dáng đứng, cùng chỗ đầu, tay, chân như ảnh 1; mặt khỉ đột mắt hổ phách, vương miện ba gai nhỏ; tay là "
           "các khối đá chạm nhau (không khoanh rời); không đỏ, không tím, không gai đỏ; mọi chi dính thân; mắt có chấm trắng; nét bút mực "
           "rung, vân sáp, tô phẳng, không bóng; nền trắng tinh."]
    T.ghi(os.path.join(gui, "HUONG_DAN.md"), hd)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "ca_con":
        ca_con()
    elif cmd == "slot":
        slot()
    elif cmd == "concept":
        concept()
    elif cmd == "so_goc":
        D2._voi_dat_non(T.so_goc, CODE, sys.argv[2] if len(sys.argv) > 2 else "A")
    else:
        print(__doc__)
