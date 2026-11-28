# Video chiêu cuối cho quảng cáo

Mỗi tướng một video riêng: tướng + hiệu ứng tách khỏi trận, nền tối một màu `#2B303A`, khung ngang 16:9, 1920 × 1080, 60 hình/giây.

## File

- `video/<mục>.mp4`: **bản cận**, dùng chính. Mọi clip cùng một khung cỡ cố định quanh hai tướng, nên con bị đánh to bằng nhau khi dựng liền nhau. Cú nhảy vọt cao (Voọc Tướng, cú đập của Tí Tách / Sóng Thần) có thể ra khỏi mép trên rồi đáp xuống.
- `video/rong/<mục>.mp4`: **bản rộng**, thấy trọn mọi thứ kể cả cú nhảy cao; tướng nhỏ hơn.
- `<bản>/<mục>_xem.jpg`: tờ soi 8 khung.
- `<mục>/khung/f_0000.png…`: từng khung chụp cả màn 3840 × 2160 (nền một màu), dùng khi cần cắt khung khác. Không vào git.
- `<mục>/khung_cat.json`: hai vùng cắt đã dùng.
- `nhat_ky.txt`: nhật ký lần quay gần nhất.

Chớp màu phủ cả khung trong khoảng 0,3 giây lúc trúng đòn là chớp màn của game (màu theo chiêu), không phải lỗi.

| Mục | Tướng | Dạng |
|---|---|---|
| `1_hoa_son_long` | Hỏa Sơn Long (boss cuối đảo Hỏa) | dạng cuối |
| `2_vooc_tuong` | Voọc Tướng | dạng 2 |
| `3_vong_ky` | Vong Kỵ | dạng 2 |
| `4_ti_tach` | Tí Tách | dạng 1 |
| `5_song_than` | Sóng Thần (dòng Tí Tách) | dạng 2 |
| `6_than_co` | Thần Cơ | dạng 2 (`robot_co_2`) |

Nhịp mỗi clip: 0,5 giây đứng, tung chiêu cuối, con bị đánh (Cua Kìm) trúng đòn lớn, 1,2 giây đuôi. Không số sát thương, không chữ, không tiếng.

## Quay lại

1. Unity không Play. Menu `PokiClash/Thử/Tướng/Quay video chiêu cuối (quảng cáo, nền tối 16:9)`, hoặc tạo file `Temp/quay_ult_video.flag`.
   - Nội dung cờ trống: quay cả 6 mục.
   - Ghi tên mục hoặc mã tướng (cách nhau dấu phẩy) để quay lại vài mục, ví dụ `3_vong_ky`.
2. Unity tự vào Play, đổi tạm Game view 3840 × 2160, quay, trả Game view và bản lưu, tự Stop.
3. Cuối tour tự chạy `ghep_video.py`. Ghép tay: `py -3 -I ghep_video.py [mục ...]`.

Thêm tướng: sửa mảng `Jobs` trong `Assets/01 Script/Editor/UltVideoTour.cs` (mã tướng, sao: 0 là dạng cuối, 1 là dạng 1).
