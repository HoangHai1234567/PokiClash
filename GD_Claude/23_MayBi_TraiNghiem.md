# Máy bi: hiệu ứng và trải nghiệm (cần phóng, đèn chạy, jackpot, rương)

Viết 2026-11-20. Người dùng dặn: "quét app AtomSpine mới, làm thêm VFX cho máy bắn bóng, đèn chạy, jackpot FX, animation khi mở
rương (rương shake nhẹ nhắc người chơi mở, hé hé, trong trong glowing), lên plan cải thiện trải nghiệm khi chơi pinball", rồi
duyệt kế hoạch ("làm đi") với các lựa chọn Claude đề xuất. Nền tảng máy bi và các hiệu ứng đã có: `07_MayBi.md`.

## Đã chốt (2026-11-20)

1. **Rig rương làm bằng AtomSpine** (`D:\AtomSpine`, CLI `packages/cli/dist/atom.mjs`; bản dựng sẵn đã có `vfx.*`, `fx.*` dù chuỗi
   phiên bản còn ghi 0.1.0). Chạy trong Canvas bằng **gói Unity của AtomSpine** (`AtomikGraphic`, uGUI):
   - `Packages/manifest.json`: `"com.atomspine.runtime": "https://github.com/HoangHai1234567/AtomSpine.git?path=/runtimes/unity#v0.2.0"`
     (repo riêng tư: máy cần đăng nhập git GitHub);
   - define `ATOMSPINE_DISABLE_IMPORTER` (giữ `Editor/AtomikImporter.cs` của dự án cho `.atomik`); rig của gói nạp lúc chạy từ
     `.bytes` bằng `AtomikFile.Load`.
2. **Hình rương tách từ ảnh có sẵn** (0 credit): `pk_ruong_<bậc>_than`, `_nap`, `_mo_sach`; lòng sáng và tia vẽ bằng script.
3. **Sáng trong rương**: quầng mềm ấm (máy bi được phép quầng, gradient từ 2026-11-10, `MachineGlow`) cộng tia phẳng.
4. **Jackpot**: được chậm máy, phóng to nhẹ, chớp mạnh; thêm tuỳ chọn "giảm nhấp nháy" trong cài đặt.
5. **Không làm**: giả "suýt trúng" (kết quả chọn trước nên làm được, nhưng là mánh máy cờ bạc; giữ nguyên tắc hiệu ứng tỉ lệ
   với giá trị thật của `07_MayBi.md`).

## Kế hoạch

| Giai đoạn | Việc |
|---|---|
| **1. Rương** | Rig 3 bậc (thân, lòng sáng, tia lọt khe, nắp, rương mở sạch, lấp lánh). Clip `cho` (đứng thở), `nhac` (nhắc mở: nhún, lắc hai nhịp, nắp hé hai lần có sáng ấm và tia lọt khe, sập lại; lặp khoảng 3 giây), `gong` (gồng: lắc mạnh dần, nắp lạch cạch, sáng tăng), `bat` (nắp bật, sự kiện `open` đổi sang rương mở sạch), `mo` (mở rồi, lòng sáng phập phồng). Dùng cho rương chờ trong khay (nhắc mở khi máy rảnh, lệch nhịp) và màn mở rương |
| **2. Cần phóng, đèn** | Mũi tên đèn dọc làn chạy lên khi sẵn sàng; lúc phóng đèn làn bật theo bi, vòng loé ở miệng ống, chạm gờ đỉnh nấm sáng và màn rung rất nhẹ. Kịch bản đèn vòm theo trạng thái (chờ, sẵn sàng, đang thả, trúng ô, rương bạc, jackpot, lên cấp). Hàng đèn dưới 5 ô: bi xuống thấp thì đèn chạy qua các ô rồi dừng ở ô thật |
| **3. Jackpot** | Báo trước 0,5–0,8 giây (đèn kiểu jackpot, chậm máy, phóng to nhẹ về ô, tiếng trống dồn); lúc trúng thêm chữ "JACKPOT!" nảy từng chữ (rig), vòi xu, giấy màu, rung màn, rung máy; sau đó rương vàng bay vào khay rồi nhắc mở |
| **4. Trải nghiệm** | Rương bay vào khay; mở mức cược mới (hút vào nút rồi nổ); bàn tay chỉ nút Thả khi rảnh khoảng 6 giây; vòng nấm từ 80 % phập phồng; tiếng chạm đinh cao dần trong một bi, tiếng và rung theo bậc thưởng; tuỳ chọn giảm nhấp nháy |
| **5. Thử máy thật** | Android: đọc được, nhịp, hiệu năng (số hạt, số Image) |

## Tiến độ

- 2026-11-20: viết kế hoạch; bắt đầu giai đoạn 1.
- 2026-11-20: **giai đoạn 1 (rương) xong, đã chạy trong Unity**:
  - gói `com.atomspine.runtime` v0.2.0 đã vào `Packages/manifest.json`; define `ATOMSPINE_DISABLE_IMPORTER` cho Standalone, Android,
    iPhone (menu `PokiClash/Cài đặt/AtomSpine: bật define tắt importer của gói`, `Editor/AtomSpineSetup.cs`); asmdef `PokiClash.Game`,
    `PokiClash.Editor` tham chiếu `AtomSpine.Runtime` (người dùng cho sửa).
  - rig: `ArtGen/Pachinko/ruong_rig/build_rig.py` dựng ba dự án AtomSpine `ruong_rig/<go|bac|vang>/` (ops trong `rig.ops`, tờ soi
    `.atomspine/soi_*.png`), xuất `--atlas-cap 240` vào `Assets/03 Art/Pachinko/Rig/ruong_<bậc>.bytes` (khoảng 360 KB mỗi bậc,
    atlas khoảng 440 px). Thân, nắp, rương mở sạch là ảnh có sẵn; quầng mềm và tia vẽ bằng script; lấp lánh `fx_sparkle`. Gỗ 3 tia,
    bạc 4, vàng 5.
  - clip: `cho`, `nhac` (3,2 giây lặp: nhún, lắc, nắp hé nhỏ rồi hé to; khe phát sáng, tia lọt khe toả hai bên, lấp lánh bay lên;
    sập lại), `gong` (0,6 giây), `bat` (sự kiện `open` ở 0,07 giây đổi sang rương mở, đổi thứ tự vẽ cho quầng, tia đè lên lòng
    rương), `mo` (lòng sáng phập phồng, tia gom lên).
  - `Kit/Ruong` có con `rig` (`AtomikGraphic`, tắt sẵn) và ba file rig (menu `PokiClash/Prefab/Máy bi/rig rương (AtomSpine)`,
    `Editor/MachineChestRigMenu.cs`). `ChestIcon.PlayRig/StopRig`; rig nạp một lần mỗi bậc (`AtomikFile.Load`), icon nhỏ trên mặt
    máy vẫn là ảnh tĩnh.
  - khay "Rương chờ": máy rảnh thì `nhac`, lệch nhịp 1,07 giây giữa các nút; đang thả, đang mở thì `cho` (`MachineScene.TrayRigs`).
    Icon khay nướng sẵn trong prefab nên gán bậc một lần lúc chạy (`ChestIcon.Bound`).
  - màn mở rương nhóm: rương chờ chạm chạy `nhac`; gồng chạy `gong` theo thời gian gồng của bậc (code lắc nửa biên độ, không nén);
    bật chạy `bat` rồi `mo`, bỏ đổi ảnh và bóp giãn của code; hạt, loé, giấy màu, xu như cũ.
  - Lượt soi `PokiClash/Thử/Máy bi/rig rương nhắc mở (đang Play)` (`Editor/MachineRigTour.cs`), ảnh `Temp/PokiShots/7xx_*.png`.
- 2026-11-20: **giai đoạn 2–3 (đèn, cần phóng, jackpot)** viết xong code: đèn làn, đèn chạy qua ô khi một bi, báo trước jackpot
  (đèn dồn, tích tắc, phóng nhẹ), chữ JACKPOT nảy từng chữ, vòi xu, loé miệng ống, tiếng đinh cao dần, tuỳ chọn "Giảm nhấp nháy"
  trong Sổ tay (`Settings.lowFlash`). Lượt soi `PokiClash/Thử/Máy bi/đèn, phóng, jackpot (đang Play)`, ảnh `8xx_*.png`.
- 2026-11-20: **màn máy bi bản 2** (người dùng: "UI và máy bắn bóng chưa đủ đẹp, chưa đủ ấn tượng", chọn concept 2 + cờ của concept 1):
  - bố cục, số đèn, nhịp đo từ bản đục máy bi Clash of Critters (`D:\CrittersRipper\analysis_ui\BAO_CAO_MAY_BI_UI.md`): vòm 87 bóng
    hai nhóm luân phiên (rảnh 1,43 giây, đang thả 0,5 giây), bảng số 26 bóng (rảnh 2,22 giây, đang cộng 0,83 giây), nút PUSH nhảy ở
    giây 13,48 mỗi 15 giây, nút cược nhún 0,9 → 1,1 → 1. Không gửi hình của họ cho Magnific.
  - 7 tờ Magnific GPT 2.6 (95 credit/tờ, `ArtGen/Pachinko/v2/PROMPTS_V2.md`): thân máy vòm đỏ có 90 bóng vẽ sẵn, gờ đế, cờ đuôi nheo;
    bảng số 30 bóng; chữ số 0–9; nút PUSH 4 trạng thái chung đế; 6 món (viên cược, khay, thanh đếm, nút liền); 12 hình sáng (nền đen,
    gỡ nền thành quầng trong suốt); nền phòng gỗ. Khung bố cục `make_parts_refs.py`, cắt `cat_v2.py` (ra `Assets/03 Art/Pachinko`
    và `Baked/Machine/may_tinh_v2.png`: góc cam ngoài vòm trong suốt), số đo `v2/refs/bo_cuc_v2.json`, `v2_do.json`.
  - Unity: menu `PokiClash/Prefab/Máy bi/bố cục bản 2 (concept 2)` (`Editor/MachineV2Menu.cs`); thân máy nằm sau bàn, bàn thu 0,92;
    lớp sáng `fx2_den_*` phủ bóng vẽ sẵn (`p.bulbs`); bảng số trên đỉnh vòm (`p.scoreSlot`, `MachineScoreBoard.MakeV2`, chữ số hình);
    viên cược bấm đổi mức (`p.betCycle`); khung khay chỉ hiện rương bậc cao nhất + tổng số (`p.trayFrame`); thanh đếm bi; ngôi sao
    huy hiệu vòm bỏ đi vì nấm đỉnh của bàn nằm đúng chỗ (thành viên ngọc giữa hai cuộn xanh).
  - Sửa mờ, vỡ (người dùng chê, cho tăng trần credit): thân máy và nền phòng gen lại GPT 2.6 bản 2k (175 credit/tờ, ảnh mẫu là bản 1k,
    giữ thiết kế, bỏ luôn ngôi sao); bản 1k cất ở `ArtGen/Pachinko/tai_ve/ban_1k/`. Nhập: nền phòng 2048 (trước bị thu còn 1024),
    ảnh máy bi bản 2 nén ASTC 4x4 (nền phòng 5x5) thay 6x6 (`ArtImporter.cs`), đèn sáng lưu sẵn 72 px (ảnh không mipmap). Unity 6
    nhập lại theo mã băm nội dung: đổi luật nhập thì phải ép nhập lại (chạm ngày giờ không đủ). Khay bản 2: bỏ nền giấy của nút, rương
    vào giữa khung.
- 2026-11-20 tối: **máy bi bản 3** (người dùng: ống phóng "không khớp gì cả", "đục kĩ con Clash of Critters và làm lại", "giảm bớt
  texture kiểu chì", "làm thật nét và thật đẹp, nặng cũng được"):
  - ống phóng như máy tham khảo: rãnh tím sẫm hẹp, mũi tên kem chỉ lên, ống vàng hai bên; vòm mặt chơi là ống vàng tô phẳng liền với
    ống phóng; sao băng to che chỗ ống chui vào mặt chơi (đuôi rủ dọc ống), sao nhỏ lật gương ở góc trái. Mặt bàn ghép lại bằng
    `v2/ghep_ban_v2.py` (cùng hình học va chạm, ống vẽ theo khoảng cách tới đường tâm làn, canvas nới 10 đơn vị bên phải; ra 2,5
    px/đơn vị), số đo `v2/refs/mat_v2.json`.
  - mũi tên sáng `fx2_mui_ten` leo dọc ống khi mời thả (dải ±0,12 làn, leo 1,8 giây, nghỉ 0,5, hai lớp lệch 1,1 giây; hiện 0,417
    giây, tắt 0,217), bi trên làn thì sáng vệt sau lưng bi (`MachineBoard.BuildChevrons`).
  - tô phẳng (Magnific GPT 2.6): thân máy 2k, bảng số 2k, nền mặt chơi 2k, nút PUSH và 6 món 1k, sao băng 1k; ảnh thu sẵn về 1,33
    lần cỡ hiện (máy 1440 px gần 1:1), nén ASTC 4x4, nền phòng 1600 x 2400 nhập 4096.
- 2026-11-20 khuya: **máy bi casino** (người dùng chọn `ArtGen/Pachinko/v2/casino_B.png`, "thêm 1 chút nhẹ kiểu tô chì, 1 chút
  thôi"; trước đó "đường vòm gấp khúc quá, làm tròn vào"):
  - vòm mặt chơi vẽ tròn (cắt góc Chaikin `smooth_poly` trong `ghep_ban_v2.py`, vách va chạm giữ nguyên).
  - 8 tờ Magnific GPT 2.6 ở `ArtGen/Pachinko/tai_ve/casino/` (thân máy 2k, bảng số 2k, nền mặt chơi 2k, nền phòng 2k, bộ phận 2k,
    nút PUSH 1k, 6 món 1k): thân máy đỏ ruby viền vàng, hai cột sao vàng, bệ đỏ sau hàng nút (khung `v2/make_casino_refs.py`, vùng vẽ
    rộng hơn `refs/bo_cuc_casino.json`); bảng số vàng 26 bóng, màn LED đỏ sẫm; đinh vàng, nấm là phỉnh casino, nấm đỉnh và núm
    đáy V là ngọc ruby, vách ô vàng, ô đáy là thẻ bài kem (ô rương thẻ vàng); nền tím lưới vàng (bỏ quầng mờ quanh lưới, ô tím tô
    phẳng giữ vân nhỏ), sảnh casino tím có vòm vàng đèn.
  - vân chì nhẹ: tờ gen dặn "very light, subtle", mặt bàn phủ thêm vân chéo 2 % (`GRAIN`).
  - cắt: `cat_v2.py` (tự dùng bản casino; `--v3` cắt lại bản 3), `ghep_ban_v2.py` (tự dùng bản casino; `--v3` bản cũ); bảng số
    `MachineScoreBoard` hằng số ScreenUvV2, BulbsV2 (26 bóng); chữ cược, chữ đếm, chữ gợi ý thành màu kem (`MachineV2Menu`);
    mặt bàn may_tinh_v2 và phỉnh, ngọc nén ASTC 4x4. Ảnh kiểm: `Temp/PokiShots/casino_man_may_1080.png`.
- 2026-11-21: **chữ số, màn mở rương** (người dùng: "số lệch", "chữ lệch không căn giữa, nút mở tất cả text quá to, fx glowing
  đằng sau nhìn xấu"; gửi ảnh mẫu chùm tia vàng toả lên, hộp quà mở toả sáng; "rương mở hé hé khi chưa tap, thi thoảng lắc lắc hé
  nhẹ, miệng rương ở trong cũng có glow"):
  - chữ số `pk_so_0..9`: hai hàng ô trên tờ GPT vẽ ở độ cao khác nhau, cắt theo trên / dưới chung cả tờ làm 6-9 cao hơn 0-5;
    `cat_v2.py digits()` giờ canh mỗi chữ theo đáy của nó, cao chung = chữ cao nhất; `MachineScoreBoard` digitH 0,86 → 0,72 sh
    (hình cắt sát hơn).
  - tiêu đề ruy băng canh giữa dải đỏ (rect giữa, lề 0, MidlineGeoAligned); nút "Mở tất cả" chữ cao ~36 % nút, nút rộng theo chữ.
  - project hoà màu trong không gian linear: alpha thấp sáng mạnh (vầng tia nền alpha 0,035 trông như ~20 %, nền đen 0,95 vẫn lộ
    mặt máy ~25 %). Bỏ vầng tia lớn sau cả màn, nền đen 0,97.
  - ánh sáng mềm cộng sáng theo ảnh mẫu (`ArtGen/Pachinko/sinh_anh_sang.py --moi` sinh `pk_g_chum` chùm tia toả lên, `pk_g_loe` loé
    ngang): chờ chạm có quầng mềm ấm sau rương (thay vầng tia răng cưa tím / xanh) + lấp lánh chớp quanh rương; mở thì hai lớp chùm tia
    sau rương lắc ngược pha, loé ngang trước miệng, kim tuyến + lấp lánh bắn ra rồi bay lên trong chùm; loé, vòng đổi sang `pk_g_quang`,
    `pk_g_sao`, `pk_g_vong`; quầng ô tổng kết mềm theo độ hiếm (Thường nhạt). Màu ánh sáng mọi bậc đều ấm (`TierLight`).
  - rig rương "nhac" (nhún, lắc, nắp hé có sáng và tia lọt khe) trước đây không chạy: rig trong prefab tắt playOnEnable nên bật holder
    là rig đứng im dáng gốc; `FlyIn` chạy lại "nhac" sau khi rương hiện.
  - menu thử mới "PokiClash/Thử/Máy bi/soi mở 3 rương (đang Play)" (không thả bi, chụp dày lúc chờ chạm).
- 2026-11-21 (sau): **kẹo EXP toả ra rõ, đã hơn** (người dùng: "kinh nghiệm toả ra tween lên chưa đã, chưa rõ, làm nhiều hơn và cải
  thiện fx máy pinball"):
  - số viên `MachineExpBar.SprayCount` 7..16 (trước 3..7; ô +5 ra 8 viên, ô +10 ra 13); bảng đổ lên thanh 8..18 viên (trước 4..10).
  - mỗi viên to hơn (76 px lên bảng, 66 px lên thanh) và có quầng sáng mềm cộng sáng đi theo (kẹo tím trên mặt bàn tím mới đọc được);
    phụt như vòi nước theo quạt hướng lên, đường vồng, nảy 0,2 → 1,3 → 1; lơ lửng; lấy đà lùi nhẹ rồi phóng nhanh dần về đích, vệt
    chấm sáng mềm dày + lấp lánh; tới nơi loé mềm, vòng sáng, lấp lánh lớn. Thứ tự rời chùm xáo trộn; chùm đông toả rộng hơn.
  - điểm đi có loé + vòng + kim tuyến (`SprayPop`); bảng số bật "+N" một lần cho cả chùm (chữ to hơn), tiếng tách cao dần theo viên.
  - ô EXP: cột sáng tím trắng dâng lên + lấp lánh bay lên (`MachineFx.ExpSlotLight`) thay chùm kẹo phụt rồi rơi; chùm kẹo thật ra
    sau 0,1 giây (trước 0,3).
  - đinh: lấp lánh mềm + chấm sáng văng; nấm (phỉnh): thêm lấp lánh, kim tuyến vàng (`BumperSpark`).
- 2026-11-28: **máy bi bản 4 "hải trình"** (người dùng: "phần máy pinball và nền chưa match nhau, chưa có texture vẽ tay, lên concept mới
  học hỏi kĩ clash of critters", hiệu ứng giữ; chọn concept C rồi xin ba nền sáng / chiều tà / tối, "làm đi"):
  - học từ máy Critters (soi `txsc_pinball_desk`, `bg_new`, `bg_dark_2`, `bg_ground`): máy là vật đứng trong thế giới game (trời mây sau
    bảng số, cây hai bên, đất dưới chân), nền gam lạnh nhạt hơn máy, tủ lặp một màu của nền, cùng nét; mặt chơi tối trầm. Không gửi hình
    của họ cho Magnific. Concept ở `ArtGen/Pachinko/v4/` (A ngày, B đêm, C tủ hải trình; `concept_v4.txt`).
  - tờ Magnific GPT 2.6 ở `ArtGen/Pachinko/tai_ve/hai_trinh/`: thân máy 2k (khung `v4/make_hai_trinh_refs.py`, cùng cửa sổ và vùng vẽ
    với casino: ván xanh ngọc đai đồng, 75 bóng vòm + 17 bóng gờ đế, dây thừng võng, bánh lái sau nút thả, mỏ neo), bảng số 1k (đồng,
    26 bóng, màn đỏ sẫm), nền mặt chơi 2k (xanh biển đêm, la bàn, sóng bọt trên hàng ô), 3 nền cầu tàu 2k (chiều tà gen trước, sáng / tối
    vẽ lại từ nó cho cùng bố cục), tờ món 1k (đèn lồng tắt / sáng, phao, phao sáng). Tổng 1.065 credit (2k 175 / tờ, người dùng cho).
  - cắt: `v2/cat_v2.py` tự dùng bản hải trình (`--casino` cắt lại bản casino): nền `pk_nen_sang|chieu|dem` (+ `pk_nen_phong` = chiều),
    `pk_den_long`, `pk_den_long_sang`, tay đòn `pk_moc_den` (vẽ bằng code); ô cửa sổ lộ ra tô xanh ngọc. Ghép mặt bàn `v2/ghep_ban_v2.py`:
    viền vòm là dây thừng xoắn (thay ống vàng), rãnh ống phóng xanh than, vân chì phủ 6 %, nấm đỉnh là phao (`pk_nam_dinh`,
    `pk_u_loi_sang`), núm đáy V sáng bằng `pk_num_sang` (MachineBoard). Đinh, phỉnh, thẻ ô, nút PUSH, 6 món, chữ số, hình sáng dùng lại
    bản casino. Ghép thử ba giờ: `v4/xem_man.py` → `v4/xem_man_v4*.jpg`.
  - Unity: `MachineScoreBoard` ScreenUvV2 / BulbsV2 đo lại (1024 x 324); `MachineDayBg` (mới, trên hộp `den_long` của khối máy): sáng
    5h–16h, chiều tà 16h–19h, tối 19h–5h theo `DayCycle.Hour` (ép giờ bằng menu Thử/Giờ trong game), qua mốc thì nền mới hiện dần 1,5 giây;
    đèn lồng sáng từ chiều tà, quầng `fx2_quang` cộng sáng lập loè nhẹ (dựng sau khi bàn Bind). Menu `bố cục bản 2` dựng thêm hộp đèn lồng
    (tay đòn khuất sau bảng số, số đo ở đầu `MachineV2Menu`, trùng `xem_man.py`). `ArtImporter`: `pk_nen_*` 4096 ASTC 5x5, đèn lồng /
    tay đòn / `pk_num_sang` ASTC 4x4 (ảnh mới phải ép nhập lại sau khi luật nhập biên dịch xong). Ba nền thêm khoảng 5 MB vào APK so với
    một nền phòng.
- 2026-11-28 (sau): **phần động + easter egg cầu tàu** (người dùng: "thêm các animation easter eggs đằng sau hoặc thêm 1 vài yếu tố
  động để vui hơn"): `Game/Machine/MachinePier.cs` trên lớp `ban_go/dong_nen` (căng theo ảnh nền, toạ độ tỉ lệ tranh), hải âu đậu bảng
  số ở `khoi_may/dong_truoc` (chạm chuyển về bằng `MachinePierTap`). Cảnh sống: mây trôi, hải âu bay ngang trời (dưới thanh kinh nghiệm,
  hai bên bảng số), thuyền buồm trôi theo chân trời, cá nhảy, lấp lánh mặt biển; đêm: sao lấp lánh, sao băng, tia hải đăng quay 6 giây,
  quầng trăng, thuyền thắp đèn; đèn lồng đung đưa (`MachineDayBg`). Khe biển lộ ra hai bên vòm rất hẹp: vùng cá / chai / cá voi đặt sát
  chân trời u 0,13–0,17 và 0,83–0,87 (đo trên ảnh ghép màn 9:16 và 18:9, `v4/xem_man.py`).
  5 bí mật (lần đầu +5 bi, cá vàng và sao băng +10, bay về chip bi, báo "Bí mật cầu tàu n/5", `SaveData.extra["pierEgg"]`): hải âu
  đậu bảng số (đêm ngủ; chạm thì kêu, rụng lông, bay mất), cá vàng, cá voi (chạm lúc nổi: phun cao, vẫy đuôi), thư trong chai (4 lá thư
  gợi ý), điều ước sao băng (đêm). Hình mới `v4/cat_dong.py` cắt tờ `tai_ve/hai_trinh/hai_au.png` (95 credit): hải âu 8 khung (khung bay
  canh chóp mỏ, khung đứng canh chân), lông vũ, thuyền, 2 mây; sinh vật biển dùng chung `Islands/Anim/anim_*` của bản đồ sảnh. Thử nhanh:
  menu `PokiClash/Thử/Máy bi/Cầu tàu: …` (đang Play), giờ ép bằng `Thử/Đảo và sảnh/Giờ trong game`.
- 2026-11-28 (lượt 2 cầu tàu): **nền 3 lớp, shader nước, mặt trời / trăng theo giờ** (người dùng: "gen lại back 3 phần, làm shader nước
  cho đẹp, làm chim bay chứ có con tĩnh con bay thì không ổn, làm mặt trời lên xuống các thứ nữa theo giờ"):
  - 7 tờ Magnific 2k + 1 tờ 1k (1.145 credit) ở `tai_ve/hai_trinh/lop/`: trời sáng / chiều / đêm (trời trống: không mặt trời, mây, chim),
    biển + đảo xa + hải đăng ngày / đêm (trên chân trời trong suốt), cầu tàu ngày / đêm, tờ mặt trời trưa, mặt trời lặn, trăng, 3 mây. Bản
    đêm, chiều vẽ lại từ chính lớp ngày (trùng khít 0,998). Cắt `v4/cat_lop.py` thành dải ngang (trời [0; 0,37] nén dọc cho dải cam sát
    chân trời, biển [0,229; 0,61], cầu [0,454; 1]), 1600 rộng, ASTC 5x5 (tổng ~7 MB như bộ nền liền cũ, đã xoá `pk_nen_sang|chieu|dem`).
    Số đo `v4/refs/lop_do.json` (chân trời 0,3158, mép cầu 0,5596, đèn hải đăng 0,924 / 0,2536).
  - `MachineDayBg` viết lại: 7 lớp pha liền theo giờ (trời chiều theo độ hoàng hôn, các bản đêm theo độ đêm; biển, cầu nhuộm ấm lúc chiều).
    Cảnh này đêm buông muộn hơn `DayCycle` chung: đêm 18h30 → 20h, sáng 4h40 → 6h, hoàng hôn đậm 5h55 và 18h10.
  - `MachinePier`: lớp động trời `dong_troi` (sao, mặt trời, trăng, 5 mây đổi màu liền theo giờ, hải âu bay, sao băng) và lớp động biển
    `dong_bien` (thuyền, cá, cá voi, chai, tia hải đăng) kẹp giữa các lớp nền. Mặt trời đi cung mọc u 0,14 (6h) → lặn u 0,86 (18h25), to
    và đỏ cam sát chân trời, lặn khuất sau lớp biển; trăng 18h50 → 5h35. Bỏ lấp lánh rời (shader làm).
  - Shader `03 Art/Shaders/UIPierSea.shader` (vật liệu `pk_nuoc_bien.mat`, `_Band` do menu ghi): nét chì mặt biển gợn theo sóng (sát
    chân trời gần như yên), vệt phản chiếu vạch ngang đứt quãng dưới mặt trời / trăng đổi chỗ 5 lần / giây, lấp lánh rải rác; biến toàn cục
    `_PierSun`, `_PierSunCol`, `_PierGlint`, `_PierTime` do MachinePier ghi.
  - Ghép thử theo giờ (không có shader, vật ngẫu nhiên): `v4/xem_lop.py [giờ ...]` → `v4/xem_lop.jpg`.
- 2026-11-28 (lượt 3 cầu tàu): **khu dưới tủ, vệt bóng ma** (người dùng: "phần dưới này chưa match với cả máy, nút ấn thì lệch, 2 thanh
  bóng và quà thì lệch ra ngoài ... nút x1 x2... chưa match với máy, gen lại đi; làm trail bóng thành kiểu bóng ma của bóng đấy mờ mờ"):
  - nút thả canh tâm bánh lái đo trên ảnh tủ (540, 1480 px khối máy; vòng đèn đế nút ở 73,5 % chiều cao ảnh nút trùng tâm); hai cột trong
    tấm ván: trái viên cược + thanh túi bi, phải khay rương + thanh mốc quà (khung đồng phía sau thanh chung, nền kem của thanh ẩn) và ô quà
    (đĩa cửa sổ đồng); số đo ở đầu `MachineV2Menu` (WheelHub, BetC, TrayC, Counter*, Gift*).
  - tờ món mới `tai_ve/hai_trinh/mon_duoi.png` (95 credit), cắt `v4/cat_duoi.py`: `pk_v2_cuoc` (men xanh than), `pk_v2_cuoc_max` (men đỏ,
    mức cược cao nhất, MachineScene), `pk_v2_khay`, `pk_v2_dem` (ô cửa sổ tròn có bi), `pk_khung_qua`, `pk_dia_qua`; lòng xanh than đo ở
    `v4/refs/duoi_do.json` (chữ đếm, phần đầy túi bi `tui_bi`, thanh mốc quà đặt vào lòng).
  - vệt bi: `MachineBoard.GhostTrail` thay dải `TrailGraphic` bằng 5 bản sao mờ của chính viên bi (mẫu cách 0,06 giây trong 0,3 giây, mờ
    0,42 → 0 theo bình phương tuổi, nhỏ dần 30 %), sinh từ prefab bi, nằm đầu lớp bi.
- 2026-11-30: **hàng thanh dưới tủ hải trình** (người dùng gửi ảnh: "thanh fill hồng đang lỗi bị stretch không match"; "số bóng bên phải
  lỗi bị to quá, làm thanh to lên căn chỉnh vào giữa"; "phần thưởng nhìn không rõ, làm to hơn rõ ràng hơn"). Menu
  "PokiClash/Prefab/Máy bi: hàng thanh dưới (hải trình)" (`Editor/MachineBottomRowMenu.cs`, bố cục bản 2 và thanh túi bi gọi lại ở cuối):
  - phần tô túi bi là viên thuốc `pk_lap_thanh` (`v4/ve_thanh_duoi.py`; trước là sk_Pill viền 36 nhét vào lòng cao 29 nên méo) trong lòng
    rãnh xanh than cách mép 3, đầu trái chui dưới vòng lỗ bi (`pk_v2_dem_bi` đè lên), lộ ra từ vành lỗ (`p.bagFill0`); hết bi thì ẩn;
  - thanh mốc quà cao bằng thanh đếm (khung `pk_khung_qua` 9 mảnh, trước 200×46 kéo méo, lòng 20 mà chữ 33), phần tô cùng viên thuốc,
    chữ kem viền mực vừa lòng rãnh, giữa phần rãnh lộ ra (cả chữ đếm túi bi);
  - ô quà đĩa 86 (trước 66), icon quà 60% đĩa, số "+120" viền mực đè mép dưới đĩa; MachineScene nhún ô quà quanh cỡ gốc prefab (trước
    nhún xong trả về cỡ 1 = 124, to gấp đôi bản dựng).
- 2026-12-04: **bản 5 hải trình** (người dùng gửi 4 ảnh: ô thưởng "ảnh xấu, số lượng không rõ, không cần chữ common/rare, gen lại cả khung";
  phần dưới máy "bỏ cuộn dây và la bàn, đẩy x1 lên trên… nằm trên mặt phẳng; ô quà cũng vậy… khi nhận quà rương lơ lửng kiểu 3D"; hai nấm
  "đẹp hơn, có thanh progress tròn bọc quanh như Clash of Critters"; bảng điểm "chưa liên quan máy mới, đẹp hơn, không che máy"). Gói gen
  `ArtGen/Pachinko/v5/` (`build_v5.py` → `gui_gpt/*.txt`, ảnh về `tai_ve/hai_trinh/v5/`), cắt bằng `v5/cat_v5.py` (số đo `v5/refs/v5_do.json`),
  ghép thử ngoài Unity `v5/xem_v5.py` → `v5/xem_v5.jpg`:
  - ô thưởng bản 3 (`RewardTile` + menu "Ô thưởng bản 3: khung vẽ tay, tranh thẻ, số to", `RewardTileMenu.LayoutV3`, PopupUiMenu gọi
    lại): khung vẽ tay `Kit/OThuong/ot_khung` (Sử thi trở lên `ot_khung_quy` có đinh sao) tô màu độ hiếm, bỏ dải chữ độ hiếm; trong ô là
    tranh: thẻ dùng tranh thẻ `tranh_<id>`, món dùng 6 tranh mới `Cards/tranh_mon_*` (bi, XP, đá tiềm năng, đá tiến hoá, pha lê, gói thẻ;
    `RewardTile.ItemArt`), không có tranh thì icon như cũ; số "×N" chữ kem viền mực to trong vạch xanh than `ot_vien_so` đáy ô; huy hiệu
    tướng chủ vòng `ot_vong`. Icon bay về ô chứa vẫn là icon (`FlyIcon`).
  - bàn điều khiển gen lại (`ban_dieu_khien_v5`, ghép vào `pk_than_may_v2` bằng `v2/cat_v2.py --chi-than-may`, ép dọc ~7,5 %): bỏ cuộn
    dây + la bàn, giữ dây hoa; tấm cược bầu dục bên trái và khay rương bên phải vẽ nằm trên mặt bàn cùng mặt nút bấm. Menu "Máy bi: bàn
    điều khiển bản 5" (`Editor/MachineV5Menu.cs`, bố cục bản 2 gọi ở cuối): `nut_cuoc` đè tấm (`pk_v5_cuoc`, mức cao `pk_v5_cuoc_max`),
    chữ "×N" co dọc 0,5 nằm phẳng; rương chờ lơ lửng trên khay (cao 104, tâm cao hơn khay 68), `MachineScene.TrayFloat` nhấp nhô 9 px, bóng
    elip `pk_v5_bong` trên khay co + nhạt khi rương lên; chữ "(trống)" nằm phẳng mờ. Nút bấm dời theo hốc mới (`MachineV2Menu.SocketV5`).
  - nấm: ô cửa sổ đồng có rãnh tối (`pk_bumper` / `_sang` đè), phần đầy vòng `pk_vong_nam_v5` vẽ bằng mã đúng rãnh, màu xanh lá (vàng lẫn
    vào vành), Filled Radial360 từ đỉnh; quà trong nấm `pk_qua_ruong_bac`, `pk_qua_bi` + "+N" (`MachineBoard.RingRewardV5`).
  - bảng số gen lại (`pk_bang_so_v2` đè: ray đỏ 32 bóng kem, màn xanh than sóng mờ, cột xanh ngọc hai đầu; `MachineScoreBoard.ScreenUvV2`,
    `BulbsV2` theo số đo); thu về rộng 600, đáy y 152 ngay trên đỉnh vòm nên không che máy, đèn lồng treo giữa bảng.
  - ảnh nhỏ không mipmap lưu sát cỡ hiện (thu nhỏ ≤ 2 lần): tranh món 300 px, quà trong nấm 128 px.
  - lượt 2 cùng ngày (người dùng: "ô x1 x2.. làm to hơn"; "phần rương ở trên ô phần quà làm nhỏ đi, để vài cái vào, nếu vượt quá 5 để 5
    cái, nhỏ nhỏ, mờ thôi nhưng đừng mờ quá"): tấm cược phóng ×1,22 (dời phải 14, ảnh tấm che kín tấm vẽ), chữ "×N" cỡ 96 co dọc 0,62
    (`MachineV5Menu.BetScale`…); trên khay lơ lửng tối đa 5 rương nhỏ (một rương chờ một cái, quý trước; 1 cái rộng 66, 5 cái rộng 54; từ 4
    cái xếp hai hàng, hàng sau cao 30, ×0,88), nhóm mờ 0,8, nhấp nhô lệch nhịp, rương quý nhất chạy rig nhắc mở; nhiều hơn 5 thì "+n" nhỏ;
    nút khay giấu rương to, phủ cả khay để chạm mở (`MachineScene.TrayMinis`, `CoverTray`). Ghép thử `v5/xem_v5.py --ban` → `v5/xem_v5_ban.jpg`.
  - thêm mức cược ×20 (từ 1400 bi), ×50 (từ 3500 bi) ở `balance.json` `progression.xSteps` (người dùng: "cho người chơi có thể x20 x50
    luôn"); mốc theo nhịp cũ ~70 × N bi = 3,5 đợt thả đầy. Tấm cược bấm vòng qua mọi mức đã mở; men đỏ chỉ ở mức cao nhất (giờ là ×50).
  - nút "Bỏ qua" ở màn mở rương (người dùng: "khi có nhiều rương quá bắt người chơi mở hết không hay, sau khi mở vài lần đầu nên có nút
    skip mở rương và show quà luôn"): từ nhóm thứ 4 (đếm cả đời `extra["chestGroups"]`; bản lưu cũ đã thả từ 600 bi thì có ngay), nút
    xanh cạnh "Mở tất cả" và cạnh "Mở tiếp (n)"; bấm thì máy mở hết rương còn lại một lượt (không hỏi nâng rương gỗ) và hiện một bảng
    tổng kết gộp mọi thưởng chưa hiện, ô bật nhanh 0,035 giây, nút "Nhận" (`MachineChestOpen.PlaySummary`, `MachineScene.OpenRest`).
  - cột đỡ bảng số (người dùng: "nối bản thông báo điểm với máy pachinko đi nhìn tách rời không hợp lý"): gen một cột gỗ xanh ngọc đai
    đồng (`v5/gui_gpt/cot_bang_v5.txt` → `pk_cot_bang` 64 x 516), menu bố cục bản 2 đặt hai cột (cột phải lật ngang) dưới hai trụ đầu
    bảng, rộng 34, từ giữa bảng xuống y 360, nằm sau thân máy nên chân khuất sau vành vòm; bảng hạ đáy 152 → 168 cho khe trời hẹp lại.
    Ghép thử `v5/xem_v5.py --bang` → `v5/xem_v5_bang.jpg`.

  - bỏ icon kẹo trên bảng số (người dùng: "bỏ cái logo kẹo đi căn số vào giữa"): `MachineScoreBoard.MakeV2` không dựng icon, số
    và quầng sáng ở giữa màn; kẹo bay lên bảng / bay khỏi bảng nhắm vào số (`IconWorld` lùi về hộp số).
