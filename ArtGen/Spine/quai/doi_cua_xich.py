# -*- coding: utf-8 -*-
"""Đổi HÌNH suất 4 đảo Kim (id `phi_thuong`, ải 15 "Tháp Canh Thép") sang tinh linh đuôi máy cưa (mã làm việc cua_xich; rig monster_3374;
ghi chú ArtGen/Spine/inbox/cua_xich_ghichu.md). Người dùng 2026-11-16: "ok cho vào game".

Giữ id tướng, id thẻ, chỉ số, hiệu ứng thẻ, số mảnh, SỐ DẠNG (2) → stages, golden không đổi. Đổi:
    tên     Phi Thương -> Thiết Cưa; danh hiệu "Tinh linh đuôi máy cưa"; dòng "Dòng Thiết Cưa"
    thẻ     Đâm Thương -> Quật Cưa (trident -> wheel); Mưa Thương -> Cưa Liên Hồi (sword -> crack); Giáp Lam -> Mai Quặng (shield)
    dạng    2026-11-16: cả hai dạng trỏ cua_xich_1 (chưa có rig dạng 2).
            2026-11-30 (người dùng: "dạng 2 của con này đâu" → "làm nốt đi"): bảng DANG: "Thiết Cưa Nhi" (cua_xich_1) → "Thiết Cưa"
            (cua_xich_2, rig dạng 2 trên cùng xương / lưới / clip, concept B2; inbox/cua_xich_2/rig/cua_xich_2.atomik). Dạng 1 vào game là bản
            gộp tiến hoá cua_xich_1_th.atomik (mang dạng 2, clip evolve), như doi_quai_bun.py. Tên dạng theo lệ "<tên> Nhi" → "<tên>" của các
            dòng 2 dạng đảo Kim (Thiết Tinh, Thiết Khoáng, Thiết Vệ...).
Tên do Claude tạm đặt, người dùng có thể đổi. Không đè, không xoá thư mục Resources/phi_thuong_* cũ.

Sửa `Assets/02 Data/Json/heroes.json`, `cards.json` (nguồn, từng khối). HeroDb.asset, CardDb.asset do menu Unity "PokiClash/Nhập dữ liệu" dựng
lại, rồi "PokiClash/Tướng/Gắn dạng .atomik vào prefab tướng" (tự dời dạng sang Heroes/Forms, nhóm Addressables noi_dung_kim). Chạy lại không đổi
gì thêm.

    py -3 -I ArtGen/Spine/quai/doi_cua_xich.py [--kiem]   heroes.json + cards.json
    py -3 -I ArtGen/Spine/quai/doi_cua_xich.py th          gộp clip tiến hoá (dạng 1 + dạng 2 bản trong game) theo cỡ trong DANG
    py -3 -I ArtGen/Spine/quai/doi_cua_xich.py chep        chép rig + chân dung (dạng 1 = bản _th; dạng đã ở Heroes/Forms/<mã>/ thì ghi ở đó)
    py -3 -I ArtGen/Spine/quai/doi_cua_xich.py lam         th + chep + heroes.json + cards.json
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import doi_phap_lua as D  # noqa: E402  (khoi_tuong, dat_dang, heroes, cards)
import doi_quai_bun as Q  # noqa: E402  (th, chep, chep_rig, du_lieu: dùng lại với bảng của tướng này)

TEN = "Thiết Cưa"
Q.ID = D.ID = "phi_thuong"
Q.TEN = TEN
Q.KHAC = D.KHAC = [("name", "Phi Thương", TEN), ("title", "Kỵ sĩ máy song thương", "Tinh linh đuôi máy cưa"),
                   ("line", "Dòng Phi Thương", "Dòng Thiết Cưa")]
Q.THE = D.THE = {"phi_thuong_skill": ("Đâm Thương", "Quật Cưa", "trident", "wheel"),
                 "phi_thuong_ult": ("Mưa Thương", "Cưa Liên Hồi", "sword", "crack"),
                 "phi_thuong_pas": ("Giáp Lam", "Mai Quặng", "shield", "shield")}
# (tên dạng, mã rig = thư mục inbox/<mã>/rig và Resources|Forms/<mã>, tên file .atomik trong rig, cỡ). Cỡ giữ như heroes.json (co_tuong.py,
# 2026-11-30 đo lại trên rig mới: dạng 1 ở 0,86 có M 117,4 = 0,78 × 150; dạng 2 ở 1,11 có M 152,2, lệch đích 150 dưới ngưỡng 0,04 → giữ).
Q.DANG = [
    (TEN + " Nhi", "cua_xich_1", "cua_xich.atomik", 0.86),
    (TEN, "cua_xich_2", "cua_xich_2.atomik", 1.11),
]
Q.TIEN_HOA = True
Q.GAME = {}               # khối game giữ như rig xuất (span đã đo trong cua_xich_rig.py)

def chep():
    """dạng 1: bản gộp tiến hoá Q.th() ghi theo MÃ (inbox/cua_xich_1/rig/cua_xich_1_th.atomik; Q.chep tìm theo tên file rig nên không thấy);
    dạng 2: rig xuất. Khối game giữ như rig."""
    (_, ma1, _, _), (_, ma2, tep2, _) = Q.DANG
    th1 = os.path.join(Q.INBOX, ma1, "rig", f"{ma1}_th.atomik")
    if not os.path.exists(th1):
        raise SystemExit(f"chưa có {th1}: chạy `th` trước")
    Q.chep_rig(ma1, os.path.basename(th1), game={})
    Q.chep_rig(ma2, tep2, game={})


if __name__ == "__main__":
    D.KIEM = "--kiem" in sys.argv
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if a[:1] == ["th"]:
        Q.th()
    elif a[:1] == ["chep"]:
        chep()
    elif a[:1] == ["lam"]:
        Q.th()
        chep()
        Q.du_lieu()
    else:
        Q.du_lieu()
