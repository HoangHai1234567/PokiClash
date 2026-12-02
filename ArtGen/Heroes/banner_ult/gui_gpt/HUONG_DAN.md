# Banner chiêu cuối (dải tuyệt kỹ): mọi dạng tướng

Người dùng 2026-12-01: gen banner chiêu cuối thật đẹp bằng GPT; duyệt lượt thử 5 tướng khởi đầu rồi cho làm đủ mọi dạng, Codex 10 luồng.
Mỗi dạng một file prompt, gửi GPT (Codex) đường dẫn file là đủ: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh.
Claude chạy `chay_codex.py` (10 luồng, hết hạn mức Codex thì Magnific), rồi `dua_vao_game.py` đưa vào game.

Ảnh mẫu của mọi file:
- ảnh 1 = chân dung tướng trong game (`the_tuong/mau/<dạng>_game.png`, 820x1024, nền trắng, đứng toàn thân): thiết kế phải giữ;
- ảnh 2 = ảnh thẻ tướng đã duyệt (`the_tuong/tai_ve/<dạng>_the.png`, 1024x1536, cận mặt trên phông trầm): con này vẽ to theo nét game;
- ảnh 3 = `C:\Atomik\PokiWar\ArtGen\Islands\refs\world_style.png` (bản đồ thế giới vẽ tay 1024x1536: nét vẽ, gạch chì).
Lưu vào `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\tai_ve\<dạng>_banner.png` (trùng tên thì thêm _2, _3).

Ảnh ngang 1536x1024; game chỉ lấy cửa sổ y 240..784 (1536 x 544), phủ dải 1028 x 360 của màn 1080 ngang.
Tướng bên trái quay phải (phe mình); phe địch game lật gương ảnh. Chữ "Tuyệt kỹ · tên tướng" + tên chiêu game in đè ở nửa phải (theo ngôn ngữ).

## Danh sách

| Hệ | Tướng | Dạng | Chiêu cuối | Nền | File prompt |
|---|---|---|---|---|---|
| Kim | Thiết Tinh | Thiết Tinh Nhi (`tinh_sat_1`) | Thiết Tinh Dập | deep rust brown #5A2E22 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tinh_sat_1.txt` |
| Kim | Thiết Tinh | Thiết Tinh (`tinh_sat_2`) | Thiết Tinh Dập | deep rust brown #5A2E22 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tinh_sat_2.txt` |
| Kim | Thiết Khoáng | Thiết Khoáng Nhi (`quang_sat_1`) | Độn Thổ Húc | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quang_sat_1.txt` |
| Kim | Thiết Khoáng | Thiết Khoáng (`quang_sat_2`) | Độn Thổ Húc | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quang_sat_2.txt` |
| Kim | Sói Giáp | Sói Giáp Con (`soi_giap_1`) | Khiên Xé Gió | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\soi_giap_1.txt` |
| Kim | Sói Giáp | Sói Giáp (`soi_giap_2`) | Khiên Xé Gió | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\soi_giap_2.txt` |
| Kim | Thiết Vệ | Thiết Vệ Nhi (`chien_sat_1`) | Vạn Kim Sắt | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\chien_sat_1.txt` |
| Kim | Thiết Vệ | Thiết Vệ (`chien_sat_2`) | Vạn Kim Sắt | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\chien_sat_2.txt` |
| Kim | Quỷ Xích | Quỷ Xích Nhi (`quy_xich_1`) | Xích Lửa Thiêu | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_xich_1.txt` |
| Kim | Quỷ Xích | Quỷ Xích (`quy_xich_2`) | Xích Lửa Thiêu | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_xich_2.txt` |
| Kim | Nhật Vương | Nhật Hoàng Tử (`vua_may_1`) | Nhật Thực Thiên Giáng | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\vua_may_1.txt` |
| Kim | Nhật Vương | Nhật Vương (`vua_may_2`) | Nhật Thực Thiên Giáng | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\vua_may_2.txt` |
| Kim | Thiết Cưa | Thiết Cưa Nhi (`cua_xich_1`) | Cưa Liên Hồi | deep pine #1F3D36 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\cua_xich_1.txt` |
| Kim | Thiết Cưa | Thiết Cưa (`cua_xich_2`) | Cưa Liên Hồi | deep pine #1F3D36 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\cua_xich_2.txt` |
| Kim | Vong Kỵ | Vong Kỵ Nhi (`ky_nguyen_1`) | Kiếm Hồn Phục Sinh | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ky_nguyen_1.txt` |
| Kim | Vong Kỵ | Vong Kỵ (`ky_nguyen_2`) | Kiếm Hồn Phục Sinh | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ky_nguyen_2.txt` |
| Kim | Thần Cơ | Thần Cơ Nhi (`robot_co_1`) | Hỏa Tiễn Liên Hoàn | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\robot_co_1.txt` |
| Kim | Thần Cơ | Thần Cơ (`robot_co_2`) | Hỏa Tiễn Liên Hoàn | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\robot_co_2.txt` |
| Kim | Pháo Giáp | Pháo Giáp Nhi (`thu_phao_1`) | Lôi Pháo Đại Cầu | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thu_phao_1.txt` |
| Kim | Pháo Giáp | Pháo Giáp (`thu_phao_2`) | Lôi Pháo Đại Cầu | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thu_phao_2.txt` |
| Mộc | Lộc Phong | Gốc Ngơ (`bom_la_1`) | Cầu Rừng Thu | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\bom_la_1.txt` |
| Mộc | Lộc Phong | Lộc Phong (`bom_la_2`) | Cầu Rừng Thu | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\bom_la_2.txt` |
| Mộc | Gạc Đá | Mầm Đá (`gac_da_1`) | Cầu Tim Rừng | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\gac_da_1.txt` |
| Mộc | Gạc Đá | Gạc Đá (`gac_da_2`) | Cầu Tim Rừng | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\gac_da_2.txt` |
| Mộc | Linh Điểu | Điểu Nhi (`gio_loc_1`) | Thiên Thạch Giáng | deep plum #4A2448 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\gio_loc_1.txt` |
| Mộc | Linh Điểu | Linh Điểu (`gio_loc_2`) | Thiên Thạch Giáng | deep plum #4A2448 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\gio_loc_2.txt` |
| Mộc | Long Vuốt | Long Vuốt Con (`long_vuot_1`) | Long Trảo Phá Giáp | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\long_vuot_1.txt` |
| Mộc | Long Vuốt | Long Vuốt (`long_vuot_2`) | Long Trảo Phá Giáp | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\long_vuot_2.txt` |
| Mộc | Mầm Ú | Hạt Ú (`mam_u_1`) | Húc Bụng | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\mam_u_1.txt` |
| Mộc | Mầm Ú | Mầm Ú (`mam_u_2`) | Húc Bụng | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\mam_u_2.txt` |
| Mộc | Mầm Ú | Hoa Ú (`mam_u_3`) | Húc Bụng | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\mam_u_3.txt` |
| Mộc | Giác Mộc | Giác Mộc Non (`giac_moc_1`) | Tim Cổ Thụ Khai Quang | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\giac_moc_1.txt` |
| Mộc | Giác Mộc | Giác Mộc (`giac_moc_2`) | Tim Cổ Thụ Khai Quang | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\giac_moc_2.txt` |
| Mộc | Lâm Tượng | Tượng Mầm (`phong_linh_1`) | Dậm Rừng | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\phong_linh_1.txt` |
| Mộc | Lâm Tượng | Lâm Tượng (`phong_linh_2`) | Dậm Rừng | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\phong_linh_2.txt` |
| Mộc | Thanh Long | Lôi Thanh Long (`moc_vuong_1`) | Lôi Long Giáng Thế | deep brick brown #4B2626 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\moc_vuong_1.txt` |
| Mộc | Thanh Long | Thanh Long Con (`moc_vuong_d1`) | Lôi Long Giáng Thế | deep brick brown #4B2626 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\moc_vuong_d1.txt` |
| Mộc | Thanh Long | Thanh Long (`moc_vuong_d2`) | Lôi Long Giáng Thế | deep brick brown #4B2626 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\moc_vuong_d2.txt` |
| Mộc | Voọc Tướng | Voọc Non (`tho_hoang_1`) | Ảo Ảnh Loạn Trảm | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tho_hoang_1.txt` |
| Mộc | Voọc Tướng | Voọc Tướng (`tho_hoang_2`) | Ảo Ảnh Loạn Trảm | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tho_hoang_2.txt` |
| Mộc | Cầu Gai | Cầu Gai Nhí (`tien_la_1`) | Lăn Gai | deep wine red #56203A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tien_la_1.txt` |
| Mộc | Cầu Gai | Cầu Gai (`tien_la_2`) | Lăn Gai | deep wine red #56203A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tien_la_2.txt` |
| Thủy | Hải Đăng | Lồng Đèn (`ca_den_1`) | Thủy Pháo | deep wine red #56203A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ca_den_1.txt` |
| Thủy | Hải Đăng | Hải Đăng (`ca_den_2`) | Thủy Pháo | deep wine red #56203A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ca_den_2.txt` |
| Thủy | Giông Bão | Giông Mưa (`giong_bao_1`) | Cầu Mưa | deep olive #3E4220 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\giong_bao_1.txt` |
| Thủy | Giông Bão | Giông Bão (`giong_bao_2`) | Cầu Mưa | deep olive #3E4220 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\giong_bao_2.txt` |
| Thủy | Sò Ngoạm | Sò Háu (`ha_ba_1`) | Lưỡi Quật | deep plum #4A2448 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ha_ba_1.txt` |
| Thủy | Sò Ngoạm | Sò Ngoạm (`ha_ba_2`) | Lưỡi Quật | deep plum #4A2448 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ha_ba_2.txt` |
| Thủy | Hải Long | Hải Long Nhi (`hai_long_1`) | Hải Long Gầm | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hai_long_1.txt` |
| Thủy | Hải Long | Hải Long Tam Thủ (`hai_long_2`) | Hải Long Gầm | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hai_long_2.txt` |
| Thủy | Hải Long | Hải Long Ngũ Đầu (`hai_long_3`) | Hải Long Gầm | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hai_long_3.txt` |
| Thủy | Hàn Ngạc | Ngạc Nhi (`han_ngac_1`) | Cọc Băng | deep ochre brown #5A4220 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\han_ngac_1.txt` |
| Thủy | Hàn Ngạc | Hàn Ngạc Vương (`han_ngac_2`) | Cọc Băng | deep ochre brown #5A4220 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\han_ngac_2.txt` |
| Thủy | Thôn Kình | Kình Nhi (`lien_kinh_1`) | Thôn Hải Pháo | deep forest green #24432C | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\lien_kinh_1.txt` |
| Thủy | Thôn Kình | Thôn Kình (`lien_kinh_2`) | Thôn Hải Pháo | deep forest green #24432C | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\lien_kinh_2.txt` |
| Thủy | Bát Trảo | Trảo Nhi (`so_ngoc_1`) | Gọi Bầy | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\so_ngoc_1.txt` |
| Thủy | Bát Trảo | Bát Trảo (`so_ngoc_2`) | Gọi Bầy | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\so_ngoc_2.txt` |
| Thủy | Thạch Giải | Thạch Giải (`thach_giai_1`) | Đá Ngầm Trồi | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thach_giai_1.txt` |
| Thủy | Thạch Giải | Thạch Thành Giải (`thach_giai_2`) | Đá Ngầm Trồi | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thach_giai_2.txt` |
| Thủy | Tí Tách | Tí Tách (`ti_tach_1`) | Mưa Rào | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ti_tach_1.txt` |
| Thủy | Tí Tách | Sóng Thần (`ti_tach_2`) | Mưa Rào | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\ti_tach_2.txt` |
| Thủy | Uyên Xà | Uyên Nhi (`uyen_xa_1`) | Mưa Bọt | deep rust brown #5A2E22 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\uyen_xa_1.txt` |
| Thủy | Uyên Xà | Uyên Xà (`uyen_xa_2`) | Mưa Bọt | deep rust brown #5A2E22 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\uyen_xa_2.txt` |
| Hỏa | Viêm Đao | Viêm Đao (`quy_dao_1`) | Liên Hoàn Đao | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_dao_1.txt` |
| Hỏa | Viêm Đao | Viêm Đao Nhi (`quy_dao_non`) | Liên Hoàn Đao | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_dao_non.txt` |
| Hỏa | Hỏa Nhãn | Nhãn Than (`hoa_nhan_1`) | Quyền Chong Chóng | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hoa_nhan_1.txt` |
| Hỏa | Hỏa Nhãn | Hỏa Nhãn (`hoa_nhan_2`) | Quyền Chong Chóng | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hoa_nhan_2.txt` |
| Hỏa | Bạch Viêm Hổ | Bạch Viêm Hổ (`hoa_ho_1`) | Ảnh Trảo Liên Hoàn | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hoa_ho_1.txt` |
| Hỏa | Bạch Viêm Hổ | Viêm Hổ Nhi (`hoa_ho_non`) | Ảnh Trảo Liên Hoàn | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hoa_ho_non.txt` |
| Hỏa | Viêm Sư | Viêm Sư (`phap_lua_1`) | Đại Hỏa Cầu | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\phap_lua_1.txt` |
| Hỏa | Viêm Sư | Viêm Đồng (`phap_lua_non`) | Đại Hỏa Cầu | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\phap_lua_non.txt` |
| Hỏa | Viêm Dũng | Viêm Dũng (`dat_nung_1`) | Ngũ Kiếm Tề Phi | deep pine #1F3D36 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\dat_nung_1.txt` |
| Hỏa | Viêm Dũng | Viêm Dũng Nhi (`dat_nung_non`) | Ngũ Kiếm Tề Phi | deep pine #1F3D36 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\dat_nung_non.txt` |
| Hỏa | Hỏa Cung | Hỏa Cung Nhi (`kim_su_1`) | Hỏa Tiễn Phá Không | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\kim_su_1.txt` |
| Hỏa | Hỏa Cung | Hỏa Cung (`kim_su_2`) | Hỏa Tiễn Phá Không | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\kim_su_2.txt` |
| Hỏa | Hỏa Sơn Long | Hỏa Sơn Long (`nui_lua_1`) | Vạn Viêm Truy Kích | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\nui_lua_1.txt` |
| Hỏa | Hỏa Sơn Long | Hỏa Sơn Thú (`nui_lua_2`) | Vạn Viêm Truy Kích | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\nui_lua_2.txt` |
| Hỏa | Hỏa Sơn Long | Hỏa Sơn Nhi (`nui_lua_non`) | Vạn Viêm Truy Kích | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\nui_lua_non.txt` |
| Hỏa | Hỏa Quy | Hỏa Quy (`rua_lua_1`) | Sừng Tụ Hỏa Cầu | deep forest green #24432C | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\rua_lua_1.txt` |
| Hỏa | Hỏa Quy | Hỏa Quy Con (`rua_lua_non`) | Sừng Tụ Hỏa Cầu | deep forest green #24432C | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\rua_lua_non.txt` |
| Hỏa | Nham Thần | Nham Con (`nham_than_1`) | Cầu Lửa Lăn | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\nham_than_1.txt` |
| Hỏa | Nham Thần | Nham Thần (`nham_than_2`) | Cầu Lửa Lăn | deep magenta #5A1F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\nham_than_2.txt` |
| Hỏa | Tiểu Quỷ Lava | Tiểu Quỷ Lava (`quy_lava_1`) | Giáo Nham Giáng Thế | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_lava_1.txt` |
| Hỏa | Tiểu Quỷ Lava | Hiệp Sĩ Dung Nham (`quy_lava_2`) | Giáo Nham Giáng Thế | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_lava_2.txt` |
| Thổ | Tê Thiềm | Tê Thiềm Nhi (`thu_da_1`) | Lăn Nện | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thu_da_1.txt` |
| Thổ | Tê Thiềm | Tê Thiềm (`thu_da_2`) | Lăn Nện | deep sapphire #1D3466 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thu_da_2.txt` |
| Thổ | Thiên Thạch Thú | Thiên Thạch Thú (`tinh_hach_1`) | Quả Cầu Thiên Thạch | deep plum #4A2448 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tinh_hach_1.txt` |
| Thổ | Thiên Thạch Thú | Thiên Thạch Thú Non (`tinh_hach_non`) | Quả Cầu Thiên Thạch | deep plum #4A2448 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\tinh_hach_non.txt` |
| Thổ | Thổ Tinh | Thổ Tinh (`thach_de_1`) | Hằng Tinh Diệt | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thach_de_1.txt` |
| Thổ | Thổ Tinh | Tiểu Thổ Tinh (`thach_de_non`) | Hằng Tinh Diệt | deep petrol blue #1F3F4F | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\thach_de_non.txt` |
| Thổ | Cổ Vương | Cổ Vương Nhi (`hat_de_1`) | Thần Trụ Giáng Thế | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hat_de_1.txt` |
| Thổ | Cổ Vương | Cổ Vương (`hat_de_2`) | Thần Trụ Giáng Thế | deep indigo #2A2F63 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\hat_de_2.txt` |
| Thổ | Sa Long | Sa Long (`rong_cat_1`) | Cột Sa Thạch | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\rong_cat_1.txt` |
| Thổ | Sa Long | Sa Long Nhi (`rong_cat_non`) | Cột Sa Thạch | deep dark teal #1E4A48 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\rong_cat_non.txt` |
| Thổ | Bùn Ngoạm | Bùn Ngoạm (`quai_bun_1`) | Nuốt Chửng | deep pine #1F3D36 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quai_bun_1.txt` |
| Thổ | Bùn Ngoạm | Bùn Ngoạm Nhi (`quai_bun_non`) | Nuốt Chửng | deep pine #1F3D36 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quai_bun_non.txt` |
| Thổ | Sa Tích | Sa Tích Nhi (`than_lan_cat_1`) | Lốc Cát | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\than_lan_cat_1.txt` |
| Thổ | Sa Tích | Sa Tích (`than_lan_cat_2`) | Lốc Cát | deep charcoal blue #2B3340 | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\than_lan_cat_2.txt` |
| Thổ | Sơn Viên | Sơn Viên (`quy_nui_1`) | Cự Thạch | deep forest green #24432C | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_nui_1.txt` |
| Thổ | Sơn Viên | Sơn Viên Nhi (`quy_nui_non`) | Cự Thạch | deep forest green #24432C | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\quy_nui_non.txt` |
| Thổ | Sa Trùng | Sa Trùng (`sau_dat_1`) | Miệng Sa Mạc | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\sau_dat_1.txt` |
| Thổ | Sa Trùng | Sa Trùng Nhi (`sau_dat_non`) | Miệng Sa Mạc | deep stormy violet #3B2D5E | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\sau_dat_non.txt` |
| Thổ | Sọ Thạch | Sọ Thạch Nhi (`so_thach_1`) | Địa Chấn Tinh Thể | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\so_thach_1.txt` |
| Thổ | Sọ Thạch | Sọ Thạch (`so_thach_2`) | Địa Chấn Tinh Thể | deep navy blue #22345A | `C:\Atomik\PokiWar\ArtGen\Heroes\banner_ult\gui_gpt\so_thach_2.txt` |

## Cách kiểm

- Tướng to bên trái, quay phải, đầu cao ~300–400 px, đỉnh đầu trong cửa sổ; đúng thiết kế (màu, mào, tai, vệt, số chi), không thêm thứ con gốc không có.
- Biểu cảm "chiến", dáng tung chiêu có lực; chiêu bùng ra quét sang phải, đúng chiêu trong game.
- Vùng chữ (x 640..1470, y 390..670) yên: nền + vệt tốc độ, không mặt, không mảng trắng lớn.
- Bốn góc cửa sổ không có thứ quan trọng (dải xiên, phe địch lật gương).
- Nét mực nâu rung, vân chì sáp rõ; tô phẳng, không bóng, không ánh sáng, không quầng; một chấm sáng trong mắt. Không chữ.

## Câu sửa nhanh (gen.py --note "...")

- "Bigger hero: the head must be about 380 px tall inside the window."
- "Keep the middle of the right half calm: move the big effect shapes to the top and bottom edges."
- "Keep the design of image 1 exactly: same face, eyes and markings; remove the added details."
- "Dark-brown wobbly outline and visible crayon grain, not a clean vector look."
- "Flat colours only: remove every shadow, highlight and glow."
- "The hero must face the viewer's right."
