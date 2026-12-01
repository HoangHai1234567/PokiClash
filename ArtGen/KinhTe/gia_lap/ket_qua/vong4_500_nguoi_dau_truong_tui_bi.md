# Vòng 4 (2026-12-01): 500 người, game có Đảo Đấu Trường và túi bi

Game ở commit `35d8276b` (Assets không sửa gì). 500 người chơi ảo × 90 ngày, mỗi ô 16–17 người (trước: 10). Bảng đầy đủ:
`tong_hop_N5_game_hai_lai.md` (game hiện tại), `pha_dao_N_500_nguoi.md`, `so_sanh_N_500_nguoi.md`.

## Thay đổi của game so với vòng 3 (J2, 2026-11-27)

| Thay đổi | Runner xử lý thế nào |
|---|---|
| Đảo Đấu Trường (vé, cúp, xu, quầy đổi, quà mùa) | Mới: `ArenaVisit`. Chăm và vừa dùng 5 vé, người xem quảng cáo lấy thêm vé quảng cáo; ít dùng 3 vé. Thắng như Hầm đấu. Đổi xu ưu tiên đá tiến hóa → mảnh tướng nổi bật → đá tiềm năng → đá tinh |
| Túi bi (trần bi tự sinh ở Nhà 400–800) | Lõi tự áp. Runner sửa "Hái ×2" (trước cộng thẳng, vượt trần) và thêm "thả bi xong quay lại hái" (`sim.reharvest`) |
| Popup "Sắp hết bi" | Runner gọi `LowBalls` như game: lúc vào máy chưa đủ một đợt, và sau khi thả còn chưa đủ một đợt |
| Ô đội 3 ở cấp 100 (trước 200), nộ đầu lượt, stages.json mới, bậc 3 nạp đầu thêm trứng | Lõi và dữ liệu tự áp |

## Các lượt

| Bộ số | Là gì |
|---|---|
| `N1_game_1201` | Game hiện tại, người chơi không quay lại hái khi túi chặn |
| `N2_khong_dau_truong` | N1 nhưng không ra Đấu Trường (đối chứng Đấu Trường, cùng hạt giống) |
| `N3_khong_tui_bi` | N1 nhưng trần túi 100 triệu (đối chứng túi bi) |
| `N4_game_hai_lai` | N1 + quay lại hái; bộ đếm ruộng lệch 1e-9 nên đếm "hái lại" oan, thay bằng N5 |
| **`N5_game_hai_lai`** | **N1 + quay lại hái, đếm đúng. Đại diện cho game hôm nay** |

0 / 2.500 người vỡ kinh tế, 0 quá giờ.

## Phá đảo (xong 350 ải, ngày, người không ra đảo Casino)

| Nhóm | J2 (game 27/11, 300 người) | N2 không Đấu Trường | **N5 game hôm nay** |
|---|---|---|---|
| Chăm F0 | 54 | 57 | **53** |
| Chăm FA xem ít / nhiều | 45 (gộp) | 50 / 45 | **50 / 40** |
| Chăm chi 15 USD | 42 | 44 | **41** |
| Chăm chi 80 USD | 25 | 27 | **26** |
| Chăm chi 600 USD | 12 | 12 | **12** |
| Vừa F0 | – (khoảng 104 ở G90) | ~108 | **~105** |
| Vừa FA xem ít / nhiều | 68 (gộp) | 82 / 60 | **83 / 56** |
| Ít (mọi nhóm) | không xong trong 90 ngày | ~216–220 | ~219–231 (theo tốc độ, người ít bị chặn bởi thời gian) |

Các đổi khác (ô 3 ở cấp 100, nộ đầu lượt, ải mới) không đo riêng được: N2 so với J2 chậm 0–3 ngày, trong ngưỡng nhiễu ±4.

## Đấu Trường (N1 so với N2, cùng hạt giống)

- Nhanh hơn ở người chăm và vừa không chi hoặc chi ít: chăm F0 57 → 53 ngày, chăm xem nhiều QC 45 → 40, chăm chi 15 USD 44 → 41,
  vừa F0 ~108 → ~104. Người chi 80 / 600 USD và người chơi ít: không đổi. Gặp tường của chăm F0 giảm 7% (1.411 → 1.315 lần / 90 ngày).
- Người không chi: thắng 55–60%, xu khoảng 115–120 mỗi ngày, cúp ngày 90 khoảng 2.300–2.400 (Cao Thủ). Trong 90 ngày đổi được 38–41
  đá tiến hóa (6–8% tổng đá; người chơi ít 31, 13%), khoảng 500–600 mảnh tướng nổi bật.
- Mảnh tướng nổi bật làm tăng nhu cầu đá: phiên kẹt đá của chăm F0 tăng 234 → 249. Đá tiến hóa vẫn là nút kẹt.
- Vé quảng cáo chiếm suất quảng cáo: người xem nhiều đã chạm số lượt họ chịu xem mỗi ngày (giả định persona, không phải luật game),
  nên 1,7 vé quảng cáo mỗi ngày thay cho quảng cáo ra bi.
  Bi từ quảng cáo giảm 7% (1.330 → 1.237 mỗi ngày), chạm cấp 200 muộn 4–5 ngày, nhưng vẫn phá đảo sớm hơn.
- Ghép trận chỉ theo cúp: người chi nhiều thắng 72–95%; người chơi ít mà chi tiền (ít đánh, cúp thấp, tướng mạnh) thắng 85–95%.

## Túi bi (N5 so với N3; trường hợp xấu nhất: N1 so với N3)

| Nhóm | Bi thu / ngày không túi | Có túi, quay lại hái (N5) | Có túi, không quay lại (N1) |
|---|---|---|---|
| Chăm, vừa (mọi nhóm) | – | không đổi | không đổi |
| Ít F0 | 572 | 578 | 579 |
| Ít xem nhiều QC | 1.343 (cấp N90 178) | 1.231, −8% (cấp 172) | 784, −42% (cấp 144) |
| Ít chi 80 USD | 4.360 (cấp 200 ngày 40) | 4.032, −8% (ngày 43) | 3.084, −29% (ngày 53) |

- Túi chỉ chặn người vào game một lần mỗi ngày và có nguồn bi ngoài Nhà ở đầu phiên: gói nạp, Lọ Bi, quà ngày ×2, "Hái ×2" (chỉ lấy
  tới nửa chỗ trống), bi của rương AFK trước khi hái ruộng. Người chăm, vừa thả hết bi mỗi phiên nên không bao giờ chạm trần.
- Nếu người chơi quay lại hái sau khi thả bi thì túi chỉ bớt khoảng 8% bi của nhóm đó. Nếu không quay lại, cây đầy rồi ngừng ra bi,
  mất 30–40%. Vậy giao diện phải nhắc được người chơi quay lại hái (bong bóng số bi trên cây, chữ "túi đầy" chỉ đường sang máy bi).
- Không ảnh hưởng số ải qua (người chơi ít bị chặn bởi thời gian), chỉ chậm cấp.

## Popup

- "Sắp hết bi" (mới): 19–31 lần mỗi người không chi trong 90 ngày, 11–13 lần ở người chi nhiều (trần 24 giờ sau khi đóng).
- "Hết bi" (miễn phí): khoảng 3 lần mỗi ngày như trước.

## Việc nên làm

1. Ghép trận Đấu Trường theo cả lực chiến, hoặc thêm bot mạnh ở cúp thấp, để người mạnh mà ít đánh không thắng 90%.
2. Bán đá tiến hóa ở chỗ người kẹt: Đấu Trường phát thêm mảnh nên nhu cầu đá còn tăng.
3. Giao diện túi bi: khi túi chặn, nhắc người chơi quay lại hái sau khi thả bi (khác nhau 8% hay 30–40% bi của người chơi ít có chi tiền).
4. Biết là vé quảng cáo Đấu Trường tranh suất xem với quảng cáo ra bi: tổng lượt xem không tăng, chỉ chuyển chỗ (bi sang đá, mảnh).
