# Máy quả sống "Háu Ăn" (lều Hội Máy Quả, đảo Casino)

Người dùng dặn 2026-11-26: gen hẳn một máy slot, rig xương để nó nhún, lắc hai bên, jackpot thì nhảy lên lắc; học cách diễn của hoạt hình
ống cao su (kiểu Cuphead); làm bằng AtomSpine. Đã chốt: **hướng B (Háu Ăn)**, **Lão Mực kéo cần**; sau khi xem rig: "làm nốt đi".
Kế hoạch dealer liên quan: `GD_Claude/31_LaoMuc_Dealer.md` mốc D5; lõi trò: `Assets/01 Script/Core/Casino/Slots.cs`.

**Trạng thái (2026-11-26): rig có viền + 12 clip, đã vào game, chạy thử bằng tour trong Unity.** Trang xem: `xem_rig.html` (ảnh chụp trong
game, ảnh động từng clip). Chưa thử máy Android thật.

**2026-12-02, chân nối giày** (người dùng chê "chân và giày của slot machine chưa có độ liên kết"): trước đó ống chân không có viền (lỗi
`ve_vien.py`: đường bao đã giản lược chỉ còn hai đầu mút cạnh thẳng nên bộ lọc bỏ trọn hai mép), cổ giày bị viền chạy ngang miệng như
cái nắp, và ống là đường cong bậc hai S -> E nên đâm xiên 22–80 độ vào cổ giày. Đã sửa: ống có viền hai mép (ảnh thêm lề 7 px); miệng cổ
giày khoét chữ U đúng bề rộng ống, viền theo vành trước (`chuan_bi.khoet_co_giay`); đốt cuối bám trọn một xương (`dung_rig.w_leg`) và luôn
thẳng theo trục giày (`hoat_anh.leg_points`). Ảnh sạch hiện có vá bằng `rig/va_chan_giay.py` (chạy một lần).
Lượt 2 cùng ngày ("đoạn gần giày hơi cong gãy, làm nó cong ra ngoài vòng vào hoặc thẳng"): bản 4 đốt dồn khúc quay về thẳng vào một khớp
ngay trên cổ giày (đốt 1 khuất trong thân nên phần thấy được chỉ có hai khớp). Đổi ống thành **8 đốt** (`dung_rig.NLEG`, dựng lại rig từ
đầu theo thứ tự ở dưới): bảy đốt trên là gù chuông f^3 (1 − f)^2,5 lệch ra ngoài, hai đầu dốc 0, có thành phần xoay để tới đốt cuối ống đi
đúng trục giày; độ phình giữ đúng dài ống, tối đa 0,32 dây cung. Góc nhảy mỗi khung ngang bản cũ (idle 17°, tiếp đất 46–48°); nối clip
không đổi; `duong_num.json` không đổi (không phải nướng lại tay Lão Mực). Đã thử và bỏ: kẹp thẳng cả hai đầu với 4 đốt (gập nhọn, thắt lưới
dưới thân); 4 đốt cong bậc hai + đốt cuối thẳng (gãy ở khớp cuối). Ảnh so trước / sau: `xem/so_chan_giay.png`.

## Concept (đã duyệt)

`xem.html`: ba hướng, cảnh thử, thử nhịp. `build_concept.py` sinh `concept/luot_1_huong_{A,B,C}.txt`; ảnh `concept/huong_*.png`,
`concept/canh_thu_C.png`; `cat_thu.py` → `thu/may_*.png` (cho phần thử nhịp).

## Hình (Magnific GPT 2.6, 1k high, 95 credit mỗi tờ; nền lều phóng classic 2k 72 credit)

| Tờ | Là gì |
|---|---|
| `rig/L1_goc.png` | bản chuẩn cả con, không viền, nền hồng #FF3AD0, ô cuộn trống (chỉ để đo và so) |
| `rig/L2_than.png` | thân trống đúng chỗ: không mắt, mày, miệng, cần, lò xo, chân |
| `rig/L3_chi.png` | đúng chỗ: sao + lò xo, dải mày, cần + núm, hai chân (vẽ đủ phần khuất) |
| `rig/L4_mat.png` | 8 cặp mắt: trung tính, nhìn xuống, lồi, nhắm chặt, cười nhắm, chớp, buồn, mắt sao |
| `rig/L5_mieng.png` | 6 miệng: cười, nghiến, rớt hàm, chữ o, mếu, cười to |
| `leu/nen_leu_qua_1k.png` → `_2k.jpg` | nền lều 9:16 trống: bục thảm đỏ giữa, quầy bên phải (mép quầy thẳng ngang ở y 1204 px ảnh 2k), thùng bi bên trái |
| `leu/nen_v2/tai_ve/nen_leu_tron_mg.png` | nền bản 2 (2026-12-04, người dùng: "một màu trơn, mờ nhẹ để nổi hai nhân vật"): cùng bố cục, tường tím mận một màu, không hoa văn; Magnific GPT 2.6 9:16 (Codex chỉ ra 2:3, bục bị dẹt, bỏ). `leu/nen_v2/lam_mo.py` phóng 1144 x 2048, mờ theo chiều sâu (trên 3,4 px, dưới 1,4 px), nhạt màu 10 %, ghi `nen_2k_mo.jpg` + `Assets/03 Art/Casino/Leu/sl_nen.jpg`; mép quầy vẫn y 1207 như bản cũ |
| `leu/nen_v3/` | nền bản 3 + bệ lớp riêng (2026-12-04, người dùng: "cái bệ chân của slotmachine làm cảm giác con slotmachine đứng lệch"): `prompt_magnific.txt` → `tai_ve/nen_khong_be_mg.png` (bản 2 bỏ bệ, sàn gỗ chạy liền; 95 credit); `../nen_v2/lam_mo.py --src ../nen_v3/tai_ve/nen_khong_be_mg.png --ra ../nen_v3` ghi `sl_nen.jpg`; `be.py` cắt bệ từ `nen_v2/nen_2k.jpg` (dải trái bị cột dây che lấy đối xứng, uốn dọc cho vạch liền) → `Assets/03 Art/Casino/Leu/sl_be.png` + `be.json`; menu đặt tâm thảm ở `bo_cuc.json` "be" (giữa hai chân máy, rộng 580 cho bệ nằm trọn màn 18:9) |
| `leu/bieu_tuong_1k.png` | 9 biểu tượng cuộn (vẽ lại theo icon của game: lửa, nước, lá, thỏi, đá, bi, vương miện, sao, rương) |

## Script (chạy `py -3 -I <tên>`; đường dẫn tính từ chỗ đặt script)

| Script | Việc |
|---|---|
| `rig/chuan_bi.py` | tách nền, cắt mảnh vào `atom/images/`, dựng lại ống chân, khoét miệng cổ giày, đèn sáng; ghi `atom/geo.json` |
| `rig/va_chan_giay.py` | (đã chạy 2026-12-02, một lần) vá ảnh sạch cũ: lề ống chân + miệng cổ giày như `chuan_bi.py` bản mới |
| `rig/ghep_thu.py` | ghép mảnh lại cạnh L1 → `rig/soi/ghep_thu.png` |
| `rig/dung_rig.py` | xương, mảnh, lưới, trọng số (dựng lại project AtomSpine từ đầu); `--luoi`: chỉ dựng lại lưới + trọng số (sau khi vẽ viền) |
| `rig/hoat_anh.py [clip]` | dáng theo giờ + bộ nướng (khối thân trễ, chân ống cao su, lò xo cần / ăng ten) → khoá AtomSpine; nướng `pull` thì ghi `atom/duong_num.json` (đường núm cần) |
| `rig/ve_vien.py [--xem]` | viền mực: nét `paint.stroke` vào lớp `vien` của từng ảnh mảnh (ảnh sạch giữ ở `atom/images_khong_vien/`); xong chạy `dung_rig.py --luoi` |
| `rig/kiem.py` | đọc `.atomik` đã xuất: góc nhảy lớn nhất mỗi khung, lệch khung cuối so với clip nối tiếp |
| `rig/xem.py`, `rig/ghep_luot.py` | tờ khung + GIF từng clip, GIF lượt quay trọn → `xem/` |
| `rig/xem_keo.py` | soi clip `sl_pull` của Lão Mực có bám núm cần không → `xem/keo_can_to.png` |
| `rig/mo_studio.py` | mở AtomSpine Studio cho project `atom/` |
| `leu/dua_vao_unity.py` | chép nền, 9 biểu tượng (`Assets/03 Art/Casino/Leu/sl_*`), rig (`Assets/03 Art/Casino/MayQua/may_qua.bytes`) |
| `loc_may_qua.py` | thêm bản dịch tiếng Anh của chuỗi mới vào `Resources/Loc/en/ui.json` (chỉ thêm khoá) |

Thứ tự dựng lại từ đầu: `chuan_bi` (xoá `atom/images_khong_vien/` và `atom/images/*.ora` trước) → `dung_rig` → `hoat_anh` → `ve_vien` →
`dung_rig --luoi` → `atom export atomik --atlas-cap 1100` → nướng lại `sl_pull` của Lão Mực (`ArtGen/Casino/dealer/rig/hoat_anh.py sl_pull`,
xuất `--atlas-cap 1200`) → `leu/dua_vao_unity.py` + chép `lao_muc.bytes`.

## Clip và sự kiện của rig máy

`idle` (lặp 4 s), `pull` (0,9; `keo` 0,47) → `spin` (lặp 0,5) → `stop_1`, `stop_2` (0,4; `cach` 0) → `spin` hoặc `tease` (lặp 0,5) →
`stop_3` (0,5) → `lose` (1,2) / `win` (1,6; `nha_bi` 0,20 và 0,84) / `jackpot` (4,0; `no` 0,56, `het_no` 1,40, `dap` 1,50, `nha_bi` 2,0) /
`free` (1,2; `mien_phi` 0,2); `appear` (1,4; `chao` 0,5). Clip một lần kết thúc ở dáng nghỉ (= idle giây 0; ăng ten còn lệch vài độ).

Chỗ bám cho game: xương `tam_d` + `cuon` (khung và tâm ô cuộn), `num` (núm cần), `mieng`, `sao` (chỗ phun bi).

## Trong game

- Bố cục sân khấu: `bo_cuc.json` (máy tỉ lệ 0,90 gốc (−160, 1452); Lão Mực 0,60 gốc (350, 1437); mép quầy y 1137). Màn 1:2 chỉ thấy
  x ±480 nên cả hai nằm trong đó. Đổi bố cục thì sửa hằng số ở `Editor/CasinoSlotMenu.cs` và nướng lại `sl_pull`.
- `Game/Casino/SlotReels.cs`: hình ba cuộn (Image uGUI trong Mask), mỗi khung đặt theo xương `tam_d` / `cuon` của máy.
- **Cuộn chạy nhanh như máy thật** (người dùng dặn 2026-11-26: "khi gạt cần làm 3 row chạy thật nhanh, tạo cảm giác giống slot thật"):
  38 ô / giây (`SlotScene.ReelSpeed`), tăng tốc 0,16 s, hãm 0,26 s cuối, ba cuộn nổ máy lệch nhau 0,05 s, dừng ở 0,85 / 1,30 / 1,80 s
  sau lúc giật cần; từ 9 ô / giây mỗi ô đổi sang hình nhoè dọc `Leu/sl_bt_<k>_nhoe.png` (200 x 380, `leu/dua_vao_unity.py` sinh) nên
  các vệt nối thành dải; tiếng lạch cạch (`peg`) dày lúc ba cuộn cùng chạy, thưa dần khi từng cuộn dừng.
- `App/Scenes/Casino/SlotScene.cs`: máy và Lão Mực đều là `DealerRig` + `DealerLayer`; `pull` của máy và `sl_pull` của Lão Mực phát cùng
  một khung; bi phun là pool Image, rung màn theo sự kiện `dap`.
- `Editor/CasinoSlotMenu.cs`: menu "Lều Máy Quả: dựng scene" (cờ `Temp/casino_sl_build.flag`), tour `Temp/casino_sl_tour.flag` → ảnh
  `Temp/PokiShots/casino_sl/` (trượt, trúng, jackpot, ba Rương bằng hạt giống dò trước).

## Việc còn lại

1. Người dùng chơi thử trên máy Android; chỉnh theo nhận xét (Studio Comment mode cho animation).
2. Âm thanh riêng (tiếng cần, cuộn, bi) đang dùng tiếng sẵn của game.
3. Màn 1:2 cắt vài px mép trái thân máy lúc bẹp ngang.
