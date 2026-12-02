# Tranh thẻ riêng của tướng: gói gửi GPT

Người dùng 2026-12-02: gen tranh riêng cho 3 thẻ của mỗi tướng (Chiêu, Tuyệt kỹ, Bị động), một dạng mỗi tướng (dạng mang tên chính).
Mỗi tướng một file prompt: GPT tự mở ảnh mẫu ghi trong file và tự lưu ảnh vào `ArtGen/Cards/rieng/tai_ve/<mã tướng>.png`.
Claude chạy `py -3 -I ArtGen/Cards/rieng/chay.py` (Codex song song, hết hạn mức thì Magnific), soi, rồi `cat.py`, `chep_vao_game.py`.

## Ảnh mẫu trông thế nào

- image 1: chân dung tướng trong game (`ArtGen/Heroes/the_tuong/mau/<dạng>_game.png`, 820 × 1024, nền trắng, đứng toàn thân).
- image 2: `ArtGen/Cards/tai_ve/luot_01_2.png` (1536 × 1024, nền trắng): tấm 9 tranh thẻ chung đã duyệt, để giữ nét và bộ ký hiệu.
- image 3: `ArtGen/Cards/rieng/gui_gpt/bo_cuc_3.png` (1536 × 1024, nền trắng): 3 ô xám 704 × 440 đánh số 1–3 (hai ô trên, một ô dưới giữa).

## Cách kiểm

- Đủ 3 ô đúng chỗ, mỗi ô có viền mực, khe trắng giữa các ô; ô 1 Chiêu, ô 2 Tuyệt kỹ, ô 3 Bị động.
- Tướng đúng thiết kế ảnh 1 (đầu, mặt, sừng / tai, màu, vũ khí, số chi), không thêm đồ.
- Nhìn là đoán được thẻ làm gì: đòn đánh trúng hình nộm rơm, cháy = lửa cam trên hình nộm, choáng = sao vàng, giảm thủ = khiên nứt + mũi tên đỏ, giảm sát thương nhận = khiên xanh / bong bóng, hồi = tim + dấu cộng xanh.
- Tuyệt kỹ hoành tráng hơn Chiêu.
- Không chữ, không số; không bóng đổ, không quầng sáng, không bóng loáng; tô phẳng.

## Câu sửa nhanh (gửi GPT kèm file prompt)

- Lệch ô: `Same pictures, but put each one exactly inside its rectangle from image 3, with white gutters between them.`
- Tướng sai hình: `Same pictures, but the hero must look exactly like image 1 (same head, face, colours, weapon); change only the pose.`
- Bóng, sáng: `Same pictures, but flat colours only: no shading, no glow, no shine spots, no drop shadows.`
- Nhỏ, rối: `Same pictures, but make the hero and the effect bigger and simpler, readable at 272 x 170 px.`

## File prompt (50 tướng)

| Tướng | Hệ | Dạng | File prompt | Lưu vào |
|---|---|---|---|---|
| Tiểu Quỷ Lava | hoa | quy_lava_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\su_tu_lua.txt` | `tai_ve/su_tu_lua.png` |
| Hỏa Nhãn | hoa | hoa_nhan_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\hoa_nhan.txt` | `tai_ve/hoa_nhan.png` |
| Hỏa Cung | hoa | kim_su_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\kim_su.txt` | `tai_ve/kim_su.png` |
| Nham Thần | hoa | nham_than_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\nham_than.txt` | `tai_ve/nham_than.png` |
| Viêm Sư | hoa | phap_lua_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\hong_lien.txt` | `tai_ve/hong_lien.png` |
| Viêm Đao | hoa | quy_dao_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\giap_long.txt` | `tai_ve/giap_long.png` |
| Viêm Dũng | hoa | dat_nung_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\huyen_viem.txt` | `tai_ve/huyen_viem.png` |
| Bạch Viêm Hổ | hoa | hoa_ho_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\hoa_tinh.txt` | `tai_ve/hoa_tinh.png` |
| Hỏa Sơn Long | hoa | nui_lua_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\lan_hoa.txt` | `tai_ve/lan_hoa.png` |
| Hỏa Quy | hoa | rua_lua_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\nguu_quyen.txt` | `tai_ve/nguu_quyen.png` |
| Thạch Giải | thuy | thach_giai_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\thach_giai.txt` | `tai_ve/thach_giai.png` |
| Hải Đăng | thuy | ca_den_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\ca_den.txt` | `tai_ve/ca_den.png` |
| Tí Tách | thuy | ti_tach_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\ti_tach.txt` | `tai_ve/ti_tach.png` |
| Hải Long Tam Thủ | thuy | hai_long_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\hai_long.txt` | `tai_ve/hai_long.png` |
| Hàn Ngạc Vương | thuy | han_ngac_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\han_ngac.txt` | `tai_ve/han_ngac.png` |
| Sò Ngoạm | thuy | ha_ba_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\ha_ba.txt` | `tai_ve/ha_ba.png` |
| Bát Trảo | thuy | so_ngoc_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\so_ngoc.txt` | `tai_ve/so_ngoc.png` |
| Giông Bão | thuy | giong_bao_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\giong_bao.txt` | `tai_ve/giong_bao.png` |
| Uyên Xà | thuy | uyen_xa_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\uyen_xa.txt` | `tai_ve/uyen_xa.png` |
| Thôn Kình | thuy | lien_kinh_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\lien_kinh.txt` | `tai_ve/lien_kinh.png` |
| Cầu Gai | moc | tien_la_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\tien_la.txt` | `tai_ve/tien_la.png` |
| Mầm Ú | moc | mam_u_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\mam_u.txt` | `tai_ve/mam_u.png` |
| Gạc Đá | moc | gac_da_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\gac_da.txt` | `tai_ve/gac_da.png` |
| Lộc Phong | moc | bom_la_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\bom_la.txt` | `tai_ve/bom_la.png` |
| Lâm Tượng | moc | phong_linh_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\phong_linh.txt` | `tai_ve/phong_linh.png` |
| Linh Điểu | moc | gio_loc_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\gio_loc.txt` | `tai_ve/gio_loc.png` |
| Long Vuốt | moc | long_vuot_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\long_vuot.txt` | `tai_ve/long_vuot.png` |
| Voọc Tướng | moc | tho_hoang_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\tho_hoang.txt` | `tai_ve/tho_hoang.png` |
| Giác Mộc | moc | giac_moc_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\moc_tinh.txt` | `tai_ve/moc_tinh.png` |
| Thanh Long | moc | moc_vuong_d2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\thanh_long.txt` | `tai_ve/thanh_long.png` |
| Thiết Tinh | kim | tinh_sat_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\bo_cap.txt` | `tai_ve/bo_cap.png` |
| Thiết Khoáng | kim | quang_sat_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\bo_ngua.txt` | `tai_ve/bo_ngua.png` |
| Thiết Vệ | kim | chien_sat_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\doc_giac.txt` | `tai_ve/doc_giac.png` |
| Thiết Cưa | kim | cua_xich_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\phi_thuong.txt` | `tai_ve/phi_thuong.png` |
| Quỷ Xích | kim | quy_xich_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\khien_bac.txt` | `tai_ve/khien_bac.png` |
| Sói Giáp | kim | soi_giap_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\chien_than.txt` | `tai_ve/chien_than.png` |
| Thần Cơ | kim | robot_co_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\thiet_phu.txt` | `tai_ve/thiet_phu.png` |
| Vong Kỵ | kim | ky_nguyen_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\tam_kiem.txt` | `tai_ve/tam_kiem.png` |
| Pháo Giáp | kim | thu_phao_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\ung_thep.txt` | `tai_ve/ung_thep.png` |
| Nhật Vương | kim | vua_may_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\kim_nghe.txt` | `tai_ve/kim_nghe.png` |
| Sọ Thạch | tho | so_thach_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\thach_nhan.txt` | `tai_ve/thach_nhan.png` |
| Sa Tích | tho | than_lan_cat_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\lung_vuong.txt` | `tai_ve/lung_vuong.png` |
| Tê Thiềm | tho | thu_da_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\cao_da.txt` | `tai_ve/cao_da.png` |
| Sa Long | tho | rong_cat_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\ho_khoan.txt` | `tai_ve/ho_khoan.png` |
| Sơn Viên | tho | quy_nui_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\phu_van.txt` | `tai_ve/phu_van.png` |
| Cổ Vương | tho | hat_de_2 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\hat_de.txt` | `tai_ve/hat_de.png` |
| Sa Trùng | tho | sau_dat_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\rua_nui.txt` | `tai_ve/rua_nui.png` |
| Bùn Ngoạm | tho | quai_bun_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\ho_kim_cuong.txt` | `tai_ve/ho_kim_cuong.png` |
| Thiên Thạch Thú | tho | tinh_hach_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\cu_phu.txt` | `tai_ve/cu_phu.png` |
| Thổ Tinh | tho | thach_de_1 | `C:\Atomik\PokiWar\ArtGen\Cards\rieng\gui_gpt\giap_nham.txt` | `tai_ve/giap_nham.png` |
