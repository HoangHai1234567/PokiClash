# Banner động Sọ Thạch Nhi (thach_nhan, hệ Thổ): giai đoạn 1, 3 concept

Người dùng 2026-12-02: banner động cho 4 tướng khởi đầu còn lại, đẹp ngang bản mẫu "Tí Tách lướt sóng", sáng tạo.
Mỗi concept một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu và tự lưu ảnh (máy chạy: `py -3 -I ArtGen/Hud/sanh_v4/banner_thach_nhan/chay.py 3`).

## Ảnh mẫu (cùng thứ tự trong mọi file)

1. `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\mau\so_thach_1_game.png`: Sọ Thạch Nhi trong game, nền trắng, nhìn ngang quay phải: sọ đá kem có vân sọc nâu nhạt và vết nứt, tinh thể hổ phách cam (sừng lớn phía trước, một viên trên đỉnh, một viên to sau sọ, hàng nhỏ dọc lưng), một mắt xếch nâu, thân nâu sẫm có chấm vuông, bốn chân ngắn, móng vàng (820x1024).
2. `C:\Atomik\PokiWar\Assets\03 Art\HeroCards\Resources\HeroCards\so_thach_1.png`: ảnh thẻ cận mặt, nền tím vân chì (384x480).
3. `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: bản đồ thế giới vẽ tay, nét mực nâu, vân chì sáp (1024x1536).

## File prompt và chỗ lưu (ngang 1536x1024, game lấy cửa sổ y 286..738)

- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\gui_gpt\concept_a.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\tai_ve\concept_a.png`: Đá Lăn Thần Tốc
- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\gui_gpt\concept_b.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\tai_ve\concept_b.png`: Hội Diều Rồng
- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\gui_gpt\concept_c.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\tai_ve\concept_c.png`: Đảo Đá Bay

## Lượt 2: vẽ lại theo bố cục ghép (lượt 1 sai cỡ so với khung)

Viền khung che thêm ~50 px trên / dưới cửa sổ, chỗ thấy thật là y 335..688. `bo_cuc.py` thu / dời mảnh của chính concept lượt 1 (`bo_cuc\bo_cuc_<a|b|c>.png`, 1536x1024, ghép thô: mép cắt, lề mờ) làm ảnh mẫu 1; ảnh mẫu 2..4 như trên.

- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\gui_gpt\concept_a_v2.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\tai_ve\concept_a_v2.png`: Đá Lăn Thần Tốc
- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\gui_gpt\concept_b_v2.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\tai_ve\concept_b_v2.png`: Hội Diều Rồng
- `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\gui_gpt\concept_c_v2.txt` -> `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_thach_nhan\tai_ve\concept_c_v2.png`: Đảo Đá Bay

## Cách kiểm

- Đúng tướng: sọ đá kem có sọc + nứt, tinh thể cam đúng chỗ, một mắt xếch, thân nâu bốn chân, móng vàng; không thêm miệng, tay.
- Nét vẽ tay viền nâu sẫm, vân chì sáp; tô phẳng, không bóng (kể cả bóng dưới chân), không sáng, không quầng, không gradient.
- Không chữ, không khung. Tướng to (300–360 px), nằm giữa x 170–900 trong cửa sổ y 286..738; góc dưới phải (sau đường chéo từ góc trên phải xuống x≈1135 ở đáy) không có thứ quan trọng.
- Khối cảnh lớn chuyển động (tuyết lở bụi / diều rồng / đảo bay + thác cát) là hình rõ, tách được lớp.

## Câu sửa nhanh (gen_codex.py --note "...")

- "Keep the hero exactly like image 1: cream rock skull with stripes, amber crystals, one slanted eye, dark-brown body."
- "Remove every shadow under the hero and objects; flat colours only."
- "Make the hero bigger (about 340 px tall) and keep it between x=170 and x=900."
- "Remove all text and letters."
