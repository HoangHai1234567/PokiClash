# Sửa đứt gáy Hải Long dạng 1 (hai_long_1), 2026-11-29

**Lỗi:** mảnh đầu `hk/lai_head_k` (cắt lai từ concept) ôm luôn dải gáy có vây chạy xuống cổ, nhưng dải đó buộc 100% vào xương
đầu `hk`. Cổ `cck/lai_neck_k` buộc vào chuỗi `nk6..nk13`. Khi cổ uốn (idle, attack, cast, appear, die), dải gáy đi theo đầu,
tách khỏi cổ, nên hở vệt trắng chéo trên cổ.

**Sửa (chỉ trọng số, không vẽ lại):** đỉnh lưới đầu nằm dưới đường ranh xiên từ góc cằm (-40, 395) tới chân bờm lấy trọng số
của mép cổ ngay cạnh (nội suy từ 8 đỉnh cổ gần nhất), chuyển mượt về trọng số cũ trong dải chuyển tiếp (D0=-10, D1=90 px quanh
đường ranh), giảm dần theo chiều ngang về phía hàm (XA=-45, XB=70). Kết quả: 231 đỉnh, 877 -> 1225 ảnh hưởng.
`truoc_sau.png`: hàng trên là bản gốc, hàng dưới là bản sửa (idle 2.33, idle 1.6, attack 0.46, cast 1.83, die 1.14, appear 2.74).

**Đưa vào game** (AtomSpine, chỉ thay trọng số của một lưới, atlas, khối game và clip giữ nguyên từng byte):

```
atom import atomik "Assets/03 Art/Heroes/Forms/hai_long_1/hai_long_1.atomik" <proj>
atom do -p <proj> -f fix_gay.ops
atom export atomik -p <proj> --merge-into "Assets/03 Art/Heroes/Forms/hai_long_1/hai_long_1.atomik" --att hk/lai_head_k
```

Sinh lại `fix_gay.ops` với bộ số khác: `MODE=line XB=70 D1=90 py -3 -I sinh_ops.py` (đọc `head_full.json`, `neck_full.json`,
`world_setup.json` là bản dump `atom q att ... full --json` / `atom q world setup --json` của file game trước khi sửa;
`phan_tich.py` vẽ `phan_tich.png` để xem vùng). Biến môi trường bị `-I` bỏ qua thì sửa mặc định trong `sinh_ops.py`.

## Lần 2 (cùng ngày): vẽ bù ảnh cổ

Người dùng soi video thấy còn (1) khe hở dưới cằm, (2) sát mặt nước phía lưng lộ một đoạn lưng trơn không vây bị cắt.

- (1) ảnh cổ có một dải xanh rời ở mép trên, cách thân cổ một khe trong suốt 4–8 px không có lưới; đầu nhấc lên thì lộ khe,
  viền sticker tô thành vệt trắng.
- (2) mảnh cổ cắt từ concept hết vây ở y≈170 (thế giới), mặt nạ `cat` cắt thân ở y=112; ở concept dải đó do con sóng cuộn
  lớn che, rig dùng sóng nhỏ nên lộ.

**Sửa (Paint AtomSpine, `ve_co.ops`):** nhân bản dải vây một nhịp (hàng 216..261, cột 0..131, bỏ góc có viền bụng) thành 3
lớp dời (13, 44)·k nằm dưới lớp gốc; xoá nét cong sóng của concept ở chân vây gốc; lớp xanh `89EBC8` lót khe dưới cằm. Rồi
`att.remesh cck lai_neck_k edge=8 inner=13 maxVerts=900` (511 -> 737 đỉnh; phần mới lấy trọng số khuếch tán từ lưới cũ quanh nó).
`truoc_sau_lan2.png`: hàng 1, 3 là bản lần 1; hàng 2, 4 là bản lần 2 (idle 1.6, idle 2.33, attack .46, attack .69, cast 1.83,
die 1.14 / appear 2.74, appear 3.4, hit .46, skill .91, walk .4, evolve .4).

**Đưa vào game** (chỉ thay lưới + điểm ảnh của `cck/lai_neck_k`, atlas bảng 256 màu giữ nguyên bảng màu, 693 -> 707 KB):

```
atom import atomik "Assets/03 Art/Heroes/Forms/hai_long_1/hai_long_1.atomik" <proj>
atom paint -p <proj> -f ve_co.ops
atom do -p <proj> "att.remesh cck lai_neck_k edge=8 inner=13 maxVerts=900"
atom export atomik -p <proj> --merge-into "Assets/03 Art/Heroes/Forms/hai_long_1/hai_long_1.atomik" --mesh-att cck/lai_neck_k
```

(Lần 1 phải chạy trước nếu dựng lại từ bản gốc: `fix_gay.ops` + `--att hk/lai_head_k`.)

**Còn lại:**
- die (đầu ngửa ~90°): chân bờm hơi kéo thành vệt sọc trong dải chuyển tiếp.
- attack lúc lao tới (~0,3 s): mép cắt dưới cổ họng (sát ngay dưới mắt) hơi hở khỏi đỉnh cổ; lúc chồm cao nhất lộ mép dưới
  cùng của ô ảnh cổ (ô atlas chỉ cao tới đó; kéo dài thêm cần đóng gói lại atlas).
- Dựng lại bằng `tm10.py rig 1` rồi `vao_game.py` sẽ MẤT cả hai lần sửa (bộ dựng vẫn gán dải gáy cho mảnh đầu, cổ cắt ở mặt
  nước concept). Khi đó chạy lại các lệnh trên.
