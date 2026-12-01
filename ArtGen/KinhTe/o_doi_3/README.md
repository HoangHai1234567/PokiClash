# Ô đội 3 ở cấp 100: hàng bù "3 ô" của ải (2026-12-01)

Người dùng: "ô thứ 3 mốc 200 không hợp lý, nên để ở 100 120". Chọn **cấp 100** (`Progress.SlotLevels = { 1, 60, 100 }`).

## Vì sao 100

Giả lập 300 người chơi, 30 ngày (`ArtGen/KinhTe/gia_lap`, bộ số `S200` / `S120` / `S100`, chạy ở bản sao trong scratchpad). Ngày tới cấp 100 / 120 (trung vị):

| Nhóm | Cấp 100 | Cấp 120 |
|---|---|---|
| chăm, không chi, không quảng cáo | ngày 24 (17/20 người) | 1/20 người tới trong 30 ngày |
| chăm, xem quảng cáo | ngày 17–18 | ngày 25 |
| chăm, chi ít (14 USD) | ngày 13 | ngày 20 |
| vừa, xem quảng cáo | ngày 21 | 8/20 người tới |
| vừa, chi ít | ngày 16 | ngày 23–24 |

Cấp 120 thì người không chi tiền gần như không có ô 3 trong tháng đầu. Ô 2 vẫn ở cấp 60 (ngày 4–11).

Nhịp lên cấp gần như không đổi giữa 200 / 120 / 100 (cấp là thứ chặn): cấp ngày 30 như nhau, số ải ngày 30 nhích 0–13, số trận thua giảm.

## Hàng bù 3 ô

Ải cấp ≥ 60 vốn cộng thêm cường hóa theo số ô đội (`IslandGen.Plan.extra`, GD_Claude/14 mục "Bù ô đội theo cấp"). Trước đây hàng 3 ô lấy bằng hàng 2 ô (ô 3 ở cấp 200).
Nếu chỉ dời ô 3 mà không bù, từ cấp 100 đội 3 tướng thắng 92–100% ải thường, 80–96% mini boss, 85–96% boss.

Cách dò (`Tune.cs`): mỗi đảo, đội 3 tướng Khá của hệ khắc đảo; bằng cấp địch, sao và thẻ theo cấp; 150 trận mỗi ải cấp ≥ 100. Với từng nhóm ải
(1 địch, 2 địch, 3 địch, mini boss, boss), dò phần bù sao cho đội 3 tướng thắng bằng đội 2 tướng đầu trong số đó gặp hàng 2 ô.

| Đảo (đội dò) | 1 địch | 2 địch | 3 địch | mini boss | boss |
|---|---|---|---|---|---|
| Thủy (Sọ Thạch, Tê Thiềm, Sa Long) | 0,6 → 1,06 | 0,45 → 0,91 | 0,3 → 0,66 | 0,4 → 0,86 | 0,85 → 1,35 |
| Hỏa (Hải Đăng, Tí Tách, Sò Ngoạm) | 0,7 → 1,13 | 0,5 → 0,86 | 0,35 → 0,7 | 0,65 → 1,0 | 0,95 → 1,48 |
| Kim (Tiểu Quỷ Lava, Hỏa Cung, Nham Thần) | 0,88 → 1,46 | 0,47 → 0,87 | 0,34 → 0,78 | 0,67 → 1,06 | 0,8 → 1,29 |
| Mộc (Thiết Tinh, Thiết Khoáng, Thiết Cưa; bảng mặc định `SlotExtra`) | 1,05 → 1,52 | 0,65 → 1,18 | 0,45 → 0,84 | 1,0 → 1,49 | 0,95 → 1,3 |
| Thổ (Cầu Gai, Gạc Đá, Lộc Phong) | 0,8 → 1,19 | 0,42 → 0,78 | 0,3 → 0,65 | 0,55 → 0,99 | 0,55 → 1,05 |

(hàng 2 ô → hàng 3 ô; ải tướng thường giữ 0,2, không có ải nào cấp ≥ 100.) Sinh lại `stages.json`: 191 ải cấp ≥ 100 đổi cường hóa, không đổi gì khác.
Tỉ lệ thắng sau khi bù (đội 3 tướng) bằng đội 2 tướng trước đây, lệch ≤ 3 điểm.

## Chạy

```
py -3 -I chay.py tune 100 [150] [đảo]   # bảng dò, in hàng 3 ô đề xuất (dữ liệu đã bù hay chưa đều dò đúng)
py -3 -I chay.py regen 100              # out/stages.json từ IslandGen.cs hiện tại (giống menu "Đảo 70 ải: sinh lại")
py -3 -I chay.py gold                   # out/gold/: golden islands, roster, zones, cardtext; sim_cells.json để ghép vào sim.json
```

`--nhap <thư mục>` lấy `Core/`, `Editor/IslandGen.cs`, `02 Data/` từ bản nháp. Tối đa 5 tiến trình (một mỗi đảo).
Đổi cấp ô 3 lần nữa: sửa `Progress.SlotLevels`, chạy `tune`, chép hàng 3 ô vào `IslandGen.cs`, `regen`, `gold`, sửa `ZoneTests`.
