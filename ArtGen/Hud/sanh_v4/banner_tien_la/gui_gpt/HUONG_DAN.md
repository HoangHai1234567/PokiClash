# Banner động Cầu Gai Nhí (tien_la_1, hệ Mộc): giai đoạn 1, 3 concept

Mỗi concept một file prompt, gửi GPT (Codex) đường dẫn file là đủ (máy tự chạy: `py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/chay.py 3`).
GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh. Sinh lại file prompt: `build_concept.py`.

| File prompt | Lưu vào | Cảnh |
|---|---|---|
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_tien_la\gui_gpt\concept_a.txt` | `tai_ve\concept_a.png` | Rodeo bọ tê giác (đồng cỏ thu, trời cam) |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_tien_la\gui_gpt\concept_b.txt` | `tai_ve\concept_b.png` | Múa lân đêm hội (trời chàm, đèn lồng, pháo hoa hình hoa) |
| `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_tien_la\gui_gpt\concept_c.txt` | `tai_ve\concept_c.png` | Khinh khí cầu bồ công anh (trời tím nhạt, đảo bay) |

## Các lượt đã gen (2026-12-02) và bản chọn

- A: `concept_a` tướng nhỏ, sừng như đuôi bọ cạp; `concept_a2` tướng to nhưng đầu bọ nằm dưới cửa sổ; `concept_a3` bố cục đúng, tướng nhỏ,
  răng nhọn; **`concept_a4`** (vẽ lại a3, ảnh mẫu 4 = a3): răng, chấm đúng ảnh 1, tướng vẫn ~280 px.
- B: `concept_b` tướng đẹp nhưng đèn lồng, pháo hoa nằm trên cửa sổ; `concept_b2` có khối sáng tối, đèn trời phát sáng (bỏ);
  **`concept_b3`** (vẽ lại b, ảnh mẫu 4 = b): đồ lễ hội vào trong cửa sổ.
- C: **`concept_c`**; `concept_c2` tướng nhỏ, bồ công anh nằm ngang như cái chuỳ (bỏ).
- Lượt vẽ lại (`a4`, `b3`) có thêm `image 4` = ảnh lượt trước.

## Ảnh mẫu (cả 3 file dùng chung, đúng thứ tự)

1. `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\mau\tien_la_1_game.png` (820 x 1024, nền trắng): Cầu Gai nhìn thẳng, cả người.
   Xương rồng tròn xanh lá, gân dọc xanh sẫm, chấm kem, vài gai nón kem; vương miện ~7 cánh hồng nhọn có gân; **không có mắt**,
   mặt là cái miệng to há rộng (dải răng kem lởm chởm trên dưới, trong đỏ tía); tay ba khoanh tròn, nắm đấm ba gai; chân ngắn ba móng.
2. `C:\Atomik\PokiWar\Assets\03 Art\HeroCards\Resources\HeroCards\tien_la_1.png` (384 x 480, nền xám gạch chì): ảnh thẻ, cận mặt + nắm đấm.
3. `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png` (1024 x 1536): bản đồ thế giới vẽ tay, mẫu nét mực nâu + vân chì sáp.

## Cách kiểm

- Đúng tướng: không mọc mắt, mũi, mũ; đủ cánh hồng, gân, chấm, gai, tay khoanh tròn; màu và tỉ lệ như ảnh 1.
- Nét: viền nâu sẫm rung tay, vân chì sáp rõ, tô phẳng; không bóng, không điểm sáng, không quầng, không gradient; không chữ, không khung.
- Bố cục: cửa sổ y 286..738; tướng to (280–360 px), nằm khoảng x 154..922; góc dưới phải (sau đường xiên tới x≈1137 ở đáy) trống thứ quan trọng.
- Soi chung: `py -3 -I ArtGen/Hud/sanh_v4/banner_tien_la/xem_concept.py` -> `banner_tien_la\xem_concept.jpg`.

## Câu sửa nhanh (gen_codex.py --note "...")

- "The hero has NO eyes: remove the eyes, its face is only the huge toothy mouth."
- "Keep the hero design exactly like image 1: ringed spiky arms, pink petal crown, cream dots and thorns."
- "Remove every shadow, highlight and glow: flat colours only."
- "Make the hero bigger (about 330 px tall) and move it inside x=154..922."
- "Remove all text and letters."

## Giai đoạn 2: tách lớp concept A (mã `cuoi_bo`, người dùng chọn 2026-12-02)

Ảnh mẫu duy nhất: `C:\Atomik\PokiWar\ArtGen\Hud\sanh_v4\banner_tien_la\tai_ve\concept_a4.png` (1536 x 1024, concept đã chọn). Mỗi lớp
vẽ đúng khung concept trên nền hồng sen #FF00FF (trời thì đục). Sinh file: `build_lop.py`; chạy: `chay.py 6 lop_...`.

| File prompt (`gui_gpt\`) | Lưu vào (`tai_ve\`) | Lớp |
|---|---|---|
| `lop_troi.txt` | `lop_troi.png` | trời cam + mặt trời + mây (đục) |
| `lop_co.txt` | `lop_co.png` | đồi cỏ vàng |
| `lop_bo_than.txt` / `lop_bo_dau.txt` / `lop_bo_canh.txt` | `lop_bo_*.png` | thân bọ / đầu + sừng / hai cánh màng |
| `lop_bo_chan2.txt` | `lop_bo_chan2.png` | hai chân trước tách rời (lượt 1 `lop_bo_chan` dính nhau, bỏ) |
| `lop_tuong_than.txt` / `lop_tuong_tay.txt` / `lop_tuong_hoa.txt` | `lop_tuong_*.png` | thân Cầu Gai (miệng) / hai tay / vương miện cánh hoa |
| `lop_day.txt` | `lop_day.png` | thòng lọng dây hoa + dây cương |
| `lop_hat.txt` | `lop_hat.png` | tờ hạt 4 x 3: lá thu, cánh hoa, bụi |

Kiểm: đúng chỗ đúng cỡ với concept (chuan_bi.py dò dời, tờ `atom\xem_chuan_bi.jpg`), nền hồng sen phẳng, mảnh bị che vẽ đủ.
Rig và clip: `atom\` (chuan_bi.py -> rig.py -> hoat_anh.py -> xuat.py -> xem.py gif kiem, tinh.py; kiem_noi.py, kiem_nhay.py).
