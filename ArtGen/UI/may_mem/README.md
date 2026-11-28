# Mây mềm (2026-11-28)

Người dùng: "phần mây đang bị quá nhiều và outline quá đậm, học mây kiểu này [ref_may_mem.png], làm nó to hơn, ít mây đi, bỏ outline đậm và làm nó mềm mại hơn".

- `ve_may.py [--xuat]`: vẽ 4 dáng mây (ruột trắng, viền xám nhạt 6 px / 1024, nét cong ở khe, vân giấy rất nhẹ, không bóng) → `Assets/03 Art/Islands/may_mem_1..4.png`; hai nửa màn mây chuyển scene → `Assets/03 Art/Kit/may_chuyen_trai.png`, `may_chuyen_phai.png` (cùng chiều, khối bên trái; CloudCover lật nửa phải). Tờ soi `xem_may.png`, `xem_chuyen.png`.
- `xem_dai_tau.py`: dựng lại dải mây chuyến tàu (ShipVoyage.Build / Side) ngoài Unity, soát cỡ, mật độ, khoảng trống quanh tàu → `xem_dai_tau.png`.
- Sảnh: `ArtGen/Islands/sanh_moi/may_mem_sanh.py --ghi` sinh lại vành mây + mây che đảo trong `hub_map.json` (tờ soi trước / sau `xem_may_mem.png`, `xem_may_mem_che.png`).
- Unity: menu `PokiClash/Prefab/Sảnh và đảo/Mây mềm: vành sảnh, Nhà, Casino, chuyến tàu` (Editor/MayMemMenu.cs) vá ChuyenTau, Hub, Home, Casino tại chỗ.

Tông đậm nhạt: mỗi đám một tông ở màu Image (1 / 0,955 / 0,91; đám xám là lớp trước, vẽ sau). DayNight, ShipVoyage nhân màu giờ lên tông đó, nên ảnh chỉ cần một tông trắng.

Số đám: chuyến tàu 96 → ~21 trên màn dọc (prefab 32), sảnh vành 506 → 149, mây che đảo 198 → 60 (đã soát kín đảo), Nhà 150 → 46, Casino 46 → 14.
