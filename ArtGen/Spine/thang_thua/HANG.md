# Hàng đợi clip thắng / thua (Claude chính cập nhật; 2026-12-04)

Người dùng: "xong được con nào mở tôi xem con đấy" → tướng xong thì `py -3 -I lam_trang.py mở`. "Tí Tách ổn rồi, chép vào game đi, chia
nhiều agent hơn làm liên tục" → ~8 agent rig chạy cùng lúc, xong con nào giao con kế. Người dùng (sau Sọ Thạch): "làm xong cứ chép vào game hết, tôi vào game duyệt sau" → agent nộp vào ra/, Claude chính chép ngay bằng `py -3 -I chep_vao_game.py <dạng...>` (kiểm Assets chưa đổi sau lúc ghép) rồi refresh Unity, không chờ duyệt. Trước đó: duyệt xong mới chép `ra/<dạng>.atomik` vào Assets
(đè đúng file `Assets/03 Art/Heroes/{Resources|Forms}/<dạng>/<dạng>.atomik`, kiểm Assets chưa đổi sau lúc ghép).

Người dùng (2026-12-04, sau Gạc Đá): "làm được tầm 25 tướng thì dừng (mỗi đảo 5 tướng)" → chỉ làm 5 tướng đầu mỗi đảo theo thứ tự
ải (ải 1, 5, 10, 15, 20 trong stages.json). Còn lại ghi DỪNG (ngoài 25): không giao. Thứ tự giao nốt: cao_da, ho_khoan, nham_than,
nguu_quyen, so_ngoc, khien_bac, phong_linh, phu_van.

Người dùng (sau khi xem 24 con đợt 1): "lỗi, làm tiếp 25 con tiếp theo, chia 25 agent" → đợt 2 giao một lượt 25 agent; lỗi giáo gãy
(Tiểu Quỷ Lava) và cổ / hàm (Sa Long) giao lại agent cũ sửa.

Trạng thái: đang làm / chờ duyệt / ĐÃ VÀO GAME / lỗi.

| # | Tướng | Mã | Dạng | Trạng thái |
|---|---|---|---|---|
| 1 | Tí Tách | ti_tach | ti_tach_1, ti_tach_2 | ĐÃ VÀO GAME |
| 2 | Tiểu Quỷ Lava | su_tu_lua | quy_lava_1, quy_lava_2 | ĐÃ VÀO GAME (giáo cầm ở tâm găng + vẽ trên tay, mọi clip; bản cũ sao lưu ở scratchpad\bak\quy_lava_giao) |
| 3 | Thiết Tinh | bo_cap | tinh_sat_1, tinh_sat_2 | ĐÃ VÀO GAME |
| 4 | Cầu Gai | tien_la | tien_la_1, tien_la_2 | ĐÃ VÀO GAME |
| 5 | Sọ Thạch | thach_nhan | so_thach_1, so_thach_2 | ĐÃ VÀO GAME |
| 6 | Thiết Vệ | doc_giac | chien_sat_1, chien_sat_2 | ĐÃ VÀO GAME |
| 7 | Mầm Ú | mam_u | mam_u_1, mam_u_2, mam_u_3 | ĐÃ VÀO GAME |
| 8 | Thạch Giải | thach_giai | thach_giai_1, thach_giai_2 | ĐÃ VÀO GAME |
| 9 | Hỏa Nhãn | hoa_nhan | hoa_nhan_1, hoa_nhan_2 | ĐÃ VÀO GAME |
| 10 | Sa Tích | lung_vuong | than_lan_cat_1, than_lan_cat_2 | ĐÃ VÀO GAME |
| 11 | Thiết Khoáng | bo_ngua | quang_sat_1, quang_sat_2 | ĐÃ VÀO GAME |
| 12 | Thiết Cưa | phi_thuong | cua_xich_1, cua_xich_2 | ĐÃ VÀO GAME |
| 13 | Gạc Đá | gac_da | gac_da_1, gac_da_2 | ĐÃ VÀO GAME |
| 14 | Lộc Phong | bom_la | bom_la_1, bom_la_2 | ĐÃ VÀO GAME |
| 15 | Hải Đăng | ca_den | ca_den_1, ca_den_2 | ĐÃ VÀO GAME |
| 16 | Sò Ngoạm | ha_ba | ha_ba_1, ha_ba_2 | ĐÃ VÀO GAME |
| 17 | Hỏa Cung | kim_su | kim_su_1, kim_su_2 | ĐÃ VÀO GAME |
| 18 | Nham Thần | nham_than | nham_than_1, nham_than_2 | ĐÃ VÀO GAME |
| 19 | Tê Thiềm | cao_da | thu_da_1, thu_da_2 | ĐÃ VÀO GAME |
| 20 | Sa Long | ho_khoan | rong_cat_non, rong_cat_1 | ĐÃ VÀO GAME |
| 21 | Quỷ Xích | khien_bac | quy_xich_1, quy_xich_2 | ĐÃ VÀO GAME |
| 22 | Sói Giáp | chien_than | soi_giap_1, soi_giap_2 | ĐÃ VÀO GAME |
| 23 | Lâm Tượng | phong_linh | phong_linh_1, phong_linh_2 | ĐÃ VÀO GAME |
| 24 | Linh Điểu | gio_loc | gio_loc_1, gio_loc_2 | ĐÃ VÀO GAME |
| 25 | Bát Trảo | so_ngoc | so_ngoc_1, so_ngoc_2 | ĐÃ VÀO GAME |
| 26 | Giông Bão | giong_bao | giong_bao_1, giong_bao_2 | ĐÃ VÀO GAME |
| 27 | Viêm Sư | hong_lien | phap_lua_non, phap_lua_1 | ĐÃ VÀO GAME |
| 28 | Hỏa Quy | nguu_quyen | rua_lua_non, rua_lua_1 | ĐÃ VÀO GAME |
| 29 | Sơn Viên | phu_van | quy_nui_non, quy_nui_1 | ĐÃ VÀO GAME |
| 30 | Cổ Vương | hat_de | hat_de_1, hat_de_2 | ĐÃ VÀO GAME |
| 31 | Thần Cơ | thiet_phu | robot_co_1, robot_co_2 | ĐÃ VÀO GAME |
| 32 | Vong Kỵ | tam_kiem | ky_nguyen_1, ky_nguyen_2 | ĐÃ VÀO GAME (kiếm xoay trong tay lúc thắng, chống ngược lúc thua: chờ người dùng duyệt) |
| 33 | Pháo Giáp | ung_thep | thu_phao_1, thu_phao_2 | ĐÃ VÀO GAME |
| 34 | Long Vuốt | long_vuot | long_vuot_1, long_vuot_2 | ĐÃ VÀO GAME |
| 35 | Voọc Tướng | tho_hoang | tho_hoang_1, tho_hoang_2 | ĐÃ VÀO GAME (win hất kiếm rời tay 0,4 s rồi bắt lại: chờ người dùng duyệt) |
| 36 | Giác Mộc | moc_tinh | giac_moc_1, giac_moc_2 | ĐÃ VÀO GAME |
| 37 | Hàn Ngạc | han_ngac | han_ngac_1, han_ngac_2 | ĐÃ VÀO GAME |
| 38 | Uyên Xà | uyen_xa | uyen_xa_1, uyen_xa_2 | ĐÃ VÀO GAME |
| 39 | Thôn Kình | lien_kinh | lien_kinh_1, lien_kinh_2 | ĐÃ VÀO GAME |
| 40 | Viêm Đao | giap_long | quy_dao_non, quy_dao_1 | ĐÃ VÀO GAME |
| 41 | Viêm Dũng | huyen_viem | dat_nung_non, dat_nung_1 | ĐÃ VÀO GAME |
| 42 | Bạch Viêm Hổ | hoa_tinh | hoa_ho_non, hoa_ho_1 | ĐÃ VÀO GAME |
| 43 | Sa Trùng | rua_nui | sau_dat_non, sau_dat_1 | ĐÃ VÀO GAME |
| 44 | Bùn Ngoạm | ho_kim_cuong | quai_bun_non, quai_bun_1 | ĐÃ VÀO GAME |
| 45 | Thiên Thạch Thú | cu_phu | tinh_hach_non, tinh_hach_1 | ĐÃ VÀO GAME |
| 46 | Nhật Vương | kim_nghe | vua_may_1, vua_may_2 | ĐÃ VÀO GAME |
| 47 | Thanh Long | thanh_long | moc_vuong_d1, moc_vuong_d2, moc_vuong_1 | ĐÃ VÀO GAME |
| 48 | Hải Long | hai_long | hai_long_1, hai_long_2, hai_long_3 | ĐÃ VÀO GAME |
| 49 | Hỏa Sơn Long | lan_hoa | nui_lua_non, nui_lua_2, nui_lua_1 | ĐÃ VÀO GAME |
| 50 | Thổ Tinh | giap_nham | thach_de_non, thach_de_1 | ĐÃ VÀO GAME |
