# Banner động Thiết Tinh Nhi (`bo_cap`): giai đoạn 1, 3 concept

Mỗi lượt một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh. Chạy cả ba:
`py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/chay.py 3`.

## Ảnh mẫu (chung cho cả ba)

1. `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\mau\tinh_sat_1_game.png`: Thiết Tinh Nhi trong game, 820x1024 nền trắng, cả người: thân tròn trắng kem, mắt vàng viền xanh đậm, cười một răng nanh,
   vương miện 3 tinh thể xanh lam, 2 cánh tinh thể, 2 tinh thể xanh ngọc nhỏ, đuôi tinh thể tím.
2. `C:\Atomik\PokiWar\Assets\03 Art\HeroCards\Resources\HeroCards\tinh_sat_1.png`: ảnh thẻ 384x480, cận mặt trên nền vàng đất.
3. `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: bản đồ thế giới vẽ tay 1024x1536 (nét mực nâu, vân chì sáp).

## File prompt và chỗ lưu

- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_bo_cap\gui_gpt\concept_bo_cap_a.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_bo_cap\tai_ve\concept_bo_cap_a.png`: A Mine-Cart Stunt
- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_bo_cap\gui_gpt\concept_bo_cap_b.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_bo_cap\tai_ve\concept_bo_cap_b.png`: B Brass Parade
- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_bo_cap\gui_gpt\concept_bo_cap_c.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_bo_cap\tai_ve\concept_bo_cap_c.png`: C Sleeping Dragon's Hoard

## Cách kiểm

- Đúng tướng: thân kem, mắt vàng viền xanh đậm, lông mày cau, một răng nanh, sao trên má, đủ tinh thể (vương miện 3, cánh 2, xanh ngọc 2,
  đuôi tím); tay chỉ là mẩu tròn nhỏ, không mọc tay dài.
- Nét: viền nâu sẫm rung tay, chì màu sáp, tô phẳng; không bóng, không ánh kim, không quầng sáng; không chữ, không khung.
- Bố cục: trong cửa sổ y 286..738 tướng to ở khoảng x 160..920, mặt rõ; góc dưới phải (mép xiên) chỉ có cảnh.

## Câu sửa nhanh (gen_codex.py --note "...")

- "Keep the hero exactly as image 1: tiny stubby hands only, all crystals, amber eyes, one fang."
- "Remove all shading, shine and highlights on gold, gems and metal: flat colours only."
- "Remove all text, letters and numbers."
- "Make the hero bigger and move it left so it sits between x=160 and x=920 inside the window y=286..738."

# Giai đoạn 2: tách lớp concept C "Thiết Tinh trộm ngọc" (`trom_ngoc`, người dùng chọn 2026-12-02)

Sinh bằng `build_lop.py`, chạy `py -3 -I ArtGen/Hud/sanh_v4/banner_bo_cap/chay.py 5 lop_hang lop_rong ...`. Ảnh mẫu chung: `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_bo_cap\tai_ve\concept_bo_cap_c.png` (concept C 1536x1024; game lấy cửa sổ y 266..718). Riêng lớp tinh thể đính thêm ảnh tướng trong game (`C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\mau\tinh_sat_1_game.png`) để vẽ đủ cánh phải bị ngọc che.

| File prompt (`gui_gpt\`) | Ảnh lưu (`tai_ve\`) | Là gì |
|---|---|---|
| `lop_hang.txt` | `lop_hang.png` | nền hang trống (đặc, không hồng sen) |
| `lop_rong.txt` | `lop_rong.png` | con rồng ngủ, vẽ đủ phần bị che, nền hồng sen |
| `lop_rong_mat_ti.txt`, `lop_rong_mat_nua.txt` | `lop_rong_mat_ti.png`, `lop_rong_mat_nua.png` | rồng y hệt, mắt trái hé / mở nửa (chỉ lấy miếng mắt) |
| `lop_vang.txt` | `lop_vang_2.png` (bản dùng) | đống vàng; lượt 1 `lop_vang.png` đắp cao che mõm rồng, lượt 2 ghi rõ mép trên |
| `lop_tuong.txt` | `lop_tuong.png` | thân tướng (mặt, tay, chân), không tinh thể, không ngọc |
| `lop_tinh_the.txt` | `lop_tinh_the.png` | 9 tinh thể + đuôi tím, vẽ đủ |
| `lop_ngoc.txt` | `lop_ngoc.png` | viên hồng ngọc, vẽ đủ |
| `lop_fx.txt` | `lop_fx.png` | tờ 3 x 3 hạt: dơi 2 khung, xu thẳng / nghiêng, lấp lánh, mảnh tinh thể, khói, mồ hôi, vụn ngọc |

Cách kiểm: mọi lớp đúng chỗ đúng cỡ concept (chuan_bi.py tự dò độ dời, tờ so `atom\xem_chuan_bi.jpg`); nền hồng sen phẳng; không chữ, không bóng.
Rig + clip: `atom\chuan_bi.py` -> `atom\rig.py` / `atom\hoat_anh.py` -> `atom\kiem_noi.py` -> `atom\xuat.py` -> `atom\xem.py gif kiem`.
