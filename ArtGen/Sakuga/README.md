# Sakuga: control UI phản ứng kiểu hoạt hình (2026-11-28)

Học từ repo [finktheartist/sakuga-vfx](https://github.com/finktheartist/sakuga-vfx) (Justin Finkelman, **MIT**, bản sao giấy phép ở
`LICENSE_sakuga-vfx.txt`). Người dùng dặn: **hiệu ứng phải giống với repo**; chữ Nhật đổi sang chữ tiếng Anh được.

Lõi hiệu ứng (`core.js`: lò xo, bụi mây, sao va chạm, mảnh pha lê, lưỡi chém, vương miện nước, vạch tốc độ, nêm nhấn, cung rung, lấp lánh,
chữ tượng thanh) được chuyển sang C# cho uGUI ở `Assets/01 Script/UI/Kit/Sakuga/`, giữ nguyên số, nhịp, lò xo, bảng màu. Khung công
tắc là 43 khung vẽ của repo. Vì có chép mã và tranh của repo, **khi phát hành phải ghi thông báo bản quyền MIT** ở trang giấy phép /
credits của game.

## Theme game (2026-11-28, sau khi duyệt bản giống repo)

Người dùng: "làm các hiệu ứng này sang theme của mình, làm lại setting cho đẹp". Giữ nguyên chuyển động, nhịp, số đo của repo; đổi lớp áo:
- lớp hiệu ứng + thanh trượt + radio: material Kit + bảng texel `Baked/Sketch/sk_Sakuga.png` (nét mực nâu `_PokiInk`, tô có vân sáp
  sáng chéo như nút của game); kem, vàng sáp (sao va chạm), giấy sẫm (bụi), lam (nước, phần đầy), đỏ cam (nhấn);
- chữ tượng thanh: `bake_theme.py` tô dáng chữ cọ của repo bằng màu sáp (BAM! vàng, CLICK! cam, POP! hồng, WHOOSH! lam, RUMBLE tím,
  SKID! chấm nâu), vân sáp, viền mực nâu + viền giấy kem;
- công tắc: 43 khung repo đổi màu (mực tím than → mực nâu, rãnh xám → giấy sẫm, nước lavender → lam, hồng → đỏ cam) theo mô hình
  "nét mực + một màu tô" (điểm gần một màu tô coi là tô thuần, không thì vân giấy loang lổ), thêm vân sáp, CLICK! cam;
- Sổ tay: 4 thẻ giấy màu có băng keo (Âm thanh xanh trời / Chơi xanh lá / Ngôn ngữ vàng / Hướng dẫn hồng), icon vẽ tay đầu dòng
  (`gen/icon_sheet_v1.png` → `Assets/03 Art/Icons/CaiDat/icon_cd_*.png`, 128 px), gạch chì ngăn dòng.
- Bản giống repo cất ở `repo_style/` (`bake_chu.py` dựng lại).

## Giữ đúng repo (phần chuyển động)

- Bảng màu hiệu ứng P: trắng `#fff`, tím lavender `#b8b3ff`, nét `#5a4fd8`, nhấn hồng `#ff5fa8`. Control: card `#fff`, ink `#1d1a4a`,
  pri `#8f8df7`, viền 3,2 px.
- Tỉ lệ: 1 px CSS của repo = `SakugaFx.K` = 1,6 đơn vị UI (công tắc 108 × 54 → 173 × 86).
- Control lúc nghỉ là control trơn; hai tông + nét, không gradient, không quầng; hiệu ứng rời đi bằng co nhỏ / mảnh dần, không mờ dần;
  lò xo thay easing; hiệu ứng theo tốc độ; tối đa một chữ mỗi phản ứng, đúng lúc va chạm; trạng thái đổi ngay.
- Bỏ duy nhất bóng lệch cứng `--sk-sh` (CLAUDE.md: UI không vẽ bóng).

## Chữ tượng thanh tiếng Anh

| Repo | Game | Kiểu (như repo) | Dùng ở repo |
|---|---|---|---|
| ドン! | BAM! | đặc tím than, viền trắng | nút, thanh tải xong |
| カチッ | CLICK! | rỗng (trắng, viền tím than); trong khung công tắc: hồng viền tím than | tooltip, công tắc |
| ポン | POP! | rỗng | radio, sao |
| シュッ | WHOOSH! | tím `#5a4fd8`, viền trắng | thanh trượt kéo nhanh |
| ズザッ | SKID! | chấm lưới | ô đánh dấu, thông báo |
| ゴゴゴゴ | RUMBLE | đặc | thanh tải |

- Bóng chữ đen gen một tờ 3 × 2 trên Magnific (project PokiWar, GPT 2.6, 1k high, nền trong, 95 credit) với ảnh mẫu là tờ chữ Nhật
  của repo (`gen/ref_sakuga_words_nhat.png`): `gen/chu_den_v2.png`.
- `bake_chu.py <repo>` tô theo đúng `bake()` của repo (viền 3,5 % bề ngang chữ; chấm bán kính 5,2 trên lưới 22 × 44) →
  `Assets/03 Art/Kit/Resources/Sakuga/chu_*.png` (rộng 448); và dựng lại khung công tắc: xoá chữ カチッ! (mảng có màu hồng ở nửa
  trên, khung 19–30), dán CLICK! hồng viền tím than cùng tâm, cùng chiều cao → `Assets/03 Art/Baked/Sakuga/cong_tac_khung.png`.
- Bản chì sáp đầu tiên (`gen/chu_sheet_v1.png`, `gen/cut/`) đã bỏ vì không giống repo.

## Trong game

- `SakugaFx` (prefab `Kit/SakugaLop`): lớp hiệu ứng phủ màn, mỗi khung một lưới, 3 ô chữ dựng sẵn.
- `SakugaToggle` (`Kit/SakugaCongTac`): 43 khung, bật 0 → 42, tắt 11 → 0, 30 khung / giây; rung máy ở khung 13 (đập đầu rãnh).
- `SakugaSlider` (`Kit/SakugaThanhTruot`): núm giãn theo tốc độ, bong bóng % nghiêng, mây + vạch + mảnh khi nhanh, WHOOSH!, thả nhanh
  thì lưỡi chém + sao + mảnh + nêm, rồi bụi + cung rung.
- `SakugaRadio`: chấm nảy vào, quạt nêm, vạch, hai cụm bụi, POP!.
- Sổ tay (Cài đặt): công tắc thay nút Bật/Tắt; dòng mới "Nhạc", "Tiếng động" (âm lượng, `settings.music` / `settings.sfx`); Ngôn
  ngữ là radio hai lựa chọn.
- Dựng / dựng lại: menu "PokiClash/Prefab/Giao diện chung/Sakuga: lớp hiệu ứng, công tắc, thanh trượt + Sổ tay" (hoặc cờ
  `Temp/sakuga_build.flag`); menu chụp luôn tờ xem trước trong cảnh preview (không Play) ra `xem/sakuga_xem.png`.
- Thanh tải "Tí Tách lướt sóng" (2026-11-30). Bản đầu vẽ sóng bằng code (`SakugaWaveFill`) bị chê "chưa đủ đẹp"; người dùng muốn
  thiết kế hẳn lại, chọn ý "thú lướt sóng", vẽ lai. Làm theo đúng bài học của repo ("nước vẽ bằng code không bao giờ giống tranh"):
  dải 5 khung chính gen trước (`song/khung_chinh/strip_B.png`, được chọn), rồi gen 3 tờ nền trong (6 khung ngọn sóng lặp, 6 dáng
  Tí Tách + ván, 6 khung vương miện nước; `song/gen/`), Magnific project PokiWar, GPT 2.6 1k high, 95 credit/ảnh (6 ảnh = 570).
  `song/cat_song.py` cắt về thang chung (thanh dày 96 px), căn theo viền thanh như repo căn khung công tắc theo vỏ →
  `Assets/03 Art/Baked/Sakuga/LuotSong/*.png` + `song/song_meta.json`. `SakugaProgress` (viết lại) điều khiển trên lò xo: sóng to
  dần, nhịp khung theo tốc độ, Tí Tách cúi lấy đà / lướt / ngồi theo tốc độ, WHOOSH!, đầy thì vương miện + BAM! + bật nhảy (ván
  lật kickflip) + đáp đầu thanh + lấp lánh. Dựng vào ChuyenTau + BootTitle bằng `SakugaKitMenu.SurfInto`; menu "Sakuga: thanh tải
  lướt sóng (ChuyenTau + BootTitle)" hoặc cờ `Temp/sakuga_song.flag` (nội dung `xem`: chỉ chụp) → `xem/tai_song.png`,
  `xem/tai_song_zoom.png`. Thanh mới dày 76 (cũ 56): khung y 50, chữ % y -17, mẹo y -76 trên giấy ghi chú.
- Thanh tải 4 hệ còn lại (2026-11-30, người dùng: "thanh loading này có thể làm tiếp cho 4 hệ còn lại"): cùng khung thanh, cùng cách
  chạy, tướng khởi đầu của hệ cưỡi trên mép trước: Tiểu Quỷ Lava cưỡi khiên trên sóng dung nham (Hỏa), Cầu Gai cưỡi lá trên sóng lá
  (Mộc), Thiết Tinh cưỡi phiến tinh thể trên sóng tinh thể (Kim), Sọ Thạch cưỡi phiến đá trên sóng cát (Thổ). Làm như bản Thủy: dải 5
  khung chính mỗi hệ (`he/<hệ>/khung_chinh/strip_1.png`, ảnh mẫu strip_B + chân dung tướng), rồi 3 tờ nền trong (mép trước 6 khung,
  bùng nổ cuối thanh 6 khung, 6 dáng; ảnh mẫu là tờ cùng loại của bản Thủy) → `he/<hệ>/gen/`; Magnific project PokiWar, GPT 2.6 1k high,
  16 ảnh × 95 = 1520 credit; prompt sinh bằng `he/viet_prompt.py`. `he/cat_he.py` cắt (gọi lại hàm của `song/cat_song.py`, bộ dò nét
  mực chặt hơn vì đỏ dung nham / xanh lá đậm / nâu đất không phải mực): viền, nền kem, mặt nạ lòng dùng chung của LuotSong; lòng thanh
  lấy khung 5 của dải hệ căn khít khung thanh Thủy, vá chỗ ván đè mép trên; dáng co theo chiều cao tướng ngồi ở khung 5 →
  `Baked/Sakuga/Luot<Hệ>/` + `he/<hệ>/meta.json` (cả màu hạt toé), tờ soi `he/<hệ>/xem/ghep_thu.png`. `SakugaProgress` giữ 5 bộ (cây
  "thanh", "thanh_<hệ>"), mỗi lần mở game chọn ngẫu nhiên một hệ khác hệ lần trước (PlayerPrefs `sakuga_thanh_tai_he`), cả phiên dùng
  chung; giọt, bọt, bụi của lớp hiệu ứng theo màu chất liệu. Menu / cờ `Temp/sakuga_song.flag` như trên, tờ xem `xem/tai_song_<hệ>.png`.
- Chỗ nên đem dùng tiếp (repo có sẵn mẫu): thông báo (trượt vào, bụi + SKID!), thanh tải (mây giông + RUMBLE, xong thì BAM!), nút xác
  nhận lớn (lõm, sao sau nút, BAM!), tooltip (CLICK!), sao đánh giá (POP!).
