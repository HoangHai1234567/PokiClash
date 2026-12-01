# Vòng 5 (2026-12-01): làm ba việc của vòng 4 rồi đo lại

Người dùng chọn cả ba theo đề xuất của vòng 4 (`vong4_500_nguoi_dau_truong_tui_bi.md`). 500 người × 90 ngày, so cặp cùng hạt giống với
`N5_game_hai_lai` (game trước ba việc). Bảng đầy đủ: `tong_hop_N8_san_10.md` (game sau cùng), `pha_dao_N5_N8_ba_viec.md`.

## Đã làm trong game

| Việc | Ở đâu |
|---|---|
| Đấu Trường: sàn lực chiến. Từ trận thứ hai, đội bot không yếu hơn `powerFloor` × lực chiến đội mình; thiếu thì bot lên cấp, tới cấp 200 thì thêm sao, rồi thêm cấp thẻ. Cúp đối thủ giữ nguyên | `Core/Arena/Arena.cs` (`Match`, `Floor`), `ArenaConfig.powerFloor`, `balance.json` `arena.powerFloor` = 1,0 |
| Túi bi: nhắc về Nhà khi túi còn chỗ mà cây / công trình ra bi đã đầy (đang ngừng ra bi): hỏi "Về Nhà" lúc thoát máy bi (tối đa mỗi 3 giờ), chấm "!" ở nút Nhà | `Core/BallBag.cs` (`Waiting`, `Stopped`, `Remind`), `App/Scenes/MachineScene.cs` (`HomeRemind`), `App/LobbyDock.cs` |
| Gói Tiến Hóa: nút Tiến hóa bấm được khi đủ cấp mà thiếu đá; bộ máy ưu đãi chào đúng số đá còn thiếu (giá bậc `evoPrices` 0,99–19,99, giá trị ×4), mỗi ngày một gói mới, còn hạn thì hiện lại; không chào được thì hỏi sang mục Trứng tướng của Cửa hàng | `Core/Offers.cs` (`EvolveShort`, `EvoShort`, `TapRoom`, mẫu `evo`), `OfferBook.evoDay`, `App/Shop/OfferHost.cs` (`ShowNow`), `Game/Heroes/HeroDetailDialog.cs` |

Test: `ArenaTests.TimTran_SanLucChien`, `ShopTests.TienHoa_ThieuDa_ChaoGoiDungSoDaThieu`, `TreesTests.TuiBi_NhacVeNha_KhiCayDayMaTuiConCho`
(và sửa 2 test Đấu Trường cũ). Ngoài Unity: đạt hết trừ 5 ca hỏng có sẵn ở HEAD (Pachinko, Sim, BattleGolden không chạy được ngoài
Unity). Trong Unity: 277 test, 3 ca hỏng có sẵn (LocTests ×2: chữ prefab và tên dạng "Thiết Cưa Nhi"; PrefabOnlyTests: `AddComponent`
có từ trước); sau khi chốt sàn 1,0 chạy lại ArenaTests, ShopTests, TreesTests: 53 / 53 đạt.

## Đấu Trường: sàn 0,8 không tác dụng, chốt 1,0

Thắng rất dốc theo lực chiến (bộ đếm mới trong runner, theo tỉ lệ lực chiến bot ÷ đội mình; 3 người chạy riêng trên dữ liệu N6, sàn 0,8):

| Người chơi | bot < 0,8 | 0,8–1 | 1–1,25 | ≥ 1,25 |
|---|---|---|---|---|
| Ít, chi 600 USD | – | 93% (196 trận) | 25% (4 trận) | – |
| Ít, chi 80 USD | – | 99% (167 trận) | 69% (36 trận) | 22% (9 trận) |
| Chăm, không chi | – | 87% (163 trận) | 48% (180 trận) | 24% (101 trận) |

Tỉ lệ thắng và đá tiến hóa từ Đấu Trường trong 90 ngày theo mức sàn (N5 không sàn, N6 0,8, N7 0,9, N8 1,0):

| Nhóm | Không sàn | 0,8 | 0,9 | **1,0** | Đá: không sàn → 1,0 |
|---|---|---|---|---|---|
| Chăm F0 | 57% | 57% | 57% | **56%** | 41 → 40 |
| Chăm chi 600 USD | 84% | 82% | 82% | **78%** | 61 → 56 |
| Vừa chi 600 USD | 78% | 77% | 76% | **73%** | 61 → 56 |
| Ít F0 | 58% | 58% | 58% | **55%** | 31 → 25 |
| Ít chi 15 USD | 70% | 70% | 70% | **66%** | 40 → 34 |
| Ít chi 80 USD | 90% | 89% | 86% | **71%** | 52 → 40 |
| Ít chi 600 USD | 94% | 92% | 83% | **67%** | 53 → 38 |

Người dùng chốt 1,0. Phá đảo (người không ra Casino) N5 → N8: chăm F0 53 → 59 (nhóm có ra đảo thận trọng: 52 → 53), chăm xem nhiều QC
40 → 42, chăm chi 15 USD 41 → 42, vừa xem nhiều QC 56 → 58, các nhóm khác chênh 0–1 ngày. Phần lớn trong ngưỡng nhiễu ±4; chăm F0 có thể
chậm 2–3 ngày thật vì thắng ít hơn một chút.

## Gói Tiến Hóa

| Nhóm | Bấm Tiến hóa khi thiếu đá / người | Popup | Mua | USD / người (90 ngày) |
|---|---|---|---|---|
| F0, FA | 58–60 | 23–24 | 0 | 0 |
| Chi 15 USD | 53 | 22 | 0,8 | 1,16 (3% tổng chi) |
| Chi 80 USD | 27 | 13 | 1,1 | 2,30 (1%) |
| Chi 600 USD | 8 | 7 | 4,9 | 24,59 (1%) |

- Lần đầu gói không bật lần nào: popup "Sắp hết bi" ở máy bi vừa bật thì nhịp `gapMin` (3 phút) chặn lượt bấm ngay sau đó. Đã cho popup
  do người chơi tự bấm bỏ qua nhịp đó (`TapRoom`), vẫn tính trần ngày và "Hôm nay không hiện nữa".
- Người chơi ảo có ngân sách cố định nên gói chỉ dời tiền từ chỗ khác sang (người chi 15 USD mua gói đá ngày / tuần ít đi 1 USD). Giả lập
  không đo được gói này có làm người chơi chịu chi thêm không.

## Túi bi

Runner đã giả định người chơi quay lại hái từ vòng 4 (`sim.reharvest`), nên nhắc về Nhà không đổi số trong giả lập. Giá trị của nó là làm
cho giả định đó đúng ngoài đời: người chơi ít có chi tiền quay lại hái thì chỉ bớt 8% bi, không quay lại thì bớt 30–40%.

## Các lượt

| Bộ số | Là gì |
|---|---|
| `N6_sua_ba_viec` | Ba việc, sàn 0,8 (đã có `TapRoom` và thêm sao ở cấp 200) |
| `N7_san_09` | N6, sàn 0,9 |
| **`N8_san_10`** | **N6, sàn 1,0: đúng game hiện tại** |
