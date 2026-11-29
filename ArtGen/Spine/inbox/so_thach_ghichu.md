# Sọ Thạch (`so_thach`): tướng khởi đầu MỚI của đảo Thổ (suất ải 1, id `thach_nhan`), thay Quỷ Đá

2026-11-29 khuya (máy D, GD_Claude/38). Người dùng xem Quỷ Đá trong Sổ tướng: "tướng thổ này bạn làm lệch với các tướng khác quá và cũng xấu,
tôi nghĩ nên đổi concept", mở trang Sword x Staff, chọn `monster_3353` ("lấy con này đi, đây là dạng 1"), "gen lại theo hệ đất".

## Rig con gốc `monster_3353`

Tinh linh băng: mai sọ trắng (`tougu_01`, có hốc mắt trong suốt), mắt (`yanjing_01`), thân thấp (`st_01`), 7 gai tinh thể (`jiao_01..07`, mảnh
chữ nhật xoay 0/90), sừng xương (`gujiao_01`), hàm (`zui_01..03`), 4 chân (`qianjiao_l/r_01`, `houjiao_l/r_01`). 36 xương, 20 slot, 10 clip
(block_01, die_01, floating_01, hit_01, hit_02, idle_01, run_01, skill_01, skill_02, stun_01). Quét: `scan/monster_3353/info.json`,
`att_idle0.json`. Chuyển động gốc của nhà phát hành game tham khảo: chỉ dùng nội bộ, không đính ảnh con gốc cho GPT.

## Bố cục (`ArtGen/Spine/so_thach_bo_cuc.py`)

Khối đúng HÌNH THẬT từng mảnh: uv trong vùng → toạ độ atlas theo spine-ts 4.2 (xoay, offsets), warp kênh alpha từng tam giác (bản cáo hổ phách
tô kín lưới nên hốc mắt, gai sau lưng bị mai che). `mau/kiem_mau.png` ráp màu gốc để tự soi khớp (khớp trang xem), không gửi ra ngoài.

## Concept dạng 1 lượt 1 (`gui_gpt/so_thach_1/luot_1_concept.txt`)

A sa thạch hổ phách / B đất nung thạch anh vàng / C đá hẻm núi; `inbox/so_thach_1/tai_ve/L1_<A|B|C>.png`, tờ `mau/chon_concept.jpg`.
Việc sau: chọn concept, mảnh theo khung part (bám con gốc), rig, clip, chiêu, dạng 2 (người dùng chọn con gốc), thay Quỷ Đá trong game.

## Chốt (2026-11-29 khuya)

- Dạng 1: người dùng chọn **A** (sa thạch hổ phách), dặn "viền chân ghép với người đừng để lộ viền đen" (chỗ đầu chân cắm vào thân không có
  nét mực). Agent con dựng rig `inbox/so_thach_1/rig/`.
- Dạng 2: người dùng "dạng 2 bạn tự tư duy rồi gen nhé". Claude chọn `monster_3354` (thú lông xù tròn, sừng + ngà tinh thể; cùng họ, cùng nét
  chibi với 3353; các con đá khác như gấu 3411, lợn rừng 3413, golem 3454, hổ 3622 vẽ kiểu chi tiết, lệch nét). Rig gốc không có mảnh mắt
  (lông che mặt): concept vẽ hai mắt dữ dưới mép mảng lông trước. Sơ đồ `so_thach2_bo_cuc.py`, quét `scan/monster_3354/`. Concept lượt 1:
  A "bộ lông phiến sa thạch" (chốt) / B "mai đá" (GPT ra nền đen + quầng, loại); `inbox/so_thach_2/tai_ve/L1_A.png`, tờ `mau/chon_concept.jpg`.

## Đổi hướng dạng 2 (2026-11-29 khuya, lượt 2)

Người dùng chê bản 3354: "nhìn không liên quan gì đến dạng 1, dạng 1 là kiểu khủng long sừng sang dạng 2 lại thành voi, ngoài ra phần texture
vẽ tay hơi nặng (nhiều quá), lấy các con khác làm ref nữa đi".

- Dạng 1 gen lại vân nhẹ: `so_thach_1/tai_ve/L2_A.png` (cùng bố cục A, ref style là chân dung tướng trong game cong_da_1, hoa_ho_non,
  quy_lava_1); tờ so `so_thach_1/mau/so_L1_L2.jpg`. Agent con dựng rig dạng 1 theo L2_A.
- Dạng 2 đổi sang `monster_3666` (khủng long bốn chân thấp, lưng phủ cụm gai tinh thể lớn, đầu thấp húc tới: đúng "khủng long sừng lớn lên").
  Sơ đồ `so_thach2_bo_cuc.py` (MA = monster_3666, tô màu theo MÀU GỐC từng mảnh vì tên slot không đủ: vàng → gai/móng, lục → thân/đầu,
  trắng xám → bụng, chân theo tên). Ref theo thứ tự: sơ đồ, dạng 1 L2_A, ba chân dung style.
- Concept lượt 2: `so_thach_2/tai_ve/L2_A.png`, `L2_B.png` (mai sọ sa thạch lớn có diềm + hai sừng hổ phách, thân đất nâu đốm sỏi, cụm tinh thể
  hổ phách trên lưng, móng hổ phách; B mai to hơn, mắt dữ hơn). Tờ `so_thach_2/mau/so_L2.jpg` (dạng 1 | sơ đồ | A | B).
- Người dùng chọn **B** (2026-11-29 khuya: "B, làm tiếp rig dạng 2"). Rig dạng 2 trên 3666 do agent con dựng song song với dạng 1.

## Dạng 1 rig (agent con, 2026-11-29 khuya) — `inbox/so_thach_1/rig/so_thach_1.atomik` (bản 3, 173 KB, atlas 1016×1200)

Concept dùng: `tai_ve/L2_A.png` (bản vân nhẹ, thay L1_A theo lời người dùng). Dạng 2 / evolve: huỷ (đổi kế hoạch).
- Mảnh: `ArtGen/Spine/so_thach_manh.py [concept]` (mặc định L2_A, không có thì L1_A; cùng bố cục là chạy lại được) → `so_thach_1/manh/part/`
  + `ti_le.json`, tờ soi `_ghep.png` (ráp ngược cạnh concept, IoU 0,971), `_manh.png`. Cách: warp NGƯỢC từng tam giác lưới của họ từ
  concept về ảnh vùng, giữ alpha gốc × phủ lưới; điểm hợp lệ = mảnh trên cùng ở khung 0 idle; cụm màu họ khác lấn mép bị bỏ (nâu thân /
  kem mai / cam tinh thể); phần bị che loang Telea + vân chì tự sinh. Chân: dải chồng lên thân bỏ vạch tối + mép trên thân mờ 5 px →
  KHÔNG viền đen ở khớp chân – thân (soi walk, skill, die). Mày kem trong lỗ hốc mắt chuyển sang alpha của MAI (đi theo mai). Chân xa
  (houjiao_l, qianjiao_l) lấy chân gần cùng phía tối 10 %; hàm zui_01 tô phẳng nâu vàng, zui_02/03 (khuất) cùng màu; `bu` màu thân.
- Rig: `ArtGen/Spine/so_thach_rig.py` (khuôn hoa_ho_rig: 36 xương họ + move + mieng ở mũi sừng jiao_01; lưới, trọng số họ; D_PX 1,6).
  Clip ← gốc: appear ← floating_01 nửa sau (rơi, dập, nảy) · idle ← idle_01 · walk ← run_01 · attack ← skill_01 (lùi lấy đà, húc; nén nhịp
  hồi, trúng 0,58 s) · cast ← skill_02 (đâm sừng, bóng mờ jiao_07; nhả 0,93 s, đứng yên) · skill ← floating_01 làm cú nhảy dập (nhún trộn từ
  idle 0,25 s, bật, dập đất 0,917 s, nảy; mắt giữ mở) · hit ← hit_01 · die ← die_01 + mờ 0,45 s. game: height 371,7, stay cast+skill,
  muzzle (310,6, 250,0), impact nhẹ dạng 1.
- Còn xấu: phần tinh thể khuất dưới mai là màu loang (mờ, hơi nhoè khi mai nhấc ở attack / skill); ngẩng đầu (attack lấy đà, die) mép mày
  nghiêng ngược nên mắt trông buồn thoáng qua; hàm mất vết nứt của concept; chân xa là bản sao chân gần; die mờ dần từng mảnh nên lúc mờ
  thấy mảnh chồng nhau (như các rig khác). Chưa vào game.

## Rig dạng 2 (3666, concept L2_B)

2026-11-29 khuya, máy D. Người dùng chọn **B** ("B, làm tiếp rig dạng 2"). Agent con dựng; chưa vào game (dừng ở .atomik trong inbox).

Lệnh (theo thứ tự):
- Quét thêm (một Chrome qua khoá): `quai/khoa.py chrome -- mo_xe/chay.py att <rig> monster_3666 scan/monster_3666/att_goc.json`;
  `... chay.py sample <rig> monster_3666 scan/monster_3666/sample_goc.json <11 clip> 30`; tờ clip gốc `scan/monster_3666/khung/*.jpg`
  (chỉ xem trong máy).
- Mảnh: `py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/so_thach2_manh.py`.
  - Ra `inbox/so_thach_2/manh/part/<vùng>.png`.
  - Ra `manh/_ghep.png` (ráp lại cạnh concept, IoU hình bóng 0,929) và `_manh.png` (tờ từng mảnh).
  - Ra `_top.npy` + `_top.json` (slot trên cùng từng điểm, để soi lỗi).
- Rig: `py -3 -I ArtGen/Spine/quai/khoa.py nang -- py -3 -I ArtGen/Spine/so_thach2_rig.py`.
  - Ra `inbox/so_thach_2/rig/so_thach_2.atomik`: bản 3, 331 KB, 107 xương, 82 slot, atlas 1608×1656.
  - Kèm tờ `khung_<clip>.png`, `chan_dung.png`, `xem.html`, và `so_concept.jpg` (concept | rig khung 0).
- Soi: `so_thach2_rig.py soi <clip> <giây,...> [tỉ lệ]`. Kiểm bước xoay: `so_thach2_rig.py kiem`.

Quyết định:
- Mảnh lấy ngược từ concept như dạng 1 (`so_thach2_manh.py` chép từ `so_thach_manh.py` rồi sửa). Họ màu theo vai khối trên sơ đồ (`phan_loai`):
  - chân, thân → nâu; đầu, bụng → kem; gai, móng → cam;
  - lọc phần mảnh khác lấn sang ở mọi mảnh trừ đầu `P_tou_*`, vì con mắt nâu nằm trong mai kem;
  - mảnh thân / đuôi chỉ nhận nâu; chân chính chỉ nâu (móng là mảnh riêng).
- Phần bị che:
  - tinh thể và mai: tô PHẲNG một màu + vân chì, vì Telea kéo vệt nhoè ở chỗ hình bóng rig khác concept;
  - thân: loang Telea;
  - vân chì tự sinh × 0,6 (người dùng chê vân nặng).
- Mảnh ẩn gần hết lấy màu họ từ concept. Thân `P_shenti1/2/3` (lộ khi chồm, gầm) là nâu `(150, 89, 53)`. Chân xa (L) lấy theo chân gần (R), tối hơn 0,88.
- Chân gần vẽ trên thân: vạch tối loang lại, mép trên thân mờ 5 px (không lộ viền đen).
- 3666 không có slot mắt: mắt vẽ trong `P_tou_2` (đầu) giữ nguyên.
- Mí chớp `P_yanpi` (chớp ở idle / hit / die / stun) được dời, phóng tới tròng mắt concept (943, 689) px, tô màu mai kem. Lúc chớp còn một vệt cong dưới mí, đọc thành mắt nhắm.
- Đầu (bone7) phóng 1,15 (`SO2_DAU`, mặc định 1,15) cho mai sọ to như concept B. Mí và `mieng` đặt ở hệ chưa phóng, rồi đi theo xương.
- 5 xương kế thừa noRotationOrReflection (bone32/36/40/44/50): góc riêng = góc thế giới − góc cha, ở mọi khung.
- Thứ tự vẽ của họ không đổi ở clip nào: không slot di động, không khoá draw-order.
- Clip → clip gốc, giờ trúng (game: `hitClips` attack/cast/skill, `hitTimes` 0,55 / 0,82 / 1,24; `stay` cast, skill; attack lao theo `move`):
  - idle = chu kỳ 2 s của idle_01. walk = run_01. hit = hit_01. die = die_01 + giữ 0,55 s + mờ.
  - attack 1,25 s = HÚC LAO: skill_01 (thu mình, giữ dáng khi lao, hất đầu húc) + `move` tới 0,38 chiều cao. Trúng 0,55 (sự kiện `huc`).
  - cast 1,85 s = GẦM: skill_04 (thu mình, ngóc đầu há miệng 0,56, giữ run tới 1,40). Trúng 0,82 (`gam` 0,56). `muzzle` = xương `mieng` ở hàm.
  - skill 2,0 s = ĐỘNG ĐẤT: skill_03 kéo dài (chồm đứng tới 0,78, GIỮ run gồng tới 1,18, nện 1,24, dội). Trúng 1,24 (`gong` 0,78, `dam_dat` 1,24).
  - appear 1,5 s: rơi xuống, đáp 0,30 (`cham_dat`), nhún, gầm ngắn 0,58, về idle.
  - impact: attack (0,08 / 0,45 / 0,12), cast (0,08 / 0,5 / 0,1), skill (0,16 / 1,15 / 0,22), không chớp màn.

Còn dở / cần chọn:
- Chưa vào game: thay suất `thach_nhan` cùng dạng 1, Nhập dữ liệu, Gắn dạng, tour.
- Chưa có FX trên sân cho chiêu húc, gầm, động đất.
- Viền vẽ sau cùng (chưa vẽ).
- Mai sọ vẫn hơi nhỏ hơn concept ở phía sau đầu (lưới đầu gốc không trùm tới đó). Muốn to nữa thì tăng `SO2_DAU`.
- Vài chỗ nhoè nhẹ ở mép tinh thể – thân (khe giữa các mảnh của họ).

## Dạng 1 lượt sửa (agent con, 2026-11-29 khuya, người dùng: "sửa những chỗ chưa đẹp, chiêu cuối đẹp hơn")

- Mắt: mày kem trong lỗ mai thành mảnh riêng `may_mat` (lưới 5×5, trọng số nội suy từ lưới mai, vẽ ngay dưới mai); xương mắt `yanjing_01`
  đổi cha st_03 → `tougu_01` nên mắt + mày + hốc đi cùng mai: mọi khung mày vẫn chém xuống phía mũi. attack / cast / skill / appear giữ mắt
  mở (bỏ nháy của mẫu); hit vẫn nheo, die vẫn nhắm.
- Gai bị mai che (jiao_03/04/05): mặt cắt, cạnh, vân lấy từ jiao_01/02 (co theo hộp, chọn lật khớp màu), không còn loang trơn.
- Hàm zui_01: nền nâu vàng + 2 sọc sa thạch + vết nứt chì có nhánh (màu đo trên mai).
- Chân xa: nền chân gần đã gỡ móng / sỏi, móng đặt lại lệch nửa nhịp (cỡ ±), sỏi chỗ khác; chân trước xa giữ móng concept thấy được.
- die (1,45 s): sụp như die_01; từ 0,58 s sáu tinh thể lần lượt phình rồi lún mất; từ 1,0 s thân bẹp xuống đất; chỉ mờ 0,12 s cuối.
- attack: khai lunge ["attack"]; move lùi 0,05 × cao tới 0,45 s rồi lao tới 0,5 × cao lúc húc 0,58 s, giữ tới 0,74 s, về 1,16 s.
- skill (2,0 s, đứng yên): thu mình 0–0,20 · phình 1,16 + gai dựng + rung lách cách 0,20–0,46 · duỗi bật, RỜI ĐẤT 0,50 · bay (cao thêm
  0,7 × cao) · ĐỈNH 0,86–0,98 (gai xoè, mai ngẩng) · rơi · CHẠM ĐẤT / trúng 1,10 (nén 0,70, mai húc đất, rung) · nảy 1 lên ~1,21 chạm
  1,32 · gai loé phình ~1,23 · nảy 2 lên ~1,49 chạm 1,62 · về idle 2,0.
