# 40. Đảo Đấu Trường (PvP xếp hạng với bot)

Người dùng 2026-11-30: "làm thêm 1 đảo nữa là đảo pvp đi, icon đó sẽ thay chỗ cho sổ thẻ (để sổ thẻ chỗ khác)", sau khi chọn hướng
"chế độ đấu trường cho người chơi cày nhận thưởng khi không đủ sức đánh ải tiếp theo, có bot mô phỏng như người thật, có rank".

Lý do chọn (trả lời người dùng cùng ngày): 350 ải (5 đảo × 70, chơi song song, cấp địch 1 → ~195) đủ cho người không trả tiền 2–3 tháng,
nhưng người trả tiền hết việc sau 2–4 tuần (giả lập `33`: chi 80 USD xong ngày ~25, chi 600 USD ngày 12). Thêm ải không đổi ngày phá đảo
vì thứ chặn là EXP. Đấu trường không có điểm kết, là chỗ duy nhất so sức mạnh với "người khác", nên là chỗ tiêu không đáy.

## 1. Chốt

| Mục | Chốt |
|---|---|
| Vào đảo | ô thứ 4 hàng nút đáy (trước là Sổ thẻ), icon `arena` (khiên + kiếm chéo), chữ "Đấu trường"; ở đảo này ô đó thành "Đảo chính" |
| Sổ thẻ | dời sang cột công trình bên phải (ô vuông `san_so_the`, cuối cột), vẫn hiện từ sau trận 2 như cũ, hướng dẫn C18 khoanh ô mới |
| Mở | cấp 15 (`arena.openLevel`). Trước đó nút vẫn hiện (khi xong chuỗi hướng dẫn), chạm báo điều kiện |
| Đi lại | tàu như đảo Casino: sảnh → đảo chéo lên phải, Nhà → đảo sang phải, Casino → đảo sang phải (về ngược lại) |
| Trên đảo | Đấu trường (giữa), Bảng vàng (bảng xếp hạng), Bục vinh quang (bậc và quà mùa), Quầy đổi xu, Sân tập (màn riêng, đấu tập không tính cúp), bến tàu |
| Trận | bấm Tìm trận → chờ ghép → VS → trận thẻ bài thường; đội địch là "người chơi" bot cùng mức cúp, đội theo cấp ứng với cúp (mục 3) |
| Mùa | 1 tuần, thứ Hai 0 giờ (giờ máy, như cửa hàng `Shop.Week`). Hết mùa: chốt hạng, quà mùa chờ nhận lần ghé đảo sau; cúp dưới 2.000 giữ nguyên, phần trên 2.000 giữ một nửa |
| Vé | 5 vé miễn phí mỗi ngày + tối đa 3 vé xem quảng cáo (`arena_ticket`). Không bán vé bằng bi |
| Xếp hạng | theo **cúp** như PvP thật (người dùng 2026-11-30): không chọn dễ / khó, cúp càng cao đối thủ càng cao cấp, đội càng mạnh |
| Thưởng | **không bi, không EXP** (giữ tường cấp của `34`). Xu Đấu Trường mỗi trận + mốc thắng trong ngày + quà mùa theo bậc + quà top 3; xu đổi ở Quầy: mảnh tướng nổi bật, đá tiến hóa, đá tiềm năng, đá tinh, có trần mỗi tuần |

## 2. Bot

Không có máy chủ: bảng xếp hạng và đối thủ sinh hết trên máy, cố định theo (mùa, số thứ tự bot) nên mở lại vẫn y nguyên.

- **Bảng mùa** 50 người: người chơi + 49 bot. Bot có tên (2026-11-30: 274 tên nhiều nước, nhiều kiểu đặt: tên thật, tên + số, biệt danh, tài khoản viết thường, thẻ hội `[VN]`, tên trang trí, gõ bừa, tên mặc định `Player48213`; Nhật / Hàn / Trung / Nga viết chữ gốc; Việt chừng một phần năm; phông dự phòng `App/NameFonts.cs` lấy phông CJK của máy, tên máy không vẽ được thì bỏ), tướng đại diện, thứ tự tướng cố định cả mùa.
- **Cúp bot** = cúp đầu mùa + cúp mỗi ngày × số ngày đã qua + phần trong ngày theo giờ "thức" riêng của bot (7–12 giờ dậy, 20–24 giờ
  nghỉ). Cúp đầu mùa xoay quanh cúp đầu mùa của người chơi (± 150 + 15% cúp, cộng nhiễu) nên bảng luôn có người trên kẻ dưới. Cúp mỗi
  ngày theo "tay nghề" bot, từ −40 (đang tụt) tới +50, mỗi ngày nhân nhiễu 0,7–1,3: người đứng yên ở mức của mình nằm giữa bảng.
- Không ghi chữ "người chơi online" ở đâu: chỉ tên, avatar, đội, cúp, cấp. Khi có máy chủ: thay dần bằng đội chụp lại của người thật, bot lấp chỗ trống.

## 3. Tìm trận, cúp và bậc

Người dùng 2026-11-30: bấm vào đấu trường phải có tìm trận giả rồi ghép trận như PvP thật; **không chia dễ / khó, đánh theo cúp, cúp càng
cao thì đối thủ càng cao cấp, quái càng mạnh**. (Bản đầu cùng ngày cho chọn 3 đối thủ dễ / vừa / khó theo lực chiến đội mình, đã bỏ.)

- **Tìm trận**: chờ 2,5–5,5 giây + 0,6 giây mỗi bậc (chỉ là màn chờ). Đối thủ là một trong 6 bot có cúp gần mình nhất, cúp kẹp trong ± 80
  cúp của mình. Tất định theo (mùa, số trận): huỷ tìm rồi tìm lại vẫn gặp cùng người. Ghép được thì trừ vé ngay, không lùi được.
- **Đội đối thủ** = một người chơi bình thường ở cấp L(cúp của đối thủ): tướng cấp L, sao / thẻ như địch ở ải cùng cấp
  (`Teams.EnemyStar` / `EnemyCard`), số tướng theo ô đội của cấp L (1 tướng tới cấp 59, 2 tướng từ 60, 3 tướng từ 200). Trên 2.900 cúp
  đối thủ đã cấp 200 thì thêm 1 sao mỗi 150 cúp (người nuôi kỹ, tối đa 20 sao): cấp người chơi tối đa 200 nên không cho đối thủ "cấp 215".
- **Sàn lực chiến** (người dùng chọn 2026-12-01 sau giả lập 500 người, `ArtGen/KinhTe/gia_lap/ket_qua/vong4_500_nguoi_dau_truong_tui_bi.md`):
  ghép chỉ theo cúp thì người mạnh mà ít đánh (cúp thấp) thắng 85–95%. Từ trận thứ hai, đội bot không yếu hơn `powerFloor` = 1,0 × lực
  chiến đội mình: thiếu thì bot lên cấp (vẫn là người chơi bình thường ở cấp đó), tới cấp 200 vẫn thiếu thì thêm sao, rồi thêm cấp thẻ.
  Cúp của đối thủ giữ nguyên nên cúp được / mất không đổi. Trận khởi động đầu tiên giữ luật cũ (`Arena.Floor`).
  Đo (500 người, 90 ngày): thắng rất dốc theo lực chiến (bot 80–100% lực chiến mình thì vẫn thắng 87–99%, 100–125% thì 25–69%), nên sàn
  0,8 gần như không tác dụng. Tỉ lệ thắng theo sàn không / 0,8 / 0,9 / 1,0: người chơi ít chi 600 USD 94 / 92 / 83 / 67%, chi 80 USD
  90 / 89 / 86 / 71%, người chăm chi 600 USD 84 / 82 / 82 / 78%, người chăm không chi 57 / 57 / 57 / 56%. Người dùng chốt 1,0.

| Cúp | 0 | 200 | 500 | 900 | 1.400 | 2.000 | 2.700 | 3.000 |
|---|---|---|---|---|---|---|---|---|
| Cấp đối thủ | 12 | 25 | 45 | 72 | 105 | 145 | 192 | 200 |

- **Cúp mỗi trận**: thắng +30, thua −25 khi đối thủ bằng cúp mình; mỗi 8 cúp đối thủ hơn mình thì thắng +1, thua −1 (kém thì ngược lại),
  kẹp trong 50–150%. Chuỗi thắng: từ trận thắng thứ 3 liền, +3 cúp mỗi trận, tối đa +9.
- **Trận như PvP thật** (người dùng 2026-11-30: "giới hạn mỗi lượt 30 giây, random ai đi trước"):
  - Mỗi lượt của bạn có **30 giây**, chỉ đếm lúc bấm được, không đếm lúc chiêu đang chiếu hay thẻ đang bay. Còn 10 giây thì vòng đồng hồ đỏ, phập phồng, tích tắc. Hết giờ thì máy chọn nốt lượt đó.
  - **Tung đồng xu** chọn bên đi trước (`randomFirst`).
  - Đi trước lợi rất lớn: máy đánh, cùng cấp, đi trước thắng 51–77%, đi sau chỉ 19–40% (`build.py run first 30`). Vì vậy **lượt đầu của bên đi trước chỉ chọn 1 thẻ** (`openPicks`), như game thẻ bài thật bớt bài cho người đi trước:

    | Lượt đầu bên đi trước | Chênh thắng đi trước − đi sau |
    |---|---|
    | 5 thẻ | ~35 điểm |
    | 3 thẻ | 10–28 điểm |
    | 2 thẻ | ~12 điểm |
    | 1 thẻ | ~6 điểm (−1…9) |

  - Đối thủ (bot) "suy nghĩ" như người, đồng hồ của nó cũng chạy: đầu lượt 1,2–3,2 giây, thỉnh thoảng (12%) nghĩ lâu 5–11 giây; mỗi lần chọn 0,5–1,6 giây. Không bao giờ để hết giờ.
  - Vào trận đối thủ có thể chào: "Chào nhé!", "Chúc may mắn!", "GLHF"…
  - Màn VS ghi "Đấu trường · bậc · cúp" và đúng lực chiến đội đối thủ.
  - Sân tập không có đồng hồ, không tung đồng xu (bạn luôn đi trước như trận thường).
  - Đo lại thang cúp với đồng xu + bù 1 thẻ: người chơi đứng ở đối thủ hơn mình 0–4 cấp, bậc theo cấp gần như cũ, nên giữ nguyên thang.
- **Không bảo hộ bậc** (`tierFloor` tắt): bản có bảo hộ làm người chơi lỡ vượt mốc bậc kẹt ở mốc, toàn gặp đội quá sức, thắng chỉ 20–33%.
- **Xu**: thắng 10 + 3 × bậc (Đồng 10 … Huyền Thoại 28), thua 3.

Đo bằng máy tự đánh hai bên (`ArtGen/Arena/tool`, `py -3 -I build.py run cal 16` / `run top 16`), người chơi bình thường từng cấp (sao,
thẻ như địch cùng cấp) gặp đối thủ lệch cấp: chênh 8 cấp là từ ~95% xuống ~25%, rất dốc. Người thật giỏi hơn máy ~10%, điểm đứng là chỗ
thắng thật 45% (= 25 / 55):

| Cấp người chơi | 15 | 30 | 45 | 60 | 80 | 100 | 130 | 160 | 200 (3 tướng) |
|---|---|---|---|---|---|---|---|---|---|
| Đứng ở (cúp) | ~105 | ~360 | ~615 | ~805 | ~1.090 | ~1.395 | ~1.860 | ~2.265 | ~3.000 |
| Bậc | Đồng | Bạc | Vàng | Vàng | Bạch Kim | Bạch Kim | Kim Cương | Cao Thủ | Huyền Thoại |

Huy hiệu, tiềm năng, Sổ Phép (đội địch không có) và tướng hiếm hơn đẩy người chơi lên cao hơn bảng này: người nuôi kỹ leo bậc.

| Bậc | Cúp | Quà mùa (theo cúp cuối mùa) |
|---|---|---|
| Đồng | 0 | 30 xu |
| Bạc | 200 | 60 xu, 2 đá tiềm năng |
| Vàng | 500 | 100 xu, 4 đá tiềm năng |
| Bạch Kim | 900 | 150 xu, 6 đá tiềm năng, 1 đá tiến hóa |
| Kim Cương | 1400 | 220 xu, 8 đá tiềm năng, 1 đá tiến hóa, 1 đá tinh |
| Cao Thủ | 2000 | 300 xu, 10 đá tiềm năng, 2 đá tiến hóa, 1 đá tinh |
| Huyền Thoại | 2700 | 400 xu, 12 đá tiềm năng, 3 đá tiến hóa, 2 đá tinh |

Top 1 / 2–3 / 4–10 bảng mùa: thêm 150 / 80 / 40 xu. **Sang mùa**: dưới 2.000 cúp giữ nguyên; phần trên 2.000 chỉ giữ một nửa
(`resetFrom`, `carry`), nên chỉ người top phải leo lại mỗi tuần.

Giả lập 3 tuần từ 0 cúp, đánh hết vé mỗi ngày, thắng / thua bằng trận máy thật + 10% (`build.py run week 3`; bảng dưới đo trước khi
có đồng xu, đo lại sau khi có đồng xu + bù 1 thẻ thì kết quả gần như nhau: đứng ở mức của mình thắng 42–48%, giữa bảng, xu ~350–480 /
tuần không quảng cáo, ~700–870 có quảng cáo):

| Người chơi | Tuần 1 | Tuần 2 | Tuần 3 |
|---|---|---|---|
| Cấp 15, không quảng cáo | 91 cúp (Đồng), hạng 25, thắng 48%, 374 + 30 xu | 77 (Đồng), hạng 25, 42%, 375 + 30 | 103 (Đồng), hạng 28, 45%, 347 + 30 |
| Cấp 30, không quảng cáo | 356 (Bạc), hạng 2, 71%, 584 + 140 | 402 (Bạc), hạng 23, 45%, 375 + 60 | 341 (Bạc), hạng 34, 40%, 342 + 60 |
| Cấp 60, không quảng cáo | 769 (Vàng), hạng 1, 88%, 782 + 250 | 761 (Vàng), hạng 25, 42%, 410 + 100 | 774 (Vàng), hạng 29, 45%, 463 + 100 |
| Cấp 60, xem quảng cáo | 790 (Vàng), hạng 1, 78%, 1.040 + 250 | 810 (Vàng), hạng 24, 46%, 746 + 100 | 782 (Vàng), hạng 31, 42%, 701 + 100 |
| Cấp 100, xem quảng cáo | 1.444 (Kim Cương), hạng 1, 94% | 1.410 (Kim Cương), hạng 30, 44%, 821 + 220 | 1.392 (Bạch Kim), hạng 31, 44%, 818 + 150 |
| Cấp 150, xem quảng cáo | 1.672 (Kim Cương), hạng 1, 100% | 2.327 (Cao Thủ), hạng 1, 73% | 2.308 (Cao Thủ), hạng 22, 48%, 1.012 + 300 |
| Cấp 200, xem quảng cáo | 1.672 (Kim Cương), hạng 1, 100% | 3.178 (Huyền Thoại), hạng 1, 94% | 3.483 (Huyền Thoại), hạng 1, 76%, 1.624 + 550 |

Tuần đầu (leo từ 0) thắng nhiều, lên top bảng. Sau đó đứng ở mức của mình: thắng 42–48%, hạng giữa bảng, xu mỗi tuần ~350–460 không
quảng cáo, ~700–820 có quảng cáo, cộng quà mùa 100–300. Muốn lên bậc thì phải mạnh lên (nâng cấp, sao, huy hiệu, tiềm năng): đấu trường
là chỗ so sức mạnh, không phải chỗ cày vượt tường cấp.

Mốc thắng trong ngày (thanh trên đầu sân, icon): 1 thắng 10 xu; 3 thắng 20 xu + 1 đá tiềm năng; 5 thắng 30 xu + 3 mảnh tướng nổi bật.

## 4. Quầy đổi xu (làm mới thứ Hai)

| Món | Giá | Trần / tuần |
|---|---|---|
| 5 mảnh tướng nổi bật (3 tướng mỗi tuần, ưu tiên Sử Thi, Huyền Thoại) | 60 | 4 mỗi tướng |
| 1 đá tiến hóa | 150 | 2 |
| 3 đá tiềm năng | 40 | 5 |
| 1 đá tinh | 200 | 1 |

Một tuần chơi đủ (~800–1.000 xu kể cả quà mùa) mua được khoảng 2 đá tiến hóa + 1 đá tinh + 15 đá tiềm năng + 20 mảnh: ngang Hầm đấu, không có bi.
**Chưa đo bằng giả lập 300 người**: số trên là đề xuất, đo xong thì chỉnh ở khối `arena` của `balance.json`.

## 5. Màn

- **Đảo** (scene `Arena`, `ArenaScene`, menu dựng `PokiClash/Prefab/Đảo Đấu Trường/Đảo: dựng màn`): ảnh đảo một lớp
  `03 Art/Arena/arena_dao.png` (gen Magnific GPT 2.6, `ArtGen/Arena/gen/dao_v1.png`, cắt bằng `ArtGen/Arena/xu_ly.py`), điểm chạm theo
  `arena_art.json`, kéo + phóng nhẹ như đảo Casino, tàu đậu ở bến nam. Bảng tên trên đỉnh mỗi công trình; Bảng vàng / Bục / Quầy mở hộp.
- **Đảo: nước, phần động, ngày / đêm** (người dùng 2026-11-30: "chưa có shader nước và nhìn hơi tĩnh, nhớ làm cả ngày/đêm như các đảo
  khác"). Ảnh `ArtGen/Arena/dao_dong/lam_dong.py` (đọc `arena_dao.png`, không sửa nó; `--xem` ảnh soát + đêm phỏng chừng, `--gif` mô phỏng),
  gắn bằng menu `PokiClash/Prefab/Đảo Đấu Trường/Đảo: nước, phần động, đèn đêm` (`Editor/ArenaIsleMenu.cs`, "Đảo: dựng màn" gọi lại):
  - Sóng gần bờ như sảnh / Casino: lớp `bien_bo` (UIHomeSea, mặt nạ `Baked/Shore/arena_bo.png`, ô lát biển chung), đêm tối xa bờ.
  - Ảnh đảo lắc bằng shader `PokiClash/UIIslandSway` (dời uv theo mặt nạ `Baked/Arena/arena_lac.png`, không cắt ảnh, không rách): 5 cờ
    trên vành đấu trường bay (sóng chạy từ cột ra đuôi), 6 cây dừa lắc + lá rung, 4 băng rôn tường, 2 đuôi nơ bục, 28 lá dải cờ, biển
    quầy đổi xu, 3 người rơm sân tập lắc lò xo. Độ dời lớn nhất 0,93 px / px (< 1: không gập ảnh).
  - 4 ngọn đuốc cắt rời, vẽ trên lớp nhuộm đêm (`UIIslandFlame`: lập loè nhảy khung 10 hình/giây, đêm sáng thêm), nền dưới đã vá; về đêm
    có vùng sáng hai bậc (UITorch kiểu đèn như đuốc sảnh).
  - Đêm: lòng 21 cửa vòm vòng ngoài + lòng cổng đấu trường sáng ấm (`arena_e_cua.png`, UIIslandEmit như đèn đêm Casino); nhuộm theo giờ,
    nắng, biển, mây theo DayNight như cũ.
  - IslandAnim khoá `arena` (`03 Art/Arena/dao/arena_dong.json`): sóng trôi, lấp lánh trên biển / cúp / đống xu / bảng vàng, gió cuộn
    qua cỏ, 3 hải âu lượn, thuyền đánh cá dập dềnh ngoài khơi trái (tránh đường tàu về nam).
  - Mùa Noel (20/11–6/1, người dùng 2026-11-30 "làm luôn tuyết Noel cho đảo đấu trường"): tuyết rơi dời theo bản đồ + tuyết phủ (vách đá,
    vành và khán đài đấu trường, dừa, mái quầy, thùng, rào, bến) như đảo Casino: MapSeason + SeasonSkin đổi `arena_dao` sang
    `Resources/Seasons/noel/map/arena_dao.png` (`ArtGen/Arena/dao_dong/tuyet_noel.py`); cờ, lửa, cúp không phủ tuyết.
- **Sân đấu** (scene `ArenaFight`, `ArenaFightScene`): nền `arena_san.jpg` (đấu trường lộ thiên, bảng điểm trống giữa, cổng song sắt,
  sàn cát, hàng khán giả đáy).
  - Sảnh: trên bảng điểm có huy hiệu bậc, cúp, thanh tới bậc sau. Đội mình (rig thật) chạy vào từ mép trái, đứng idle giữa sàn; chạm sàn để đổi đội. Có vé + nút quảng cáo thêm vé, đồng hồ mùa, thanh mốc thắng ngày (icon quà). Dải đáy: đội mình, Đổi đội, **Tìm trận**.
  - Tìm trận: bảng tối phủ lên cổng gồm vòng nét đứt quay quanh huy hiệu bậc đang phập phồng, "Đang tìm đối thủ…", đồng hồ đếm lên, dòng phụ "Cùng bậc … · quanh n cúp". Qua 60% thời gian chờ, dòng phụ đổi thành "Mở rộng phạm vi tìm…". Nút đáy thành Huỷ, phím Back cũng huỷ.
  - Ghép được: "Đã tìm thấy đối thủ!" + tên. Đội mình dạt sang trái, đội đối thủ chạy từ cổng ra bên phải. Hai bảng tên hiện ra: xanh bên mình, đỏ bên đối thủ, mỗi bảng có huy hiệu, tên, "bậc · cúp · cấp", lực chiến (đỏ / xanh so với đội mình). Dấu VS (ảnh `BattleIntro/vs_no`) đập xuống giữa, sân rung. Dòng "Thắng +x cúp · Thua −y cúp". Hai dấu Sẵn sàng hiện lần lượt, mỗi đội nảy một cái. Nút đáy đếm "Vào trận sau 3, 2, 1" rồi vào trận, lúc này phím Back không lùi được.
  - Trong trận: tung đồng xu trước hiệp 1 (đồng xu hai mặt Bạn / Đối thủ lật rồi rơi, "Bạn đi trước!" / "Đối thủ đi trước!" + dòng bù
    lượt đầu), vòng đồng hồ lượt giữa mép dưới sân (xanh lượt bạn, đỏ lượt đối thủ). Prefab `Dialogs/TranDauTruong` (`ArenaBattleHud`).
  - Kết trận: hộp kết quả (cúp ±, xu, chuỗi, mốc ngày), "Về Đấu trường".
- **Sân đấu bản 2: khán giả, cổng, người dẫn trận** (người dùng 2026-11-30: "gen lại phần đấu trường và khán giả, thêm khán giả phần
  sau, bạn cắt ảnh kiểu bị lỗi"; "làm người dẫn trận"). Bản 1 cắt khán giả từ ảnh phẳng, bị chê lỗi, đã bỏ. Ảnh gen Magnific (project
  PokiWar, 4 × 95 credit), xử lý bằng `ArtGen/Arena/tach_lop.py`:
  - **Nền** `san_trong_v2.png` (cùng bố cục cũ): khán đài TRỐNG trái, phải và dãy vòm phía sau; ban công bình luận bên trái cổng; bỏ dây
    cờ vắt ngang ghế và bóng khán giả ở đáy. Nền trong game `arena_san_dong.jpg` (lòng vòm cổng vá trống song).
  - **Khán giả** là ảnh riêng (`khan_gia_v1.png`: 8 dải người ngồi, đáy thẳng), xếp lên từng hàng ghế:
    - Đo mép trước của 6 hàng bên trái (trên ban công), 10 hàng bên phải, và đường cong dãy vòm phía sau (hàng khán giả đứng chạy vòng sau bảng điểm).
    - Mỗi hàng nối các dải (lật xen kẽ), đáy uốn theo mép ghế, cắt thành đoạn 2–4 người ở khe giữa các đầu; 50 đoạn gom vào atlas `lop/arena_kg_atlas.png` 2048 × 512, mỗi đoạn là một RawImage.
    - Đầu hàng sát cột kéo vào trong cột rồi xoá phần nằm trong công trình (viền cột dò theo nét mực dọc; vành chân cột đo tay), nên người ngồi khuất sau cột, không còn vết cắt thẳng.
    - Lớp trước `lop/arena_truoc.png` (cờ treo, nguyệt quế, quả cầu cột, khung bảng) đè lên khán giả xa.
  - **Hàng đầu** `hang_dau_v1.png` (bóng tím than nhìn từ sau) ở đáy, cắt 5 mảng.
  - Mọi mảng khán giả gắn `ArenaCrowd`: nhún bằng giãn từ mép dưới (scale Y, không dời nên không hở chân ghế), lệch nhịp. Reo khi đội mình vào sân, đối thủ ra cổng, dấu VS. Tiếng dùng chung với Hầm đấu (`pitCrowd`, `pitCheer1/2`).
    Bản 3 (người dùng 2026-11-30: "cho mấy nhân vật này anim nhẹ nhàng", làm bởi phiên khác, chỉ sửa code chạy):
    - nhún lúc thường mạnh gấp 1,8 lần;
    - mỗi đoạn lắc lư nghiêng quanh mép dưới ±1,1° (hàng đầu ±0,6°);
    - cứ khoảng 1,1 giây một đoạn khán đài bật nhảy một cú (thứ tự tất định);
    - reo thì mạnh thêm 1,6 lần.
  - **Cổng**: khung Mask theo lòng vòm + song sắt (tách từ nền mới như bản 1), mở khi đối thủ chạy ra, sập lại nảy nhẹ.
  - **Người dẫn trận** `ArenaAnnouncer` (`dan_tran_v1.png`): gà trống MC áo đuôi tôm đỏ cầm loa đồng, kiểu hoạt hình ống cao su như Lão Mực (mẫu nét `ArtGen/Casino/dealer`).
    - 4 tư thế cùng khung: đứng, hô loa, chỉ, reo. Đứng ở mép ban công trái, cao 300.
    - Động theo thủ tục: đứng đung đưa ±2,4° quanh chân, thở 1,8%, thỉnh thoảng ưỡn ngực; nói thì nảy theo nhịp chữ và lắc nhẹ; reo thì nhảy.
    - Không nói thì cứ 6–11 giây tự làm một trò: chỉ tay ra sân (1,7 giây), nhún reo một cái (0,9 giây), hoặc ngó quanh (lật hình khoảng 0,9 giây). Có lời nói thì bỏ trò ngay (bản 2, cùng đợt).
    - Lời hiện trong bong bóng bên phải đầu, giữa đáy bảng điểm và đỉnh cổng (không đè bảng tìm trận), chữ chạy dần, lách cách nhỏ.
    - Nói khi: vào sân (chào; vừa thắng / thua thì câu khác), tìm trận, huỷ, đối thủ ra cổng, "Trận đấu bắt đầu!" + đếm 3-2-1. Rảnh 14–20 giây thì nói một mẹo; chạm vào cũng nói mẹo.
- **Sân tập** (scene `ArenaTraining`, `ArenaTrainingScene`, màn riêng; người dùng 2026-11-30: sân tập phải khác đấu trường để khỏi nhầm):
  - Nền `arena_tap.jpg` (gen Magnific `ArtGen/Arena/gen/san_tap_v1.png`): bãi tập trên đồi cỏ buổi sáng, bảng gỗ có mái, cổng gỗ hai cánh, bù nhìn rơm, giá kiếm gỗ, bia bắn, rơm, vòng dây trên bãi đất, rào gỗ. Không khán giả, không đá.
  - Không tìm trận, không vé, không cúp, không bảng tên người chơi. Đội mình bên trái, đội tập bên phải chạy ra từ cổng gỗ. Bảng gỗ ghi icon hệ, "Đội tập <hệ>", độ mạnh · lực chiến.
  - Năm chip hệ (đội tập toàn tướng hệ đó, cố định trong ngày) và ba chip Yếu / Ngang / Mạnh (lực chiến đội mình × 0,85 / 1 / 1,15). Vuốt trên bãi cũng đổi hệ, chạm bãi để xem đội tập.
  - Đội tập **chỉ có tướng người chơi đã biết** (người dùng 2026-11-30): đã mở khoá, hoặc là địch ở ải đã qua / ải đang mở của từng đảo (`Arena.Known`). Hệ chưa biết tướng nào thì chip mờ, icon ổ khoá, chạm báo cách mở.
  - Dải đáy: Đổi đội, **Đấu tập** (vào trận ngay). Kết trận: "Đấu lại", "Về Sân tập".

## 6. Code

| Phần | File |
|---|---|
| Lõi | `Core/Arena/Arena.cs` (mùa, vé, cúp, bậc, tìm trận `Match` / `FoeAt`, sân tập `Practice`, kết trận, quầy), `Core/Arena/ArenaBots.cs` (tên, cúp bot, bảng), `Core/Arena/ArenaConfig.cs` (khối `arena`, `LevelAt`) |
| Bản lưu | `SaveData.arena` (`ArenaState`, null = chưa ra đảo), khoá "arena" |
| Trận | `BattleArgs.arena` (`ArenaRef`; `slot` = độ "epic": xếp hạng theo bậc, sân tập theo độ mạnh), `BattleController` (đội địch, đồng xu, đồng hồ lượt, đối thủ suy nghĩ, kết trận `ArenaResult`), `Battle.first` / `Battle.openPicks` (bên đi trước, bù lượt đầu; mặc định 0 = như cũ), `App/Scenes/Arena/ArenaBattleHud.cs` |
| Màn | `App/Scenes/Arena/ArenaScene.cs`, `ArenaFightScene.cs`, `ArenaTrainingScene.cs`, `ArenaSquad.cs` (đội rig trên sân, dùng chung), `ArenaResult.cs`, `ArenaDialogs.cs` |
| Dựng | `Editor/ArenaSceneMenu.cs` (đảo), `Editor/ArenaFightMenu.cs` (sân đấu, sân tập, hộp, kệ sảnh) |
| Test | `Tests/ArenaTests.cs` (thêm `TimTran_SanLucChien` 2026-12-01) |

## 7. Tiến độ

- 2026-11-30 (bản 1): chốt luật (file này); gen 5 ảnh qua Magnific (project PokiWar, GPT 2.6 1k high, 95 credit / ảnh): đảo, sân trong,
  4 icon phẳng (`arena`, `arena_coin`, `arena_ticket`, `trophy`), ô Sổ thẻ (`san_so_the`), 7 huy hiệu bậc (`arena_hang_1..7`); lõi + test;
  màn đảo, sân đấu, hộp danh sách, kết trận; vá kệ sảnh (ô 4 = Đấu trường, Sổ thẻ sang cột phải), tàu, trận, hướng dẫn mở tính năng
  ("Đảo Đấu Trường đã mở!"), 68 khoá tiếng Anh.
- 2026-11-30 (bản 2, người dùng dặn): tìm trận giả + ghép trận như PvP thật; bỏ dễ / vừa / khó, xếp theo cúp (cúp cao → đối thủ cấp cao,
  đội mạnh); sân tập thành màn riêng nền bãi tập (gen thêm 1 ảnh, 95 credit). Đo lại bằng máy tự đánh (thang cấp theo cúp, giả lập 3 tuần),
  bỏ bảo hộ bậc, bot cúp quanh người chơi. 11 test đạt ngoài Unity và trong Unity; prefab `Screens/ArenaFight`, `Screens/ArenaTraining` +
  scene `ArenaTraining` (Build Settings) dựng trong Unity, đủ tham chiếu. 31 khoá tiếng Anh mới. Chưa chạy thử trong Play (người dùng tự test).
- 2026-11-30 (bản 3, người dùng dặn): trận xếp hạng như PvP thật: đồng hồ lượt 30 giây, tung đồng xu chọn bên đi trước, bù lượt đầu
  (đo lợi thế đi trước bằng máy tự đánh), đối thủ suy nghĩ có đồng hồ, lời chào, màn VS ghi cúp. 12 test.
- Dựng lại: menu "PokiClash/Prefab/Đảo Đấu Trường/Dựng tất cả" (hoặc từng mục "Sân đấu: dựng scene", "Sân tập: dựng scene").
- Dụng cụ: `ArtGen/Arena/tool/` (`build.py` biên dịch lõi + runner + test ngoài Unity: `run board | cal n | top n | first n [bù…] | week n`,
  `kiem_bien_dich.py game|editor`, `va.py` / `va_app.py` vá file dùng chung lên bản mới nhất trên đĩa, `du_lieu.py` ghi khối `arena` + bản
  dịch, `unity.py` gọi cầu nối Unity, `t_run.py` test EditMode); `ArtGen/Arena/xu_ly.py [dao|san|tap|icon]` cắt ảnh, `ArtGen/Arena/tach_lop.py [--xem]` tách lớp cổng + khán giả.
- 2026-11-30 (bản 4, người dùng dặn): cổng sắt mở / đóng và khán giả nhún ở sân đấu (bản 1 cắt từ nền, `PitCrowd`).
- 2026-11-30 (bản 5, người dùng dặn): gen lại sân đấu (khán đài trống + ban công) và khán giả thành ảnh riêng (thêm hàng phía sau),
  người dẫn trận gà trống MC; sân tập chỉ tướng đã biết. 4 ảnh Magnific (380 credit). 13 test.
- 2026-11-30 (bản 6, người dùng dặn): FTUE đấu trường do gà MC dẫn (mục 8), trận xếp hạng đầu là trận khởi động, đồng hồ lượt đứng khi
  lớp hướng dẫn chặn chạm, trang Cách chơi "Đấu trường". 14 test Đấu trường.
- 2026-12-01: giả lập kinh tế 500 người có đấu trường (`ArtGen/KinhTe/gia_lap`, vòng 4): người không chi thắng 55–60%, nhanh phá đảo 4–5
  ngày; người mạnh mà cúp thấp thắng 85–95% → người dùng chọn sàn lực chiến (mục 3, `Arena.Floor`, test `TimTran_SanLucChien`); đo
  0,8 / 0,9 / 1,0 rồi chốt 1,0.
- Còn: người dẫn trận mới là 4 tư thế đổi ảnh, có thể làm rig sau; công trình đảo tách lớp để nhún khi chạm; bảng vàng / quầy hiện là hộp danh sách, có thể dựng thành sân khấu riêng sau.

## 8. Hướng dẫn người mới (FTUE)

Người dùng 2026-11-30: "làm ftue thật kĩ cho phần đấu trường". Theo nếp FTUE Nhà (`25_FTUE.md`, 2026-11-29): rải theo lúc gặp, mỗi lần
một thứ; bước làm lần đầu thì ép chạm, lời giải thích là lời có khoanh (chạm đâu cũng qua).

- **Người dẫn: gà trống MC Gà Cồ** (người dẫn trận ở ban công sân đấu), như Lão Mực ở đảo Casino. Ở sân đấu chính ông nói (đổi tư thế,
  nhún theo lời, ghi chú hiện cạnh đầu, không tối màn khi không khoanh gì); màn khác (đảo, sân tập, trận, hộp kết quả) ông trồi lên góc
  dưới màn (4 tư thế `lop/arena_mc_0..3`, khung `ga_mc_goc` trong `Kit/HuongDan`).
- **Cờ riêng của đảo** (`ArenaState.guide`, mã `dt_…`), không theo cờ FTUE chung: bản lưu cũ cũng được dẫn. Vẫn theo công tắc "Gợi ý";
  tắt thì đảo lùi về hộp giới thiệu cũ.

| # | Khi | Chỗ khoanh | Lời (rút gọn) | Kiểu |
|---|---|---|---|---|
| — | sảnh, khoảnh khắc "Đảo Đấu Trường đã mở!" (cấp 15, có từ trước) | nút Đấu trường hàng đáy | "Chạm Đấu trường để ra đảo." (`h_arena2`) | Ép |
| dt_port | lần đầu ra đảo (thay hộp giới thiệu cũ) | — / Đấu trường / Sân tập | chào; Đấu trường: vé mỗi ngày, ghép theo cúp, thắng có cúp + xu; Sân tập: không mất vé, không mất cúp | Lời có khoanh |
| dt_enter | sau dt_port, và mỗi lần ghé tới khi vào sân | Đấu trường | "Vào Đấu trường đánh trận đầu tiên nào!" | Ép |
| dt_lobby | lần đầu vào sân đấu | — / bảng điểm / ô vé | bậc và cúp, thắng cộng thua trừ, Đồng → Huyền Thoại; mỗi trận 1 vé, mỗi ngày 5 vé | Lời có khoanh (gà trên ban công) |
| dt_search | sau dt_lobby, tới khi tìm trận lần đầu | nút Tìm trận | "Bấm Tìm trận: tôi sẽ ghép bạn với người cùng mức cúp!" | Ép |
| dt_vs | ghép trận đầu (đếm 3-2-1 chờ nghe xong) | dòng cúp được / mất + hai bảng tên | đối thủ cúp cao thắng được nhiều, thua mất ít; lực chiến đỏ / xanh | Lời có khoanh |
| dt_coin | trận xếp hạng đầu, sau đồng xu (chia bài chờ nghe xong) | — | đi trước: lượt đầu chỉ chọn 1 thẻ cho công bằng; đối thủ đi trước: đồng hồ đỏ là họ đang nghĩ | Lời gà góc màn |
| dt_timer | lượt đầu của bạn trong trận xếp hạng đầu | vòng đồng hồ lượt | 30 giây, chỉ đếm lúc chọn được, còn 10 giây thì đỏ, hết giờ máy chọn nốt | Lời có khoanh |
| dt_result | kết trận xếp hạng đầu | ô cúp trong hộp kết quả | thắng: +cúp, xu, đổi ở Quầy; thua: mất cúp, vẫn có xu, trận sau theo cúp mới | Lời có khoanh |
| dt_day | về sân sau trận xếp hạng đầu | thanh mốc thắng ngày + icon quà | thắng 1, 3, 5 trận có quà thêm | Lời có khoanh |
| dt_team | về sân sau lần thua đầu | nút Đổi đội + chân dung đội | nâng cấp, lên sao, đổi đội; chạm sân để đổi | Lời có khoanh |
| dt_ve | vào sân lần đầu hết vé | nút +1 vé (hoặc Tìm trận) | mai có 5 vé; quảng cáo thêm vé; Sân tập không cần vé | Lời có khoanh |
| dt_quay → dt_bang → dt_buc | về đảo sau trận đầu, mỗi lần ghé một cái | Quầy đổi xu / Bảng vàng / Bục vinh quang | đổi gì, hàng mới thứ Hai; 50 người, top 3 có quà; mùa 1 tuần, quà theo bậc, trên 2.000 cúp giữ một nửa | Lời có khoanh |
| dt_tap | lần đầu vào Sân tập | hàng chip hệ / chip độ mạnh / nút Đấu tập | chọn hệ, ổ khoá là chưa gặp; Yếu / Ngang / Mạnh so với đội bạn; không mất gì, thử thoải mái | Lời có khoanh |
| dt_mua | lần đầu có quà mùa trước | nút Nhận trong Bục vinh quang | quà theo bậc cuối mùa, trên 2.000 cúp giữ một nửa | Lời có khoanh |

- Tự mở Quầy / Bảng vàng / Bục trước khi được dẫn thì coi như đã biết, gà không khoanh lại.
- **Trận xếp hạng đầu là trận khởi động**: chưa đánh trận nào và còn bậc Đồng thì đối thủ thấp hơn mình ít nhất 5 cấp
  (`Arena.FirstFight`, `FirstFoeGap`; người chơi cấp 15 gặp đối thủ cấp ≤ 10). Đồng xu vẫn tung thật. Từ trận thứ hai ghép theo cúp như cũ.
- **Đồng hồ lượt đứng khi lớp hướng dẫn chặn chạm** (lời gà, bước ép), để đọc lời không mất giờ.
- Hộp tạm dừng trận đấu trường ghi tên đối thủ, trận xếp hạng ghi "bỏ trận là thua".
- Lúc gà đang dẫn, người dẫn trận không chào, không chen mẹo, chạm vào không nói mẹo.
- Cách chơi có trang **"Đấu trường"** (mở khi đã ra đảo, số lấy từ khối `arena`); màn tải có mẹo đấu trường (sau khi ra đảo).
- Code: `App/Scenes/Arena/ArenaGuide.cs` (lời, thứ tự, cờ), `Guide.SayGa / SayGaAt / ForceGa / MarkGroup` (chỗ khoanh nhiều mảnh),
  `GuideOverlay` (gà góc màn / trên ban công), `ArenaAnnouncer.GuideTalk / GuideEnd`; móc ở `ArenaScene`, `ArenaFightScene`,
  `ArenaTrainingScene`, `ArenaResult`, `ArenaDialogs`, `BattleController`, `HubScene`. Dựng gà góc màn: menu
  `PokiClash/Prefab/Đảo Đấu Trường/Gà MC: góc màn trong lớp hướng dẫn` (`Editor/GuideGaMcMenu.cs`; dựng lại cả lớp phủ cũng tự thêm).
- Thử: `PokiClash/Thử/Đảo Đấu Trường/Hướng dẫn đảo: chạy lại từ đầu (đang Play)` / `…: bỏ qua hết` (`Editor/ArenaGuideMenu.cs`).
- Test: `ArenaTests.HuongDan_TranDauDe_TrangCachChoi`, cờ hướng dẫn trong `BanLuu_DocGhi`; `TutorialTests.MoTinhNang…` biết thêm
  khoảnh khắc mở đảo (cấp 15).
- Bản tiếng Anh: 35 khoá mới (`ArtGen/Arena/ftue_tool/loc_en.py`; gà tên "Rocco"). Biên dịch thử ngoài Unity: `ArtGen/Arena/ftue_tool/`.
