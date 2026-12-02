# -*- coding: utf-8 -*-
"""Thiết Cưa (cua_xich, rig monster_3374): VẼ LẠI ĐẦU cả hai dạng (người dùng 2026-12-02: "đầu của tướng này ở cả 2 dạng xấu quá, xem lại con
gốc trong sword x staff và gen lại cho tôi phần đầu").

Soi (scratchpad, tờ cận đầu con gốc / D3 / B2): đầu con gốc đọc tốt vì dựng gọn: MỘT mũ trùm liền vuốt ra sau thành một mũi, mép trước sắc cắt
ngang phần trên con mắt to, mặt tròn trơn không mõm, chùm tinh thể gọn mọc sau mũ như vương miện. Bản của mình: mũ chồng nhiều khúc tròn (như cuộn
khăn), mõm thằn lằn dài có lỗ mũi, cột quặng thô; dạng 2 thêm bờm gai xám nhạt, mép răng cưa, sừng lưỡi liềm to → rối, khối đầu không ra hình.
Hướng mới: học CÁCH DỰNG đầu của con gốc (một mũ liền, mép trước sắc qua mắt, mặt tròn, vương miện sau), hình / màu là của mình (thép súng, gỉ
cam, quặng sắt). Hai phương án, mỗi phương án đủ hai dạng (dạng 2 là bản lớn, dữ hơn của cùng thiết kế):
  A "mũ thép vuốt": mũ liền vuốt ra sau một mũi, khấc nhíu mày, mặt tròn không mõm, miệng ngậm một nanh; ba tinh thể quặng xoè sau đầu.
  B "mào quặng": mũ tròn liền, mép trước khấc; một hàng gai quặng dọc đỉnh như mào; hàm bạnh hai nanh nhỏ chĩa lên.

    cua_xich_dau_moi.py goi    → gui_gpt/cua_xich_1/luot_5_dau_<A|B>.txt, gui_gpt/cua_xich_2/luot_3_dau_<A|B>.txt (+ mục HUONG_DAN.md)
Người dùng chọn A cho cả hai dạng (2026-12-02: "chọn A cho cả 2 dạng, làm tiếp đi") → concept mới: dạng 1 `L5_dauA.png`, dạng 2 `L3_dauA.png`
(chép thành `tai_ve/L1_duyet.png`; bản cũ giữ `L1_duyet_D3.png` / `L1_duyet_B2.png`). Mảnh đầu mới (rig gắn mỗi mảnh theo lưới part gốc nó
thay, cua_xich_rig.py): MŨ một mảnh `mai_truoc` (thay to_02; mũi vuốt sau nằm chỗ sừng cũ), MẶT `mat` (thay to_01, tròn, không mắt), TINH THỂ
`quang` (thay tofa, vẽ đủ chân khuất sau mũ). Bỏ đốt mai sau, sừng, tai xa (youerduo). Mắt giữ mảnh cũ (concept mới giữ đúng chỗ mắt: lòng mắt
tâm (800, 619) so với (800, 626)).
  - dạng 1: MŨ cắt thẳng từ concept (không gì che nó; GPT vẽ lại "đúng chỗ" hay lệch, memory manh-concept-quy-dang-goc); mặt, tinh thể có phần
    khuất → tờ GPT M_N2, M_N3 (ảnh mẫu = concept mới).
  - dạng 2: dùng chung xương / lưới với dạng 1, rig nhân tỉ lệ → mảnh vẽ đúng KHUNG mảnh dạng 1: ba tờ GPT M_N1 (mũ), M_N2, M_N3, ảnh 1 = concept
    mới dạng 1 (chỗ, cỡ), ảnh 2 = concept A dạng 2 (dáng, màu).
    cua_xich_dau_moi.py manh   → file prompt tờ mảnh gui_gpt/cua_xich_1/luot_6_manh_N*.txt, gui_gpt/cua_xich_2/luot_4_manh_N*.txt
    cua_xich_dau_moi.py cat <1|2>   cắt mảnh đầu mới vào inbox/cua_xich_<d>/manh/ (+ moi.json; bản cũ chép vào manh/_truoc_1202/)
Ảnh con gốc là của game tham khảo: chỉ dùng trong máy làm mẫu, không đăng công khai."""
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
IN1 = os.path.join(HERE, "inbox", "cua_xich_1")
IN2 = os.path.join(HERE, "inbox", "cua_xich_2")
GOC = os.path.join(IN1, "mau", "goc_ca_con.png")
CON1 = os.path.join(IN1, "tai_ve", "L5_dauA.png")
CON2 = os.path.join(IN2, "tai_ve", "L3_dauA.png")
MUC = "#2B2118"


def Wp(p):
    return os.path.normpath(p)


def ghi(p, lines):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


# phần chung của hai phương án (đầu mới thay MỌI mảnh đầu cũ)
GOC_E = ("the creature our rig is based on (another game's design, painted digitally), 1536x1024, white background. Study ONLY how its HEAD "
         "is CONSTRUCTED, because that head reads well at small size: ONE single sleek hood over the top and back of the head, a crisp front "
         "edge of the hood that cuts across the top of the big eye, a smooth round face below with no snout, and a tidy crown of crystals "
         "standing behind the hood. Do NOT copy its shapes, colours or crystals; our head is our own iron design described below.")

STYLE = ("the drawing style of image 1 (wobbly dark-brown ink outline #2B2118, visible coloured-pencil and crayon hatching, flat colours, "
         "no shading, no highlights except the one small white dot in the eye, no glow, no gradients)")

# phương án → (tên Việt, mô tả Việt, CHANGE dạng 1, CHANGE dạng 2)
KIEU = {
    "A": ("mũ thép vuốt", "một mũ liền vuốt ra sau một mũi, khấc nhíu mày, mặt tròn không mõm, miệng ngậm một nanh; ba tinh thể quặng xoè sau đầu",
          [
              "HOOD: ONE single smooth piece of dark gunmetal iron (the same dark grey as the tail housing), covering the top and the back of "
              "the head. Seen from the side it is a sleek wedge that sweeps BACKWARD and slightly up into ONE pointed tip at the upper left of "
              "the head (about where the old horn grew). Its FRONT EDGE is one crisp, gently curved line running from high at the back of the "
              "head, down across the TOP THIRD of the eye, to the front of the face, with a small downward NOTCH right above the eye (a fierce "
              "frown). A thin rust-orange (#C8642B) band lines the underside of that front edge. No segments, no bands, no bumps, no spikes "
              "on the hood.",
              "FACE: the pale grey face is a smooth ROUND ball: no snout, no nose, no muzzle. A short closed mouth line low on the right side "
              "of the face with ONE small white fang pointing down at its front corner. Keep the two short rust-orange war-paint marks on the "
              "cheek, below and left of the eye.",
              "ORE CROWN: behind the hood, a tidy fan of THREE sharp iron-ore crystals (flat-sided, pointed, dark iron grey with rust-orange "
              "tips), rising from the back of the head and leaning backward: the middle one tallest (about as tall as the hood), the two "
              "others shorter and spreading apart to each side of it. One ink line down the middle of each crystal for its edge, nothing "
              "else. They stay inside the area the old ore columns used, and their bases hide behind the hood.",
              "FAR SIDE: a thin sliver of the far side of the hood shows behind the head as a darker edge, so the head reads as one solid "
              "helmet. No second horn.",
          ],
          [
              "HOOD: ONE single smooth piece of dark gunmetal iron, bigger and sharper than a cub's: a sleek wedge covering the top and back "
              "of the head that sweeps BACKWARD into ONE long pointed tip at the upper left of the head (where the old left horn grew). Its "
              "FRONT EDGE is one crisp curved line from high at the back down across the TOP THIRD of the eye to the front of the face, with a "
              "deep downward V NOTCH right above the eye (an angry frown). A rust-orange (#C8642B) band lines the underside of that front "
              "edge. Along the hood's BACK edge (not the front) a row of four small, even saw teeth, the same dark iron. Nothing else on it.",
              "FACE: the pale grey face is a smooth ROUND ball: no snout, no nose, no muzzle. A short closed mouth line low on the right side "
              "of the face with TWO white fangs pointing down. Keep the two rust-orange war-paint marks on the cheek.",
              "ORE CROWN: behind the hood, a tidy fan of FIVE sharp iron-ore crystals (flat-sided, pointed, dark iron grey with bright "
              "rust-orange tips), rising from the back of the head and leaning backward: the middle one tallest (a bit taller than the "
              "hood), two medium ones beside it, two small ones at the outside, spreading like a crown. One ink line down the middle of each "
              "crystal, nothing else. Their bases hide behind the hood.",
              "FAR SIDE: a thin darker sliver of the far side of the hood shows behind the head, so the head reads as one solid helmet.",
          ]),
    "B": ("mào quặng", "mũ tròn liền, mép trước khấc; một hàng gai quặng dọc đỉnh như mào; hàm bạnh hai nanh nhỏ chĩa lên",
          [
              "HOOD: ONE single smooth piece of dark gunmetal iron (the same dark grey as the tail housing) shaped like a rounded helmet over "
              "the top and back of the head; at the back it ends in a SHORT blunt point. Its FRONT EDGE is one crisp line across the TOP "
              "THIRD of the eye with a small downward NOTCH right above the eye (a fierce frown). A thin rust-orange (#C8642B) band lines the "
              "underside of that front edge. No segments, no bands, no bumps.",
              "ORE CREST: ONE row of FOUR iron-ore crystal spikes stands along the top MIDLINE of the hood like a mohawk, from just behind the "
              "brow to the back point: the second from the front is the biggest, then they get smaller toward the back; all lean backward. "
              "Flat-sided, pointed, dark iron grey with rust-orange tips, one ink line down the middle of each. Their bases sit in the hood "
              "(no gap). No horn.",
              "FACE AND JAW: the pale grey face is a ROUND ball with no long snout and no nose. Its lower front edge is a short, blunt, "
              "slightly jutting JAW (an underbite) with TWO tiny white fangs pointing UP from the lower lip, like a tough little bulldog. "
              "Keep the two short rust-orange war-paint marks on the cheek, below and left of the eye.",
              "FAR SIDE: a thin darker sliver of the far side of the hood shows behind the head.",
          ],
          [
              "HOOD: ONE single smooth piece of dark gunmetal iron shaped like a rounded helmet over the top and back of the head, bigger and "
              "heavier than a cub's; at the back it ends in a short, strong point. Its FRONT EDGE is one crisp line across the TOP THIRD of "
              "the eye with a deep downward V NOTCH right above the eye (an angry frown). A rust-orange (#C8642B) band lines the underside of "
              "that front edge. No segments, no bands, no bumps.",
              "ORE CREST: ONE row of FIVE big iron-ore crystal spikes stands along the top MIDLINE of the hood like a mohawk, from just behind "
              "the brow to the back point: the second from the front is the biggest (taller than the hood), then smaller toward the back; "
              "all lean backward. Flat-sided, pointed, dark iron grey with bright rust-orange tips, one ink line down the middle of each. "
              "Their bases sit in the hood (no gap). No horns.",
              "FACE AND JAW: the pale grey face is a ROUND ball with no long snout and no nose. Its lower front edge is a strong, jutting "
              "underbite JAW with TWO white fangs pointing UP from the lower lip, bigger than a cub's. Keep the two rust-orange war-paint "
              "marks on the cheek.",
              "FAR SIDE: a thin darker sliver of the far side of the hood shows behind the head.",
          ]),
}

# dạng: (thư mục inbox, thư mục gói, tên file prompt, ảnh nháp, mô tả ảnh 1, những thứ phải bỏ, những thứ giữ)
DANG = {
    1: (IN1, "cua_xich_1", "luot_5_dau", os.path.join(IN1, "tai_ve", "L1_duyet.png"),
        "OUR HERO (cub form), 1536x1024, white background: a wild little iron beast facing right, one big amber slit-pupil eye, small "
        "clawed paws, a ring-pull cord on the belly, a pale grey round body, two dark legs (the near thigh ribbed), and a tail with an "
        "oblong housing plate, a hub with a thin rusty ring and a toothed disc. Its HEAD is the part we redraw: KEEP everything else of it.",
        "the stacked rounded shell bands over the head, the hooked horn at the upper left, the muzzle with its nostril and fang, the three "
        "ore columns and the small ore lump behind the head",
        "the whole tail (oblong housing plate, hub with its thin rusty ring, disc with 8 square pale teeth); the body; both legs and the "
        "ribbed near thigh; both paws with their claws; the ring of the pull cord under the left paw and its short cord down to a hole low "
        "on the belly"),
    2: (IN2, "cua_xich_2", "luot_3_dau", os.path.join(IN2, "tai_ve", "L1_duyet.png"),
        "OUR HERO (evolved form, bigger and tougher), 1536x1024, white background: a wild iron beast facing right, one big amber "
        "slit-pupil eye, clawed paws with long claws, a ring-pull cord on the belly, a body of two armour plates, two strong dark legs, and "
        "a big tail with an oblong housing plate, a hub and a toothed disc with rust-orange teeth. Its HEAD is the part we redraw: KEEP "
        "everything else of it.",
        "the shell bands with saw-tooth edges over the head, the two big crescent horns, the spiky pale fur collar around the head and "
        "neck, the snout with its nostril and two fangs, the three ore bars behind the head",
        "the whole tail (oblong housing plate, hub, disc with rust-orange teeth); the body with its two armour plates; both legs; both "
        "paws with their long claws; the ring of the pull cord and its short cord down to a hole low on the belly"),
}


def goi():
    for d, (inbox, gui_ten, ten_luot, nhap, nhap_e, bo, giu) in DANG.items():
        gui = os.path.join(HERE, "gui_gpt", gui_ten)
        tai = os.path.join(inbox, "tai_ve")
        R = [(nhap, nhap_e, f"Concept dạng {d} đã duyệt (1536×1024, nền trắng; cả con, nhìn sang phải): giữ mọi thứ trừ đầu"),
             (GOC, GOC_E, "Hình con gốc 3374 (1536×1024, nền trắng, vẽ số): chỉ học CÁCH DỰNG đầu (một mũ liền, mép trước sắc qua mắt, mặt "
                          "tròn, vương miện sau), không chép hình")]
        hd_p = os.path.join(gui, "HUONG_DAN.md")
        hd = open(hd_p, encoding="utf-8").read().rstrip("\n").split("\n") if os.path.exists(hd_p) else []
        moc = f"## Đầu mới ({ten_luot}, 2026-12-02)"
        if moc in hd:
            hd = hd[:hd.index(moc)]
        hd += ["", moc, "",
               "Người dùng: \"đầu của tướng này ở cả 2 dạng xấu quá, xem lại con gốc trong sword x staff và gen lại cho tôi phần đầu\". "
               "Vẽ lại CHỈ đầu trên concept đã duyệt; hai phương án, mỗi file một phương án:", "",
               "| Ảnh mẫu | Đường dẫn | Trông như thế nào |", "|---|---|---|"]
        hd += [f"| {i} | `{Wp(r)}` | {vi} |" for i, (r, _, vi) in enumerate(R, 1)]
        hd += [""]
        for k, (vi, vi2, doi1, doi2) in KIEU.items():
            doi = doi1 if d == 1 else doi2
            ten = f"L5_dau{k}" if d == 1 else f"L3_dau{k}"
            out = os.path.join(tai, ten + ".png")
            p = os.path.join(gui, f"{ten_luot}_{k}.txt")
            t = ["IMAGES (attached in this order; open each from its path):"]
            t += [f"image {i} = {Wp(r)}: {e}" for i, (r, e, _) in enumerate(R, 1)]
            t += ["", f"SAVE: save it as a PNG to {Wp(out)}",
                  f"If a file with that name already exists, save as {ten}_2.png, {ten}_3.png ... in the same folder. Do not edit, move or "
                  "delete any other file.", "",
                  "TASK: EDIT image 1 (our hero). Redraw it on the same 1536x1024 canvas, same pose, every piece in the same place and at the "
                  "same size: if the new picture were laid over image 1, everything below the head must coincide exactly. Redraw ONLY the "
                  "HEAD with a NEW design (described under NEW HEAD), cleaner and better-looking than the old one. The new head sits in the "
                  "same place and has about the same size as the old head (not bigger, not smaller), still facing right.", "",
                  f"REMOVE (old head pieces, draw none of them): {bo}.", "",
                  f"KEEP IDENTICAL (as in image 1): {giu}; the single big round amber eye with its vertical slit pupil and small white dot "
                  f"(same place and size); all body colours; {STYLE}.", "",
                  "NEW HEAD:"] + [f"- {x}" for x in doi] + ["",
                  "The head must read as ONE clear, strong shape at small size, like a sleek helmet: few pieces, big simple areas of colour. "
                  "Palette for the head: dark gunmetal iron, pale grey face, rust-orange accents, amber eye. Very simple design, few details: "
                  "add nothing that is not listed (no scars, no cracks, no bolts, no rivets, no extra spikes, no fur).", "",
                  "Every leg, paw and the tail base stay JOINED to the body; the head sits firmly on the body; every piece whole and unbroken.",
                  "",
                  "Mood: a tough, fierce wild iron beast ready to fight (a game hero), not a cute mascot, not scary.", "",
                  "CANVAS: landscape 1536x1024, pure-white background (#FFFFFF), no ground line, no cast shadow, no labels, no frame, no text."]
            ghi(p, t)
            hd += [f"- **{k}** ({vi}: {vi2}): chỉ gửi GPT đường dẫn `{Wp(p)}`; ảnh lưu vào `{Wp(out)}` (trùng tên thì `_2`, `_3`…)."]
            print(p)
        hd += ["", "Kiểm: chồng lên ảnh mẫu 1 thì mọi thứ dưới đầu (thân, chân, tay, đuôi, dây) phải trùng; đầu cùng chỗ, cùng cỡ; một mắt, mép "
               "mũ cắt phần trên mắt; không còn mõm dài, mũ khúc, sừng cũ, bờm gai.",
               "Sửa nhanh: \"keep the head the same size as in image 1\" (đầu to / nhỏ ra); \"the hood is ONE piece, no bands\" (mũ còn khúc); "
               "\"no snout, the face is a round ball\" (còn mõm)."]
        ghi(hd_p, hd)


# ================================================================ tờ mảnh đầu mới
# màu đo trên concept A (mặt, gỉ cam) để ghi vào prompt
MAT = "#D2CAC2"
GI = "#C8642B"
# tờ: (mã, tên mảnh, slot của họ mà nó thay, mô tả dạng 1, mô tả dạng 2); dạng 1 không có N1 (mũ cắt thẳng từ concept)
TO = [
    ("N1", "mai_truoc", "to_02", None,
     "the HOOD of the EVOLVED form (image 2), drawn at the PLACE and SIZE of the cub's hood in image 1: ONE single smooth piece of dark "
     "gunmetal iron over the top and back of the head, a sleek wedge sweeping backward into ONE long pointed tip at the upper left (a bit "
     "longer than the cub's tip), its FRONT EDGE one crisp curved line over the eye with a deep downward V NOTCH right above the eye (it "
     "crosses the eye at the same place as in image 1), a rust-orange band " + GI + " lining the underside of that front edge, and along "
     "the hood's BACK edge (upper left, not the front) a row of FOUR small, even, neat saw teeth of the same dark iron. Complete as ONE "
     "closed shape; nothing else on it"),
    ("N2", "mat", "to_01",
     "the FACE of image 1: the pale grey round head ball " + MAT + " with its short closed mouth line low on the right and the ONE small white "
     "fang, and the TWO rust-orange war-paint marks " + GI + " on the cheek. Draw the WHOLE round head ball complete: its top, hidden under "
     "the hood in image 1, is plain pale skin continuing the round shape. WITHOUT THE EYE: where the eye is in image 1 just paint plain pale "
     "skin (no eye, no eye outline, no eyelid). Without the hood, the crystals, the paws and the ring",
     "the FACE of the EVOLVED form (image 2), drawn at the PLACE and SIZE of the cub's face in image 1: the pale grey round head ball " + MAT +
     " with a short closed mouth line low on the right and TWO white fangs pointing down, and the TWO rust-orange war-paint marks " + GI +
     " on the cheek. Draw the WHOLE round head ball complete: its top, hidden under the hood, is plain pale skin continuing the round shape. "
     "WITHOUT THE EYE: where the eye is just paint plain pale skin (no eye, no eye outline). Without the hood, the crystals, the paws and "
     "the ring"),
    ("N3", "quang", "tofa",
     "the THREE IRON-ORE CRYSTALS behind the hood in image 1 (the tall middle one, the shorter left one, the right one leaning back), as ONE "
     "piece: flat-sided, pointed, dark iron grey with rust-orange tips " + GI + ", one ink line down the middle of each, at exactly their "
     "places, sizes and angles in image 1. COMPLETE them down to their bases: the lower parts hidden behind the hood in image 1 are drawn "
     "too, continuing each crystal straight down about 90 px below the hood's top edge, where the three bases join into one rounded clump",
     "the iron-ore CROWN of the EVOLVED form (image 2), drawn at the PLACE of the cub's crystals in image 1 (standing behind the hood, "
     "leaning backward like them): FIVE sharp iron-ore crystals as ONE piece, flat-sided, pointed, dark iron grey with bright rust-orange "
     "tips " + GI + ", one ink line down the middle of each: the middle one tallest (about 1.2 times the cub's tallest), two medium ones "
     "beside it, two small ones at the outside, spreading like a crown. COMPLETE them down to their bases: the lower parts that the hood "
     "covers are drawn too, continuing each crystal straight down about 90 px below the hood's top edge, where the bases join into one "
     "rounded clump"),
]


def manh():
    for d in (1, 2):
        gui = os.path.join(HERE, "gui_gpt", f"cua_xich_{d}")
        tai = os.path.join(IN1 if d == 1 else IN2, "tai_ve")
        ten_luot = "luot_6_manh" if d == 1 else "luot_4_manh"
        R = [(CON1, "the APPROVED picture of OUR character (cub form), 1536x1024, white background: a small fierce iron beast facing right: "
                    "ONE sleek dark gunmetal hood over its head that sweeps back to a point at the upper left, its front edge with a rust-"
                    "orange lining cutting across the top of one big amber slit-pupil eye, a pale round face with a small fang, three "
                    "iron-ore crystals with rusty tips standing behind the hood, small slate paws holding a ring-pull cord, and a tail with "
                    "a saw housing and a toothed disc." + (" It gives the PLACE and the SIZE of every piece." if d == 2 else ""),
              "Concept mới dạng 1 (A, 1536×1024, nền trắng)")]
        if d == 2:
            R.append((CON2, "the APPROVED picture of the EVOLVED form of OUR character, 1536x1024, white background, drawn at a different "
                            "place and scale: take ONLY the new LOOK of the pieces from it (shapes, colours), not their position.",
                      "Concept mới dạng 2 (A, 1536×1024, nền trắng): chỉ lấy dáng, màu"))
        hd_p = os.path.join(gui, "HUONG_DAN.md")
        hd = open(hd_p, encoding="utf-8").read().rstrip("\n").split("\n") if os.path.exists(hd_p) else []
        moc = f"## Mảnh đầu mới A ({ten_luot}, 2026-12-02)"
        if moc in hd:
            hd = hd[:hd.index(moc)]
        hd += ["", moc, "", "Người dùng chọn A cho cả hai dạng. Claude tự gen và cắt (người dùng không cần làm gì).", "",
               "| Ảnh mẫu | Đường dẫn | Trông như thế nào |", "|---|---|---|"]
        hd += [f"| {i} | `{Wp(r)}` | {vi} |" for i, (r, _, vi) in enumerate(R, 1)]
        hd += [""]
        for ma, ten, sl, mt1, mt2 in TO:
            mt = mt1 if d == 1 else mt2
            if mt is None:
                continue
            out = os.path.join(tai, f"M_{ma}.png")
            p = os.path.join(gui, f"{ten_luot}_{ma}.txt")
            t = ["IMAGES (attached in this order; open each from its path):"]
            t += [f"image {i} = {Wp(r)}: {e}" for i, (r, e, _) in enumerate(R, 1)]
            t += ["", f"SAVE: save it as a PNG to {Wp(out)}",
                  f"If a file with that name already exists, save as M_{ma}_2.png, M_{ma}_3.png ... in the same folder. Do not edit, move or "
                  "delete any other file.", "",
                  "TASK: draw ONLY the ONE piece described below on a pure-white 1536x1024 canvas, in the SAME POSITION and at the SAME SIZE "
                  "as in image 1 (if your picture were laid over image 1, the piece must sit exactly on its place). REMOVE everything else "
                  "and leave pure white there. COMPLETE the piece into ONE CLOSED SHAPE with the ink outline all the way round: the parts "
                  "of it that are hidden behind other things in image 1 are drawn too, continuing its shape naturally.", "",
                  "THE PIECE:", f"{mt}.", "",
                  f"STYLE: exactly the style of image {len(R)}: wobbly dark-brown ink outline ({MUC}, about 9 px), thin ink lines for the few "
                  "inner lines, every area ONE flat colour with visible crayon hatching; the same colours. No shading, no highlights, no "
                  "gradients, no glow, no shadows. Simple: no rivets, bolts, cracks, scratches or extra spikes.", "",
                  "CANVAS: landscape 1536x1024, pure-white background (#FFFFFF), no ground line, no labels, no frame, nothing added."]
            ghi(p, t)
            hd += [f"- `{Wp(p)}`: {ten} (thay `{sl}`), lưu `{Wp(out)}` (trùng tên thì `_2`, `_3`…)."]
            print(p)
        hd += ["", "Kiểm: ghép lại khung 0 idle (`cua_xich_rig.py ghep`, dạng 2 `CX_DANG=2`) phải trùng concept mới; mặt tròn đủ, chân tinh "
               "thể nấp sau mũ, không hở."]
        ghi(hd_p, hd)


def mu2():
    """tờ mũ dạng 2 lượt 2: lượt 1 (chỉ tả bằng lời + concept dạng 2) ra lưỡi liềm to chùm lên tinh thể, mép trước không qua mắt. Lượt 2: ảnh 1
    = CHÍNH mũ dạng 1 (cắt từ concept, đứng riêng đúng chỗ: tai_ve/_mu_d1.png của dạng 2), giữ đường bao, chỉ đổi bốn điểm."""
    gui = os.path.join(HERE, "gui_gpt", "cua_xich_2")
    ref = os.path.join(IN2, "tai_ve", "_mu_d1.png")
    out = os.path.join(IN2, "tai_ve", "M_N1.png")
    p = os.path.join(gui, "luot_4_manh_N1b.txt")
    t = ["IMAGES (attached in this order; open each from its path):",
         f"image 1 = {Wp(ref)}: the CUB'S HOOD alone, 1536x1024, white background: one sleek dark gunmetal hood piece with a rust-orange "
         "lining along its lower front edge and a small notch near its right end. It gives the PLACE, the SIZE and the OUTLINE to keep.",
         f"image 2 = {Wp(CON2)}: the EVOLVED form of our character (approved design), drawn at a different place and scale: take from it only "
         "the tougher look (deep V notch, saw teeth on the back edge, wider orange lining).",
         "", f"SAVE: save it as a PNG to {Wp(out)}",
         "If a file with that name already exists, save as M_N1_2.png, M_N1_3.png ... in the same folder. Do not edit, move or delete any "
         "other file.", "",
         "TASK: redraw the hood of image 1 on a pure-white 1536x1024 canvas, in the SAME PLACE, at the SAME SIZE and with the SAME OUTLINE "
         "(if your picture were laid over image 1, the hood must coincide with it), changing ONLY these four things:",
         "1. the small notch near the right end of the orange lining becomes a clear, deeper downward V notch (about 40 px deep) at the same "
         "place;",
         "2. along the hood's TOP / BACK edge, starting just right of the pointed tip on the left and going right for about a third of the "
         "top edge, a row of FOUR small, even, neat triangular saw teeth (each about 28 px tall) pointing up and back, the same dark gunmetal "
         "with the same ink outline;",
         "3. the pointed tip on the far left is about 40 px longer, still pointed, continuing the same direction;",
         "4. the rust-orange lining band along the lower front edge is about 1.5 times wider (grow it upward into the hood, the lower edge "
         "stays where it is).",
         "Everything else exactly as in image 1: the same lower front edge line, the same right end, the same dark gunmetal colour. ONE closed "
         "shape; nothing else on the canvas.", "",
         f"STYLE: exactly the style of image 1: wobbly dark-brown ink outline ({MUC}, about 9 px), every area ONE flat colour with visible "
         "crayon hatching. No shading, no highlights, no gradients, no glow, no shadows. No rivets, cracks or scratches.", "",
         "CANVAS: landscape 1536x1024, pure-white background (#FFFFFF), no labels, no frame, nothing added."]
    ghi(p, t)
    print(p)


# ================================================================ cắt
def _nap_M(d):
    sys.path.insert(0, HERE)
    import cua_xich as G
    import cua_xich_manh as M
    base = IN1 if d == 1 else IN2
    M.MANH = os.path.join(base, "manh")
    G.TAI = os.path.join(base, "tai_ve")
    return G, M


def sao_luu(manh_dir):
    """chép mảnh đầu cũ + moi.json vào manh/_truoc_1202/ (một lần)."""
    bk = os.path.join(manh_dir, "_truoc_1202")
    if os.path.isdir(bk):
        return
    os.makedirs(bk)
    for f in ("moi.json", "mai_truoc.png", "mai_sau.png", "sung.png", "mat.png", "quang.png", "tai_xa.png", "tai_xa_s.png"):
        if os.path.exists(os.path.join(manh_dir, f)):
            shutil.copy2(os.path.join(manh_dir, f), os.path.join(bk, f))
    print("  sao lưu đầu cũ →", bk)


def cat_mu_concept(M, con, ra_dir):
    """MŨ dạng 1 cắt thẳng từ concept: các vùng tô của mũ (sắt sẫm + lót gỉ cam) chọn bằng hạt rồi lan qua vùng tô cùng nhóm nằm sát nhau;
    nét mực = vùng mực trong tầm nét của các vùng tô đó (đủ nét viền ngoài cả phía tinh thể, vì tinh thể nằm SAU mũ)."""
    import cv2
    import numpy as np
    from PIL import Image
    rgb = np.asarray(Image.open(con).convert("RGB")).astype(np.int32)
    Hh, Ww = rgb.shape[:2]
    fg = ~M.nen_trang(rgb)
    lum = rgb.mean(2)
    r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    trang = rgb.min(2) > 236
    muc = (lum < 50) | ((lum < 62) & (r_ - b_ > 22))
    long_ = (fg & ~muc & ~trang).astype(np.uint8)
    long_ = cv2.erode(long_, M.el(1))
    n, lab, st, cen = cv2.connectedComponentsWithStats(long_, 8)
    HAT = [(810, 450), (720, 420), (960, 560)]                 # sắt sẫm của mũ (giữa, gần mũi sau, gần khấc)
    chon = {int(lab[y, x]) for x, y in HAT if lab[y, x] > 0}
    sat = np.zeros(n, bool)
    sat[list(chon)] = True
    # lót gỉ cam: vùng cam nằm sát (≤ 16 px) DƯỚI vùng sắt của mũ
    mu0 = np.isin(lab, list(chon))
    y_mu = np.nonzero(mu0)[0].mean()
    gan_mu = cv2.dilate(mu0.astype(np.uint8), M.el(16)).astype(bool)
    for i in range(1, n):
        if i in chon or st[i, 4] < 40:
            continue
        m = lab == i
        mau = rgb[m].mean(0)
        cam = mau[0] > 170 and mau[0] - mau[2] > 70
        if cam and (m & gan_mu).sum() > 0.3 * m.sum() and cen[i][1] > y_mu:
            chon.add(i)
    long_mu = np.isin(lab, list(chon))
    mm = long_mu | (cv2.dilate(long_mu.astype(np.uint8), M.el(12)).astype(bool) & muc & fg)
    mm = cv2.morphologyEx(mm.astype(np.uint8), cv2.MORPH_CLOSE, M.el(2)).astype(bool)
    # lấp lỗ nhỏ (vân chì) trong mũ
    cs, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    big = max(cs, key=cv2.contourArea)
    full = np.zeros_like(mm, np.uint8)
    cv2.drawContours(full, [big], -1, 1, -1)
    mm = full.astype(bool) & fg & ~trang
    ys, xs = np.nonzero(mm)
    print(f"  mũ: {len(chon)} vùng tô, hộp {xs.min()},{ys.min()}–{xs.max()},{ys.max()}, {mm.sum()} px")
    Image.fromarray((mm * 255).astype(np.uint8)).save(os.path.join(ra_dir, "_mu_mask.png"))
    return mm


def ghi_manh(M, ten, sl, rgb, mm0, moi, ma):
    """như cua_xich_manh.cat_r: cắt hộp, mép mềm, đổi cỡ về 1,5 px / đơn vị rig, ghi moi.json (4 góc thế giới khung 0 idle)."""
    import cv2
    import numpy as np
    from PIL import Image
    _, Ti, spx = M.phep_can()
    ys, xs = np.nonzero(mm0)
    pad = 4
    Hh, Ww = mm0.shape
    x0, y0, x1, y1 = max(0, xs.min() - pad), max(0, ys.min() - pad), min(Ww - 1, xs.max() + pad), min(Hh - 1, ys.max() + pad)
    mm = mm0[y0:y1 + 1, x0:x1 + 1]
    al = np.clip(cv2.GaussianBlur(mm.astype(np.float32), (0, 0), 0.8) * 1.25, 0, 1)
    rgba = np.dstack([rgb[y0:y1 + 1, x0:x1 + 1].astype(np.uint8), (al * 255).astype(np.uint8)])
    k = M.DPU * M.RES / spx
    out = Image.fromarray(rgba, "RGBA").convert("RGBa")
    out = out.resize((max(1, round(out.width * k)), max(1, round(out.height * k))), Image.LANCZOS).convert("RGBA")
    out.save(os.path.join(M.MANH, ten + ".png"))
    hop = np.array([[x0, y0], [x1 + 1, y0], [x1 + 1, y1 + 1], [x0, y1 + 1]], float)
    moi[ten] = dict(slot=sl, hop=[int(x0), int(y0), int(x1 + 1), int(y1 + 1)], the_gioi=Ti(hop).tolist(), to=ma)
    print(f"  {ten:9s} hộp {x0},{y0}–{x1},{y1} → {ten}.png {out.size} (thay {sl})")


def cat(d):
    import numpy as np
    from PIL import Image
    G, M = _nap_M(d)
    sys.path.insert(0, os.path.join(HERE, "quai"))
    from quai import anh
    sao_luu(M.MANH)
    pj = os.path.join(M.MANH, "moi.json")
    moi = json.load(open(pj))
    for k in ("mai_sau", "sung", "tai_xa", "tai_xa_s"):
        moi.pop(k, None)
    if d == 1:
        rgb = np.asarray(Image.open(CON1).convert("RGB"))
        mm = cat_mu_concept(M, CON1, M.MANH)
        ghi_manh(M, "mai_truoc", "to_02", rgb, mm, moi, "concept")
    for ma, ten, sl, mt1, mt2 in TO:
        if d == 1 and ma == "N1":
            continue
        path = anh.to_moi_nhat(G.TAI, f"M_{ma}")
        if not path:
            print(f"{ma}: chưa gen")
            continue
        rgb = np.asarray(Image.open(path).convert("RGB").resize((1536, 1024), Image.LANCZOS))
        fg = ~M.nen_trang(rgb.astype(np.int32))
        # nền = trắng LIỀN mép tờ (nen_trang); trắng khép kín trong hình (nanh, răng) là của mảnh, KHÔNG khoét lỗ. Bản đầu (2026-12-02) lấy
        # fg & ~(trắng > 236) như cat_r → nanh trắng thành lỗ trong suốt, thân sẫm lộ qua (người dùng: "răng lỗi này"). Ba mảnh đầu không có
        # lỗ thật nên lấp kín mọi lỗ trong mỗi khối.
        import cv2
        mm = fg.copy()
        n, lab, st, _ = cv2.connectedComponentsWithStats(mm.astype(np.uint8), 8)
        if n > 2:                                       # chỉ giữ khối lớn (GPT đôi khi chấm rác)
            giu = [i for i in range(1, n) if st[i, 4] > 0.02 * st[1:, 4].max()]
            mm = np.isin(lab, giu)
        cs, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        kin = np.zeros(mm.shape, np.uint8)
        cv2.drawContours(kin, cs, -1, 1, -1)
        mm = kin.astype(bool)
        print(f"{ma}: {os.path.basename(path)}")
        ghi_manh(M, ten, sl, rgb, mm, moi, ma)
    json.dump(moi, open(pj, "w"), indent=1)
    print("moi.json:", {k: v["hop"] for k, v in moi.items()})


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "goi":
        goi()
    elif cmd == "manh":
        manh()
    elif cmd == "mu2":
        mu2()
    elif cmd == "cat":
        cat(int(sys.argv[2]))
    else:
        print(__doc__)
