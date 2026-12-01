# Giả lập cân bằng sức mạnh tướng (2026-12-02)

Chạy ngoài Unity, dùng `Core.dll` của máy giả lập kinh tế (`../gia_lap/out/Core.dll`; chạy `../gia_lap/build.py build` trước nếu lõi vừa
đổi). Hai bên máy tự đánh (`BattleSim`), mỗi cặp đánh cả hai lượt đi trước. Không ghi gì vào `Assets`; file trung gian vào `out/`.

| Lệnh | Việc |
|---|---|
| `py -3 -I dich.py <Json> synth curve [n]` | Tỉ lệ thắng theo tỉ lệ lực chiến, ba cặp: trung tính, bị khắc, khắc |
| `py -3 -I dich.py <Json> synth matrix [lực chiến] [n] [sao] [thẻ] [cấp]` | 50 tướng cùng cấp, sao, thẻ, nhân đều máu và công cho cùng lực chiến, đánh vòng tròn 1 đấu 1 |
| `py -3 -I dich.py <Json> synth team2 [số đội] [k]` | Đội 2 tướng ghép ngẫu nhiên, cùng lực chiến mỗi tướng |
| `py -3 -I dich.py <Json> synth cards [n]` | Cấp thẻ đáng bao nhiêu lực chiến (chia đôi tìm hệ số ngang) |
| `py -3 -I dich.py <Json> synth scen` / `scen2` | Trận giống người dùng kể (cấp 100, 2 Kim ~50k gặp 2 Hỏa ~35k ở Đền / Hang), nhiều đội Kim, hạt giống cố định của Đền |
| `py -3 -I dich.py <Json> <bản lưu> info` | Giải mã bản sao bản lưu (`SaveCrypt` của lõi), tóm tắt đội, Đền, Hang |
| `py -3 -I ky_nang.py <lượt> [n]` | Sửa số bộ kỹ năng trên bản sao dữ liệu (`out/json_<lượt>`), chạy ma trận, gom theo bộ kỹ năng (`nhom_bo.py`) |
| `py -3 -I he_so.py <mạnh> <yếu> [n]` | Bản lõi nháp với hệ số khắc hệ khác, chạy đường cong |

`<Json>` là thư mục dữ liệu, thường `../../../Assets/02 Data/Json`.

Kết quả lần đầu (trước và sau khi cân): `ket_qua/`. Tóm tắt và quyết định: `GD_Claude/simulation/README.md` mục 2.6.

Lưu ý:
- Lực chiến "cùng" ở ma trận là nhân đều máu và công (không đổi cấp): cấp còn cộng vào tốc độ nên đổi cấp làm lệch kết quả.
- 1 đấu 1 nhiễu khoảng ±2 điểm (50 trận mỗi lượt đi trước), đội 2 người khoảng ±4. Chênh dưới 3 điểm chưa kết luận.
- Bộ kỹ năng dùng chung theo nhóm (nhiều tướng cùng một bộ số), nên sửa một bộ là sửa cả nhóm. Muốn biết thẻ nào gây lệch thì tách
  từng thẻ (`HERO_PATCHES` trong `ky_nang.py`: thay thẻ của tướng bằng thẻ của tướng trung bình).
