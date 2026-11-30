# Màn Đền Huy Hiệu bản sân khấu: ảnh nền 5 đền và 10 huy hiệu (2026-11-30)

Người dùng chê bản cũ (khung giới thiệu, 5 thẻ bệ chữ, hộp danh sách trận): "sáng tạo hơn trong thiết kế đi tôi thấy cái này chưa đẹp,
cần thì tạo hẳn scene riêng". Bản mới: mỗi hệ một ngôi đền vẽ riêng cùng bố cục, vuốt ngang để sang đền khác; huy hiệu gắn vào hốc tròn
trên vách; địch của trận đứng trên sân bằng rig thật; thanh trên là chuỗi trận của bậc (3 sao dưới mỗi nút, rương xong bậc ở cuối rãnh).
Code: `Assets/01 Script/App/Scenes/BadgesScene.cs`, menu dựng `Editor/BadgeTempleMenu.cs`
("PokiClash/Prefab/Nhà và side meta/Đền Huy Hiệu: dựng sân khấu", hoặc cờ `Temp/badge_temple_build.flag`).

## Đã gen (Magnific GPT 2.6, project PokiWar)

| File | Là gì | Prompt | Credit |
|---|---|---|---|
| `nen_thuy_1k.png` | đền Thủy 9:16 (752 × 1344): mái ngói xanh, bảng đá trống, hốc tròn lòng xanh than, cột san hô, thác nước hai bên, sân đá sáng giữa nước | `luot_1_nen_thuy.txt` | 95 |
| `nen_hoa_1k.png`, `nen_kim_1k.png`, `nen_moc_1k.png`, `nen_tho_1k.png` | 4 đền còn lại, ảnh mẫu 1 là đền Thủy (khoá bố cục) | `luot_2_nen_4_he.txt` | 4 × 95 |
| `nen_<hệ>_2k.jpg` | bản phóng classic 2k (preset Art, subtle), 1144 × 2048 | | 5 × 72 |
| `huy_hieu_10_bac_1k.png` | 10 khung huy hiệu theo bậc (Đồng … Thần Thoại) trên nền trong suốt, lưới 5 × 2, lòng kem trống | trong lịch sử Magnific | 95 |

Tổng 1030 credit. Ảnh mẫu: nền Hang Tiềm Năng (`ArtGen/Cave/nen_hang_1k.png`, khoá nét vẽ), bản đồ thế giới (`ArtGen/Islands/refs/world_style.png`).

Ảnh xem nhanh: `xem_5_den.jpg` (5 đền cạnh nhau), `_xem_huy_hieu.jpg` (10 huy hiệu trên nền xanh).

## Đưa vào Unity

1. `py -3 -I do_nen.py`: đo bảng đá, lòng hốc tròn, mặt sân, màu mép trên / đáy của từng đền (ảnh 1k) → `do_nen.json`.
2. `py -3 -I dua_vao_unity.py` ghi vào `Assets/03 Art/Den/`:
   - `den_nen_<hệ>.jpg`: nền dùng trong game, ArtImporter nhập 2048 (luật `/Den/den_nen_`);
   - `den_huy_hieu_<1..10>.png`: huy hiệu cắt khỏi tờ, cao 320 px, có mipmap (luật `/Den/den_huy_hieu_`);
   - `den.json`: số đo trên ảnh 2k + tâm, bán kính lòng kem từng huy hiệu (menu dựng đọc file này).
3. `py -3 -I loc_den.py`: thêm chữ tiếng Anh của màn vào `Assets/Resources/Loc/en/ui.json` (chỉ thêm khoá chưa có).
4. Unity: menu dựng ở trên.

**Gen lại nền thì phải đo lại**: chạy lại bước 1, 2, 4. Chỗ đứng của địch (`Stand`), tâm hốc (`Gate`) và bán kính lòng huy hiệu (`HoleR`)
ghi trong `BadgesScene.cs` theo số đo hiện tại (5 đền trùng nhau trong vài px).
