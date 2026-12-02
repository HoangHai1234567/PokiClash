# Banner động Tiểu Quỷ Lava (su_tu_lua): giai đoạn 1, 3 concept

Mỗi lượt một file prompt (tiếng Anh). Gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.
Máy chạy bằng `chay.py` (Codex song song); hết hạn mức Codex thì `ArtGen/Spine/gen_magnific.py <file prompt>` (trần 100 credit / ảnh).

## Ảnh mẫu (cùng thứ tự trong mọi file)

1. `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\mau\quy_lava_1_game.png`: Tiểu Quỷ Lava trong game, 820x1024 nền trắng, cả người: thân trứng đỏ gạch, bụng hồng cá hồi viền gợn, 3 đốm,
   2 sừng đá nâu sẫm vân nứt cam, tóc lửa đỏ-cam-vàng cao hơn đầu, mắt vàng xếch, 2 răng nanh, 2 nắm đấm đá to, khiên đá, lưỡi dung nham cam.
2. `C:\Atomik\PokiWar\Assets\03 Art\HeroCards\Resources\HeroCards\quy_lava_1.png`: ảnh thẻ 384x480, cận mặt cùng tướng trên nền xanh lục, nét vẽ tay to.
3. `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png`: bản đồ thế giới vẽ tay 1024x1536 (nét mực nâu, vân chì sáp).

## Ba file prompt

| File | Lưu vào | Cảnh |
|---|---|---|
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\gui_gpt\concept_a.txt` | `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\tai_ve\concept_a.png` | A: Bóng chày núi lửa |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\gui_gpt\concept_b.txt` | `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\tai_ve\concept_b.png` | B: Múa rồng lồng đèn |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\gui_gpt\concept_c.txt` | `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\tai_ve\concept_c.png` | C: Cá voi cực quang |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\gui_gpt\concept_a2.txt` | `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\tai_ve\concept_a2.png` | A2: Bóng chày núi lửa (lượt 2) |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\gui_gpt\concept_c2.txt` | `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\tai_ve\concept_c2.png` | C2: Cá voi cực quang (lượt 2) |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\gui_gpt\concept_a3.txt` | `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\tai_ve\concept_a3.png` | A3: sửa trên concept_a.png |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\gui_gpt\concept_c3.txt` | `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_su_tu_lua\tai_ve\concept_c3.png` | C3: sửa trên concept_c2.png |

## Cách kiểm

- Đúng tướng: thân trứng đỏ gạch, bụng hồng viền gợn, 3 đốm, 2 sừng đá vân cam, tóc lửa ba màu, mắt vàng xếch, 2 nanh, nắm đấm đá to, chân đá.
- Nét: viền mực nâu sẫm hơi rung, vân chì sáp rõ; tô phẳng, không bóng, không quầng sáng, không gradient; không chữ, không khung.
- Bố cục: cắt thử cửa sổ y 286..738; tướng to trong khoảng 10–60 % bề ngang, trọn tóc lửa trong cửa sổ; góc dưới phải (phải đường
  xiên từ góc trên phải xuống 74 % bề ngang ở đáy) không có thứ quan trọng.

## Câu sửa nhanh (chay / gen_codex --note "...")

- "Keep the hero exactly like image 1: brick-red egg body, two dark-stone horns with orange cracks, tall flame hair, huge stone fists."
- "Make the hero bigger: about 420 px tall inside the window y 286..738, centred around x=450."
- "Flat colouring only: remove every shadow, highlight, glow and gradient."
- "Remove all text and letters."
- "Move everything important out of the lower-right corner (right of the line from x=1536,y=286 to x=1137,y=738)."
