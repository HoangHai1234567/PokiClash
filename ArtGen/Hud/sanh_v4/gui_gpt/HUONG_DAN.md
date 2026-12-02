# UI sảnh bản 4: icon đơn giản + banner người chơi

Người dùng 2026-12-02: sảnh gọn kiểu Clash Royale; icon nhận quà / cột phải đơn giản, màu nổi; nút ≡; banner tĩnh thay ô cấp.
Mỗi lượt một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.
Ảnh mẫu chung: `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png` (bản đồ thế giới vẽ tay 1024x1536: nét mực nâu, vân chì sáp). Banner hệ thêm ảnh đảo của hệ đó (`C:\Atomik\PokiWar\Assets\03 Art\Islands\sanh_dao_<hệ>.png`, ảnh đảo nhìn từ trên, nền trong).

## Tờ icon (ngang 1536x1024, lưới 3 x 2 ô 512, nền hồng sen phẳng #FF00FF)

- `gui_gpt\to_icon_a.txt` -> `tai_ve\to_icon_a.png`: den, hang, so_phep, so_the, afk, lo_bi
- `gui_gpt\to_icon_b.txt` -> `tai_ve\to_icon_b.png`: nhap_mon, khoi_hanh, flash, hot, relief, companion
- `gui_gpt\to_icon_c.txt` -> `tai_ve\to_icon_c.png`: nearstar, jump, newisle, comeback, chain, offer
- `gui_gpt\to_icon_d.txt` -> `tai_ve\to_icon_d.png`: menu, cup, flag, pen, crown, fav

## Banner (ngang 1536x1024, game lấy cửa sổ y 272..752)

- `gui_gpt\banner_ban_do.txt` -> `tai_ve\banner_ban_do.png`: Bản Đồ
- `gui_gpt\banner_thuy.txt` -> `tai_ve\banner_thuy.png`: Biển Xanh (ảnh đảo thuy)
- `gui_gpt\banner_hoa.txt` -> `tai_ve\banner_hoa.png`: Núi Lửa (ảnh đảo hoa)
- `gui_gpt\banner_moc.txt` -> `tai_ve\banner_moc.png`: Rừng Già (ảnh đảo moc)
- `gui_gpt\banner_kim.txt` -> `tai_ve\banner_kim.png`: Xưởng Máy (ảnh đảo kim)
- `gui_gpt\banner_tho.txt` -> `tai_ve\banner_tho.png`: Hẻm Đá (ảnh đảo tho)

## Cách kiểm

- Icon: một vật to, hình bóng rõ, tối đa 3 màu tươi + nét mực nâu; không lấp lánh, không chữ, không bóng; nền hồng sen phẳng không vân.
- Sáu icon một tờ cùng nét, cùng độ dày viền; mỗi icon nằm gọn trong ô, cách mép ô ≥ 40 px.
- Banner: cảnh to, ít chi tiết, đọc được khi nhỏ; 1/4 dưới cửa sổ đơn giản (game in tên đè); không chữ, không nhân vật.

## Câu sửa nhanh (gen.py --note "...")

- "Simpler: fewer inner lines, no small details, one big readable shape."
- "The background must be perfectly flat magenta #FF00FF with no texture."
- "Keep every icon inside its own 512 cell with at least 40 px of margin."
- "Remove all text and letters."
