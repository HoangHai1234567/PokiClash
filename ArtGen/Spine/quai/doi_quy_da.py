# -*- coding: utf-8 -*-
"""Đổi HÌNH suất ải 1 đảo Thổ (id `thach_nhan`, tướng khởi đầu hệ Thổ) từ Thạch Giáp (tatu mai đá hổ phách, rig cong_da_1/2) sang QUỶ ĐÁ
(mã làm việc quy_da; rig tự dựng AtomSpine ArtGen/Spine/quy_da/, tay chân bay rời kiểu spirit; ghi chú ArtGen/Spine/inbox/quy_da_ghichu.md).
Người dùng 2026-11-29 (đợt 5 tướng khởi đầu, GD_Claude/38): "đổi sang 1 dạng quỷ đá, làm bằng đất đá (tách chân tay ra kiểu spirit)",
chọn concept A (dạng 1) rồi "làm theo đề xuất" (dạng 2 = B).

Giữ id tướng, id thẻ, chỉ số, hiệu ứng thẻ, cỡ (không đổi bản lưu, không đổi golden số; số dạng vẫn 2). Tên do Claude đặt, người dùng đổi được:
    Thạch Giáp -> Quỷ Đá  "Quỷ đá sa thạch tay bay"  dòng "Dòng Quỷ Đá"; dạng Quỷ Đá Nhi (quy_da_1) / Quỷ Đá (quy_da_2)
    thẻ  Văng Sỏi -> Nện Đất (rock -> crack); Mưa Hổ Phách -> Búa Đá Song Quyền (star -> fist); Mai Đá -> Thân Sa Thạch (shield giữ)
Bảng tiếng Anh Resources/Loc/en (names.json, cards.json) thêm chữ mới (LocTests.DuBanDich_TenTrongDuLieu). Không xoá Resources/cong_da_*.
Sau đó trong Unity: "PokiClash/Nhập dữ liệu", "PokiClash/Tướng/Gắn dạng .atomik vào prefab tướng".
    py -3 -I ArtGen/Spine/quai/doi_quy_da.py [--kiem]     heroes.json + cards.json + bảng tiếng Anh
    py -3 -I ArtGen/Spine/quai/doi_quy_da.py chep          chép ArtGen/Spine/quy_da/out/quy_da_<1|2>.atomik + chân dung vào Resources/quy_da_<1|2>/
"""
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import doi_phap_lua as D  # noqa: E402

ID = "thach_nhan"
TEN, TEN_NON = "Quỷ Đá", "Quỷ Đá Nhi"
CO1, CO2 = 0.77, 0.95
KHAC = [("name", "Thạch Giáp", TEN), ("title", "Tatu mai đá hổ phách", "Quỷ đá sa thạch tay bay"), ("line", "Dòng Thạch Giáp", "Dòng Quỷ Đá")]
THE = {"thach_nhan_skill": ("Văng Sỏi", "Nện Đất", "rock", "crack"),
       "thach_nhan_ult": ("Mưa Hổ Phách", "Búa Đá Song Quyền", "star", "fist"),
       "thach_nhan_pas": ("Mai Đá", "Thân Sa Thạch", "shield", "shield")}
EN_NAMES = {TEN: "Rockimp", TEN_NON: "Pebblimp", "Quỷ đá sa thạch tay bay": "Sandstone imp with flying fists", "Dòng Quỷ Đá": "Rockimp line"}
EN_CARDS = {"Nện Đất": "Ground Slam", "Búa Đá Song Quyền": "Twin Stone Hammer", "Thân Sa Thạch": "Sandstone Body"}
OUT = os.path.normpath(os.path.join(HERE, "..", "quy_da", "out"))
LOC = os.path.join(D.ROOT, "Assets", "Resources", "Loc", "en")


def kiem_ten():
    h = json.load(open(os.path.join(D.DATA, "Json", "heroes.json"), encoding="utf-8"))
    ten = {x["name"]: x["id"] for x in h["heroes"]}
    for t in (TEN, TEN_NON):
        assert ten.get(t, ID) == ID, f"tên {t} trùng tướng {ten.get(t)}"


def them_loc(ten_file, muc):
    """thêm khoá chưa có vào cuối bảng (giữ kiểu xuống dòng, thụt 1 dấu cách như file gốc)"""
    p = os.path.join(LOC, ten_file)
    t = open(p, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    co = json.loads(t)
    moi = [(k, v) for k, v in muc.items() if k not in co]
    for k, v in muc.items():
        if k in co and co[k] != v:
            print(f"  {ten_file}: '{k}' đã có bản dịch '{co[k]}' (giữ)")
    if moi:
        i = t.rstrip().rfind("}")
        dau = t[:i].rstrip()
        them = "".join(f",{nl} {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in moi)
        t2 = dau + them + nl + t[i:]
        json.loads(t2)
        if not D.KIEM:
            open(p, "wb").write(t2.encode("utf-8"))
    print(f"  Resources/Loc/en/{ten_file}: thêm {len(moi)}" + (" (chỉ kiểm)" if D.KIEM and moi else ""))


def chep():
    for ma in ("quy_da_1", "quy_da_2"):
        d = os.path.join(D.RES, ma)
        os.makedirs(d, exist_ok=True)
        for nguon, dich in ((f"{ma}.atomik", f"{ma}.atomik"), (f"{ma}_portrait.png", f"{ma}_portrait.png")):
            p, q = os.path.join(OUT, nguon), os.path.join(d, dich)
            giong = os.path.exists(q) and open(p, "rb").read() == open(q, "rb").read()
            if not giong and not D.KIEM:
                shutil.copyfile(p, q)
            print(f"  {os.path.relpath(q, D.ROOT)}: {'giữ' if giong else 'chép'} ({os.path.getsize(p) // 1024} KB)")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    D.ID, D.KHAC, D.THE = ID, KHAC, THE
    if a[:1] == ["chep"]:
        chep()
    else:
        kiem_ten()
        D.heroes([(TEN_NON, "quy_da_1", CO1), (TEN, "quy_da_2", CO2)])
        D.cards()
        them_loc("names.json", EN_NAMES)
        them_loc("cards.json", EN_CARDS)
