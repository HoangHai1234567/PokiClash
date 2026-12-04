# Máy bi bản 5: ô thưởng, bàn điều khiển, nấm, bảng số (2026-12-04)

Dựng bằng `py -3 -I ArtGen/Pachinko/v5/build_v5.py`. Gen từng file (Codex): `py -3 -I ArtGen/Spine/gen.py <file>`; Codex hết hạn mức thì
`py -3 -I ArtGen/Spine/gen_magnific.py <file>`. Ảnh lưu ở `C:\Atomik\PokiWar\ArtGen\Pachinko\tai_ve\hai_trinh\v5`.

| File prompt | Ảnh ra | Là gì |
|---|---|---|
| ban_v5.txt | ban_v5.png | bàn điều khiển giả 3D mới: bỏ cuộn dây, la bàn; tấm cược bầu dục (trái) và khay rương (phải) nằm phẳng trên mặt bàn cùng ổ nút |
| o_thuong_v5.txt | o_thuong_v5.png | khung ô thưởng viền trắng (game tô màu độ hiếm), viên số, vòng huy hiệu tướng, khung quý có sao góc |
| tranh_mon_v5.txt | tranh_mon_v5.png | 6 tranh món cùng nét tranh thẻ: bi, XP, đá tiềm năng, đá tiến hóa, đá tinh, xấp thẻ |
| nam_v5.txt | nam_v5.png | nấm thưởng kiểu ô cửa sổ đồng có rãnh trống cho vòng tiến độ (thường, sáng), icon rương bạc, icon 3 bi |
| bang_so_v5.txt | bang_so_v5.png | bảng số kiểu bảng tên tủ: ray đỏ 32 bóng kem, màn xanh than, trụ gỗ xanh ngọc hai đầu, thấp hơn bảng cũ |
| cot_bang_v5.txt | cot_bang_v5.png | một cột gỗ xanh ngọc đai đồng thẳng đứng (120 x 960 giữa ảnh 1024), game đặt hai cột dưới hai trụ đầu bảng số, chân khuất sau vòm |

Ảnh mẫu (thư mục `C:\Atomik\PokiWar\ArtGen\Pachinko\v5\refs`):
- `khung_*.png`: khung bố cục nền hồng tím (magenta), vùng tô màu nhạt đánh số, nét xanh; chỉ là ghi chú.
- `ban_dieu_khien_cu.png` (1720x600, nền trắng): bàn điều khiển đang dùng (có cuộn dây, la bàn).
- `than_may_hien_tai.png` (680x1020, nền trắng): cả tủ máy hải trình đang dùng.
- `tranh_the_mau.png` (1344x560): 6 tranh thẻ (Hổ Khoan và 4 thẻ chung) làm mẫu nét cho tranh món.
- `icon_mon_hien_tai.png` (1280x256, nền trắng): icon bi, XP, đá tiềm năng, đá tiến hóa, đá tinh hiện có.
- `ruong_bac_hien_tai.png`: rương bạc của game. `nam_hien_tai.png`: nấm cũ (thường, sáng) trên nền xanh than.
- `bang_so_cu.png` (1024x267, nền trắng): bảng số đang dùng (bản 5).
- `dinh_tu_hien_tai.png` (1360x747, nền trời xanh nhạt): đỉnh tủ với bảng số lơ lửng trên vòm (lý do làm cột đỡ). Ảnh màn hình người dùng gửi ở `C:\Atomik\PokiWar\ArtGen\Pachinko\v5\anh_nguoi_dung`.

Kiểm: nền ngoài vật là magenta phẳng; không chữ (trừ XP trên ngôi sao); không bóng đổ; bàn điều khiển giữ ổ đúng chỗ, tấm cược và khay
nằm phẳng cùng góc nhìn với ổ; rãnh nấm đều, trống; bảng số đủ bóng tách rời, màn trống.

Câu sửa nhanh: "keep the background flat magenta", "remove all text", "the bet plate and the tray must lie flat on the desk like the socket",
"leave the channel ring empty and evenly wide".
