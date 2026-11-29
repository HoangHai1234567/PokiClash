# Quỷ đá (`quy_da`): tướng khởi đầu MỚI của đảo Thổ (thay hình Thạch Giáp, suất ải 1, id `thach_nhan`)

Bắt đầu 2026-11-29 (máy D, đợt "5 tướng khởi đầu đẹp hơn", GD_Claude/38). Thay hướng cáo hổ phách (`ho_phach_ghichu.md`, đã bỏ). Người dùng:
"concept tướng đảo thổ chưa ổn, có thể đổi sang 1 dạng quỷ đá, làm bằng đất đá (tách chân tay ra kiểu spirit)". Giữ id tướng, thẻ, chỉ số.

## Cách làm: tự dựng rig bằng AtomSpine từ một ảnh concept

Không dùng rig quái Sword x Staff: lướt atlas cả 348 quái (scratch `sxs_tong/tong_*.jpg`) không có con đá nào sẵn tay chân rời; tay chân bay
rời là kiểu dễ rig nhất (mảnh cứng, không khớp nối nên không hở khớp). Mảnh: đầu, thân, 2 nắm đấm, 2 bàn chân, 2–3 mảnh đá vụn bay; xương
mỗi mảnh treo vào thân / root, chuyển động tự dựng (lơ lửng nhấp nhô, nắm đấm bay theo đòn: đấm phóng tay kiểu tên lửa).

## Concept dạng 1 (GPT 2.6 qua Magnific, 1k high, 95 credit / ảnh, project PokiWar)

- Lượt 1 (`gui_gpt/quy_da_1/luot_1_concept.txt`, sơ đồ khối elip `quy_da_1/mau/bo_cuc.png` vẽ bằng `ArtGen/Spine/quy_da_bo_cuc.py`): GPT bám
  sơ đồ quá sát, ra chồng bi đá tròn, quá đơn giản (`tai_ve/L1_A/B/C.png`, tờ `mau/chon_concept.jpg`). Claude tự loại, không đưa chọn.
- Lượt 2 (`gui_gpt/quy_da_1/luot_2_concept.txt`, bỏ sơ đồ, tả dáng bằng lời, khối đá góc cạnh, nắm đấm to có ngón, thế sẵn sàng đánh):
  `tai_ve/L2_A/B/C.png`, tờ `mau/chon_concept_l2.jpg`. Cả ba nền xanh phẳng, không viền, mọi mảnh rời nhau (B đầu chạm thân).

| Hướng | Nội dung | Ghi chú |
|---|---|---|
| A · sa thạch | đá sa thạch vân lớp cam đất / vàng cát, sừng nâu đỏ, cụm tinh thể cam trên đầu và mu nắm đấm | ấm, rõ đất; cam + sừng dễ giống Tiểu Quỷ Lava (Hỏa) |
| B · hoa cương + topaz | đá hoa cương be xám lốm đốm, sừng và gờ tinh thể topaz vàng | khác hẳn các tướng Thổ đang có, vàng = màu hệ Thổ; Claude đề xuất |
| C · bazan vân vàng | đá bazan xám đen mặt lục giác, vân quặng vàng, cục vàng trên trán | dáng mạnh; vân vàng trên đá tối dễ đọc thành nứt dung nham (Hỏa) |

Tổng credit: lượt 1 285 + lượt 2 285 (cộng 285 của cáo hổ phách).

## Việc sau khi chốt

Tách nền, cắt mảnh theo mảng rời (đầu / thân / nắm đấm / chân / đá vụn), dựng rig AtomSpine (skill atomspine, pokiclash-spine-rig mục 12),
clip idle (lơ lửng, nắm đấm lắc lệch pha), walk, attack (đấm phóng nắm đấm), cast, skill, hit, die, appear, evolve; dạng 2 cùng bộ mảnh
nhưng to, nhiều tinh thể, dữ hơn (gen lại từ concept dạng 1); chiêu + FX hệ Thổ; vào game thay cong_da_1/2 ở suất `thach_nhan`.

## Tiến độ 2026-11-29 (tối): người dùng chọn concept A (sa thạch) cho dạng 1

### Dạng 1: rig + clip xong (chưa vào game, chưa viền)

- Cắt: `ArtGen/Spine/quy_da/quy_da_cat.py` (tách nền xanh mềm 2 ngưỡng + tách ngược màu ở mép, khử ám xanh) → 9 mảnh `quy_da/quy_da_1/images/`
  (dau, than, nam_gan, nam_xa, chan_gan, chan_xa, da1–3), `parts.json` (gốc chân 680,985 trên concept).
- Rig: `quy_da/quy_da_rig.py` → `quy_da_1/rig.ops` (project AtomSpine `ArtGen/Spine/quy_da/quy_da_1/`, checkpoint `rig`). Mảnh cứng, mỗi mảnh
  một xương con của `move`; nắm đấm gần là `fly_nam` con của root + xương `far` (950 px trước mặt): đòn thường khai far + stay nên trong game
  nắm đấm bay tới đúng đối thủ (AolaActor.FarAtomik). `mieng` (miệng), `vo` (mặt nắm đấm gần), `dat` (đất trước mặt).
- Clip: `quy_da/quy_da_anim.py` → `quy_da_1/anim.ops`: idle 2,4 (lơ lửng, khoe nắm đấm 1,45–2,0), walk 1,0, attack 1,0 (trúng 0,5: rút nắm
  đấm, phóng như tên lửa, nảy, bay về; hạt đá + chớp va chạm nướng ở `vo`), cast 1,4 (trúng 0,8: hai nắm đấm giơ cao, nện đất), skill 2,0
  (trúng 1,3: nắm đấm quay vòng dồn lực, chập trên đầu, búa đôi nện đất), hit 0,5, die 1,6 (mảnh rơi nảy, tan), appear 0,9 (mảnh bay tới
  ghép). cast / skill không nướng hiệu ứng (lớp hạt trên sân vẽ). THIẾU evolve: khuôn game gộp dạng 2 vào dạng 1, làm khi có rig dạng 2.
- Xuất: `atom export atomik --atlas-cap 520` (atlas 832x320, x0,534) → `quy_da/quy_da_game.py` thêm khối game (cao 966; trúng attack 0,5 /
  cast 0,8 / skill 1,3; stay cả ba; far attack; muzzle = `vo` ở khung trúng cast) → `quy_da/out/quy_da_1.atomik` + `quy_da_1_portrait.png`.
- Xem: `quy_da/xem/index.html` (GIF từng clip, `quy_da/quy_da_xem.py`), tờ khung `quy_da/xem/k_<clip>.png`.
- Viền: chưa vẽ (luật viền sau cùng: người dùng chốt animation rồi mới vẽ bằng Paint AtomSpine).

### Dạng 2: concept lượt 1 (`gui_gpt/quy_da_2/luot_1_concept.txt`, 190 credit)

Tờ `inbox/quy_da_2/mau/chon_concept.jpg` (dạng 1 | A | B).
- A (`quy_da_2/tai_ve/L1_A.png`): chiến binh sa thạch, sừng dài, lõi hổ phách giữa ngực, găng đá gai tinh thể. Thiết kế đẹp nhưng GPT lại ra
  NỀN ĐEN + QUẦNG SÁNG (trái luật): chọn A thì gen lại bản "giống hệt, nền xanh phẳng, bỏ quầng".
- B (`quy_da_2/tai_ve/L1_B.png`): như A + hai giáp vai đá bay rời; nền xanh đúng luật, mọi mảnh rời (11 mảng). Dùng được ngay.

## Tiến độ 2026-11-29 (khuya): người dùng chọn dạng 2 = B (giáp vai bay); rig dạng 2 + evolve dạng 1 xong (chưa vào game, chưa viền)

- Script chung hai dạng (đối số 1 / 2): `quy_da_cat.py` (dạng 2 cắt 11 mảnh, thêm `vai_xa` / `vai_gan`), `quy_da_rig.py` (điểm xương suy từ
  parts.json, cùng tên xương; giáp vai con của thân, lắc trễ bằng anim.spring / anim.wave), `quy_da_anim.py` (dạng 2 AMP 1,2, clip dài hơn
  chút, rung sân ở đòn; giờ trúng giữ 0,5 / 0,8 / 1,3). Dạng 1: `quy_da_nut.py` vẽ 4 vết nứt sáng phẳng (`nut_*`, slot ẩn sẵn bằng
  attachment rỗng) + clip `evolve_a` (run dần, nứt hiện dần 0,35–0,86, vỡ vỏ văng mảnh 1,05–1,35, hạt đá).
- `quy_da_game.py`: khối game hai dạng; dạng 1 gộp dạng 2 (atomik_dang.gop_tien_hoa, k_B 1,21 = 0,95/0,77 × 971/990, nhe 0,6), phần dạng 1
  của clip `evolve` thay bằng `evolve_a` (tls + sa + sk), rồi bỏ `evolve_a`.
- Sửa dạng 1 theo soi: idle / walk biên độ lớn hơn (thân nhấp nhô 12 px, nắm đấm khoe nhấc 62 px), die chân trượt ra hai bên (đầu rơi giữa,
  không đè chân), skill gập thân -9° + đầu -7° (bản trước gập 28°).
- Ra: `quy_da/out/quy_da_1.atomik` (146 KB, cao 971, có evolve, atlas 832x600) + `quy_da_1_portrait.png`; `quy_da/out/quy_da_2.atomik`
  (113 KB, cao 990) + `quy_da_2_portrait.png`. Cả hai: trúng attack 0,5 / cast 0,8 / skill 1,3; stay attack, cast, skill; far attack;
  muzzle dạng 1 [641.8, 32.4], dạng 2 [700, 15].
- Xem: `quy_da/xem/index.html` (GIF hai dạng), tờ khung `quy_da/xem/k1_<clip>.png`, `k2_<clip>.png`.
- Size trong khối gộp dùng 0,77 / 0,95 (cỡ cong_da_1/2 hiện tại); đổi size trong heroes.json thì chạy lại quy_da_game.py.
