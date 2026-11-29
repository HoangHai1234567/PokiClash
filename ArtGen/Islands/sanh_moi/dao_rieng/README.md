# Đảo sảnh rời, ít chi tiết (2026-11-29)

Người dùng: đảo ở màn sảnh "concept ổn nhưng quá nhiều chi tiết gây loạn mắt", gen lại từng đảo, cùng style và concept, ít chi tiết hơn,
"giữ layout như ảnh gốc nhưng gen tách từng đảo ra rồi đặt chúng sát nhau, thậm chí đè lên nhau không sao, set layer trên dưới cho logic",
giữ phần động (bảng tên, tuyết...). Bản 1 (gen/<hệ>_1, đảo tròn đơn giản, xếp xa nhau) bị chê; bản 2 (gen/<hệ>_2) đang dùng.

## Quy trình

| Bước | Script / việc | Ra |
|---|---|---|
| 1 | `dung_mau.py <hệ> <tỉ lệ> v2`: đảo cũ (cắt từ tranh liền) đặt lên biển phẳng #06DEFC | `mau/mau_<hệ>_v2.png`, `mau/mau_meta.json` |
| 2 | Magnific GPT 2.6 2k high (175 credit), project PokiWar, prompt `prompt_v2.txt`: vẽ lại TẠI CHỖ, chi tiết vừa | `gen/<hệ>_2.png` |
| 3 | `xep_sat.py`: khớp ECC về toạ độ world_map 2048 x 3592, lớp hoa → kim → tho → moc → thuy, xén viền bọt nằm trên đất đảo dưới | `cat_v2/<hệ>_xep.png`, `cat_v2/xep.json`, `xem_xep_sat.jpg` |
| 4 | `dua_vao_sanh.py`: sao lưu bản cũ vào `cu/` (một lần), ghi ảnh đảo (Thủy kèm thuyền, san hô cắt từ ảnh cũ), world_map.png, quầng mốc, hub_map.json "islands" (thứ tự = lớp vẽ), phần động + đèn quầng của island_anim.json | Assets/03 Art/Islands |
| 5 | `../may_mem_sanh.py --rieng --ghi`: mây vành + mây che theo phần nhìn thấy của từng đảo | hub_map.json |
| 6 | `../nuoc_dong.py`: nước chảy (thác Hỏa, 2 thác Mộc, thác Thủy), bọt chân thác, lấp lánh, rồi easter egg (`../trung_sanh/trung_sanh.py`) | sanh_nuoc_*, Baked/Islands/Resources/*_hc, island_anim.json |
| 7 | `../den_dem.py`: chỗ phát sáng ban đêm (chỉ phần nhìn thấy), đuốc | sanh_phat_*, hub_night.json |
| 8 | `tuyet_moi.py` (đệm ảnh) → GPT 2.6 1k high vẽ lại có tuyết (95 credit, prompt trong script) → `ArtGen/Seasons/noel/tach_tuyet.py hoa moc tho thuy` → `xuat_noel.py` | Seasons/Resources/Seasons/noel/tuyet_* |
| 9 | Unity: menu `PokiClash/Prefab/Sảnh và đảo/Đảo sảnh rời: thay ảnh đảo` (Editor/HubIslandSwapMenu.cs): vá Hub.prefab tại chỗ, gọi đèn đêm + mây mềm | Hub.prefab |

Toạ độ phần động, nước, đèn, easter egg ghi theo ảnh nới 1024 x 1796 (= world_map / 2). `luoi.py` kẻ lưới toạ độ để đo.

## Lưu ý

- `build_sanh.py` (tranh liền cũ) dừng khi hub_map.json có `"layered": true`; muốn về bản cũ: `--tranh-lien` (và chép lại `cu/`).
- Sửa ảnh một đảo thì chạy lại từ bước 3 (hoặc 4), rồi 5 → 9; lớp tuyết của đảo đó phải gen lại (khớp từng nét).
- Xoáy nước vẽ cũ đã bỏ: phần động `whirlpool` (hình xoáy quay, đặc) ở biển phải đồi Thủy; easter egg e_xoay ở đó.
- Bến tàu: cầu tàu Thủy và tháp cầu Hỏa trong hình mới trùng chỗ cũ, giữ toạ độ của ShipBuild.cs.
- `gen/cau_1.png` (4 cầu treo, nền trong suốt) chưa dùng: các đảo giáp nhau, Thủy tự vẽ cầu thang lên.
