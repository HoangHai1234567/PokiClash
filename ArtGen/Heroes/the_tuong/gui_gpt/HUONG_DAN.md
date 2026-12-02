# Ảnh thẻ tướng: cận mặt, biểu cảm (mọi dạng tướng)

Người dùng dặn 2026-11-30: kiểu thẻ đánh nhau, cận mặt, biểu cảm mạnh, góc máy động; phông màu trầm, tướng cùng hệ không trùng phông.
Mỗi dạng một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.
Claude chạy bằng `py -3 -I ArtGen/Spine/gen.py <file prompt>` (từng file một), rồi `dua_vao_game.py` đưa vào game.

Ảnh mẫu của mọi file: ảnh 1 = chân dung tướng trong game (mau/<dạng>_game.png, 820x1024, nền trắng, đứng toàn thân);
ảnh 2 = `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png` (bản đồ thế giới vẽ tay 1024x1536: nét vẽ, gạch chì). Lưu vào `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\tai_ve\<dạng>_the.png` (trùng tên thì thêm _2, _3).

## Danh sách

| Hệ | Tướng | Dạng | Độ hiếm | Phông | File prompt |
|---|---|---|---|---|---|
| Hỏa | Viêm Đao | Viêm Đao Nhi (1) | sử thi | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_dao_non.txt` |
| Hỏa | Viêm Đao | Viêm Đao (2) | sử thi | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_dao_1.txt` |
| Hỏa | Hỏa Nhãn | Nhãn Than (1) | thường | dusty teal #5E8C8A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hoa_nhan_1.txt` |
| Hỏa | Hỏa Nhãn | Hỏa Nhãn (2) | thường | dusty teal #5E8C8A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hoa_nhan_2.txt` |
| Hỏa | Bạch Viêm Hổ | Viêm Hổ Nhi (1) | sử thi | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hoa_ho_non.txt` |
| Hỏa | Bạch Viêm Hổ | Bạch Viêm Hổ (2) | sử thi | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hoa_ho_1.txt` |
| Hỏa | Viêm Sư | Viêm Đồng (1) | hiếm | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\phap_lua_non.txt` |
| Hỏa | Viêm Sư | Viêm Sư (2) | hiếm | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\phap_lua_1.txt` |
| Hỏa | Viêm Dũng | Viêm Dũng Nhi (1) | sử thi | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\dat_nung_non.txt` |
| Hỏa | Viêm Dũng | Viêm Dũng (2) | sử thi | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\dat_nung_1.txt` |
| Hỏa | Hỏa Cung | Hỏa Cung Nhi (1) | không thường | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\kim_su_1.txt` |
| Hỏa | Hỏa Cung | Hỏa Cung (2) | không thường | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\kim_su_2.txt` |
| Hỏa | Hỏa Sơn Long | Hỏa Sơn Nhi (1) | huyền thoại | stone grey #7D8087 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\nui_lua_non.txt` |
| Hỏa | Hỏa Sơn Long | Hỏa Sơn Thú (2) | huyền thoại | stone grey #7D8087 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\nui_lua_2.txt` |
| Hỏa | Hỏa Sơn Long | Hỏa Sơn Long (3) | huyền thoại | stone grey #7D8087 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\nui_lua_1.txt` |
| Hỏa | Hỏa Quy | Hỏa Quy Con (1) | hiếm | muted plum #7A5C7E | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\rua_lua_non.txt` |
| Hỏa | Hỏa Quy | Hỏa Quy (2) | hiếm | muted plum #7A5C7E | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\rua_lua_1.txt` |
| Hỏa | Nham Thần | Nham Con (1) | không thường | seafoam grey #7FA39A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\nham_than_1.txt` |
| Hỏa | Nham Thần | Nham Thần (2) | không thường | seafoam grey #7FA39A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\nham_than_2.txt` |
| Hỏa | Tiểu Quỷ Lava | Tiểu Quỷ Lava (1) | không thường | pine green #4A6E5A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_lava_1.txt` |
| Hỏa | Tiểu Quỷ Lava | Hiệp Sĩ Dung Nham (2) | không thường | pine green #4A6E5A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_lava_2.txt` |
| Kim | Thiết Tinh | Thiết Tinh Nhi (1) | không thường | muted mustard #B0974F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tinh_sat_1.txt` |
| Kim | Thiết Tinh | Thiết Tinh (2) | không thường | muted mustard #B0974F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tinh_sat_2.txt` |
| Kim | Thiết Khoáng | Thiết Khoáng Nhi (1) | không thường | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quang_sat_1.txt` |
| Kim | Thiết Khoáng | Thiết Khoáng (2) | không thường | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quang_sat_2.txt` |
| Kim | Sói Giáp | Sói Giáp Con (1) | hiếm | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\soi_giap_1.txt` |
| Kim | Sói Giáp | Sói Giáp (2) | hiếm | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\soi_giap_2.txt` |
| Kim | Thiết Vệ | Thiết Vệ Nhi (1) | thường | dusty teal #5E8C8A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\chien_sat_1.txt` |
| Kim | Thiết Vệ | Thiết Vệ (2) | thường | dusty teal #5E8C8A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\chien_sat_2.txt` |
| Kim | Quỷ Xích | Quỷ Xích Nhi (1) | hiếm | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_xich_1.txt` |
| Kim | Quỷ Xích | Quỷ Xích (2) | hiếm | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_xich_2.txt` |
| Kim | Nhật Vương | Nhật Hoàng Tử (1) | huyền thoại | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\vua_may_1.txt` |
| Kim | Nhật Vương | Nhật Vương (2) | huyền thoại | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\vua_may_2.txt` |
| Kim | Thiết Cưa | Thiết Cưa Nhi (1) | không thường | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\cua_xich_1.txt` |
| Kim | Thiết Cưa | Thiết Cưa (2) | không thường | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\cua_xich_2.txt` |
| Kim | Vong Kỵ | Vong Kỵ Nhi (1) | sử thi | lavender grey #8E89A8 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ky_nguyen_1.txt` |
| Kim | Vong Kỵ | Vong Kỵ (2) | sử thi | lavender grey #8E89A8 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ky_nguyen_2.txt` |
| Kim | Thần Cơ | Thần Cơ Nhi (1) | sử thi | pine green #4A6E5A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\robot_co_1.txt` |
| Kim | Thần Cơ | Thần Cơ (2) | sử thi | pine green #4A6E5A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\robot_co_2.txt` |
| Kim | Pháo Giáp | Pháo Giáp Nhi (1) | sử thi | muted burgundy #80485A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thu_phao_1.txt` |
| Kim | Pháo Giáp | Pháo Giáp (2) | sử thi | muted burgundy #80485A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thu_phao_2.txt` |
| Mộc | Lộc Phong | Gốc Ngơ (1) | không thường | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\bom_la_1.txt` |
| Mộc | Lộc Phong | Lộc Phong (2) | không thường | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\bom_la_2.txt` |
| Mộc | Gạc Đá | Mầm Đá (1) | không thường | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\gac_da_1.txt` |
| Mộc | Gạc Đá | Gạc Đá (2) | không thường | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\gac_da_2.txt` |
| Mộc | Linh Điểu | Điểu Nhi (1) | hiếm | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\gio_loc_1.txt` |
| Mộc | Linh Điểu | Linh Điểu (2) | hiếm | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\gio_loc_2.txt` |
| Mộc | Long Vuốt | Long Vuốt Con (1) | sử thi | lavender grey #8E89A8 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\long_vuot_1.txt` |
| Mộc | Long Vuốt | Long Vuốt (2) | sử thi | lavender grey #8E89A8 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\long_vuot_2.txt` |
| Mộc | Mầm Ú | Hạt Ú (1) | thường | muted plum #7A5C7E | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\mam_u_1.txt` |
| Mộc | Mầm Ú | Mầm Ú (2) | thường | muted plum #7A5C7E | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\mam_u_2.txt` |
| Mộc | Mầm Ú | Hoa Ú (3) | thường | muted plum #7A5C7E | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\mam_u_3.txt` |
| Mộc | Giác Mộc | Giác Mộc Non (1) | sử thi | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\giac_moc_1.txt` |
| Mộc | Giác Mộc | Giác Mộc (2) | sử thi | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\giac_moc_2.txt` |
| Mộc | Lâm Tượng | Tượng Mầm (1) | hiếm | mauve #9A7690 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\phong_linh_1.txt` |
| Mộc | Lâm Tượng | Lâm Tượng (2) | hiếm | mauve #9A7690 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\phong_linh_2.txt` |
| Mộc | Thanh Long | Thanh Long Con (1) | huyền thoại | muted burgundy #80485A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\moc_vuong_d1.txt` |
| Mộc | Thanh Long | Thanh Long (2) | huyền thoại | muted burgundy #80485A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\moc_vuong_d2.txt` |
| Mộc | Thanh Long | Lôi Thanh Long (3) | huyền thoại | muted burgundy #80485A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\moc_vuong_1.txt` |
| Mộc | Voọc Tướng | Voọc Non (1) | sử thi | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tho_hoang_1.txt` |
| Mộc | Voọc Tướng | Voọc Tướng (2) | sử thi | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tho_hoang_2.txt` |
| Mộc | Cầu Gai | Cầu Gai Nhí (1) | không thường | stone grey #7D8087 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tien_la_1.txt` |
| Mộc | Cầu Gai | Cầu Gai (2) | không thường | stone grey #7D8087 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tien_la_2.txt` |
| Thổ | Tê Thiềm | Tê Thiềm Nhi (1) | không thường | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thu_da_1.txt` |
| Thổ | Tê Thiềm | Tê Thiềm (2) | không thường | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thu_da_2.txt` |
| Thổ | Thiên Thạch Thú | Thiên Thạch Thú Non (1) | sử thi | muted plum #7A5C7E | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tinh_hach_non.txt` |
| Thổ | Thiên Thạch Thú | Thiên Thạch Thú (2) | sử thi | muted plum #7A5C7E | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\tinh_hach_1.txt` |
| Thổ | Thổ Tinh | Tiểu Thổ Tinh (1) | huyền thoại | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thach_de_non.txt` |
| Thổ | Thổ Tinh | Thổ Tinh (2) | huyền thoại | slate blue #5B6E8F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thach_de_1.txt` |
| Thổ | Cổ Vương | Cổ Vương Nhi (1) | hiếm | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hat_de_1.txt` |
| Thổ | Cổ Vương | Cổ Vương (2) | hiếm | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hat_de_2.txt` |
| Thổ | Sa Long | Sa Long Nhi (1) | không thường | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\rong_cat_non.txt` |
| Thổ | Sa Long | Sa Long (2) | không thường | faded denim #6F87A6 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\rong_cat_1.txt` |
| Thổ | Bùn Ngoạm | Bùn Ngoạm Nhi (1) | sử thi | dusty teal #5E8C8A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quai_bun_non.txt` |
| Thổ | Bùn Ngoạm | Bùn Ngoạm (2) | sử thi | dusty teal #5E8C8A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quai_bun_1.txt` |
| Thổ | Sa Tích | Sa Tích Nhi (1) | thường | seafoam grey #7FA39A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\than_lan_cat_1.txt` |
| Thổ | Sa Tích | Sa Tích (2) | thường | seafoam grey #7FA39A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\than_lan_cat_2.txt` |
| Thổ | Sơn Viên | Sơn Viên Nhi (1) | hiếm | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_nui_non.txt` |
| Thổ | Sơn Viên | Sơn Viên (2) | hiếm | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\quy_nui_1.txt` |
| Thổ | Sa Trùng | Sa Trùng Nhi (1) | sử thi | pine green #4A6E5A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\sau_dat_non.txt` |
| Thổ | Sa Trùng | Sa Trùng (2) | sử thi | pine green #4A6E5A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\sau_dat_1.txt` |
| Thổ | Sọ Thạch | Sọ Thạch Nhi (1) | không thường | lavender grey #8E89A8 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\so_thach_1.txt` |
| Thổ | Sọ Thạch | Sọ Thạch (2) | không thường | lavender grey #8E89A8 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\so_thach_2.txt` |
| Thủy | Hải Đăng | Lồng Đèn (1) | không thường | mauve #9A7690 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ca_den_1.txt` |
| Thủy | Hải Đăng | Hải Đăng (2) | không thường | mauve #9A7690 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ca_den_2.txt` |
| Thủy | Giông Bão | Giông Mưa (1) | hiếm | sage green #8FA387 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\giong_bao_1.txt` |
| Thủy | Giông Bão | Giông Bão (2) | hiếm | sage green #8FA387 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\giong_bao_2.txt` |
| Thủy | Sò Ngoạm | Sò Háu (1) | không thường | olive moss #7C8452 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ha_ba_1.txt` |
| Thủy | Sò Ngoạm | Sò Ngoạm (2) | không thường | olive moss #7C8452 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ha_ba_2.txt` |
| Thủy | Hải Long | Hải Long Nhi (1) | huyền thoại | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hai_long_1.txt` |
| Thủy | Hải Long | Hải Long Tam Thủ (2) | huyền thoại | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hai_long_2.txt` |
| Thủy | Hải Long | Hải Long Ngũ Đầu (3) | huyền thoại | dusty violet #6E5E99 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\hai_long_3.txt` |
| Thủy | Hàn Ngạc | Ngạc Nhi (1) | sử thi | muted mustard #B0974F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\han_ngac_1.txt` |
| Thủy | Hàn Ngạc | Hàn Ngạc Vương (2) | sử thi | muted mustard #B0974F | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\han_ngac_2.txt` |
| Thủy | Thôn Kình | Kình Nhi (1) | sử thi | clay brown #8A6A52 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\lien_kinh_1.txt` |
| Thủy | Thôn Kình | Thôn Kình (2) | sử thi | clay brown #8A6A52 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\lien_kinh_2.txt` |
| Thủy | Bát Trảo | Trảo Nhi (1) | hiếm | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\so_ngoc_1.txt` |
| Thủy | Bát Trảo | Bát Trảo (2) | hiếm | petrol blue #3F6F7A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\so_ngoc_2.txt` |
| Thủy | Thạch Giải | Thạch Giải (1) | thường | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thach_giai_1.txt` |
| Thủy | Thạch Giải | Thạch Thành Giải (2) | thường | muted indigo #535C86 | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\thach_giai_2.txt` |
| Thủy | Tí Tách | Tí Tách (1) | không thường | muted terracotta #A0695A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ti_tach_1.txt` |
| Thủy | Tí Tách | Sóng Thần (2) | không thường | muted terracotta #A0695A | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\ti_tach_2.txt` |
| Thủy | Uyên Xà | Uyên Nhi (1) | sử thi | warm taupe #8C7B6B | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\uyen_xa_1.txt` |
| Thủy | Uyên Xà | Uyên Xà (2) | sử thi | warm taupe #8C7B6B | `C:\Atomik\PokiWar\ArtGen\Heroes\the_tuong\gui_gpt\uyen_xa_2.txt` |

## Cách kiểm

- Cận mặt, mặt chiếm khoảng nửa khung, thân bị mép dưới cắt; không phải dáng đứng toàn thân.
- Biểu cảm rõ, có thái độ mà vẫn dễ thương; góc máy động, một bộ phận chồm về phía người xem.
- Đúng thiết kế con trong game (màu, mào, tai, vệt, phụ kiện, số chi); không thêm giáp, gai, hoa văn, miệng, tay.
- Nét mực nâu rung, vân chì sáp rõ (không phẳng như vector); tô phẳng, không bóng, không ánh sáng; một chấm sáng trong mắt.
- Phông đúng màu trầm ghi trong bảng, khác hẳn màu tướng; tướng cùng hệ không trùng phông; vài vật bay theo hệ; không cảnh.
- Khung thẻ là phần giữa y 128..1408 của ảnh 1024x1536; hai góc trên khung không có mặt, mắt.

## Câu sửa nhanh (gen.py --note "...")

- "Closer: the face must fill about half of the card window; cut the body at the bottom edge."
- "Pull the camera back a little: the whole head and shoulders must be readable."
- "Keep the design of image 1 exactly: same face, eyes and markings; remove the added details."
- "Dark-brown wobbly outline and visible crayon grain, not a clean vector look."
- "Flat colours only: remove every shadow, highlight and glow."
- "Keep the top corners of the window clear of the face."
