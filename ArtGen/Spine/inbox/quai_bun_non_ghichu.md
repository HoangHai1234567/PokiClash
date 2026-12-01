# Bùn Ngoạm Nhi (`quai_bun_non`): dạng 1 của tướng 8 đảo Thổ (ải 50, id `ho_kim_cuong`)

Dạng 2 = quái bùn (`quai_bun`, ghi chú `quai_bun_ghichu.md`). Rig, lưới, chuyển động gốc là của nhà phát hành game tham khảo
(`monster_3668`): chỉ dùng nội bộ, không đăng công khai.

## 1. Lời dặn (2026-11-17)

- "ok cho vào game, làm dạng 1 đi" (sau khi duyệt rig quái bùn lượt sửa 3).
- Hỏi rig dạng 1 → người dùng chọn **"Cùng rig 3668"** (đổi tỉ lệ ngay trên rig quái bùn, như Giác Mộc Non / Thanh Long dạng 1). Kho Sword x Staff
  không có dạng trước của 3668 (3664–3667, 3670: thú lửa, pha lê, rồng pha lê, gã xích; tờ `scratchpad .../ke/ke.jpg`).
- Tên: "tùy bạn đặt, đặt dễ hiểu là được" → tướng **Bùn Ngoạm** (danh hiệu "Quái bùn nuốt chửng"), dạng 1 **Bùn Ngoạm Nhi**. Thẻ: Đấm Bùn Trồi /
  Nuốt Chửng / Thân Bùn / Bùn Tái Tạo (boss). Phần vào game của dạng 2 do một agent làm (mục "Vào game" trong `quai_bun_ghichu.md`).

## 2. Tỉ lệ (tỉ lệ trước, concept sau)

`mo_xe/atomik_bocuc.py` trên `quai_bun_1/rig/quai_bun.atomik`, tờ `quai_bun_non/mau/so_ab.jpg`, `so_cd.jpg` (A–D):
- Chọn D (`mau/ti_le.json`): thân `bone2` 0,8; đầu `bone5` 1,45 (gồm đầu thường bone6 và hàm khổng lồ bone63); tay gần `bone7`, tay xa `bone19`
  0,85; dải bùn lưng `bone50`, `lujing_04` 0,4. Khối tròn be dưới miệng là HÀM DƯỚI (thuộc đầu) nên to theo đầu.
- Bố cục cho concept: `mau/bo_cuc.png` 1536×1024, khung nhìn cố định (−760, −80) → (760, 933) đơn vị rig (1,01 px / đơn vị).
- Soi da cũ ở dáng gắt (`mau/soi_d.jpg`): khi dựng rig dạng 1 phải sửa thêm: tay co giãn `G_*` (chuỗi fly, không thuộc bone19) và nắm đấm khổng
  lồ `nam_ngam` (con của far) còn cỡ người lớn; quả bóng `bong` (con của move) không co theo thân; hàm khổng lồ × 1,45 × `HA_TO` 1,7 quá to; hàm
  dưới ở appear thõng dài.

## 3. Concept lượt 1 (Magnific GPT 2.6, 1k high, 95 credit / ảnh, 2 ảnh = 190 credit)

`quai_bun_non.py concept` → `gui_gpt/quai_bun_non/luot_1_concept_A.txt`, `_B.txt` + `HUONG_DAN.md`; ảnh 1 = `mau/bo_cuc.png`, ảnh 2 = concept dạng 2
`quai_bun_1/tai_ve/L1_duyet.png`.
- A `tai_ve/L1_A.png`: bùn non sô-cô-la sáng hơn, mắt hổ phách to cau mày, hai sừng cuội nhú, răng cuội sữa thưa, nắm tay ba viên sỏi, ba giọt bùn
  ngắn trên lưng. IoU với bố cục 0,861.
- B `tai_ve/L1_B.png`: như A nhưng đội nửa VỎ TRỨNG ĐÁ CUỘI vỡ răng cưa trên đầu (lớn lên mảnh vỏ thành hai sừng đá), không sừng. IoU 0,885.
- Tờ chọn `mau/chon_concept.jpg` (A, B, dạng 2). Chờ người dùng chọn.

**Người dùng chọn A (2026-11-17)** → `tai_ve/L1_duyet.png`.

## 4. Mảnh (`quai_bun_non.py manh` → prompt, `cat` → `inbox/quai_bun_non/manh/`)

- Đo màu (k-means từng vai trò): màu concept dạng 1 gần TRÙNG màu mảnh dạng 2 (bùn #884D30 / #824C30, bụng #B3774A / #AC774B, đá, lòng miệng)
  → không đổi màu; mọi mảnh dạng 2 chép nguyên, ảnh part theo khung gốc dùng chung (`quai_bun_1/manh/part_can`).
- Gen lại 3 tờ (Magnific GPT 2.6 1k high, 95 credit / tờ, 285 credit; gói `gui_gpt/quai_bun_non/luot_2_*.txt` + `HUONG_DAN_luot_2.md`):
  `tai_ve/M_dau.png` (đầu = hàm trên, sừng nhú, răng sữa trên, bỏ mắt), `M_ham.png` (bụng be + răng sữa dưới), `M_bong.png` (quả bóng dạng 2 vẽ lại
  mặt con non: mắt to, sừng nhú, tay ba viên sỏi; IoU viền với quả bóng cũ 0,961). Đầu / hàm đặt chồng concept trùng khít (`mau/_so_dau_ham.jpg`).
- Mắt mở cắt thẳng từ concept; mắt nhắm dựng bằng mã (tô da + nét mí), như dạng 2.
- Đầu, hàm, mắt cắt trên khung concept dạng 1 rồi QUY VỀ KHUNG CONCEPT DẠNG 2: px dạng 1 → đơn vị rig (`atomik_dang.canvas_map(KHUNG)`, lề 1,06:
  0,953 px / đơn vị) → nghịch đảo biến đổi cây đầu `bone5` ở khung 0 idle (`mau/T_idle0.json`: × 1,16, dời (−67, −200)) → px dạng 2
  (`quai_bun_1/mau/goc_ca_con.json`). Rig nhân tỉ lệ thì mảnh phóng lại đúng chỗ concept.

## 5. Rig dạng non (`QB_DANG=non py -3 -I quai_bun_rig.py` → `inbox/quai_bun_non/rig/`)

- Cùng script với dạng 2 (`NON`): mảnh ở `quai_bun_non/manh`; sau khi dựng nhân tỉ lệ dáng gốc theo `mau/ti_le.json` + hai cổ tay `bone10`,
  `bone22` 0,78 (nắm sỏi nhỏ) + nắm đấm khổng lồ `nam_ngam` 0,7; quả bóng `bong` 0,8, cục đất `cuc` 0,82 (co quanh tâm, hạ cho đáy chạm đất; độ
  lún khi bẹp nhân theo `K_BONG`, `K_CUC`); hàm khổng lồ `HA_TO` 1,35, `HA_NHO` 1,25 (đầu đã × 1,45).
- Tay co giãn (chuỗi `all2…`, gắn vào fly, chuyển động theo toạ độ thế giới của con gốc): mỗi khung dời theo vai mới (`bone19` của rig đã nhân
  tỉ lệ, cùng dáng), co `K_TAY_CO` 0,68 quanh vai, pha theo phần quãng vai → far nên nắm đấm vẫn tới đúng far; tay mảnh / nắm nhỏ × 0,68.
- Hàm to thụt sâu hơn mép mặt nạ đất ở appear (gầm), skill (nhổ), die (−46 / −80 / −41 đv): ba clip đó hạ mặt nạ thêm `H_CAT_NON` 100 (cast
  giữ nguyên vì tay cắm xuống đất). Đo lại: mọi clip ≥ +20 đv trên đường cắt.
- Xuất: 187 xương, 83 slot, 25 sự kiện, cao 694 (dạng 2: 1020), `.atomik` 503 KB (dưới trần). Runtime thật (`rig/that/*.jpg`): mọi clip đúng;
  60 khung/giây bước xoay lớn nhất trên slot đang hiện như dạng 2 (skill 81°, attack 73°: các cú vụt có sẵn). `thu_xem` đủ 8 clip.
- Clip `evolve` (thử, cỡ tạm 0,92 / 1,12; scratch `thu_th.py`, như `doi_tho5_dang2.th`): `rig/quai_bun_non_th.atomik` 748 KB (mang dạng 2 bản
  nhẹ: vượt trần 0,5 MB như Giác Mộc Non 944 KB), tờ `rig/khung_evolve.png`: dạng 1 gồng, mờ 1,05–1,35 s, dạng 2 hiện, lớn dần, dừng ở khung 0
  idle dạng 2.

## 6. Vào game (2026-11-28, phiên assets-85)

Người dùng hỏi "dạng 1 của con này đâu" (màn tướng chỉ hiện một dạng): rig xong từ 17/11 nhưng bước này chưa ai làm, Bùn Ngoạm là tướng duy
nhất trong game còn một dạng.
- Cỡ: dạng 2 giữ 1,08 (chỉnh tay `ArtGen/CoTuong/chinh_tay.json`, nay `[0.78, 1.08]`); dạng 1 0,78 = độ to M (cách đo `co_tuong.py`) bằng 0,78
  lần dạng 2 như mọi dòng 2 dạng (M dạng 1 / dạng 2 cùng size = 1,077 vì đầu to, bè).
- `quai/doi_quai_bun.py` (DANG hai dạng, lệnh `th` mới): gộp lại `evolve` với cỡ thật (dạng 2 × 0,942), `rig/quai_bun_non_th.atomik` 748 KB,
  tờ `rig/khung_evolve.png` (đã xem: gồng, mờ 1,05–1,35 s, dạng 2 lớn tới cỡ thật). Chép vào `Resources/quai_bun_non/`, khối game giữ như
  rig xuất (span 3,6: camera sticker tự nới khung theo clip từ 2026-11-19; chiêu cuối dạng 1 vươn tới 2,97 chiều cao). Dạng 2 không đổi (so
  nội dung đã giải nén, gzip khác giờ thì không ghi lại). `heroes.json` forms 2 dạng, aola / size chung theo dạng 1.
- `stages.json` ải 330 (ải 50 đảo Thổ, mini boss): thêm `"evo": true` (đúng như IslandGen sinh khi tướng có > 1 dạng). Golden: `roster.json`
  (forms n 2, idx như cu_phu; tướng trên nút ải 330 sao 1), `islands.json` ải 330 (`evo`, `hpPct` −0,375 do boss tiến hóa).
- Hiệu ứng (`HatBun.cs`): bộ số theo dạng `BunDang` (BunD2 = số cũ, BunD1 đo bằng `ArtGen/Spine/quai_bun_do_hat.py`: cùng cách đo ra lại
  đúng bảng dạng 2). Dạng 1: lao 1,80 chiều cao (dạng 2 1,23), bóng tâm (0,195; 0,529) bán kính 0,553, gai × 1,189, miệng to (0,299; 0,776),
  vai (0,28; 0,63), chỗ cắm tay 0,656, đáy nắm đấm 0,833 dưới far, cục đất ra sân (0,195; 0,326). Mã `n_bun_danh1`, `n_bun_troi1`,
  `n_bun_ngoam1` (HatNuoc.PlayNuoc, StageView.ThoAtk / ThoFx theo dạng), ra sân `BunRaSan(..., non)` theo `a.form`. Tiếng: SkillSfx bỏ số đuôi.
- Test: `RosterTests` (forms ho_kim_cuong; Tiers 2; mẫu dòng 1 bậc còn Thiết Cưa), `EvolutionStripMenu` (mẫu 1 bậc → Sơn Viên). Ngoài Unity:
  Roster, Island, Progression, Potential, Badge, Starter, BattleGolden, Zone, Afk, Farm, CoreGolden, SoPhep, Home, Trees, Shop đạt hết. Unity:
  biên dịch sạch, Nhập dữ liệu (50 tướng, 350 ải), Gắn dạng (`ho_kim_cuong: prefab giữ 2 dạng (quai_bun_non, quai_bun_1)`). Chưa soi trong trận
  (người dùng tự test).

### Sửa tay xa (2026-11-28, người dùng soi màn tướng: "tay lỗi rồi")

- Lỗi: nắm sỏi của tay xa lơ lửng giữa bụng, không thấy cánh tay. Đầu × 1,45 làm hàm dưới (khối bụng be) trùm khuỷu và cẳng tay xa (slot
  `tay_xa_duoi` vẽ sau `ham`); dạng 2 bụng nhỏ hơn nên cẳng tay vòng ra ngoài mép phải bụng, nắm đấm bám mép dưới.
- Đã thử (tờ trong scratchpad phiên): phóng cả tay xa × 1,41 (tay giơ lên đầu ở cast / attack thành cục bùn to, dải bùn rủ lòi ra), chỉ xoay
  khuỷu (nắm đấm ra mép nhưng vẫn không thấy cẳng tay), đưa `tay_xa_duoi` lên trước `ham` (cẳng tay mọc ra từ trong miệng).
- Chốt trong `quai_bun_rig.py` (nhánh NON): bone19 1,2 (thay 0,85 của `mau/ti_le.json`), bone21 và bone53 (dải rủ ở cánh tay, xương con
  khác của bone20) × 0,85 / 1,2: cánh tay trên dài ra cho khuỷu ra ngoài mép bụng, cẳng tay / nắm sỏi / dải rủ giữ cỡ cũ. Xuất lại = bản cũ
  vá ba xương (lệch đỉnh ≤ 0,12 đv, atlas, khối game y nguyên). Soi đủ 8 clip cũ / mới: nắm đấm bám mép dưới-phải bụng ở idle / walk / hit,
  tay giơ ở cast, attack chỉ to thêm đoạn trên; dải rủ `P_shouL1_1` lộ một mẩu ở attack 1,04–1,14 như bản cũ (dài hơn chút). Số đo HatBun
  không đổi (không điểm nào thuộc chuỗi bone19). `doi_quai_bun.py th` + `chep` (Forms/quai_bun_non), chân dung mới, Unity Gắn dạng lại.
  Bản rig cũ giữ ở scratchpad phiên (`rig_non_cu`).

### Sửa lớp tay xa (2026-12-01, người dùng thử ở màn thử chiêu: "tay bên trái bị lỗi layer, có lúc đúng ra phải ở sau body thì các ngón tay đá lại nằm ở trước")

- Tay đó là TAY XA (tay L của rig, `bone19 → 22`; trong trận tướng phe mình lật ngang nên nó ở bên trái màn). Con gốc vẽ bàn + 8 đốt ngón tay
  xa (`P_shouL3*`) TRƯỚC cả đầu, còn cẳng tay `tay_xa_duoi` sau lòng miệng / hàm (bụng) / đầu. Với hình của mình cẳng tay nấp sau bụng (dạng này
  đầu × 1,45: cổ tay khuất suốt idle, hit, phần lớn walk) nên nắm sỏi trôi trước bụng / miệng, không dính tay; dạng 2 bị một phần idle, hit,
  appear 1,42.
- Sửa ở `quai_bun_rig.py` (SLOT, chung hai dạng): bàn + ngón tay xa vẽ NGAY SAU cẳng tay xa, trước lòng miệng / hàm / đầu. Cổ tay khuất sau bụng
  thì nắm tay khuất theo; cổ tay lộ ngoài mép bụng thì bàn tay gần như không chồng lên bụng nên nhìn như cũ. Bản `@sau` (attack) giữ nguyên.
- Xuất lại hai dạng: chỉ khác thứ tự slot (xương, lưới, trọng số, atlas, khối game, mọi khoá của 8 clip trùng tuyệt đối với bản cũ, so theo
  tên); gộp lại tiến hoá `quai_bun_non_th.atomik` bằng `doi_quai_bun.th()`. Chân dung `chan_dung.png` đổi (nắm tay xa khuất sau bụng).

## 7. Việc tiếp

1. Người dùng thử trong trận: dạng 1 ra sân, đòn thường, chiêu mana, chiêu cuối (nuốt / nhổ), boss ải 330 tiến hóa giữa trận.
2. Tên "Bùn Ngoạm Nhi" (tiếng Anh "Gulplet") do Claude đặt, người dùng đổi được.
