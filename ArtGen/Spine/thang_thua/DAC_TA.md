# Clip thắng / thua cho tướng (đặc tả chung cho agent rig, 2026-12-04)

Người dùng: "phần thắng/thua vẫn chưa rõ ràng về âm thanh và hình ảnh. Có thể thêm animation thắng/thua cho các tướng được không,
chia agent ra làm". Mỗi agent làm MỘT tướng (mọi dạng của nó). Người dùng xem GIF từng tướng ở `xem/index.html` rồi duyệt; Claude chính
chép vào game. Tí Tách (`ti_tach_1`, `ti_tach_2`) đã được DUYỆT: xem `xem/ti_tach_1_win.png`, `ti_tach_1_lose.png` làm mẫu mức đạt.

## Hai clip, mỗi dạng
- **"win"** (mừng thắng): lặp liền, 2,0–2,6 s, khung đầu và khung cuối TRÙNG dáng idle khung 0 (nối vòng không giật). Mừng theo tính
  cách riêng của con (đừng chỉ nhún + lắc): nén lấy đà, bật nảy, giơ vũ khí / nắm tay, gầm, xoay, xù lông / gai, phụ kiện bung…
  Có "vẻ chiến": quả quyết, tự hào, dễ thương; không linh vật nhí nhố, không đáng sợ. Đứng tại chỗ (không lao); hình không vươn ngang
  quá ~1,6 lần chiều cao. Mỗi lần chân / đáy / vũ khí chạm đất ghi sự kiện `"cham_dat"`; gầm / reo há mồm ghi `"gam"` (code thêm bụi,
  rung). Tay cầm vũ khí phải thật sự cầm.
- **"lose"** (ủ rũ thua, vẫn ĐỨNG, không nằm: nằm là clip "die"): lặp liền, 2,4–3,2 s, cả vòng ở dáng ủ rũ (khung đầu = khung cuối =
  dáng xìu): cúi đầu, vai / tai / đuôi / phụ kiện rũ, mắt cụp hoặc nhắm buồn (nếu rig có mắt đổi được), một tiếng thở dài (hít lên rồi xẹp
  sâu), run nhẹ, sụt sịt, đá sỏi, gãi đầu… Không vẽ nước mắt, giọt mồ hôi hay hạt hiệu ứng trong rig (lớp hiệu ứng lo).
- Hai clip hiện ở hộp kết quả trận (tướng cao ~200–260 px) và trên sân: dáng phải đọc rõ ở cỡ nhỏ (đổi hình bóng lớn, không chỉ xoay
  vài độ). Không đổi clip, mảnh, xương, ảnh nào sẵn có.
- Con to / boss (huyền thoại, nhiều đầu, rắn dài): biên độ theo khối lượng (nặng thì chậm, ít bật nhảy), vẫn phải đọc rõ.

## Cách làm
1. Đọc trước: skill `animation-petclash` (nhịp, chống cứng, nén giãn, phụ kiện trễ, bảng kiểm), `pokiclash-spine-rig`, `atomspine`
   (Skill tool, hoặc `C:\Users\Admin\.claude\skills\<tên>\SKILL.md`); memory trong
   `C:\Users\Admin\.claude\projects\c--Atomik-PokiWar\memory\`: `animation-khong-don-dieu.md`, `dong-tac-co-diem-tua.md`,
   `tu-soi-rig-truoc-khi-bao.md`, `rig-kiem-goc-nhay.md`, `rig-kiem-bang-runtime-that.md`, `rig-khong-ve-vfx.md`, `tach-ham-ha-mom.md`,
   `thu-tu-lop-theo-con-goc.md`, `khop-manh-cung-bo-tron.md`, `animation-humanoid` (skill, nếu tướng dạng người).
2. Tìm script nguồn dựng ra .atomik của từng dạng trong `C:\Atomik\PokiWar\ArtGen\Spine\` (grep rigName / tên dạng; có con dựng bằng
   AtomSpine CLI, có con ở `quai/`, `tmXX`). Thêm hai clip vào script nguồn (để dựng lại sau này vẫn còn), viết theo đúng cách các
   clip sẵn có. Dựng ra thư mục đầu ra riêng trong ArtGen, KHÔNG ghi vào `Assets`.
3. Ghép CHỈ hai clip mới vào file đang dùng trong game:
   `py -3 -I C:\Atomik\PokiWar\ArtGen\Spine\thang_thua\ghep_clip.py "<atomik trong Assets>" "<atomik vừa dựng>" "C:\Atomik\PokiWar\ArtGen\Spine\thang_thua\ra\<dạng>.atomik" win lose`
   (`--xem <file>` in xương / slot / clip). Dừng nếu xương / slot / att lệch: tìm vì sao bản dựng lệch bản trong game (đừng ép); sửa được
   trong cách gọi script thì sửa, không thì báo. Script nguồn không dựng lại được nữa (thiếu ảnh, thư viện đổi) thì có thể viết clip
   bằng mã riêng trực tiếp trên rig trong Assets (đọc xương từ file, sinh timeline cùng định dạng), miễn chỉ thêm hai clip.
4. Tự soi trước khi báo: tờ khung, so khung đầu / cuối (nối vòng), đo góc nhảy 360° mọi xương giữa hai khung liền, khớp không hở / rách,
   mảnh dính thân, thứ tự lớp; xem bằng runtime thật nếu có. Xuất GIF mỗi clip ở tốc độ thật:
   `C:\Atomik\PokiWar\ArtGen\Spine\thang_thua\xem\<dạng>_win.gif`, `<dạng>_lose.gif` (nền xám nhạt) và tờ khung
   `<dạng>_win.png`, `<dạng>_lose.png` (12 khung, ghi giờ + sự kiện dưới mỗi khung, như mẫu Tí Tách).

## Cấm
Không sửa thư viện dùng chung (`ArtGen/Spine/quai/*.py`, `atomik.py`, `beast.py`, các module hoat / soi / xuat / tienhoa…), script của
tướng khác, `Assets`, memory, CLAUDE.md, tài liệu chung, file này. Không đụng Unity (không Play, không MCP), không gen ảnh. Cần đổi thư
viện chung thì dừng và báo.

## Nước mắt (2026-12-05)
ĐÃ BỎ. Người dùng từng xin thêm nước mắt khi thua; bản lớp mã Unity (AolaTears, ngấn lệ + giọt lăn theo điểm mắt đánh dấu tay) bị chê
lỗi nhiều (ngấn lệ to hơn mắt, phủ kín mặt như ở Quái Bùn). Người dùng định chuyển vào rig, rồi chốt "bỏ nước mắt đi không cần". Code và
dữ liệu đã gỡ khỏi game. Clip lose không có nước mắt, không lớp mã, không trong rig. Công cụ đánh dấu mắt còn ở `nuoc_mat/`.

## Báo cáo cuối (ngắn, tiếng Việt)
Mỗi dạng: ý tưởng win / lose một dòng; độ dài; sự kiện; file đã ghép trong `ra\`; GIF và tờ khung; kết quả tự soi; script đã sửa;
vấn đề còn lại.

## Kinh nghiệm gom dần (Claude chính ghi)
- Tí Tách: lộn / xoay cả vòng thì mở vòng góc liền 0→360 (runtime trộn bằng LerpAngle); lò xo mềm của idle trễ quá nửa vòng làm góc đổi
  dấu, nhảy 60° mỗi khung → dùng lò xo cứng hơn trong clip win, hoà phần lò xo hai đầu clip về idle để nối vòng khít.
- Script dựng lại có thể khai thêm "win" vào `game.hitClips` (vì sự kiện `gam`); file ghép giữ `game` của Assets nên không sao.
- `ra\<dạng>.atomik` + GIF + tờ khung là BẢN NỘP: ghi một lần ở bản cuối. Lỡ sửa sau đó thì ghi đè cả ba cùng lúc và nói rõ trong báo cáo
  (Claude chính có thể đã chép bản trước vào game). Có tin "đã duyệt / dừng" thì không ghi gì nữa.
- Rig mặt đổi hình (mắt > <, ^ ^, mồm há) đọc rõ cảm xúc ở cỡ nhỏ hơn mọi động tác thân: rig có slot mắt / mồm đổi được thì dùng.
- Tiểu Quỷ Lava: dạng 1 của nhiều tướng là RIG GỘP TIẾN HÓA (thêm xương `n_*` của dạng 2 + clip `evolve`), dựng lẻ dạng 1 sẽ lệch
  xương / slot. Gộp bản dựng dạng 1 với bản dựng dạng 2 bằng `ArtGen\Spine\mo_xe/atomik_dang.py` `gop_tien_hoa` (hoặc lệnh `all`
  của script nếu có) thành file tạm, rồi mới `ghep_clip` từ file tạm. Clip cũ trong game có thể khác bản dựng lại (script trôi): không
  đụng; chỉ cần idle khung 0 của FILE GAME trùng khung đầu / cuối win.
- Scratchpad dùng chung giữa các agent: để file nháp trong thư mục con riêng `scratchpad\<mã tướng>\`, đừng ghi thẳng vào gốc.
- Gạc Đá: con dùng bộ xương gốc (Sword x Staff) lấy mẫu từ file ở `D:\Ripper\SwordxStaff\scan\monster_<id>\`; phải thêm clip vào file
  lấy mẫu ở đó thì sao lưu bản cũ vào scratchpad trước và ghi rõ trong báo cáo. Script có dùng `hash()` chuỗi thì chạy với
  `PYTHONHASHSEED=0` cho kết quả ổn định. Chép `ra\` vào game là việc của Claude chính (agent không đụng Assets).
- Chuyển vào clip: lúc kết trận code trộn 0,4 s từ dáng đang đứng sang "win" / "lose" (AolaSticker.BlendInto), nên "lose" bắt đầu
  thẳng ở dáng xìu là đúng, không cần đoạn lún từ idle. Hộp kết quả hiện tướng ngay ở clip đó.
- Người dùng bắt lỗi (2026-12-04, đợt 1):
  - Tiểu Quỷ Lava dạng 2: lưỡi giáo dựng đứng còn cán chéo xuống, hai mảnh lệch trục ở nắm tay → trông như giáo GÃY. Vật cứng gồm
    nhiều mảnh (giáo = lưỡi + cán, búa = đầu + cán, cung + dây…) phải giữ đúng góc và chỗ nối giữa các mảnh như idle ở MỌI khung (đo
    góc lệch ≤ 2°, chỗ nối khít).
  - Sa Long dạng 1 lúc gầm: cổ vươn quá dài thành cuống mảnh, hàm dưới tách khỏi đầu (hở), chỗ nối đầu – cổ – sừng lộ mép cắt. Vươn /
    ngửa vừa phải (không kéo giãn mảnh quá ~10 % so với idle), hàm há vẫn dính bản lề, soi cận mọi khung cực trị tìm mép cắt lộ.
  - Nguyên nhân giáo gãy (Tiểu Quỷ Lava): lưỡi + cán cùng một xương nhưng clip XOAY GIÁO TRONG GĂNG (góc giáo so cẳng tay lệch idle tới
    ±178°), nhìn như lưỡi dựng trên nắm tay còn cán chéo xuống. Vũ khí cầm tay: giữ góc vũ khí so với cẳng tay đúng như idle (nắm chặt),
    cẳng tay quay theo vũ khí; đo "vũ khí xoay trong tay" ≤ ~2° mọi khung.
- Người dùng bắt lỗi (2026-12-05, sau khi xem đủ 50 tướng):
  - Giác Mộc lose: đầu xoay 91–111° (mõm chĩa đất, mặt úp) → "xoay đầu nhìn dị tật". Cúi đầu ≤ ~35° so với idle; vẻ buồn lấy từ
    thân sụp, cổ hạ, lá / tai rũ, nhịp thở dài. Đầu là một mảnh liền thì không xoay quá mức mặt còn đọc được.
  - Long Vuốt win / lose: hạ hông sâu trong khi IK hai đoạn không giới hạn → gối gập thêm 30–65°, khúc ống nằm ngang, cổ chân bẻ
    ngược, "chân gãy không liên kết với bàn chân". Giới hạn gối so với idle (gập thêm ≤ ~10°), hông thấp quá giới hạn thì nâng /
    nén cả thân, không gập gối; bàn chân đứng đất giữ đúng chỗ (nguoi_cay_rig.py `chan_vung`).
- Sói Giáp: hàm `an_slot` trong `tinh_sat_tt_kiem.py` bỏ MỌI slot ẩn sẵn (fade 1) khỏi hình, nên GIF / tờ khung mất mặt há, mắt nhắm
  (slot đổi hình bật lên trong clip). Mượn bộ kiểm đó thì chỉ bỏ slot `n_*` (xem `soi_giap_tt_kiem.py`). Chỉ ảnh hưởng ảnh xem, không
  ảnh hưởng file game.
- Người dùng (2026-12-04, Tiểu Quỷ Lava): "giáo phải nằm ở tay của tướng, chỗ bàn tay và layer phải nằm trên ở cả 3 dạng" → đã sửa mọi
  clip: cán qua đúng tâm găng (đo khoảng cách tâm nắm → trục cán), slot giáo sau mọi slot tay. Vũ khí cầm tay của tướng khác: soát cán
  qua tâm nắm, không sượt mép găng; đổi thứ tự lớp chỉ khi người dùng yêu cầu (đổi slot thì chep_vao_game.py từ chối, Claude chính chép).
