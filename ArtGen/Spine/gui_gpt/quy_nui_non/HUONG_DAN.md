# Gói GPT: Sơn Viên NHI (dạng 1 mới của `phu_van`), rig `monster_3421`

Con gốc của rig: `monster_3421` (game tham khảo, golem đá sừng cùng họ 3612). Ảnh mẫu 1 là hình con gốc: chỉ dùng trong máy, không đăng công khai.

## Lượt 1: concept dạng nhỏ (2026-12-01)

Người dùng: "làm dạng mới" (hai dạng Sơn Viên đang chung rig quy_nui_1, chỉ khác cỡ), chọn con gốc 3421 và tên "Sơn Viên Nhi / Sơn Viên". Claude đề xuất hai hướng, người dùng chọn.

| Ảnh mẫu | Đường dẫn | Trông như thế nào |
|---|---|---|
| 1 | `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_non\mau\goc_ca_con.png` | Con gốc 3421 khung 0 idle: golem đá thấp mập nhìn thẳng, thân tảng đá tròn có tấm ngực khắc, đầu vòm nhỏ hai sừng đỏ một mắt đỏ, hai sừng đen cong lớn mọc trên vai, hai tay là các KHOANH ĐÁ RỜI xếp nối tới nắm đấm khối buông thấp hai bên, chân ngắn mập (chỉ lấy DÁNG và chỗ các chi) |
| 2 | `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_1\tai_ve\L1_duyet.png` | Sơn Viên dạng cuối đã duyệt (quy_nui_1/tai_ve/L1_duyet.png): giữ loài, mặt, màu, chất liệu |
| 3 | `C:\Atomik\PokiWar\ArtGen\Spine\inbox\golem_lua_1\tai_ve\L1_duyet.png` | Golem lửa (tướng đảo Hỏa) đã duyệt: lấy cách vẽ ĐÁ theo nét game (bút mực rung, vân sáp, đá tô phẳng hai tông mặt trước / mặt bên) |
| 4 | `C:\Atomik\PokiWar\ArtGen\Spine\inbox\dat_nung_1\tai_ve\L1_duyet.png` | Chiến binh đất nung (tướng đảo Hỏa) đã duyệt: lấy nét bút, vân sáp, cách tô phẳng thân khối to bằng đất |

## Hướng A: vai thành tảng đá tròn mọc mầm pha lê hổ phách; ngực mạch hổ phách mảnh chéo; khố da nhỏ

- File prompt: `C:\Atomik\PokiWar\ArtGen\Spine\gui_gpt\quy_nui_non\luot_1_concept_A.txt`
- Ảnh lưu: `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_non\tai_ve\L1_A.png`

## Hướng B: vai thành sống đá lởm chởm như dãy núi nhỏ; ngực một mảnh pha lê hổ phách hình tim; không khố

- File prompt: `C:\Atomik\PokiWar\ArtGen\Spine\gui_gpt\quy_nui_non\luot_1_concept_B.txt`
- Ảnh lưu: `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_non\tai_ve\L1_B.png`

Gen: `py -3 -I ArtGen/Spine/gen.py <file prompt>` (Codex; hết hạn mức thì gen_magnific.py). Bản được chọn chép thành `L1_duyet.png`.

Kiểm: cùng dáng đứng, cùng chỗ đầu, tay, chân như ảnh 1; mặt khỉ đột mắt hổ phách, vương miện ba gai nhỏ; tay là các khối đá chạm nhau (không khoanh rời); không đỏ, không tím, không gai đỏ; mọi chi dính thân; mắt có chấm trắng; nét bút mực rung, vân sáp, tô phẳng, không bóng; nền trắng tinh.

## Lượt 2: mảnh đúng chỗ, đúng cỡ trên concept duyệt (2026-12-01, agent dạng 1)

Ảnh mẫu duy nhất (ảnh 1) = `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_non\tai_ve\L1_duyet.png`: concept duyệt (1536 × 1024, nền trắng: vượn đá non nhìn thẳng). Mỗi tờ vài khối đá không chạm nhau, đúng chỗ, đúng cỡ, vẽ đủ phần bị che. Các khối lộ trọn trên concept (vai, nắm đấm, đùi, đầu, hàm) Claude cắt thẳng từ concept, không gen. Gen: `py -3 -I ArtGen/Spine/gen_magnific.py <file>` (95 credit / tờ) hoặc `gen.py` (Codex).

- **T1** (than, ban_g, ban_x): chỉ gửi đường dẫn `C:\Atomik\PokiWar\ArtGen\Spine\gui_gpt\quy_nui_non\luot_2_T1.txt`; ảnh lưu vào `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_non\tai_ve\M_T1.png`.
- **T2** (tren_g, tren_x, kho): chỉ gửi đường dẫn `C:\Atomik\PokiWar\ArtGen\Spine\gui_gpt\quy_nui_non\luot_2_T2.txt`; ảnh lưu vào `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_non\tai_ve\M_T2.png`.
- **T3** (canh_g, canh_x, hong): chỉ gửi đường dẫn `C:\Atomik\PokiWar\ArtGen\Spine\gui_gpt\quy_nui_non\luot_2_T3.txt`; ảnh lưu vào `C:\Atomik\PokiWar\ArtGen\Spine\inbox\quy_nui_non\tai_ve\M_T3.png`.

Từng ảnh về trông thế nào: nền trắng 1536 × 1024, chỉ còn vài khối đá nâu be (T1: thân tròn to giữa + hai bàn chân dưới; T2: hai bắp tay + khố; T3: hai cẳng tay + khối hông tối), mỗi khối nằm đúng chỗ của nó trên concept.

Kiểm: từng khối trùng chỗ, cỡ với concept (`quy_nui_non_manh.py ghep`); phần bị che vẽ đủ, viền kín; không thừa khối khác; nền trắng tinh. Câu sửa nhanh: "keep every part exactly where it is in image 1, same size; draw the hidden part completely".
