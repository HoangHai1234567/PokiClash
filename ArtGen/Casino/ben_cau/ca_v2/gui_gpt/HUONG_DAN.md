# Bộ cá bản 2 + icon thanh nút Bến câu (gói gửi GPT)

Người dùng 2026-12-04: "mấy con cá này gen không đẹp, gen lại bộ cá mới, học hỏi clash of critters đi" và "thiết kế lại bộ UI ở dưới nữa".
Dựng lại gói: `py -3 -I C:\Atomik\PokiWar\ArtGen\Casino\ben_cau\ca_v2\build.py`.

## Lượt 1
- `C:\Atomik\PokiWar\ArtGen\Casino\ben_cau\ca_v2\gui_gpt\to_thuy.txt`: tờ 7 cá hệ Thủy (tờ mẫu cho cả bộ). Lưu `C:\Atomik\PokiWar\ArtGen\Casino\ben_cau\ca_v2\tai_ve\to_thuy.png`.
- `C:\Atomik\PokiWar\ArtGen\Casino\ben_cau\ca_v2\gui_gpt\icon_ben_cau.txt`: 4 icon nút (Sổ Cá, giỏ cá, hộp mồi, phao câu). Lưu `C:\Atomik\PokiWar\ArtGen\Casino\ben_cau\ca_v2\tai_ve\icon_ben_cau.png`.

## Lượt 2 (dựng khi đã duyệt tờ Thủy)
- `to_kim.txt`, `to_moc.txt`, `to_hoa.txt`, `to_tho.txt`: lấy tờ Thủy làm ảnh mẫu thứ 4 cho cùng nét. Lưu `to_<hệ>.png` cùng chỗ.

## Ảnh mẫu
- `refs\critters_ca.png`: cá mái chèo đỏ trắng của Clash of Critters, 600 × 600 nền trong suốt: dáng cuộn chữ S, viền đậm, màu tươi. Chỉ học cách
  thiết kế, không chép.
- `refs\icon_style.png`: 8 icon v4 của game trên nền trắng, 1536 × 768 (vương miện, lửa, ba lô, sách tím, lọ bi, phao cứu sinh, quầy, mặt sói):
  nét mực nâu + chì sáp, màu tươi. Đây là nét phải theo.
- `refs\khung_ca.png`: bố cục 7 ô số trên nền hồng tím 1536 × 1024 (4 trên, 3 dưới; ô 7 Cá Vua to nhất).
- `refs\critters_icon.png`: túi mồi đỏ + cần câu xanh của Critters trên nền trắng, 1024 × 512 (chỉ học độ chắc).
- `refs\khung_icon.png`: bố cục 4 ô 2 × 2 trên nền hồng tím.

## Kiểm
- Nền hồng tím phẳng, cá không chạm nhau, không mảnh rời; đúng thứ tự độ hiếm (ô 1–4 trên, 5–7 dưới).
- Viền mực dày (~7 px), vân chì sáp thấy rõ, màu tươi; không bóng đổ, không bóng loáng, không quầng sáng, không chữ.
- Mỗi con một dáng (uốn S / C, nhìn 3/4), mắt quả quyết, không miệng cười toe kiểu linh vật.

## Câu sửa nhanh
- Cá chạm nhau: "Make every fish smaller so there are at least 40 px of magenta between any two fish."
- Dáng nghiêng phẳng: "Redraw fish N in a dynamic 3/4 pose, body bent in an S curve."
- Màu nhạt: "Make all colours more saturated and juicy, like image 1."
- Có bóng: "Remove every shadow and shine; flat colours with crayon grain only."

Cắt vào game: `py -3 -I ArtGen/Casino/ben_cau/ca/cat_ca.py --src ArtGen/Casino/ben_cau/ca_v2/tai_ve`
(ra `Assets/03 Art/Casino/BenCau/Ca/<id>.png`), icon: `py -3 -I ArtGen/Casino/ben_cau/ca_v2/cat_icon.py`.
