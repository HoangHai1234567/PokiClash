# -*- coding: utf-8 -*-
"""Tinh linh đuôi máy cưa DẠNG 2 (cua_xich_2, suất phi_thuong đảo Kim): concept trên CÙNG rig với dạng 1 (monster_3374).

Người dùng 2026-11-16 (sau khi dạng 1 vào game): "làm dạng 2 của tướng này". Dạng 2 dùng cùng xương, lưới, clip; tỉ lệ đổi ở rig
(cua_xich_rig.py CX_DANG=2: thân 1,12, đầu 0,82, gốc đuôi 1,12, tay 0,9). Hình bố cục dựng bằng da dạng 1 (`mau/bo_cuc.png`) làm ảnh mẫu 1 để
concept bám đúng cái rig dựng ra được (skill pokiclash-spine-rig, "DẠNG KHÁC trên CÙNG rig gốc": tỉ lệ trước, concept sau).

    CX_DANG=2 py -3 -I ArtGen/Spine/cua_xich_rig.py bo_cuc ArtGen/Spine/inbox/cua_xich_2/mau/bo_cuc.png
    py -3 -I ArtGen/Spine/cua_xich_rig.py bo_cuc ArtGen/Spine/inbox/cua_xich_2/mau/bo_cuc_d1.png
    py -3 -I ArtGen/Spine/cua_xich_da2.py concept    gói gui_gpt/cua_xich_2/luot_1_concept_<A|B|C>.txt + HUONG_DAN.md
"""
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1536, 1024
BASE2 = os.path.join(HERE, "inbox", "cua_xich_2")
MAU2 = os.path.join(BASE2, "mau")
TAI2 = os.path.join(BASE2, "tai_ve")
GUI2 = os.path.join(HERE, "gui_gpt", "cua_xich_2")
D3 = os.path.join(HERE, "inbox", "cua_xich_1", "tai_ve", "L1_duyet.png")
MUC = "#2B2118"


def Wp(p):
    return os.path.normpath(p)


def ghi(p, lines):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


def khung(ten_vao, ten_ra, cao=900.0):
    """ảnh bố cục đặt giữa khung 1536 × 1024 nền trắng (cùng tỉ lệ px / đơn vị cho dạng 1 và dạng 2: cao theo dạng 1)."""
    im = Image.open(os.path.join(MAU2, ten_vao)).convert("RGB")
    ref = Image.open(os.path.join(MAU2, "bo_cuc_d1.png"))
    k = cao / ref.height
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    can = Image.new("RGB", (W, H), (255, 255, 255))
    can.paste(im, ((W - im.width) // 2, (H - im.height) // 2 + 20))
    p = os.path.join(MAU2, ten_ra)
    can.save(p)
    return p


# ba hướng tiến hóa (Claude đề xuất, chờ người dùng chọn). Luật dạng cuối (skill mục 0a): màu chủ đạo ĐẬM hơn, đổi chi tiết đặc trưng, đổi dáng
# mảnh nhận diện; vẫn nhận ra cùng dòng; ít chi tiết như con gốc (memory concept-it-chi-tiet: không tự thêm vết nứt, huy hiệu, gai lẻ).
HUONG = {
    "A": ("quặng gỉ dữ", "mai sắt đen viền gỉ, quặng to thêm thành chùm 5 cột đầu gỉ đỏ, sừng dài cong hơn, mõm hai nanh, đĩa cưa răng to viền gỉ",
          ["SHELL: the three armour bands become darker blackened iron #45464B, each band edge with a thin rust-orange #C2592A rim line.",
           "HORNS (both, the near one and the far one behind the ore): longer and more curved, sweeping forward like hooks, dark iron on top and "
           "rust-red #A8432A underneath.",
           "IRON ORE: a bigger cluster of FIVE hexagonal ore columns standing in the middle of the head between the two horns (the middle one "
           "the tallest), dark iron grey faces with deep rust-red #B1452C tops.",
           "FACE: the same pale face but a little greyer #C9C0B7; the snout with TWO small white fangs; the cheek marks become three short "
           "slanted rust-red slashes.",
           "TAIL SAW: the housing plate blackened iron with one rust-orange stripe along its edge; the disc dark iron with its EIGHT square "
           "teeth bigger and pale steel #D9D9D9, a rust-orange ring around the hub.",
           "BODY, LEGS, PAW: blackened iron #45464B; the claws ivory. The pull ring brass, the cord rust-brown."]),
    "B": ("thép nung", "thép súng sẫm, mép các đốt mai như răng cưa, quặng thành thỏi sắt nung đầu cam đỏ, đĩa cưa thép sáng răng nhọn vuông",
          ["SHELL: the three armour bands dark gunmetal #3E4249; the back edge of each band becomes a row of short blunt SAW TEETH (like the "
           "edge of a saw blade), all leaning backward.",
           "HORNS (both): thicker, dark gunmetal with a hot orange-red #D2502A underside.",
           "IRON ORE: the ore columns become fewer and BIGGER: three thick iron INGOT-like columns in the middle of the head, gunmetal faces "
           "with flat red-hot orange #E0662B tops (flat colour, no glow).",
           "FACE: pale grey #CFC6BD; a heavier brow; the snout with one bigger fang; the cheek marks two thick orange slashes.",
           "TAIL SAW: the housing plate gunmetal with an orange-red hub ring; the disc bright steel #C9CDD3 with EIGHT square teeth, each "
           "tooth tipped orange-red.",
           "BODY, LEGS, PAW: dark gunmetal #3E4249, claws ivory; the pull ring brass, the cord dark red-brown."]),
    # lần 2: người dùng "tôi thích B hơn nhưng nhìn chưa đủ khác biệt, phải to hơn và chiến hơn" → rig to hơn (thân 1,22, đuôi cưa 1,3,
    # chân 1,25, đầu 0,8; bố cục mới) + B đẩy mạnh: sừng thú húc to chĩa tới, gờ mày khấc chữ V, hai nanh to, thỏi quặng cao to, răng cưa sắc ở
    # mép mai, thân có hai đốt giáp răng cưa như mai, vuốt dài
    "B2": ("thép nung, to và chiến", "như B nhưng sừng thú húc to chĩa tới, mày khấc chữ V, hai nanh to, thỏi quặng cao to, mép mai răng cưa "
           "sắc, thân hai đốt giáp răng cưa, vuốt dài",
           ["SHELL: the three armour bands dark gunmetal #3A3D44; the back edge of each band is a row of SHARP saw teeth (all leaning "
            "backward, clearly bigger than small bumps); the FRONT band is a very heavy scowling BROW with a deep V-shaped notch right "
            "above the eye, cutting across the top half of the eye so the eye looks narrowed and furious.",
            "HORNS (both, the near one and the far one behind the ore): MUCH BIGGER and thicker, curving forward and up like the horns of a "
            "charging bull, sharp tips, dark gunmetal on top and hot orange-red #D2502A underneath.",
            "IRON ORE: three BIG tall iron INGOT-like columns standing in the middle of the head (clearly taller and thicker than in "
            "image 1), gunmetal faces #4A4E56 with flat red-hot orange #E0662B tops (flat colour, no glow).",
            "FACE: pale grey #C8BFB6; a short heavy snout baring TWO big white fangs; the slit pupil thin; the cheek marks two thick "
            "orange-red slashes.",
            "BODY: dark gunmetal #3A3D44 covered by TWO overlapping armour bands like the head shell (each band edge a row of sharp saw "
            "teeth), inside the same round body outline; the pull ring brass, the cord dark red-brown, the hole low on the belly as before.",
            "PAW: dark gunmetal with THREE long hooked ivory claws.",
            "LEGS: dark gunmetal, the near thigh dome with saw-tooth ridges instead of soft ribs (same outline).",
            "TAIL SAW: the housing plate dark gunmetal with an orange-red ring round the hub and one orange-red stripe along its edge; the "
            "disc bright steel #C9CDD3 with EIGHT square teeth, each tooth tipped orange-red."]),
    "C": ("thép lam bạc", "mai thép lam sẫm viền bạc, quặng tinh thể sắt lam đầu bạc, sừng bạc, đĩa cưa bạc thân lam",
          ["SHELL: the three armour bands deep blue steel #3F4A60 with a thin silver #C8CED8 rim line on each band edge.",
           "HORNS (both): longer, curved forward, silver #C8CED8 on top and deep blue steel underneath.",
           "IRON ORE: four tall hexagonal iron-ore columns in the middle of the head, blue-grey steel faces #5B6780 with silver-white "
           "#E3E7EE tops.",
           "FACE: pale cool grey #D3D2D0; the snout with one fang; the cheek marks two short slanted deep-blue slashes.",
           "TAIL SAW: the housing plate deep blue steel with a silver hub ring; the disc deep blue steel with EIGHT silver square teeth.",
           "BODY, LEGS, PAW: deep blue steel #3F4A60, claws silver-white; the pull ring silver, the cord dark blue-grey."]),
}


def concept():
    bc2 = khung("bo_cuc.png", "bo_cuc_khung.png")
    bc1 = khung("bo_cuc_d1.png", "bo_cuc_d1_khung.png")
    R = [(bc2, "the LAYOUT of the new form, 1536x1024, white background: OUR first-form iron beast re-proportioned for its evolved form "
               "(smaller head, bigger body, bigger tail saw), in its idle pose, facing right: a three-band slate armour shell over the head "
               "with a hooked horn on each side (the far horn behind the ore), iron ore columns standing in the middle of the head, a pale "
               "face with a short snout and a fang, one amber slit-pupil eye cut across its top half by the shell, ONE small paw holding a "
               "pull ring with a short cord going into the belly, short legs, and on the left a tail with an oblong saw housing and a disc "
               "with eight square teeth. Keep its POSE, its PROPORTIONS and the PLACE and SIZE of every piece.",
          "Bố cục dạng 2 (1536 × 1024, nền trắng): dạng 1 trong game dựng lại trên rig với đầu nhỏ hơn, thân to hơn, đuôi cưa to hơn"),
         (bc1, "the FIRST FORM of this character as it is now in the game, 1536x1024, white background: its identity to keep (shell bands, "
               "two hooked horns, ore columns in the middle of the head, snout with fang, slit eye, pull-ring cord, saw tail).",
          "Dạng 1 như đang chạy trong game (hình rig): nhận diện dòng"),
         (D3, "the APPROVED concept drawing of the first form, 1536x1024, white background: take ONLY the hand-drawn look from it (wobbly "
              "brown ink line, crayon hatching, flat colour). Its ore position and its second paw are outdated: follow image 1 for those.",
          "Concept D3 đã duyệt của dạng 1: chỉ lấy nét vẽ")]
    hd = ["# Gói GPT: tinh linh đuôi máy cưa DẠNG 2 (cua_xich_2), tướng 4 đảo Kim (suất phi_thuong)", "",
          "Người dùng 2026-11-16, sau khi dạng 1 vào game: \"làm dạng 2 của tướng này\". Dạng 2 dùng CÙNG rig, cùng clip; tỉ lệ đổi ở rig (thân "
          "1,12, đầu 0,82, đuôi 1,12, tay 0,9); hình bố cục dựng bằng da dạng 1 làm ảnh mẫu 1. Ảnh con gốc không đính.", "",
          "## Lượt 1: concept dạng 2, ba hướng (Claude đề xuất, chờ người dùng chọn)", "",
          "| Ảnh mẫu | Đường dẫn | Trông như thế nào |", "|---|---|---|"]
    hd += [f"| {i} | `{Wp(r)}` | {vi} |" for i, (r, _, vi) in enumerate(R, 1)]
    hd += [""]
    chi = sys.argv[2:] or list(HUONG)
    for k, (vi, vi2, doi) in HUONG.items():
        out = os.path.join(TAI2, f"L1_{k}.png")
        p = os.path.join(GUI2, f"luot_1_concept_{k}.txt")
        t = ["IMAGES (attached in this order; open each from its path):"]
        t += [f"image {i} = {Wp(r)}: {e}" for i, (r, e, _) in enumerate(R, 1)]
        t += ["", f"SAVE: save it as a PNG to {Wp(out)}",
              f"If a file with that name already exists, save as L1_{k}_2.png, L1_{k}_3.png ... in the same folder. Do not edit, move or "
              "delete any other file.", "",
              "TASK: draw the EVOLVED SECOND FORM of our iron beast (image 2 is its first form): an older, " +
              ("much BIGGER, heavier and far FIERCER battle-hardened " if k == "B2" else "stronger, fiercer ") + "wild iron beast of the "
              "same line" + (", clearly different from the first form at a glance" if k == "B2" else "") + ". ONE picture in EXACTLY the pose, proportions and layout of image 1: every piece in the same place "
              "and at the same size (head shell bands, both horns, ore cluster, face and snout, eye, the one paw with the pull ring and "
              "cord, body, legs, tail housing, saw disc), with the same overlaps, so that it fits the same animation puppet. Only ONE paw "
              "shows (as in image 1), only ONE eye. Keep the identity: three overlapping armour bands over the head, the front band a "
              "heavy brow cutting across the top half of the eye, a hooked horn on each side, iron ore in the middle of the head, short "
              "snout with fang, pull ring on the belly, oblong saw housing with a hub, round disc with square teeth. Change ONLY what is "
              "listed:", ""]
        t += [f"- {d}" for d in doi]
        t += ["",
              f"DRAWING STYLE (very important): hand-drawn on paper like images 2 and 3: a wobbly dark-brown ink outline ({MUC}, about 7 px) "
              "round every piece, thinner ink lines for the few inner structural edges, every area ONE flat colour with visible "
              "coloured-pencil / wax-crayon hatching. No shading, no highlights, no white shine streaks, no gradients, no glow, no "
              "shadows, no gloss, no sparkles. SIMPLE DESIGN like the first form: no extra rivets, bolts, cables, cracks, scratches, "
              "badges, runes or extra spikes beyond what is listed.", "",
              "Mood: a tough, fierce, determined wild iron beast ready to fight (a game hero), not a cute mascot, not scary. Both legs, the "
              "paw and the tail base stay attached to the body exactly as in image 1.", "",
              "CANVAS: landscape 1536x1024, pure-white background (#FFFFFF), no ground line, no cast shadow; the character at the same "
              "place and size as in image 1. No sparkles, no dust, no speed lines, no labels, no frame."]
        if k in chi:                                   # chỉ ghi file prompt của hướng được chọn (giữ nguyên file cũ của hướng khác)
            ghi(p, t)
            print(p)
        hd += [f"- **Hướng {k}** ({vi}: {vi2}): chỉ gửi GPT đường dẫn `{Wp(p)}`; ảnh lưu vào `{Wp(out)}` (trùng tên thì `_2`, `_3`…)."]
    hd += ["", "Bản được chọn chép thành `L1_duyet.png` cùng thư mục.", "",
           "Kiểm: đúng dáng, đúng tỉ lệ, đúng chỗ và cỡ từng mảnh như ảnh 1 (chồng lên phải trùng, trừ phần đổi dáng: sừng, quặng, mép mai); "
           "vẫn nhận ra cùng dòng với dạng 1; màu đậm hơn dạng 1; một tay, một mắt; đĩa cưa răng vuông; tô phẳng, không bóng; nền trắng tinh.",
           "", "Câu sửa nhanh: \"keep every piece at the same place and size as in image 1\"; \"only one paw, only one eye\"; "
           "\"flat colour only, no shading\"."]
    ghi(os.path.join(GUI2, "HUONG_DAN.md"), hd)


# ================================================================ lượt 2: MẢNH dạng 2 (concept B2 đã chọn, 2026-11-30)
# Dạng 2 dùng CÙNG xương / lưới / clip; rig nhân tỉ lệ ở xương (cua_xich_rig.py TI_LE) và gắn mảnh trong bộ xương KHÔNG đổi tỉ lệ. Nên mảnh
# dạng 2 vẽ trong ĐÚNG KHUNG mảnh dạng 1 (tờ K1 cùng ô, tờ R cùng chỗ trên concept dạng 1), chỉ đổi da theo concept B2 → cắt bằng chính mã
# cắt của dạng 1 (cua_xich_manh.cat_k / cat_r) vào inbox/cua_xich_2/manh/, moi.json cùng hệ. Mắt, vòng, dây, vệt quay đĩa: giữ của dạng 1.
# Bề dày viền trên tờ bù tỉ lệ xương (thế giới: đuôi × 1,22 × 1,3 = 1,59, thân × 1,22, chân × 1,25, đầu × 0,98) để mọi mảnh ra ~7 px như concept.
CON2 = os.path.join(TAI2, "L1_duyet.png")
CON1 = D3
TAI1 = os.path.join(HERE, "inbox", "cua_xich_1", "tai_ve")
MAU1 = os.path.join(HERE, "inbox", "cua_xich_1", "mau")
MANH2 = os.path.join(BASE2, "manh")
GM = "#3A3D44"        # gunmetal sẫm (thân, mai)
GM_TOI = "#2E3136"    # mặt tối hơn (tấm lưng, mẩu nối, cẳng chân xa)
CAM = "#D2502A"       # cam đỏ nung
RIA = "#A9A5A1"       # răng cưa xám nhạt ở mép đốt giáp (như concept B2)
THEP = "#C9CDD3"      # đĩa thép sáng
MO_TA_K2 = {
    "juzi_01": (5.5, f"THE SAW DISC: a flat round disc of bright steel {THEP} with its EIGHT blunt SQUARE TEETH round the rim (same "
                     f"places and sizes as in image 1); each tooth pale steel with its outer end tipped hot orange-red {CAM}, each tooth "
                     "with its own ink outline; a tiny dark dot in the centre. Keep the square teeth exactly (no pointed saw teeth)."),
    "weiba_04": (5.5, f"THE BACK PLATE of the saw (the rounded oblong plate behind the disc): plain darker gunmetal {GM_TOI}."),
    "weiba_01": (5.5, f"THE SAW HOUSING (the front oblong plate of the tail): flat dark gunmetal {GM} with ONE orange-red stripe {CAM} "
                      "running along its long lower-right edge (where image 1 has a thin inner line), and near its upper end the round "
                      f"HUB: a darker round boss {GM_TOI} inside a thick orange-red ring {CAM}."),
    "shenti": (7, f"THE BODY (a round ball): dark gunmetal {GM} covered by TWO overlapping curved ARMOUR BANDS like the body in image 2: "
                  "each band's edge is drawn as a row of SHARP light-grey saw teeth {ria} leaning backward, the bands curving across "
                  "the ball from its upper left down to its lower right; stay inside the same round outline. Keep the ONE small dark "
                  "round HOLE (about {d} px wide, filled dark brown ink colour) at about x = {x}, y = {y}: a short cord comes out of it."),
    "weiba_03": (6, f"THE TAIL BASE (a short thick bent piece joining the body to the saw): plain dark gunmetal {GM}."),
    "weiba_02": (7.5, f"A SMALL JOINT PIECE of the tail: plain darker gunmetal {GM_TOI}."),
    "youxiaotui": (7.5, f"THE FAR SHIN (a short thick stick leg, its top end cut slanted): plain darker gunmetal {GM_TOI}."),
    "youdatui": (7.5, f"THE FAR THIGH (a small rounded leaf shape): plain dark gunmetal {GM}."),
    "zuoxiaotui": (7.5, f"THE NEAR SHIN (a short thick stick leg): plain dark gunmetal {GM}."),
    "zuodatui": (7.5, f"THE NEAR THIGH (a ribbed dome like a scallop shell): dark gunmetal {GM}; its rib lines (same places as in image "
                      f"1) become SHARP saw-tooth ridges, each ridge edged with small light-grey saw teeth {RIA}."),
}
# mảnh đổi dáng: (tờ, tên, slot thay, tả tiếng Anh). Mảnh vẽ ở chỗ của mảnh dạng 1 trên ảnh 1 (tờ M_R* của dạng 1), dáng mới theo concept B2.
R2 = [
    ("R1", "mai_truoc", "to_02",
     f"the FRONT PART OF THE HEAD SHELL (the middle armour band and the front armour band together as ONE piece). New look as in image 3: "
     f"dark gunmetal {GM}; the back (left) edge of each of the two bands is a row of SHARP light-grey saw teeth {RIA} leaning backward; "
     "the front band's lower edge is a very heavy scowling BROW with a deep V-shaped notch pointing down, at the same place as the small "
     "notch in image 1 (it sits right above the eye and cuts across the top half of the eye), and the shell ends at the cheek in a short "
     "edge above the snout as in image 1. Same place and about the same size as the old piece in image 1. Draw it complete as one closed "
     "shape; its left edge, where it lies over the back band and the horn, is a band edge with saw teeth"),
    ("R2", "mai_sau", "to_02",
     f"the BACK ARMOUR BAND OF THE HEAD SHELL (the band at the back of the head, the one the horn lies on). New look as in image 3: dark "
     f"gunmetal {GM}, its back (upper-left) edge a row of SHARP light-grey saw teeth {RIA} leaning backward. Same place, same size and "
     "same curved band shape as in image 1, complete as one closed shape"),
    ("R3", "sung", "zuoerduo",
     f"the NEAR HORN. New look as in image 3: a MUCH BIGGER, thicker charging-bull horn: dark gunmetal {GM} on its outer side and hot "
     f"orange-red {CAM} on its inner underside, a sharp tip. Its ROOT stays exactly where the root of the old horn is in image 1 (its "
     "lower left end, on the head), and it sweeps up and curls FORWARD (to the right) like the old hook, but about TWICE as long and "
     "twice as thick, its tip pointing up and to the right, complete down to its root"),
    ("R4", "mat", "to_01",
     "the FACE: the pale round head ball #C8BFB6 with its short heavy SNOUT on the right (same place and size as in image 1): the small "
     "dark nostril dot near its tip, the mouth line along its underside baring TWO big white FANGS pointing down (as in image 3), and "
     f"TWO thick orange-red slashes {CAM} on the cheek where image 1 has its two marks. Draw the WHOLE round head ball complete (its top "
     "is plain pale skin). WITHOUT THE EYE: no eye, no eye outline (plain skin there)"),
    ("R5", "quang", "tofa",
     "the IRON ORE on the head. New look as in image 3: THREE big iron INGOT-like hexagonal columns as ONE piece (a short one on the "
     "left, the tallest in the middle, a medium one on the right in front), gunmetal faces #4A4E56 with slightly lighter and darker "
     "faces, and flat red-hot orange #E0662B top faces (flat colour, no glow). Their bases sit where the bases of the old columns are "
     "in image 1; the columns are clearly THICKER and about 1.4 times TALLER than the old ones, complete down to their bases"),
    ("R6", "tay_trai", "zuoshou",
     f"the LEFT PAW only (the paw on the viewer's left in image 1, in front of the belly): a small rounded dark gunmetal paw {GM} with "
     "THREE long hooked ivory claws #E2DAD0 curling down (as in image 3), same place and size as the left paw in image 1, complete as "
     "one closed rounded shape. Do NOT draw the right paw of image 1"),
]


def manh():
    """file prompt lượt 2: tờ K1 (đổi da 10 mảnh, giữ hình bóng) + 6 tờ R (mỗi tờ một mảnh đổi dáng)."""
    import json
    o = json.load(open(os.path.join(MAU1, "goc_K1.json"), encoding="utf-8"))
    K1 = os.path.join(TAI1, "D_K1.png")
    out = os.path.join(TAI2, "D_K1.png")
    t = ["IMAGES (attached in this order; open each from its path):",
         f"image 1 = {Wp(K1)}: the PARTS SHEET, 1536x1024, white background: 10 separate body parts of a 2D animation puppet, each drawn "
         "alone at the exact size and place to keep: top row: the tail's saw disc with eight square teeth, the back plate of the saw, the "
         "saw housing with its hub, the round body; bottom row: the tail base, a small tail joint, the far shin, the far thigh, the near "
         "shin, the ribbed near thigh. They show the OLD grey look of the first form.",
         f"image 2 = {Wp(CON2)}: the APPROVED picture of the EVOLVED form of OUR character, 1536x1024, white background: a fierce dark "
         "gunmetal iron beast facing right with saw-tooth armour bands, big bull horns, red-hot ore ingots on its head, and a tail with a "
         "gunmetal saw housing and a bright steel disc with orange-red tipped square teeth. Take from it the colours, the details and the "
         "hand-drawn look (wobbly brown ink line, crayon hatching, flat colour). The shapes come from image 1.",
         "", f"SAVE: save it as a PNG to {Wp(out)}",
         "If a file with that name already exists, save as D_K1_2.png, D_K1_3.png ... in the same folder. Do not edit, move or delete any "
         "other file.", "",
         "TASK: RESKIN. Redraw the SAME sheet with every part REPAINTED in the new look as described below, so that the parts can be put "
         "back on the same puppet. For EVERY part keep exactly: its silhouette (the same outline), its size, its orientation and its "
         "place on the sheet (if the new picture were laid over image 1, every part must coincide with the old one). Do NOT merge parts, "
         "do NOT add parts, do NOT move parts. Pure white (#FFFFFF) between the parts.", "",
         f"NEW LOOK: hand-drawn on paper like image 2: a wobbly dark-brown ink outline ({MUC}) running all the way round every part exactly "
         "on its silhouette (the outline THICKNESS is given for each part below: keep it, some parts need a thinner line), thinner ink "
         "lines for the few inner lines, every area ONE flat colour with visible coloured-pencil / wax-crayon hatching. No shading, no "
         "highlights, no white shine streaks, no gradients, no glow, no shadows: flat colour only. SIMPLE: no rivets, bolts, cracks or "
         "scratches.", "",
         "THE PARTS (coordinates are pixels on the 1536x1024 sheet, x from the left, y from the top):"]
    for i, (r, d) in enumerate(o.items(), 1):
        x, y, cw, ch = d["hop"]
        px, mt = MO_TA_K2[r]
        mt = mt.replace("{ria}", RIA)
        if r == "shenti":
            mt = mt.replace("{x}", str(d["lo"][0])).replace("{y}", str(d["lo"][1])).replace("{d}", str(d["lo"][2]))
        t.append(f"{i}. (about x = {x} to x = {x + cw}, y = {y} to y = {y + ch}; ink outline about {px:g} px) {mt}")
    t += ["", "Plain pure-white background (#FFFFFF), no paper grain outside the parts, no labels, no numbers, no frame, nothing added."]
    p = os.path.join(GUI2, "luot_2_da_K1.txt")
    ghi(p, t)
    print(p)
    hd = ["# Gói GPT lượt 2: MẢNH dạng 2 (cua_xich_2), theo concept B2 đã chọn (`tai_ve/L1_duyet.png` = `L1_B2.png`)", "",
          "Dạng 2 dùng chung xương, lưới, clip với dạng 1; rig phóng to bằng tỉ lệ xương. Mảnh vẽ đúng khung mảnh dạng 1, chỉ đổi da / dáng.",
          "", f"- `{Wp(p)}`: tờ 10 mảnh (đĩa, tấm lưng, vỏ cưa, thân, gốc đuôi, mẩu nối, bốn khúc chân). Ảnh 1 = tờ dạng 1 `{Wp(K1)}` "
          f"(10 mảnh xám trên nền trắng), ảnh 2 = concept B2. Lưu `{Wp(out)}`. Kiểm: chồng lên ảnh 1 phải trùng hình bóng từng mảnh."]
    for ma, ten, sl, mt in R2:
        cu = os.path.join(TAI1, f"M_{ma}.png")
        out = os.path.join(TAI2, f"M_{ma}.png")
        t = ["IMAGES (attached in this order; open each from its path):",
             f"image 1 = {Wp(cu)}: the OLD PIECE, 1536x1024, white background: one piece (or two) of our first-form character, drawn "
             "alone at its exact place and size on the canvas: this gives the PLACE and the SIZE.",
             f"image 2 = {Wp(CON1)}: the FIRST FORM of our character, 1536x1024, white background, at the same place and scale as image 1: "
             "shows where the piece belongs on the body (a small slate iron beast facing right).",
             f"image 3 = {Wp(CON2)}: the EVOLVED form of our character (approved design), drawn at a slightly different place and scale: "
             "take ONLY the new LOOK of the piece from it (shape changes, colours, saw-tooth edges, hand-drawn style), not its position.",
             "", f"SAVE: save it as a PNG to {Wp(out)}",
             f"If a file with that name already exists, save as M_{ma}_2.png, M_{ma}_3.png ... in the same folder. Do not edit, move or "
             "delete any other file.", "",
             "TASK: draw ONLY the ONE piece described below, in its NEW look, on a pure-white canvas at the place of the old piece of "
             "image 1 (if your picture were laid over image 2, the piece must sit on its old place). Nothing else: no body, no other "
             "pieces. ONE CLOSED SHAPE with the ink outline all the way round; the parts hidden behind other things on the body are drawn "
             "too.", "", "THE PIECE:", f"{mt}.", "",
             f"STYLE: exactly the style of image 3: wobbly dark-brown ink outline ({MUC}, about 7 px), thin ink lines for the few inner "
             "lines, every area ONE flat colour with visible crayon hatching. No shading, no highlights, no gradients, no glow, no "
             "shadows. Simple: no rivets, cracks, scratches or extra spikes.", "",
             "CANVAS: landscape 1536x1024, pure-white background (#FFFFFF), no ground line, no labels, no frame, nothing added."]
        p = os.path.join(GUI2, f"luot_2_manh_{ma}.txt")
        ghi(p, t)
        print(p)
        hd.append(f"- `{Wp(p)}`: {ten} (thay `{sl}`). Ảnh 1 = mảnh dạng 1 `{Wp(cu)}`, ảnh 2 = concept dạng 1, ảnh 3 = concept B2. Lưu "
                  f"`{Wp(out)}`. Kiểm: đúng chỗ mảnh cũ, dáng mới như B2.")
    hd += ["", "Cắt: `py -3 -I ArtGen/Spine/cua_xich_da2.py cat` → `inbox/cua_xich_2/manh/`; rig: `CX_DANG=2 py -3 -I "
           "ArtGen/Spine/cua_xich_rig.py`."]
    ghi(os.path.join(GUI2, "HUONG_DAN_luot2.md"), hd)


def cat():
    """cắt tờ dạng 2 bằng mã cắt dạng 1 vào inbox/cua_xich_2/manh/ (chép trước mọi mảnh dạng 1 làm nền: mắt, vòng, dây, vệt quay đĩa)."""
    import json
    import shutil
    sys.path.insert(0, HERE)
    import cua_xich as G
    import cua_xich_manh as M
    goc1 = os.path.join(HERE, "inbox", "cua_xich_1", "manh")
    os.makedirs(MANH2, exist_ok=True)
    for f in os.listdir(goc1):
        if not os.path.exists(os.path.join(MANH2, f)):
            shutil.copy2(os.path.join(goc1, f), os.path.join(MANH2, f))
    M.MANH = MANH2
    G.TAI = TAI2
    M.TO_K = {"K1": M.TO_K["K1"]}
    M.R = {ma: [(ten, sl, mt)] for ma, ten, sl, mt in R2}
    M.tai_xa = lambda *a, **k: None                 # dạng 2 dựng tai xa riêng (tai_xa2) sau khi dời sừng
    M.cat_k()
    va_lo_day()
    M.cat_r()
    dời_mảnh(M)
    import cua_xich_dau                             # 2026-11-30: tai xa = sừng gần lật (bỏ dải mai sau); tai_xa2 giữ lại để so
    cua_xich_dau.tai("2")
    print(json.dumps({k: v["hop"] for k, v in json.load(open(os.path.join(MANH2, "moi.json"))).items()}))


def va_lo_day(cx=116, cy=206, R=10.5):
    """tờ K1 dạng 2: GPT vẽ thêm một mẩu dây cam thò từ lỗ bụng xuống mép thân (dây thật là mảnh `day` riêng) → xoá: trong lỗ thì tô màu
    lỗ, ngoài lỗ (tới mép dưới thân) thì chép vân thân cách 22 px sang bên. Toạ độ px ảnh manh/shenti.png."""
    import numpy as np
    p = os.path.join(MANH2, "shenti.png")
    a = np.asarray(Image.open(p).convert("RGBA")).copy()
    lo = np.median(a[cy - 4:cy + 4, cx - 4:cx + 4, :3].reshape(-1, 3), 0).astype(np.uint8)
    n = 0
    for y in range(cy - 2, 226):
        for x in range(cx - 12, cx + 14):
            q = a[y, x].astype(int)
            cam = q[0] > 110 and q[0] - q[2] > 45
            if (x - cx) ** 2 + (y - cy) ** 2 <= R * R:
                if cam:
                    a[y, x, :3] = lo
                    n += 1
                continue
            if y >= 211 and (cam or abs(x - cx) <= 10):
                src = a[y, x - 22] if x >= cx else a[y, x + 22]
                if src[3] > 200 and abs(int(src[:3].mean()) - 60) < 40:
                    a[y, x] = src
                    n += 1
    Image.fromarray(a).save(p)
    print(f"  shenti: xoá mẩu dây thò dưới lỗ bụng ({n} px)")


# dời / co mảnh R dạng 2 (px concept dạng 1) ngay trong moi.json, trước khi lật tai xa: (dx, dy, tỉ lệ, tâm co x, tâm co y), co SAU khi
# dời. Sừng GPT vẽ gốc thấp hơn lời dặn ~100 px (gốc lòi dưới mai, cạnh mắt) và cao ~1,4 lần sừng concept → dời lên rồi co quanh gốc.
# Đè bằng CX2_DOI="sung=dx,dy,s,cx,cy;quang=dx,dy".
# (dx, dy, tỉ lệ, tâm x, tâm y, góc độ ngược kim): lần 1 (-20, -100, 0,85, 710, 530). Lần 2 (2026-11-30, người dùng "đầu lỗi", bỏ cột quặng
# giữa): tai xa thành sừng lật nên mũi hai sừng gặp nhau khép vòng kín trên đầu, nửa dưới sừng gần lòi ra mép trái đầu → gốc (GPT vẽ ở ~(700,
# 620)) đặt (700, 470), co 0,75, xoay 12° ngược kim quanh gốc: mũi lùi về trái, hai sừng mở như sừng bò (so 3 phương án v1–v3).
DOI2 = {"sung": (0.0, -150.0, 0.75, 700.0, 470.0, 12.0)}
for _kv in filter(None, os.environ.get("CX2_DOI", "").split(";")):
    DOI2[_kv.split("=")[0]] = tuple(float(x) for x in _kv.split("=")[1].split(","))


def dời_mảnh(M):
    import json
    import numpy as np
    _, Ti, _ = M.phep_can()
    pj = os.path.join(MANH2, "moi.json")
    moi = json.load(open(pj))
    import math
    for ten, v in DOI2.items():
        if ten not in moi:
            continue
        dx, dy, s, cx, cy, goc = (tuple(v) + (1.0, 0.0, 0.0, 0.0))[:6]
        h = moi[ten].get("hop_ve", moi[ten]["hop"])               # hộp đúng chỗ GPT vẽ (giữ để dời lại không cộng dồn)
        P = np.array([[h[0], h[1]], [h[2], h[1]], [h[2], h[3]], [h[0], h[3]]], float) + np.array([dx, dy])
        g = math.radians(-goc)                                     # y xuống: ngược kim trên màn hình = góc âm
        Rm = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]])
        P = (P - np.array([cx, cy])) @ Rm.T * s + np.array([cx, cy])
        moi[ten].update(hop_ve=h, doi=[dx, dy, s, cx, cy, goc], goc_px=P.round(2).tolist(),
                        hop=[round(P[:, 0].min(), 2), round(P[:, 1].min(), 2), round(P[:, 0].max(), 2), round(P[:, 1].max(), 2)],
                        the_gioi=Ti(P).tolist())
        print(f"  dời {ten} {dx:+.0f}, {dy:+.0f} px concept, co {s:g}, xoay {goc:+.0f}° quanh ({cx:.0f}, {cy:.0f})")
    json.dump(moi, open(pj, "w"), indent=1)


def tai_xa2(M, truc_x=883.0, toi=0.9):
    """tai xa dạng 2 = bản LẬT NGANG của (đốt mai sau + sừng) như dạng 1, nhưng chỉ LẤP KÍN bao lồi của đốt mai sau (vòm rỗng → tấm liền,
    chống hở khi cúi đầu); sừng to hình lưỡi liềm giữ nguyên hình bóng (lấp bao lồi cả sừng ra một mảng sẫm to sau đầu)."""
    import json
    import cv2
    import numpy as np
    _, Ti, spx = M.phep_can()
    pj = os.path.join(MANH2, "moi.json")
    moi = json.load(open(pj))
    k = M.DPU * M.RES / spx
    ds = ("mai_sau", "sung")
    hs = np.array([moi[d]["hop"] for d in ds], float)
    x0, y0, x1, y1 = hs[:, 0].min(), hs[:, 1].min(), hs[:, 2].max(), hs[:, 3].max()
    size = (int(round((x1 - x0) * k)) + 2, int(round((y1 - y0) * k)) + 2)
    lop = {}
    for d in ds:
        c = Image.new("RGBA", size, (0, 0, 0, 0))
        im = Image.open(os.path.join(MANH2, d + ".png")).convert("RGBA")
        h = moi[d]["hop"]
        cw, ch = max(1, int(round((h[2] - h[0]) * k))), max(1, int(round((h[3] - h[1]) * k)))
        if abs(cw - im.width) > 2 or abs(ch - im.height) > 2:   # mảnh đã co ở dời_mảnh
            im = im.convert("RGBa").resize((cw, ch), Image.LANCZOS).convert("RGBA")
        c.alpha_composite(im, (int(round((h[0] - x0) * k)), int(round((h[1] - y0) * k))))
        lop[d] = c
    C0 = np.asarray(lop["mai_sau"]).copy()
    m0 = (C0[..., 3] > 128).astype(np.uint8)
    cs, _ = cv2.findContours(m0, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(np.concatenate(cs))
    lum0 = C0[..., :3].astype(np.int32).mean(2)
    to_ = (m0 > 0) & (lum0 > 40) & (lum0 < 110)                   # phần tô gunmetal (không mực, không răng xám nhạt)
    mau = np.median(C0[to_][:, :3], 0) if to_.any() else np.array([58, 61, 68])
    nen = np.zeros_like(C0)
    cv2.fillConvexPoly(nen, hull, (int(mau[0]), int(mau[1]), int(mau[2]), 255), lineType=cv2.LINE_AA)
    cv2.polylines(nen, [hull], True, (M.INK[0], M.INK[1], M.INK[2], 255), 4, lineType=cv2.LINE_AA)
    can_ = Image.fromarray(nen, "RGBA")
    can_.alpha_composite(lop["mai_sau"])
    can_.alpha_composite(lop["sung"])
    A = np.asarray(can_.transpose(Image.FLIP_LEFT_RIGHT)).astype(np.float32)
    lum = A[..., :3].mean(2, keepdims=True)
    A[..., :3] = np.where(lum > 45, A[..., :3] * toi, A[..., :3])
    Image.fromarray(A.astype(np.uint8), "RGBA").save(os.path.join(MANH2, "tai_xa.png"))
    mx0, mx1 = 2 * truc_x - x1, 2 * truc_x - x0
    hop = np.array([[mx0, y0], [mx1, y0], [mx1, y1], [mx0, y1]], float)
    moi["tai_xa"] = dict(slot="youerduo", hop=[int(mx0), int(y0), int(mx1), int(y1)], the_gioi=Ti(hop).tolist(),
                         to="lật mai_sau (lấp vòm) + sung")
    json.dump(moi, open(pj, "w"), indent=1)
    print(f"  tai_xa: lật mai_sau + sung quanh x {truc_x:.0f} → hộp {mx0:.0f},{y0:.0f}–{mx1:.0f},{y1:.0f}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "concept":
        concept()
    elif cmd == "manh":
        manh()
    elif cmd == "cat":
        cat()
    elif cmd == "doi":                                  # chỉ dời / co lại mảnh R theo DOI2 (khỏi cắt lại tờ), rồi dựng lại tai xa
        sys.path.insert(0, HERE)
        import cua_xich_manh as _M
        import cua_xich_dau as _D
        dời_mảnh(_M)
        _D.tai("2")
    else:
        print(__doc__)
