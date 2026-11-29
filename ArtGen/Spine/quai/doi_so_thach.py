# -*- coding: utf-8 -*-
"""Đổi HÌNH suất ải 1 đảo Thổ (id `thach_nhan`, tướng khởi đầu hệ Thổ) từ Quỷ Đá (rig tự dựng quy_da_1/2) sang SỌ THẠCH: khủng long sừng
đội mai sọ sa thạch, lưng tinh thể hổ phách, trên rig Sword x Staff (dạng 1 monster_3353 = so_thach_1, dạng 2 monster_3666 = so_thach_2;
ghi chú ArtGen/Spine/inbox/so_thach_ghichu.md). Người dùng 2026-11-29: Quỷ Đá "lệch với các tướng khác quá và cũng xấu ... nên đổi concept",
chọn monster_3353 làm dạng 1 ("gen lại theo hệ đất"), concept dạng 1 L2_A (vân nhẹ), dạng 2 L2_B; chiêu cuối hướng A "Địa Chấn Tinh Thể".

Giữ id tướng, id thẻ, chỉ số, hiệu ứng thẻ (không đổi bản lưu, không đổi golden số; số dạng vẫn 2). Tên do Claude đặt, người dùng đổi được:
    Quỷ Đá -> Sọ Thạch  "Khủng long sừng mai sọ sa thạch"  dòng "Dòng Sọ Thạch"; dạng Sọ Thạch Nhi (so_thach_1) / Sọ Thạch (so_thach_2)
    thẻ  Nện Đất -> Tinh Thể Phóng (crack -> star); Búa Đá Song Quyền -> Địa Chấn Tinh Thể (fist -> crack); Thân Sa Thạch -> Mai Sọ Sa Thạch
Bảng tiếng Anh Resources/Loc/en (names.json, cards.json) thêm chữ mới. Không xoá Resources/quy_da_* (hỏi người dùng trước khi xoá).
Hình và chuyển động gốc của rig là của nhà phát hành game tham khảo: chỉ dùng nội bộ.
Sau đó trong Unity: "PokiClash/Nhập dữ liệu", "PokiClash/Tướng/Gắn dạng .atomik vào prefab tướng"; FX: HatSoThach.cs (n_so_*), bảng
ThoFx / ThoAtk trong StageView.cs.

    py -3 -I ArtGen/Spine/quai/doi_so_thach.py [--kiem]     heroes.json + cards.json + bảng tiếng Anh
    py -3 -I ArtGen/Spine/vien_sau.py inbox/so_thach_<1|2>/rig/so_thach_<1|2>.atomik ..._vien.atomik   vẽ viền sau cùng (trước th)
    py -3 -I ArtGen/Spine/quai/doi_so_thach.py th            gộp bản nhẹ dạng 2 (bản viền) vào rig dạng 1 (bản viền) + clip evolve → so_thach_1_th.atomik
    py -3 -I ArtGen/Spine/quai/doi_so_thach.py chep [--kiem] chép .atomik (dạng 1 bản _th) + chân dung vào Resources/so_thach_<1|2>/
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SPINE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, SPINE)
import doi_phap_lua as D  # noqa: E402
import doi_quy_da as Q  # noqa: E402  (them_loc, kiem tên)

INBOX = os.path.normpath(D.INBOX)
ID = "thach_nhan"
TEN, TEN_NON = "Sọ Thạch", "Sọ Thạch Nhi"
CO1, CO2 = 0.8, 1.0
TITLE = "Khủng long sừng mai sọ sa thạch"
KHAC = [("name", "Quỷ Đá", TEN), ("title", "Quỷ đá sa thạch tay bay", TITLE), ("line", "Dòng Quỷ Đá", "Dòng Sọ Thạch")]
THE = {"thach_nhan_skill": ("Nện Đất", "Tinh Thể Phóng", "crack", "star"),
       "thach_nhan_ult": ("Búa Đá Song Quyền", "Địa Chấn Tinh Thể", "fist", "crack"),
       "thach_nhan_pas": ("Thân Sa Thạch", "Mai Sọ Sa Thạch", "shield", "shield")}
EN_NAMES = {TEN: "Skullhorn", TEN_NON: "Skullpip", TITLE: "Horned dino in a sandstone skull", "Dòng Sọ Thạch": "Skullhorn line"}
EN_CARDS = {"Tinh Thể Phóng": "Crystal Volley", "Địa Chấn Tinh Thể": "Crystal Quake", "Mai Sọ Sa Thạch": "Sandstone Skull"}
# dạng → (thư mục inbox, file .atomik trong rig/)
# bản đã VẼ VIỀN sau cùng (ArtGen/Spine/vien_sau.py, người dùng 2026-11-30 "vẽ viền cho 2 dạng"): *_vien.atomik, chan_dung_vien.png
RIG = {"so_thach_1": ("so_thach_1", "so_thach_1_th.atomik"), "so_thach_2": ("so_thach_2", "so_thach_2_vien.atomik")}
CHAN_DUNG = "chan_dung_vien.png"


def rig(ma):
    return os.path.join(INBOX, ma, "rig")


def kiem_ten():
    import json
    h = json.load(open(os.path.join(D.DATA, "Json", "heroes.json"), encoding="utf-8"))
    ten = {x["name"]: x["id"] for x in h["heroes"]}
    for t in (TEN, TEN_NON):
        assert ten.get(t, ID) == ID, f"tên {t} trùng tướng {ten.get(t)}"


def th():
    """như doi_co_vuong.th: gộp dạng 2 (bản nhẹ) vào rig dạng 1 + clip evolve; slot ẩn sẵn của hai rig giữ ẩn suốt clip."""
    sys.path.insert(0, os.path.join(SPINE, "mo_xe"))
    import atomik_dang as A
    ma1, ma2 = "so_thach_1", "so_thach_2"
    J, img, ver = A.load(os.path.join(rig(ma1), f"{ma1}_vien.atomik"))
    JB, imgB, _ = A.load(os.path.join(rig(ma2), f"{ma2}_vien.atomik"))
    an_A = {i for i, s in enumerate(J["slots"]) if s.get("fade", 0) >= 1}
    an_B = {i for i, s in enumerate(JB["slots"]) if s.get("fade", 0) >= 1}
    nA_s = len(J["slots"])
    hA, hB = J["game"]["height"], JB["game"]["height"]
    k_B = CO2 / CO1 * hA / hB
    bi = A.bi(J)
    than = bi.get("st_01", bi.get("bone"))
    img = A.gop_tien_hoa(J, img, JB, imgB, k_B, than_A=than)
    ev = J["anims"][-1]
    n = 0
    for x in ev["sa"]:
        if x["slot"] in an_A or (x["slot"] - nA_s) in an_B:
            x["keys"] = A.rot_keys([(0, 0), (ev["dur"], 0)])
            n += 1
    p = os.path.join(rig(ma1), f"{ma1}_th.atomik")
    kq = A.save(p, J, img, ver)
    print(f"{p}: {os.path.getsize(p) // 1024} KB; dạng 2 × {k_B:.3f}; xương rung {J['bones'][than]['name']}; {n} slot ẩn giữ ẩn; {kq}")
    ci = A.clip(J, "evolve")
    ts = [0.0, 0.5, 0.9, 1.05, 1.2, 1.35, 1.5, 1.8, 2.2, 2.6, 3.0]
    Ps = [A.Pose(J).at(ci, t) for t in ts]
    bs = np.array([A.bounds(P) for P in Ps])
    box = (bs[:, 0].min() - 20, bs[:, 1].min() - 20, bs[:, 2].max() + 20, bs[:, 3].max() + 20)
    sc = 300.0 / max(1.0, box[3] - box[1])
    ims = [A.render(J, img, A.Pose(J).at(ci, t), box, sc, bg=(150, 150, 150)).convert("RGB") for t in ts]
    cot = 6
    out = Image.new("RGB", (cot * ims[0].width, ((len(ims) + cot - 1) // cot) * ims[0].height), (150, 150, 150))
    for i, im in enumerate(ims):
        out.paste(im, ((i % cot) * im.width, (i // cot) * im.height))
    q = os.path.join(rig(ma1), "khung_evolve.png")
    out.save(q)
    print(q, out.size)


def chep():
    for dich, (ma, ten) in RIG.items():
        d = os.path.join(D.RES, dich)
        os.makedirs(d, exist_ok=True)
        for nguon, ra in ((ten, f"{dich}.atomik"), (CHAN_DUNG, f"{dich}_portrait.png")):
            p, q = os.path.join(rig(ma), nguon), os.path.join(d, ra)
            giong = os.path.exists(q) and open(p, "rb").read() == open(q, "rb").read()
            if not giong and not D.KIEM:
                shutil.copyfile(p, q)
            print(f"  {os.path.relpath(q, D.ROOT)}: {'giữ' if giong else 'chép'} ({os.path.getsize(p) // 1024} KB)")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    D.ID, D.KHAC, D.THE = ID, KHAC, THE
    if a[:1] == ["th"]:
        th()
    elif a[:1] == ["chep"]:
        chep()
    else:
        kiem_ten()
        D.heroes([(TEN_NON, "so_thach_1", CO1), (TEN, "so_thach_2", CO2)])
        D.cards()
        Q.them_loc("names.json", EN_NAMES)
        Q.them_loc("cards.json", EN_CARDS)
