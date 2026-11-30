# 39 — Nghiệm thu build thử + đục thử APK (2026-11-30)

Build một bản APK thử bằng bộ build riêng, đo dung lượng, rồi tự "đục" chính bản đó bằng công cụ phổ thông để xem kẻ tấn công lấy được gì. Nghiệm thu thực tế cho các lớp bảo mật ở [30_BaoMat_MaHoaBuild.md](30_BaoMat_MaHoaBuild.md).

- **Bản build:** `Build/PokiWar_0.1.0_26113002.apk` (AndroidTest, LZ4HC, nền Android).
- **Công cụ đục:** UnityPy (tương đương AssetStudio) — kẻ nghiệp dư nào cũng có.

---

## 1. Dung lượng — 263,86 MB, vượt ngân sách 70 MB rất xa

Tăng **+102,5 MB** so với bản 21/11 (161→264). Hai nguyên nhân:

### a) ~97 MB là gói Addressables bị nhét vào bản THỬ
APK thử để `splitApplicationBinary = false`, nên 5 gói nội dung tải-sau bị đóng thẳng vào:

| Gói | MB |
|---|---|
| `noi_dung_thuy` | 22,4 |
| `noi_dung_moc` | 20,4 |
| `noi_dung_hoa` | 18,8 |
| `noi_dung_kim` | 18,6 |
| `noi_dung_tho` | 17,1 |

→ Bản **AAB phát hành** sẽ tách chúng thành asset pack fast-follow (tải sau), nên **size cài ban đầu thực tế ~167 MB**. Vẫn quá budget, nhưng không phải 264.

### b) Nội dung mới từ 21/11 cộng dồn
Cục to nhất trong gói dữ liệu (sau nén):

| Nhóm / file | MB | Ghi chú |
|---|---|---|
| `hat.spriteatlasv2` | 39,5 | atlas hạt FX — to nhất, đáng mổ |
| `anh_mip.spriteatlasv2` (Shop) | 21,4 | mới |
| Casino | 17,6 | mới |
| Audio (giọng + nhạc) | 12,8 | mới |
| Bờ sảnh (`Baked/Shore`) | 9,0 | mới |
| Nước Rubfish VFX | 6,2 | mới |
| Noel (Seasons) | 7,4 | mới |

Theo loại: Texture2D 208 MB, AudioClip 13 MB, MonoBehaviour 9 MB.
Báo cáo đầy đủ: `Build/BaoCao/PokiWar_0.1.0_26113002.txt`.

---

## 2. Đục thử — kẻ tấn công moi được gì

Bối cảnh: người dùng nhờ đóng vai "một dev khác muốn đục game lấy logic, chỉ số, asset". Chạy UnityPy lên APK.

### ❌ Hở (lấy được dễ)

| Thứ | Tình trạng | Chi tiết |
|---|---|---|
| **Ảnh thường** | 48/48 mẫu ra PNG, 0 lỗi | 1.364 texture: chân dung tướng, atlas aola, UI, đảo, FX, Shop, Casino, icon, cả thanh lướt sóng mới |
| **Tên hàm / lớp** | `global-metadata.dat` đọc thẳng (magic hợp lệ, v31, 9,65 MB) | Lộ nguyên: `SaveCrypt`, `PokiCrypt`, `TexBlob`, `Unprotect`, `AcceptPlain`, `BalanceConfigAsset`, `AtomikAsset`… + chuỗi mốc `PKS1:`, `enc/`, `texture`, `balance`. Il2CppDumper sẽ lần ra chỗ xử lý khoá. |
| **Chỉ số tướng/thẻ/ải** | HeroDb / CardDb / ZoneDb đọc được | HeroDb 1.561 chuỗi, CardDb 2.883, ZoneDb 7.510 — tên + số liệu |
| **Kinh tế** | BalanceConfig đọc được *(chỉ trong APK thử)* | 1.514 chuỗi: `chest_gold`, `balls`, `stones`… |
| **Animation / âm thanh** | Một phần | `island_anim`, `arena_fx`, `goc_*_anim` đọc trơn; 175 clip nhạc/giọng rip được bằng công cụ FMOD |

### ✅ Giữ được

| Thứ | Tình trạng |
|---|---|
| **Atlas tướng .atomik** (135 dạng tự vẽ — tài sản gốc quý nhất) | 107 rig, **0 texture lộ**. Lớp 1b (AtomikImporter mã hoá) chặn được. |
| File `.bytes` lớn (`may_qua`, `lao_muc`, `cau_ca`, `ruong_*`) | Nhị phân/mã hoá, không đọc thẳng |

### ⚠️ Lưu ý: đây là APK THỬ, chưa phải bản phát hành
- Lớp **1a** (chân dung + atlas aola) và lớp **3** (balance) **chỉ chạy khi build AndroidRelease/iOS** (`PokiBuild` gọi `SecureBuild.StripBalance` / `ArtEncryptStrip` chỉ cho Release/IOS). Vắng mặt ở bản thử là đúng thiết kế.
- Nhưng lớp **1a đang TẮT cả ở release** → chân dung tướng vẫn lộ dù ship.
- Lớp **3 sẽ** strip ở AAB → kinh tế được che.
- Lớp **2 (metadata) và HeroDb/CardDb/ZoneDb lộ bất kể bản nào** — đây là lỗ thật.

---

## 3. Việc nên làm

### Bảo mật (theo mức lộ ÷ công)
1. **Lớp 2 — che `global-metadata`** (Obfuz): đang lộ hết tên hàm, làm mọi lớp khác yếu theo. Đáng làm nhất.
2. **Mã hoá HeroDb/CardDb/ZoneDb** (lớp D ở doc 30): chỉ số đang cho không.
3. **Bật lớp 1a** (chân dung + atlas aola): một dòng menu + build thử.
4. Để nghiệm thu đúng "bản ship": **đục thêm một bản AAB release** (lúc đó 1a/3 mới chạy). Cần keystore phát hành (hiện trống).

### Dung lượng
- Mổ `hat.spriteatlasv2` (39,5 MB) và `anh_mip.spriteatlasv2` Shop (21,4 MB) trước.
- Nén Audio (giọng/nhạc).
- Đường dài: tải nội dung theo nhu cầu (Addressables/PAD) để về 60–70 MB.

---

## 4. Quy trình để lặp lại
- Build qua file lệnh: ghi `build_android` vào `Library/PokiBuild/lenh.txt` (Unity đọc trong ~1 giây), hoặc menu `PokiClash/Build/Android thử (APK)`.
- **Bẫy:** build có Addressables bật hộp thoại modal "Build Addressables content on Player Build?" — chặn luồng, không ghi log. Phải có người ngồi cạnh bấm; hoặc đặt Addressables "Build With Player" cho khỏi hỏi.
- Đục: script `ArtGen` (bản dùng trong phiên để ở thư mục tạm, chưa đưa vào repo) — bung APK, quét UnityPy, thử giải texture + xuất mẫu, dò `global-metadata`, đọc MonoBehaviour balance/DB, đếm `AtomikAsset`.

---

## 5. Đã làm sau nghiệm thu (chiều 30/11)

Làm theo mục 3 "Bảo mật" (chi tiết ở [30_BaoMat_MaHoaBuild.md](30_BaoMat_MaHoaBuild.md)):

| Việc | Kết quả |
|---|---|
| 1. Lớp 2 — che `global-metadata` | ✅ Mã hoá tệp lúc build + libil2cpp vá giải lúc nạp (il2cpp riêng ở `Library/PokiIl2cpp`, không đụng bản cài Unity). Không dùng Obfuz. |
| 2. Mã hoá HeroDb / CardDb / ZoneDb | ✅ Blob mã hoá, tự kiểm từng trường trước khi strip |
| 3. Bật lớp 1a | ✅ Bật mặc định, 128 ảnh hero; blob đệm nên build sau không nhập lại ảnh |
| — BalanceConfig còn giá trị mặc định của code | ✅ strip thành bản trắng |
| — Lớp bảo mật chỉ chạy ở bản phát hành | ✅ Giờ chạy ở mọi bản không debug, kể cả APK thử |
| 4. Đục bản AAB release | ⬜ Vẫn cần keystore; APK thử giờ đã mang đủ lớp nên đục APK là đủ đại diện |

**Đục lại** bằng `py -3 -I ArtGen/BaoMat/duc_thu.py` (script đã đưa vào repo):

| Bản | LỘ |
|---|---|
| `PokiWar_0.5.5_26112721.apk` (27/11) | 6/6: metadata, HeroDb, CardDb, ZoneDb, BalanceConfig, 272 ảnh hero |
| `PokiWar_0.1.0_26113011_2.apk` (30/11) | **1/6**: còn 20 atlas `goc_*` trong gói tải sau |

**Cần người dùng:** cài `Build/PokiWar_0.1.0_26113011_2.apk` lên máy Android, mở game, vào trận, xem đảo/ải/thẻ/rương. Đây là lần đầu bản vá libil2cpp và dữ liệu mã hoá chạy trên máy thật (hỏng Lớp 2 thì văng ngay màn đầu).

Build qua `PokiClash/Build` giờ lâu hơn vài giây (dựng il2cpp riêng một lần ~2 s, strip/trả dữ liệu); lần đầu sau khi đổi bản Unity, il2cpp biên dịch lại toàn bộ.
