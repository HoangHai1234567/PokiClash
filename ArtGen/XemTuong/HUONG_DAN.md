# Sổ tướng: trang xem mọi tướng, đủ đòn, hiệu ứng và tiếng

Trang `web/index.html` hiện cả 50 tướng, mỗi dạng tiến hóa một video quay từ trận thật trong Unity. Có nút xem từng đòn: Ra sân, Đứng, Đánh, Chiêu, Tuyệt kỹ, Trúng đòn, Diễn hết.

- Hình: clip của rig, hiệu ứng hạt của sân (StageView, Hat*.cs), nền tối một màu `#2B303A`. Con bị đánh là lính của ải 3 (Tôm Đấm).
- Tiếng: tiếng chiêu (SkillSfx), tiếng whoosh / card / ult, tiếng trúng đòn. Tour ghi tên và độ to từng tiếng theo khung, script ghép trộn lại từ file gốc. Mỗi tiếng bị cắt ở cuối đoạn của nó.
- Đánh, Chiêu, Tuyệt kỹ diễn như `BattlePlayer`:
  - có tia thì chiêu mana bắn tia, không thì dùng clip chiêu;
  - con bị đánh trúng đòn lúc hiệu ứng chạm thân.
- Không có số sát thương, chữ, khung cắt tuyệt kỹ.

## Mở trang

Mở thẳng `web/index.html` bằng Chrome/Edge (đọc `data.js`, không cần máy chủ).

Phím:
- `1`–`6`: từng đòn;
- `0`: diễn hết;
- `←` `→`: đổi tướng;
- `↑` `↓`: đổi dạng;
- `M`: bật / tắt tiếng.

## Quay lại

1. Unity không Play, báo các phiên khác trước (tour giữ Unity khoảng 25 phút cho cả 105 dạng).
2. Tạo file `Temp/quay_xem_tuong.flag`, hoặc dùng menu `PokiClash/Thử/Tướng/Quay trang xem tướng (mọi dạng, đủ đòn + tiếng)`.
   - Nội dung cờ trống: quay tất cả.
   - Ghi mã tướng hay `<mã>_<dạng>` (dạng tính từ 0, cách nhau dấu phẩy) để quay lại vài dạng, ví dụ `ti_tach,lan_hoa_2`.
3. Unity tự vào Play từ Boot, quay rồi tự Stop. Game view được trả về cũ, bản lưu được sao lưu và trả lại. Khung ra `khung/<mã>_<dạng>/`, nhật ký ở `nhat_ky.txt`.
4. Ghép: `py -3 -I ghep_xem_tuong.py [mã | mã_dạng ...]`.
   - Ra `web/v/*.mp4` (H.264 960 × 540, 30 hình/giây, kèm tiếng), `web/p/*.jpg` (ảnh đại diện), `web/data.json` và `data.js`.
   - Nén nặng / nhẹ hơn: đặt biến `XEM_CQ` (mặc định 36, số nhỏ thì nét và nặng hơn).
   - Chỉ viết lại danh sách: `--data`.

Code: `Assets/01 Script/Editor/HeroShowcaseTour.cs` (tour), `ghep_xem_tuong.py` (cắt khung, trộn tiếng, mã hoá).

`khung/`, `web/v/`, `web/p/` không vào git: hình và chuyển động có phần của rig ngoài (aola, Sword x Staff). Không đăng công khai.
