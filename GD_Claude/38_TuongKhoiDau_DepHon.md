# 38. Năm tướng khởi đầu: đẹp hơn, hiệu ứng tốt hơn (FTUE)

Bắt đầu 2026-11-29. Người dùng: "để có ftue tốt và khiến người chơi gắn bó với game ở giai đoạn đầu, game cần cho các con đầu tiên phải
đẹp và hiệu ứng tốt. Bây giờ làm việc với 5 con đầu tiên trước". Trước đó là đợt soát animation + FX của 5 tướng khởi đầu và 5 tướng kế
tiếp (quay từ trận thật bằng tour "Quay trang xem tướng"), người dùng bảo "làm theo thứ tự bạn đề xuất".

## Lời dặn từng tướng (2026-11-29)

| Tướng (id) | Hệ | Lời người dùng | Việc |
|---|---|---|---|
| Cầu Gai (`tien_la`) | Mộc | "skill tôi thấy ổn nhưng sẽ phải làm lại fx cây trồi lên ở chiêu mana" | làm lại FX gai / cây trồi (`n_gai`, HatMoc.NGai + HatFbMoc gai_la) |
| Thiết Tinh (`bo_cap`) | Kim | "ổn nhưng các skill còn quá đơn giản" | làm chiêu mana (`n_sat_ban1/2`) và tuyệt kỹ (`n_sat_dap1`, `n_sat_dap`) phong phú hơn (HatSat.cs) |
| Thạch Giáp (`thach_nhan`) | Thổ | "nên làm lại 1 con khác đẹp hơn" | thiết kế tướng mới cho suất ải 1 đảo Thổ (giữ id, thẻ, chỉ số) |
| Tiểu Quỷ Lava (`su_tu_lua`) | Hỏa | "cứ sửa như những gì bạn bảo, chiêu cuối nhìn chưa đủ mạnh, chiêu mana nên cho nó tụ 1 quả cầu to hơn lâu hơn rồi bắn" | dạng 3 trùng dạng 2; thiếu clip evolve ở dạng 1; tuyệt kỹ thiếu lực lúc chạm; chiêu mana đổi sang tụ cầu lớn rồi bắn |
| Tí Tách (`ti_tach`) | Thủy | "chiêu cuối chưa đủ epic" | tuyệt kỹ (`n_va`) epic hơn; chiêu mana 5 đạn nước mảnh (đề xuất trong đợt soát) |

Thứ tự đã đề xuất và được duyệt: (1) dữ liệu Tiểu Quỷ Lava (dạng 3, clip evolve) → (2) FX tướng khởi đầu → (3) chiêu mạnh dần theo dạng
cho 5 tướng kế tiếp.

## Tiến độ

Người dùng 2026-11-29: "làm theo bạn quyết" → bỏ dạng 3 Tiểu Quỷ Lava, FX theo bảng đề xuất, tướng Thổ mới là cáo hổ phách.

- [x] **Tiểu Quỷ Lava** (`HatLava.cs` mới): bỏ dạng 3 (heroes.json, HeroDb, prefab 2 dạng, golden roster `n` 2; golden sim / trận cố định
  tính lại không đổi ô nào); clip `evolve` cho dạng 1 (gộp bản nhẹ dạng 2); clip cast hai dạng (AtomSpine, `--merge-into`): giờ nhả 1,30 /
  1,40 s, rút giáo lấy đà rồi đâm tới lúc nhả. Chiêu mana `n_lava_cau(1)`: cầu lửa tụ ở mũi giáo ~1 s (bán kính ~nửa thân, lửa tóc bị hút vào,
  dung nham nhỏ giọt, hai vòng co, toé tia lúc đầy), bay vồng kéo đuôi lửa + khói, nổ lớn + nổ phụ. Chiêu cuối `n_lava_giang(1)` phát ĐÚNG lúc
  mũi giáo cắm (trước trễ 0,55 s): chớp, hố nứt, hai vòng cung, đá + dung nham bắn, cột dung nham lớn, hai cột phụ (hai nhịp trúng), đạn dung
  nham bay vồng nổ quanh đối thủ, nổ kết.
- [x] **Tí Tách** (`HatTiTach.cs` mới): chiêu mana đạn to gấp đôi (0,14 casterH, viên cuối 1,8 lần, toé lớn). Chiêu cuối dạng 1 `n_tach_mua`:
  mây mưa tụ trong lúc bật lên, rơi đè thành vương miện nước + cột nước cao vượt đầu, mưa xiên, thác dội từ mây (nhịp 2), hai mạch phun hai bên;
  dạng 2 "Sóng Thần" `n_tach_song`: sóng thần (NSong × 1,85) dựng từ chân Tí Tách đổ ập đúng lúc rơi đè, toé lớn, bọt rơi như mưa, sóng dội lần 2.
- [x] **Thiết Tinh** (`HatSat.cs`): chiêu mana thêm pha tụ (lấp lánh hút vào vòng tinh thể trên đầu, hai vòng co), bóng mờ kéo theo tinh thể
  bay, tinh thể găm xong cắm xuống đất quanh đối thủ rồi CỘNG HƯỞNG nổ cùng lúc; bỏ chớp màn của clip cast trong khối game rig. Chiêu cuối
  thêm LỒNG TINH THỂ (6/8 tinh thể lớn bằng chính ảnh tinh thể của rig, nghiêng vào trong) nhốt đối thủ ~0,5 s rồi vỡ tung (nhịp 2).
- [x] **Cầu Gai** (`HatCauGai.cs` mới, `HatMoc.NGai`): thay khung gai lá bằng bụi xương rồng dựng từ mảnh rig Cầu Gai (thân tròn có gân, mào gai
  hồng, gai kem, ụ đất; `Resources/tien_la_2/tien_la_2_tt_*.png`): hàng bụi trồi nối tiếp tới đối thủ, cột ba khúc trồi sau lưng đối thủ + hai
  bụi hai bên, gai bắn tứ tung, cả hàng rút xuống đất. Giờ trúng không đổi.
- [x] ~~Cáo hổ phách~~ (`ArtGen/Spine/inbox/ho_phach_ghichu.md`): người dùng chê concept (2026-11-29), bỏ.
- [x] **Sọ Thạch** (ĐÃ VÀO GAME 2026-11-30 rạng sáng: Nhập dữ liệu + Gắn dạng, tour 2 lượt soi, EditMode 3 bài đỏ cũ, Sổ tướng v11; `ArtGen/Spine/inbox/so_thach_ghichu.md`, 2026-11-29 khuya): người dùng xem Quỷ Đá trong Sổ tướng: "lệch với các tướng
  khác quá và cũng xấu ... nên đổi concept", chọn con gốc Sword x Staff `monster_3353` làm dạng 1, "gen lại theo hệ đất". Bố cục đúng hình
  thật từng mảnh (`so_thach_bo_cuc.py`). Người dùng chọn A (gen lại vân nhẹ `L2_A`); dạng 2 trên `monster_3666` (khủng long sừng lớn lên,
  bản 3354 bị chê "thành voi"), chọn `L2_B`. Rig: `so_thach_manh.py` + `so_thach_rig.py` (dạng 1, đã sửa mắt buồn, gai khuất, hàm, chân xa,
  die sụp, skill bật cao dập nảy hai nhịp, lunge attack), `so_thach2_manh.py` + `so_thach2_rig.py` (dạng 2). Clip evolve gộp bằng
  `quai/doi_so_thach.py th`. FX `HatSoThach.cs`: `n_so_huc*` húc mai, `n_so_ban*` "Tinh Thể Phóng" (tụ ở mũi
  sừng, 3/5 tinh thể bay găm), `n_so_dia*` "Địa Chấn Tinh Thể" (người dùng chọn hướng A: dập đất, vết nứt, ba đợt cụm tinh thể hổ phách,
  vỡ; dạng 2 rừng tinh thể, ba vết nứt, mưa mảnh). Vào game: `doi_so_thach.py` (dữ liệu, tên Anh Skullhorn) + `chep`, vá StageView
  ThoFx / ThoAtk, Nhập dữ liệu, Gắn dạng. Tour lượt 1: lớp lưới nhân vân chì làm hổ phách ra be nhạt (đổi tông đậm), chớp màn be
  che cụm tinh thể (bỏ impactFlash rig dạng 1), đạn mana nhỏ như lá (to gấp đôi). Người dùng cho xoá Resources/quy_da_1, quy_da_2 (đã xoá 11-30). Viền vẽ sau cùng cho cả hai dạng bằng
  `ArtGen/Spine/vien_sau.py` (đường bao, mai, gai từng viên, hốc mắt; khớp chân thân không viền), chân dung vẽ lại, Sổ tướng v12.
- [x] **Quỷ đá** (tướng Thổ mới, ĐÃ VÀO GAME 2026-11-29 tối: Nhập dữ liệu + Gắn dạng, quay tour soi, EditMode 3 bài đỏ cũ; `ArtGen/Spine/inbox/quy_da_ghichu.md`): người dùng "đổi sang 1 dạng quỷ đá, làm bằng đất đá (tách chân tay
  ra kiểu spirit)". Tự dựng rig AtomSpine từ một ảnh (nắm đấm, bàn chân bay rời). Người dùng chọn concept A (sa thạch) cho dạng 1, "làm
  theo đề xuất" cho dạng 2 (B: sừng to, giáp vai bay rời). Rig + clip: `ArtGen/Spine/quy_da/` (agent con). Hiệu ứng `HatQuyDa.cs`
  (`n_quy_dam*` nắm đấm tên lửa, `n_quy_nen*` nện đất sóng chấn gai đá, `n_quy_bua*` búa đôi, vết nứt, cột sa thạch). Vào game bằng
  `ArtGen/Spine/quai/doi_quy_da.py` (giữ id `thach_nhan`, thẻ, chỉ số, cỡ; tên Quỷ Đá Nhi / Quỷ Đá, thẻ Nện Đất / Búa Đá Song Quyền /
  Thân Sa Thạch, thêm bảng tiếng Anh) rồi menu Nhập dữ liệu + Gắn dạng.
- [x] **Tí Tách dạng 2** (người dùng 2026-11-29: "bỏ cái sóng đi"): `n_tach_song` thành "Bão Tách" (bản bão to hơn dạng 1: cột 2,2 tH, mưa
  dày, thác rộng, bốn mạch phun, lốc nước trùm kết rồi sụp toé; `HatTiTach.TachBao` chung hai dạng), tiếng bỏ `fx_song`. Đã vào Unity, quay
  tour soi khung. Tên dạng 2 trong dữ liệu vẫn là "Sóng Thần" (chưa đổi).
- [x] **Tuyệt kỹ Thiết Tinh, Tiểu Quỷ Lava** (người dùng 2026-11-29: "chưa đủ epic, có thể gợi ý cho tôi thêm các pose khác đẹp hơn"; chọn
  "H1, K1"). Đã vào Unity, quay tour soi 3 lần (sửa: chỗ đập Lava nằm trên đường nối hai con vì sân nhìn chéo; tinh thể bánh xe to hơn,
  dạng 1 phóng ít hơn; tinh thể khổng lồ theo cỡ người bắn; bỏ chớp màn). EditMode 255 bài, 3 bài đỏ cũ:
  - Lava "Giáo Núi Lửa" (`n_lava_nui1/n_lava_nui`, `HatLava.NLavaNui`): clip skill mới cả hai dạng (AtomSpine, scratch `h1/h1_d*.ops`): cắm
    khiên, giơ giáo dựng cạnh đầu (runtime chỉ đọc .atomik bản 3, không khoá thứ tự vẽ được nên tay giữ ở cạnh trái đầu), chém bổ qua đỉnh
    đầu 1,42; rig đổi skill từ `lunge` sang `stay`, giờ trúng 1,62. Hạt: ngọn giáo dung nham khổng lồ (kim_lua + lua_lap) mọc từ tay cầm,
    vung có bóng nhoè, đập đất, đường nứt dung nham chạy tới đối thủ, núi lửa trào (NLavaGiang) đúng giờ trúng.
  - Thiết Tinh bản 4 (người dùng: "mũi kim nhìn tạm ổn nhưng nó không xoay thật, phần gió bụi xung quanh cũng chưa đủ lớn và không match với
    mũi kim"): mũi kim là KHOAN đa giác 8 mặt (MSolid, 3 tông tím phẳng, viền mực) quay quanh trục + 3 rãnh xoắn chạy dọc thân; tốc 3 → 18
    rad/s (nhanh hơn thì khung 30 hình/giây nháy ngược); vệt gió xoắn ốc CÙNG góc quay (hai lớp, dày, viền mực), vòng xoáy khí dẹt phụt ra
    ở mũi, bụi đất bay vòng theo phễu từ đất lên khoan; bỏ lốc khí khung vẽ sẵn. Sổ tướng đã cập nhật.
  - Thiết Tinh "Vương Miện Kiếm Tinh" bản 2 (người dùng xem Sổ tướng: "các tinh thể xung quanh merge vào nhau ... thành 1 mũi kim tinh thể
    rất to ... xoay cực nhanh, tạo ra kiểu gió xoáy ... lao thẳng vào đối thủ làm bụi đất bắn ra"): bánh xe → từng viên nhập vào mũi kim treo trên
    đầu (loé nhỏ mỗi viên, loé lớn khi đủ), kim xoay (nhấp nháy, vệt gió xoắn, lốc khí trong), lao chéo cắm đối thủ đúng giờ trúng, bụi đất,
    đá văng, vỡ. Bản 1 dưới đây (mưa kiếm + tinh thể rơi từ trời) đã thay.
  - Thiết Tinh "Vương Miện Kiếm Tinh" bản 1 (`n_sat_vuong1/n_sat_vuong`, `HatSat.NSatVuong`): clip skill mới (bay lên, ngửa, hất tới; dạng 2 tinh
    thể rig xoè rồi tan, dạng 1 gai xoè như cánh), BỎ clip `skill_land` (sân hết nhảy đè), giờ trúng 1,95, bỏ chớp trắng màn của skill. Hạt:
    bánh xe tinh thể quay sau lưng (5 / 8 viên ảnh rig), mưa kiếm găm lần lượt, tinh thể khổng lồ cắm xuống, đứng loé rồi vỡ.
  - Rig đã xuất ra scratch `xuat_1129b/` (khối game sửa bằng `sua_game_1129b.py`), code nháp `nhap_hk` biên dịch sạch; chờ lượt Unity để
    chép, quay tour, soi.
- [ ] Bước (3): chiêu mạnh dần theo dạng cho 5 tướng kế tiếp (Thạch Giải, Hỏa Nhãn, Thiết Vệ, Mầm Ú, Sa Tích).
- [ ] Thử trên Android.

## Câu hỏi đang chờ (2026-11-29)

Trang chọn mẫu (ảnh động không tiếng, hiện tại + mẫu có sẵn trong game, quay bằng tour với cờ `<mã>_<dạng>`):
`C:\Users\ADMIN\AppData\Local\Temp\claude\5e92ce638305c490\986750b7-f6ed-42f2-b0a8-1a6e7a778764\scratchpad\soat\chon\index.html`
(scratchpad có thể bị dọn; khung gốc ở `ArtGen/XemTuong/khung/`, gitignore).

1. Dạng 3 Tiểu Quỷ Lava: bỏ (về 2 dạng như 4 tướng khởi đầu kia, đề xuất) hay vẽ dạng 3 mới.
2. Mẫu FX từng mục (6 mục trong trang): duyệt đề xuất hay đổi mẫu.
3. Tướng Thổ mới: hướng (cáo hổ phách / chuột chũi khoan / rồng đất con / người dùng tự chọn con gốc Sword x Staff).
