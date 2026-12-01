# Bộ UI PokiClash (bản web để duyệt)

Mỗi thành phần UI của game có một trang demo, cấu trúc giống repo [sakuga-vfx](https://github.com/finktheartist/sakuga-vfx):
một trang gallery, mỗi thành phần một thư mục có `index.html` và một file JS tự chứa thành phần đó. Người dùng duyệt từng thành phần
trên web, duyệt xong mới làm vào Unity.

## Mở

- Không cần build. Phục vụ thư mục `Web/` rồi mở `/sakuga_kit/`:
  - server Vite của dự án (`chay_web.bat`, cổng 5180): `http://localhost:5180/sakuga_kit/`;
  - hoặc `py -3 -m http.server 5190` trong `Web/`: `http://localhost:5190/sakuga_kit/`.
- Thanh trên mỗi trang: bật tiếng, chạy chậm ×4 để soi từng nhịp, tắt hiệu ứng.

## Cấu trúc

- `index.html`: gallery, trạng thái từng thành phần (chờ duyệt / đã duyệt / chưa làm).
- `quy-chuan/`: luật chung (màu, 3 bậc viền, bo góc, khối, không bóng, vân sáp, chữ, lò xo, chữ tượng thanh, tiếng).
- Mỗi thành phần một thư mục (file JS tự chứa + `index.html` demo có bảng thông số):
  - `nut/` `<poki-nut>` (đã duyệt 2026-12-02, tiếng BAM! = bản 1);
  - `khung/` `<poki-khung>`, `<poki-hop>`; `tab/` `<poki-tab>`; `cong-tac/` `<poki-cong-tac>` (43 khung đã đổi màu, `assets/khung/`);
  - `thanh-truot/` `<poki-thanh-truot>`; `chon/` `<poki-radio>`, `<poki-danh-dau>`; `thanh/` `<poki-tien-do>`, `<poki-thanh>`;
  - `chip/` `<poki-chip>`, `<poki-cap>`; `thong-bao/` `<poki-thong-bao>`, `<poki-goi-y>`; `sao/` `<poki-sao>`, `<poki-nhan>`, `<poki-cham>`;
  - `o/` `<poki-the>`, `<poki-o-tuong>`, `<poki-o-thuong>`;
  - `vat/` `<poki-vat>`: vật bấm được trên bản đồ (đảo, công trình, tàu…), tiếng + nhún nhẹ từ chân vật (người dùng dặn 2026-12-02).
  - Thứ tự nạp: `core/poki-core.js`, `core/am.js`, rồi `nut/nut.js` (nhiều thành phần dùng nút), rồi thành phần, cuối cùng `core/trang.js`.
- `man/<tên>/`: màn ghép từ thành phần (`man/cai-dat/` có ảnh màn hiện tại trong game để so).
- `core/poki-core.js`: lõi Sakuga (lò xo, lớp hiệu ứng, chữ), chuyển từ `core.js` của repo, giữ số; lớp áo theo bản Unity
  (`Assets/01 Script/UI/Kit/Sakuga/SakugaFx.cs`). Cỡ ghi theo đơn vị UI của khung 1080; `--u` = số px CSS cho 1 đơn vị.
- `core/kit.css`: token (màu, viền, vân sáp, phông) + khung trang demo.
- `core/am.js`: bảng tiếng (thao tác → tiếng), `play(thao_tác, { rate })`. Dòng có cờ `tam` là tiếng chưa chốt.
  `assets/sfx/ui_bam.mp3` gen Magnific (PokiWar) 2026-12-02, người dùng chọn bản 1; 4 bản thử còn ở `assets/sfx/thu_bam/`.
- `core/trang.js`: thanh trên của trang demo (không thuộc bộ UI).
- `assets/`: phông, chữ tượng thanh, tiếng, icon, chép từ `Assets/` (nguồn vẫn là bản trong Unity).

## Giấy phép

Chuyển động, hiệu ứng, khung công tắc học / chép từ sakuga-vfx (Justin Finkelman, MIT): `LICENSE_sakuga-vfx.txt`.
