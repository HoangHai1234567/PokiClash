# Sơn Viên Nhi (`quy_nui_non`): dạng 1 mới của Sơn Viên (`phu_van`, tướng 5 đảo Thổ, ải 20)

Bắt đầu 2026-12-01. Người dùng thử màn thử chiêu, chê "dạng 1 và dạng 2 không khác nhau mấy, nhìn như chỉ đổi size" (hai dạng đang dùng chung
rig `quy_nui_1`), rồi chốt "làm dạng mới".

- Con gốc: người dùng chọn `monster_3421` (golem đá sừng, cùng họ, cùng bảng màu với 3612 của Sơn Viên; tờ ứng viên
  `inbox/quy_nui_non_ung_vien.png`: 3421 / 3491 / 3405 / 3422 / 3411 / 3355). Lưu ý cũ ở `tho5_ghichu.md`: từng không lấy 3421 vì ba đảo đã có
  kiểu golem; lần này người dùng tự chọn.
- Tên: "Sơn Viên Nhi" (dạng 1) / "Sơn Viên" (dạng 2, rig `quy_nui_1` giữ nguyên).
- Mổ: `<SXS>/scan/monster_3421/` (`info.json`, `att_goc.json` 84 hình, `att_idle0.json` 46 hình, tờ khung `khung/`). 56 xương, 85 slot, 4 IK,
  11 clip (`idle_01`, `run_01`, `skill_01` đấm phóng tay, `skill_02`, `skill_03`, `hit_01/02`, `block_01`, `stun_01`, `die_01`). Tay là các
  KHOANH ĐÁ RỜI (`P_shoubiL1..12`, `P_shoubiR1..8`) tới nắm đấm; sừng vai `P_jiao1..4`, đầu `P_tou/P_tou2`, mắt `P_yanjing*`.
- Script: `quy_nui_non.py` (dùng nhánh dạng nhỏ của `tho5_dang2.py`): `ca_con` → `inbox/quy_nui_non/mau/goc_ca_con.png`; `concept` → gói
  `gui_gpt/quy_nui_non/luot_1_concept_A|B.txt` + `HUONG_DAN.md`.

## Concept lượt 1 (Claude đề xuất hai hướng, chờ người dùng chọn)

Chung: giữ nhận diện Sơn Viên (vượn đá khối tròn nâu be, mặt khỉ đột mắt hổ phách nanh nhỏ, vương miện ba gai đá nhỏ), hai tay khối đá chạm nhau
(không khoanh rời), bỏ hết đỏ / tím / gai đỏ / hoa văn khắc của 3421; đổi dáng sừng vai (mảnh nhận diện của 3421).

- A: vai tảng đá tròn mọc mầm pha lê hổ phách; ngực mạch hổ phách mảnh chéo; khố da nhỏ.
- B: vai sống đá lởm chởm như dãy núi nhỏ; ngực một mảnh pha lê hổ phách hình tim; không khố.

Gen qua Magnific (Codex hết hạn mức tới 19:53): L1_A, L1_B mỗi ảnh 95 credit. IoU hình bóng với con gốc: A 0,716, B 0,702.
**Người dùng chọn A (2026-12-01)** → `tai_ve/L1_duyet.png`. Mảnh + rig giao một agent (pha 1: mảnh, rig, idle / walk / hit / die / appear;
pha 2: attack / cast / skill theo kiểu chiêu dạng 2 sau khi rig quy_nui_1 sửa xong, rồi gộp clip tiến hoá).

## Pha 1 (agent, 2026-12-01 tối): mảnh + rig idle / walk / hit / die / appear

Xương, lưới, chuyển động gốc là của nhà phát hành game tham khảo (`monster_3421`): chỉ dùng nội bộ, không đăng công khai.

### Mổ thêm

- `<SXS>/scan/monster_3421/sample_goc.json` (11 clip, 30 khung/giây, IK chân nướng sẵn trong `l`); tờ mổ từng part `scan/monster_3421/mo/idle0_0.jpg`,
  `idle0_1.jpg`, `nhom_idle0.jpg`.
- Con gốc là golem MẢNH CỨNG: mọi part bám MỘT xương (ngón, bàn chân hai xương). Tay họ: vai `bone21` / `bone22` (con của bắp `bone14` / `bone18`,
  nên vai đi theo bắp), bắp `bone14` / `bone18`, cẳng `bone15` / `bone19`, nắm đấm `bone16` / `bone20`; gốc tay `bone13` / `bone17` (con
  `rotate_01` của ngực `bone4`). Đầu `bone12`. Hông `bone2`, eo `bone3`, chân `bone5–7` (xa) / `bone8–10` (gần). Tay **L** của họ = bên PHẢI
  người xem = tay XA (vẽ sau thân).
- BỘ XƯƠNG RỜI thứ hai (P_ci4 → P_tou2, P_ci5 → P_shoubiR6 → R7, P_ci6 → P_shoubiL11 → L12, P_jia2; P_shouL4, P_shouR5): slot region bản sao, ở dáng
  gốc lệch tịnh tiến (0, −810,4) (thân + đầu + vai + bắp) / (7,4, 746,9) (nắm đấm xa) / (29,7, 763,9) (nắm đấm gần). Chỉ `die_01` dùng: nắm đấm
  xa đổi bộ ở khung 2, nắm đấm gần khung 5, thân + đầu + vai + bắp khung 11 (0,367 s); chân + hông không có bộ rời.
- Mắt họ: `P_yanjing2` (mắt nhắm / đau) bật ở hit_02, stun, die; hit_01 giữ mắt mở.

### Mảnh (`quy_nui_non_manh.py` → `inbox/quy_nui_non/manh/`, gói `gui_gpt/quy_nui_non/luot_2_T1..T3.txt`, HUONG_DAN.md mục Lượt 2)

Gen 3 tờ Magnific (GPT 2.6 1k high, **3 ảnh, 285 credit**; Codex hết hạn mức tới 19:53). Ghép lại so concept: **IoU hình bóng 0,988, lệch màu
trung bình 2,3** (`manh/_ghep.png`, `_ghep_to.png`). Lệnh: `prompt` → gen → `cat` → `cat_concept` → `sua` → `ghep`.

| mảnh | lấy từ | xương | ghi chú |
|---|---|---|---|
| `vai_g`, `vai_x` | cắt thẳng concept (+ mầm pha lê) | bone21 / bone22 | vai phải: mép trái khuất sau tai / đầu → lấp bao lồi (chỉ chỗ bị mảnh trước che) |
| `dam_g`, `dam_x` | cắt thẳng | bone16 / bone20 | nắm đấm một khối (không dùng ngón rời của họ: ngón họ không động ở các clip pha 1) |
| `dui_g`, `dui_x` | cắt thẳng | bone8 / bone5 | đáy đùi khuất sau cổ chân → lấp bao lồi |
| `ban_g`, `ban_x` | cắt thẳng (cổ chân tối + bàn chân) | MỀM theo lưới `P_tuiR3` / `P_tuiL3` | cổ chân nằm TRƯỚC đùi như concept (bàn chân của tờ T1 không dùng, lưu `ban_*_gpt`) |
| `dau` | cắt thẳng (mặt, mày, tai, mắt, ba gai) | bone12 | dưới hàm tô LÒNG MIỆNG tối (lộ khi há), chỗ hai nanh tô da môi trên, giữ nét đường miệng |
| `ham` | cắt thẳng (môi dưới + hai nanh) | `ham` (con bone12) | vẽ TRƯỚC đầu; há = hạ hàm theo trục đầu |
| `mat_nham_g/x` | dựng bằng mã (da lát + mí) | bone12 | ẩn sẵn, chớp / nhắm |
| `than` | T1 + cách lai | bone4 | chỗ lộ = đúng điểm concept, chỗ khuất = bản gen; làm tròn bao lồi; bỏ phần thân nằm dưới khối tay xa (tay xa vẽ SAU thân) và kẻ đúng nét concept ở mép đó |
| `tren_g`, `tren_x`, `kho` | T2 + cách lai | bone14 / bone18 / `kho` (con bone3) | khố: nối đỉnh 55 px (khuất sau thân) |
| `canh_g`, `canh_x`, `hong` | T3 + cách lai | bone15 / bone19 / bone2 | hông tối: đáy bo tròn (dưới đó concept là nền giữa hai chân) |

Cách lai (`lai`): bản gen dời ≤ 20 px cho phủ chỗ lộ; chỗ lộ (các mảng kín của mảnh + nét mực bao, TRỪ nét giáp mảnh vẽ trước nó và mẩu mực
vụn < 160 px) lấy concept; bản gen chỉ được vẽ ở chỗ concept không phải nền. Mảnh cắt thẳng ăn TRỌN bề dày nét mực (nới 10 px vào mực), mép chỉ
tô mực điểm giấy trắng (không tô sẫm mép giáp mảnh khác: từng ra viền đôi).

Thứ tự vẽ (sau → trước): `tren_x, canh_x, dam_x, vai_x` (tay xa sau thân như con gốc; trong tay theo concept), `hong, dui_x, ban_x, dui_g, ban_g,
kho, than, dau, ham, mat_nham_g, mat_nham_x`, `tren_g, vai_g, canh_g, dam_g` (tay gần trước hết).

### Rig (`quy_nui_non_rig.py` → `inbox/quy_nui_non/rig/`, không ghi Assets)

- 56 xương (của họ trừ 4 đích IK + shadow; thêm `move`, `kho`, `ham`, `ham2`, `mieng`), 33 slot (19 mảnh + 14 bản sao `~2` trên bộ xương rời),
  217 đỉnh, 5 clip, 8 sự kiện, `.atomik` **103 KB** (atlas 576 × 656), chiều cao game 684. Mảnh cứng gắn qua ma trận KHUNG 0 IDLE (att_idle0) rồi
  quy về dáng gốc (memory manh-concept-quy-dang-goc).
- `mieng` (con `move`, ở gốc) chưa lái: pha 2 đặt theo chiêu (như quy_nui_rig).
- Lệnh: `quai/khoa.py nang -- py -3 -I quy_nui_non_rig.py` (xuất), `... soi <clip> <giây,...> [tỉ lệ]`, `... kiem`, `... tu_soi`.

| clip | dài | nguồn | ý |
|---|---|---|---|
| appear | 2,70 | die_01 CHẠY NGƯỢC + IK | đống đá hiện ra (0,02–0,14), die_01 tua ngược từ 0,62 s (bỏ đoạn họ nằm yên): nắm đấm bay về, thân bật lên khớp vào chân, `ghep` 0,62; hoà về dáng đứng 0,98–1,24, đá rung; ĐẤM NGỰC hai nhịp (nắm đấm gần, IK hai đoạn, vai giữ thẳng, nắm đấm giữ hướng) `dam_nguc` 1,42 / 1,62, hừ; GẦM 1,86–2,36: ngửa đầu, dang tay, há to, nhắm mắt, rung; về idle |
| idle | 4,00 | khung 0 idle_01 + sóng | thở (eo nhấc 2,4), ngực / đầu trễ, tay trễ dần vai → nắm đấm, hai bên lệch nửa chu kỳ, khố đung đưa; chớp mắt 0,92 và 3,60; TRÒ 2,10–3,45: ưỡn ngực, hất cằm, đấm ngực hai nhịp (2,32 / 2,52) + hừ (hé hàm), nhắm mắt lúc đập |
| walk | 0,667 | run_01 | + khố đung đưa; đầu bù 55 % độ chúi thân (thân họ chúi ~25°); chân xa của họ bật 65° trong một khung (0,33 → 0,37) → lọc 5 khung |
| hit | 0,50 | hit_01 | hoà từ dáng nghỉ 0,05 s; nhắm mắt 0,03–0,30, hé hàm, khố hất; đầu bù 40 % độ ngửa thân |
| die | 1,45 | die_01 + mờ 0,45 | rã ra như con gốc (bộ rời), mắt nhắm, hàm trễ; hoà từ dáng nghỉ 0,06 s; khung cuối trống |

Sự kiện: appear `ghep` 0,62 (bụi + đá vụn), `dam_nguc` 1,42 / 1,62 (bụi nhỏ ở ngực), `gam` 1,86; idle `dam_nguc` 2,32 / 2,52; die `roi` 0,07,
`nga` 0,45.

### Tự soi (runtime Spine thật)

Tờ: `rig/khung_rt/<clip>.jpg` (cả con, 12 khung), `rig/can_rt/walk.jpg`, `hit.jpg` (cận cả con), `rig/can_rt2/idle.jpg` + `can_rt3/idle.jpg` (đấm
ngực), `rig/_tu_soi.jpg` (concept cạnh khung 0 idle + 8 chỗ nối ở 19 dáng cực trị), `rig/xem.html` (thu_xem: đủ 5 clip, không lỗi JS).

| # | mục | kết quả |
|---|---|---|
| 1 | chỗ nối không viền thừa / không khe | các khối đá là khối RỜI có viền riêng trên concept (giữ viền như concept); mảnh cắt ăn trọn bề dày nét chung nên lúc nghỉ không còn viền đôi / vạch sáng; khớp khuỷu, cổ tay nằm trong khối trước nên không hở ở mọi dáng soi |
| 2 | mảnh dính thân | vai, bắp, cẳng, nắm đấm, đùi, cổ chân liền nhau ở walk / hit / đấm ngực; khố, hông khuất sau thân |
| 3 | thứ tự lớp | tay xa (vai, bắp, cẳng, nắm đấm phải) sau thân và đầu như con gốc; đầu trước thân; tay gần trước hết; cổ chân trước đùi như concept |
| 4 | lỗ hai lớp | mầm pha lê mọc trên vai (không hốc) → không cần |
| 5 | mép cắt, lỗ | không lỗ nền; còn: một khấc nhỏ ở mép trái bắp tay gần dưới vai và vài vệt nối mờ trong bắp / cẳng tay (chỗ ghép concept + bản gen) chỉ lộ khi đấm ngực / vung tay |
| 6 | hàm | hàm dưới tách, há = hạ hàm; lòng miệng tối vẽ sau hàm (thuộc đầu, không thịt thừa); gầm (appear) THẤY lòng miệng |
| 7 | góc nhảy / bước dời 60 khung/giây (`chay.py sample … 60`) | không bước 360° nào; lớn nhất: idle 9° (đấm ngực), walk 13° (sau lọc; trước 33°), hit 21° (tay họ vung), die 39° (đầu clip) và nắm đấm bay của die / appear 42–57° (nắm đấm xoay khi bay, như con gốc) |
| 8 | idle không đơn điệu | thở + trễ pha + trò đấm ngực, hừ, chớp mắt |
| 9 | khối phóng to trùm chi | không phóng tỉ lệ xương nào |

### Cỡ đề xuất

Dạng 1 trên sân ~**0,86** (dạng 2 quy_nui_1 ~1,14; như Sa Long Nhi 0,85 / Sa Long 1,1).

### Chưa chắc / việc pha 2

- Concept vẽ thẳng mặt, rig họ ba phần tư: walk / hit của họ làm khối ngực chúi 25–50° nên mặt và mạch hổ phách nghiêng theo (đã bù đầu một phần).
- Vai phải (xa) vẽ SAU thân và đầu theo luật lớp con gốc; lúc nghỉ vẫn trùng concept vì thân đã khoét đúng chỗ khối tay xa.
- Nắm đấm một khối (không ngón rời): pha 2 nếu cần xoè tay thì gen thêm.
- Pha 2: attack / cast / skill khớp kiểu chiêu dạng 2 (`mieng` cho VFX), impact, clip tiến hoá gộp (`quai/doi_tho5_dang2.py th`).

## Pha 2 (agent, 2026-12-01 tối): attack / cast / skill cùng nhịp dạng 2, hiệu ứng dạng 1, tiến hoá, các bước vào game

Dạng 2 (quy_nui_1, rig 3612) đã làm lại và vào game (`quy_nui_ghichu.md` mục 5, `HatVien.cs`). Ba clip của Sơn Viên Nhi dựng CÙNG KIỂU CHIÊU,
CÙNG MỐC GIỜ dạng 2 nên dùng chung hiệu ứng (`n_vien_dam`, `n_vien_chan1`, `n_vien_tang1`); chỉ chỗ (điểm nện, tâm tảng) đo lại trên rig này.

### Cách dựng (`quy_nui_non_rig.py`, khối "PHA 2" trong `lam_clip`)

- Dáng khoá tự đặt (không lấy clip 3421: đấm phóng tay của họ không hợp): cổ tay hai tay theo khoá px concept ở khung 0 idle, khung "b" theo ngực
  (bone4) / "g" theo đất (xương move); nội suy theo CUNG quanh vai, đi vòng ngoài (tay gần qua trái, tay xa qua phải) khi phải quay > 120°
  (đường thẳng cắt qua vai làm IK lật khuỷu một khung); đích kéo về ≤ 96 % tầm với (tay duỗi thẳng hẳn thì khuỷu đổi góc rất gắt).
- IK hai đoạn (bắp + cẳng, chiều gập khuỷu cố định theo dáng nghỉ); nắm đấm đi theo cẳng. TẢNG VAI (con của bắp ở rig họ) đặt lại mỗi khung: 35 %
  theo bắp, 65 % theo ngực, góc chọn bội 360° liền mạch theo khung trước (giơ tay quá đầu thì góc gói ±180° lật, vai nhảy 126° một khung).
- Chân giữ đất bằng IK (bàn chân giữ góc thế giới) trừ lúc bay; ngực / eo nghiêng (bone4, bone3 = 40 %), hông hạ, đầu bù nửa độ nghiêng.
- Nướng xong nắn góc liền mạch (`go_vong`) trước khi xuất.

| clip | dài | mốc (giây) | ý |
|---|---|---|---|
| attack | 1,86 | bat 0,22 · dap 0,50 · dam1 0,60 · dam2 0,86 · trung 1,18 · bat_ve 1,40 · ve 1,66 | nhún, tay vung ngược → NHẢY tới (quãng lao trên `move` 0,62 chiều cao như dạng 2: đáp 0,583, đỉnh ở cú 3; độ cao cú nhảy trên `bone36` 0,28; co gối) → đáp bẹp → cú 1 ĐẤM THẲNG tay xa (thân xoắn tới) → cú 2 MÓC tay gần quét qua trước ngực → giơ HAI nắm đấm quá đầu, ngả lưng → cú 3 ĐẬP hai tay xuống đất (thân gập, hông hạ, nhắm mắt, há) → nhảy lùi về (0,15) |
| cast (Chấn Địa) | 1,55 | nen = trung 0,72 | giơ hai nắm đấm lên hai bên đầu (tay gần trái đầu, tay xa phải), ngả lưng, há gầm → gồng rung 0,40–0,64 → NỆN hai nắm đấm xuống đất phía trước (thân chúi −20°, hông hạ 86), thân dội → giữ → về. `mieng` = mặt đất giữa đầu hai nắm đấm (muzzle (155, 0)) |
| skill (Cự Thạch) | 3,00 | tu 0,15 · nen 0,50 / 0,82 · nang 1,02 · vut 1,66 · nem = trung 1,84 · dap_tay 2,04 | tảng (VFX, tâm = `mieng`, tỉ lệ = bán kính / 100; bán kính dạng 1 0,12 → 0,34 chiều cao) ngồi trên vương miện, theo đầu; hai nắm đấm nhấc lên NỆN đất hai cú (xé đá) → 1,02 hai tay vươn lên ÔM hai bên dưới vành tảng (nắm đấm chồm lên vành, vẽ trước tảng) → nâng, ngả lưng 22°, hông lùi → gồng (thân run, tảng đứng yên) → VỤT: tảng quét qua đỉnh đầu (bezier) ra trước – trên, thân chồm −32°, hông tới → rời tay (0,40; 1,20 chiều cao) → quá đà: hai nắm đấm nện đất phía trước 2,04 → về |

Tờ soi: `rig/khung_rt/attack.jpg`, `cast.jpg`, `skill.jpg` (runtime Spine thật, 15 khung), `rig/can_p2/cast.jpg` (cận cú nện), `rig/soi_skill.png`
(tảng giả vẽ sau tướng), `rig/soi_attack.png`, `rig/_tu_soi.jpg` (thêm 13 dáng pha 2). Đo 60 khung/giây (runtime thật): bước xoay lớn nhất
attack 57° (cẳng tay lúc đập cú 3, 0,14 s từ quá đầu xuống đất), cast 45° (cú nện), skill 33°; không bước nào quay ngược > 180°; nối về khung 0
idle lệch 0 px. `.atomik` 120 KB, 8 clip, 25 sự kiện. Game: hitTimes attack 1,18 / cast 0,72 / skill 1,84 (= dạng 2), stay cast + skill,
impact (0,10 / 0,5 / 0,12), (0,12 / 0,65 / 0,13), (0,17 / 1,0 / 0,16, chớp #fff3d070).

### Hiệu ứng (HatVien.cs; bản sửa ở scratchpad kbd_s/overlay, `kiem_bien_dich.py game` OK)

Không đổi giờ trúng. Thêm cho dạng 1: `VnChan1` (0,226; 0) điểm nện mana (dạng 2 vẫn HatTho.VienNen), `VnDamR1/L1` (−0,267 / 0,234) hai cú nện xé
đá, `VnTayR1/L1` (0,244 / 0,365) quá đà, `VnTang1` (44 điểm, `quy_nui_non_rig.py bang`); NVienChan2 / NVienTang2 chọn theo `dang`. Đòn thường
`n_vien_dam` dùng chung. Đổi clip skill thì chạy lại `bang` và chép bảng.

### Tiến hoá

`quy_nui_non_th.py [cỡ1] [cỡ2]` (như doi_tho5_dang2.th; đọc rig dạng 2 trong Forms, chỉ ghi inbox) → `rig/quy_nui_non_th.atomik` (234 KB) +
`rig/khung_evolve.png`. Bản hiện tại dựng với cỡ 0,71 / 0,91 (dạng 2 × 0,873 trong rig gộp). Đổi cỡ trong heroes.json thì chạy lại.

### Cỡ

Hiển thị = Height × size (không phụ thuộc chiều cao rig). Dạng 2 đang 0,91 → dạng 1 nên ~0,71 (tỉ lệ 0,78 như Sa Long 0,85 / 1,1). Nếu nâng
dạng 2 lên ~1,1–1,14 thì dạng 1 ~0,86.

### Vào game (Claude chính làm)

1. heroes.json `phu_van`: form 1 `{"name": "Sơn Viên Nhi", "aola": "quy_nui_non", "size": …}` và `aola`, `size` cấp tướng = form 1 (như
   ho_khoan / phi_thuong / thach_nhan). Cỡ: 0,71 nếu dạng 2 giữ 0,91; 0,86 nếu dạng 2 nâng lên ~1,1 (tỉ lệ 1,28 như nhau nên quy_nui_non_th.atomik
   dùng được cho cả hai cách; tỉ lệ khác thì chạy lại `quy_nui_non_th.py <cỡ1> <cỡ2>`).
2. Chép `inbox/quy_nui_non/rig/quy_nui_non_th.atomik` → `Assets/03 Art/Heroes/Resources/quy_nui_non/quy_nui_non.atomik`, `rig/chan_dung.png` →
   `Assets/03 Art/Heroes/Resources/quy_nui_non/quy_nui_non_portrait.png`; HatVien.cs từ overlay.
3. Menu `PokiClash/Nhập dữ liệu` → `PokiClash/Tướng/Gắn dạng .atomik vào prefab tướng` (tự RestoreHeroes, dựng AolaAnim, prefab 2 dạng, rồi
   ApplyHeroes dời hình sang Forms/quy_nui_non vì phu_van không phải tướng khởi đầu).
4. Test: `RosterTests` dòng 159–160 đổi sang 2 bậc (bản sửa ở scratchpad kbd_s/overlay/Tests/RosterTests.cs). Thiếu ảnh thẻ HeroCards/quy_nui_non.png.

## Vào game (2026-12-01 tối, Claude chính)

- heroes.json `phu_van`: aola cấp tướng + form 1 = `quy_nui_non`, form 1 tên "Sơn Viên Nhi", cỡ giữ 0,71 / 0,91 (dạng 2 không đổi). names.json en: "Sơn Viên Nhi" → "Gorillet".
- Chép `quy_nui_non_th.atomik` → `Resources/quy_nui_non/quy_nui_non.atomik`, chân dung → `quy_nui_non_portrait.png`; HatVien.cs (bảng dạng 1);
  RosterTests 159–160 (Tiers 2, Stops {1,2,3,4,5,6,10,13,17,20}; chạy ngoài Unity: 9/9 đạt).
- Menu Nhập dữ liệu → Gắn dạng: "phu_van: prefab giữ 2 dạng (quy_nui_non, quy_nui_1)", quy_nui_non 9 clip (có evolve), hình dời sang Forms/.
- Còn thiếu: ảnh thẻ HeroCards/quy_nui_non.png, banner chiêu cuối UltBanners/quy_nui_non.png (thẻ / banner dạng 1 trống, dùng chân dung).
