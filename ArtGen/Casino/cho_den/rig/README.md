# Lão Quạ có xương (Chợ đen, đảo Casino)

Người dùng 2026-12-04: bản nền vẽ sẵn lão Quạ "dùng tay vén áo ra nhưng ở giữa vẫn thấy 2 vạt áo"; "có thể rig xương vào làm
animation cho nó thì sao?". Bản này gen lại hình gốc đúng cấu tạo áo (mép trước áo đi từ cổ áo, qua bàn tay, xuống gấu; giữa người
không có vạt áo nào), cắt mảnh, rig AtomSpine, vẽ trong game bằng `DealerRig` hai lớp như Lão Mực.

## Các lượt gen (Magnific, project PokiWar)

| File prompt | Ra | Ghi chú |
|---|---|---|
| `luot_1_goc_rig.txt` (+ `bo_cuc_rig.png` từ `bo_cuc_rig.py`) | `tai_ve/goc_rig.png` 1024 x 1536 | không viền mực, nền xanh lơ phẳng, túi trống |
| `luot_2_mat_mieng.txt` (+ `dau_to.png`, `bo_cuc_mat.png` từ `bo_cuc_mat.py`) | `tai_ve/mat_mieng.png` | 8 mắt + 8 miệng |
| `luot_3_nen_trong.txt` | `tai_ve/nen_trong.png` 752 x 1344 | nền hẻm cũ bỏ lão Quạ + vali |

## Chạy lại từ đầu

```
py -3 -I chuan_bi.py      # cắt mảnh -> atom/images, atom/geo.json; ảnh soi soi/cat_*.png
py -3 -I dung_rig.py      # xương, mảnh, lưới, trọng số (atom/ops/0*.ops)
py -3 -I hoat_anh.py      # clip idle, talk, ban, lac_ao, che, chao (atom/ops/clip_*.ops)
py -3 -I xem.py           # GIF + tờ khung soi/<clip>.gif, soi/<clip>_to.png
(atom export atomik -p atom)  rồi  py -3 -I nen_atlas.py   # atlas bảng 256 màu: 4,5 MB -> 0,8 MB
py -3 -I dua_vao_unity.py [--assets]   # nền mới + vali đóng + rig -> ra_unity/ (hoặc thẳng Assets/03 Art/Casino/Cho)
```

Rồi trong Unity: menu "PokiClash/Prefab/Đảo Casino/Chợ đen: dựng scene" (cờ `Temp/casino_market_build.flag`), xem trước không Play:
cờ `Temp/casino_cho_preview.flag` -> `Temp/PokiShots/casino_leu_preview/cho_*.png`.

## Quy ước

- Toạ độ rig: chân lão ở y = 520 (NANG) chứ không ở 0, để mọi mảnh nằm trên mép bàn `DealerRig.TableY` = 500: lớp trước mới có viền
  sticker đúng (bỏ viền chỗ lớp sau phủ).
- Lớp trước: slot tiền tố `tui_` (mặt trước 6 túi), `ban_tay_` (hai bàn tay); còn lại lớp sau. Món hàng kẹp giữa hai lớp.
- Xương `tui_0..5` đặt đúng tâm x, vành túi (geo.json "tui"); MarketScene cho món + thẻ giá bám vị trí, góc của các xương này.
- Sự kiện: `mo_ao` (chao, áo bung), `doi` (lac_ao, giũ áo): hàng trong túi nảy lên; `ting` (ban).
- Đặt trên nền 1144 x 2044: 1 px rig = 0,95 px nền, chân ở (572, 1600), sau vali đóng (`q_vali_dong`, khung 317, 1492, 493 x 340).
- Hình gốc không viền mực: viền trắng + mực do `DealerRig` vẽ lúc chạy.
