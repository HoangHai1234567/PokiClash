# 30 — Bảo mật / Mã hoá bản build (chống đục APK)

Bắt đầu 2026-11-25. Mục tiêu: đối thủ có APK cũng khó "đục" (ảnh, code, tên hàm, chỉ số, save).

> **Nói thẳng:** không có "bất khả xâm phạm". Game chạy trên máy người chơi nên CPU/GPU cuối cùng phải giải mã để chạy — cao thủ dump bộ nhớ vẫn moi được. Mã đối xứng trong app cũng recover được. Mục tiêu thực tế: **nâng rào đủ cao để không đáng công** (kẻ nghiệp dư bỏ cuộc, kẻ giỏi tốn hàng chục giờ mà lợi chẳng bao nhiêu).

## Lõi dùng chung — `PokiCrypt`
`Assets/01 Script/Core/Security/PokiCrypt.cs` (thuần .NET, trong asmdef Core `noEngineReferences`). AES-256-CBC + HMAC-SHA256 (encrypt-then-MAC: sửa 1 byte là hỏng MAC, không giải ra). Khoá dẫn xuất bằng HKDF theo "nhãn" (`texture`/`balance`/`save` khác khoá nhau). Khoá chủ cất dạng 2 mảng XOR (không có literal khoá để grep).

**Test ngoài Unity** (không cần Editor): dùng mono/mcs của Unity
`C:\Program Files\Unity\Hub\Editor\6000.0.73f1\Editor\Data\MonoBleedingEdge\bin\mono.exe` chạy `lib\mono\4.5\mcs.exe` (ref `System.Core.dll`, `System.Security.dll`). Đã pass toàn bộ.

## Trạng thái 5 lớp

| Lớp | Việc | Trạng thái |
|---|---|---|
| Lõi | PokiCrypt (AES+HMAC) | ✅ xong, test pass |
| **4** | Mã hoá + ký **save** (chống sửa coin/gem) | ✅ xong; 11-25 vá cửa hậu JSON thô (bản phát hành chỉ nhận bản mã hoá) |
| **3** | Mã hoá **chỉ số balance** | ✅ xong; 11-30: cfg strip thành bản **trắng** (trước còn giá trị mặc định của code) |
| **3+** | Mã hoá **HeroDb / CardDb / ZoneDb** (chỉ số tướng, thẻ, ải) | ✅ 11-30, đục thử APK: không còn đọc được |
| **1a** | Mã hoá **ảnh hero dạng aola** trong Resources (chân dung + atlas, giữ ASTC) | ✅ 11-30 **BẬT mặc định**, 128 ảnh; còn 20 atlas `goc_*` trong gói tải sau chưa phủ |
| **1b** | Mã hoá **atlas tướng .atomik** (135 dạng tự vẽ) | ✅ 11-25: AtomikImporter bản 9, luôn bật (cả Editor) |
| **2** | Che **global-metadata** (tên lớp / hàm / chuỗi) | ✅ 11-30: mã hoá tệp + libil2cpp vá giải lúc nạp; **cần thử trên máy thật** |
| **5** | Chống **repack** (kiểm chữ ký APK) | ⬜ cần keystore phát hành |

**Từ 2026-11-30 mọi bản build không debug qua menu `PokiClash/Build`** (cả APK thử) đều chạy đủ các lớp trên — bản thử cũng rời máy, và nghiệm thu phải đục đúng thứ sẽ ship. Nút Build của cửa sổ Build Profiles không chạy (không mã hoá).

**Nghiệm thu:** `py -3 -I ArtGen/BaoMat/duc_thu.py [apk]` (mặc định bản mới nhất trong `Build/`) đục thử như kẻ tấn công dùng UnityPy. Bản 27/11: 6/6 mục LỘ; bản 30/11 cuối (`Build/PokiWar_0.1.0_26113011_2.apk`): **1/6** — metadata, HeroDb, CardDb, ZoneDb, BalanceConfig GIỮ; 128 ảnh hero thành blob; còn 20 atlas `goc_*` trong gói tải sau (mục D).

---

## Đã làm — cách hoạt động & cách kiểm

### Lớp 4 — Save
- `Core/Security/SaveCrypt.cs`: `Protect`/`Unprotect` ở ranh giới file (dấu `PKS1:` + Base64). Bản lưu cũ (JSON thô) đọc thẳng; lần lưu sau tự mã hoá.
- Móc trong `Game/Save/SaveService.cs`: `ReadSave()` (giải mã khi đọc), `Protect` khi Save (trên luồng chính). **Không đụng `SaveCodec`** → test không vỡ, tour sao lưu nguyên văn vẫn chạy.
- `SaveCrypt.Context` = ràng buộc theo máy, **mặc định null** (tránh khoá nhầm người chơi khi cài lại). Chỉ bật khi có hệ tài khoản.
- **Vá cửa hậu (2026-11-25):** bản đầu nhận JSON thô mãi (để đọc bản lưu cũ) → ai cũng ghi đè `save_v*.json` bằng JSON thô sửa coin/gem mà khỏi phá mã hoá. Giờ `SaveService.AcceptPlain` = `Application.isEditor || Debug.isDebugBuild`: Editor, test, tour, development build vẫn nhận thô; **bản phát hành coi JSON thô là bản lưu hỏng** (giữ `.bak`, báo người chơi). Giả định: chưa có người chơi thật giữ bản lưu thô; máy thử cài bản phát hành cũ sẽ phải chơi lại.
- Test: `SaveTests.BanLuu_GhiRaBanMaHoa`, `BanMaHoa_SuaMotKyTu_BiTuChoi`, `BanPhatHanh_TuChoiJsonTho`.
- **Kiểm:** chơi → thoát → mở file `persistentDataPath/save_v*.json`: phải thấy `PKS1:...` (không còn số thô). Sửa tay vài ký tự → mở lại game phải báo bản lưu hỏng (không nhận).
- Còn hở (cần server mới chặn được): chép đè bản lưu mã hoá cũ (lùi về lúc còn nhiều gem) vẫn được.

### Lớp 3 — Chỉ số balance
- `BalanceConfigAsset` thêm `byte[] enc` + `Resolve()` (ưu tiên enc). `GameDb.Build` dùng `Resolve()`. `DataImporter` sinh enc khi chạy **`PokiClash/Nhập dữ liệu`**.
- Lúc build: `Editor/Build/SecureBuild.cs` strip `cfg` thô (verify enc giải được trước khi strip). Hook trong `PokiBuild` (từ 11-30: mọi bản không debug).
- 11-30: `cfg` strip thành bản **trắng** đệ quy (số 0, chuỗi rỗng, danh sách rỗng, cả lớp con). Trước dùng `new BalanceConfig()` nên giá trị mặc định trong code (danh sách rương `chest_gold`…) vẫn vào bản build — đục thử thấy.
- `App/Dev/NotebookDev.cs` (bảng chỉnh số) đọc `balance.Resolve()` thay cho `balance.cfg` (bản build cfg trắng thì bảng chỉnh số về 0).
- **Kiểm:** `ArtGen/BaoMat/duc_thu.py` → mục `Lớp 3 BalanceConfig` phải GIỮ.

### Lớp 3+ — HeroDb / CardDb / ZoneDb (2026-11-30)
- Đục thử 30/11 (GD_Claude/39) đọc trơn id, tên tướng, thẻ, ải, tỉ lệ rơi. Giờ ba asset mang thêm `enc` (`ISealedDb`), Editor để trống.
- Lúc build (`SecureBuild.Strip`): chép nguyên tệp `.asset` (cả BalanceConfig) vào `Library/PokiBuild/data_backup` → chụp asset thành JSON (`PreciseJson`, luật serialize của Unity) → `PokiCrypt` nhãn `gamedb` (ràng theo tên lớp) → xoá danh sách. Build xong chép trả tệp + nhập lại; Editor tắt ngang thì lần nạp code sau tự trả (nhật ký `data_strip.txt`).
- **Tự kiểm trước khi xoá:** giải blob bằng đúng hàm lúc chạy (`SecureDb.Open`) vào bản mới rồi so sâu từng trường với asset thô, số thực so tuyệt đối theo bit; lệch thì KHÔNG strip asset đó (log `[Bảo mật] … lệch asset`).
- Lúc chạy: `GameDb.Build` gọi `SecureDb.Open` → giải blob, `JsonUtility.FromJsonOverwrite` vào chính asset trong bộ nhớ, vá số thực.
- **Bẫy số thực:** JsonUtility ghi lẫn đọc chỉ đúng ~15 chữ số; stages.json có `0.44999999999999996`, `0.30000000000000004`, `0.22499999999999998` (50 chỗ, sinh từ phép nhân). Số ghi gọn ≤15 chữ số mà vẫn đúng bit thì nằm thẳng trong JSON; số còn lại kèm bảng vá `đường dẫn<TAB>bit` sau ký tự NUL, `SecureDb.Fix` đè đúng bit (chỉ đè khi giá trị đọc ra lệch ≤1e-12).
- Sự cố lần build đầu (đã sửa): bản sao lưu bằng `Object.Instantiate` bị Unity dọn giữa build → HeroDb/CardDb kẹt trạng thái đã strip; đã dựng lại bằng "Nhập dữ liệu". Từ đó sao lưu bằng tệp. "Nhập dữ liệu" cũng xoá `enc` sót (blob chỉ có trong lúc build); Editor gặp asset còn blob thì cảnh báo.

### Lớp 1 — Ảnh hero
- `Core/Security/TexBlob.cs`: codec raw-texture (giữ đúng format, kể cả ASTC).
- `Game/Content/PokiArt.cs`: `LoadTexture/LoadSprite(key)` ưu tiên blob `Resources/enc/<key>.bytes`; không có thì lùi về `Resources.Load`. Đã swap: `AolaAnim.LoadAtlas/LoadPortrait`, `HeroArt.Face`.
- `Editor/Build/ArtEncryptStrip.cs`: bước build sinh blob + dời ảnh gốc ra ngoài Resources (theo khuôn `BuildExclude`: journal + tự khôi phục khi crash; verify từng ảnh giải được trước khi dời; bỏ qua ảnh còn bị GUID tham chiếu). **Từ 11-30 BẬT mặc định** (menu `PokiClash/Bảo mật/Mã hoá ảnh hero khi build (bật tắt)`, lưu theo máy).
- 11-30: blob đệm ở `Library/PokiBuild/art_cache` theo băm phụ thuộc của ảnh + nền build → build sau chỉ nhập lại ảnh mới đổi (lần đầu 128 ảnh, lần sau 0). Sửa lỗi E2 (trả ảnh khi chưa kịp dời) và dọn hẳn thư mục `enc/` rỗng sau build.
- **Đã chạy thật 11-30:** dời 128 ảnh (số ảnh đích hiện có), build xong trả đủ, git sạch.
- **Đã kiểm (session assets-3e, Unity thật):** menu `Bảo mật/Thử mã hoá toàn bộ ảnh hero` → **183 ĐẠT / 0 LỖI**, format `ASTC_5x5×168 + ASTC_8x8×15` (**giữ ASTC**), raw 13.3 MB → blob 13.3 MB (không phình).
- Ảnh đích chỉ là dạng **aola** (chân dung `*_portrait` + atlas aola `*_atlas` dưới `Heroes/Resources`). **Còn hở:** 20 atlas `goc_*_atlas` của `Heroes/Forms/goc_*` nằm trong gói tải sau Addressables (`ContentPacks`, nhóm `noi_dung_*`), strip Resources không phủ (đục thử 30/11 vẫn rip được).

### Lớp 2 — global-metadata (2026-11-30)
- `Editor/Build/MetadataCrypt.cs`. Bản cài Unity (Program Files) không ghi được, nên Unity được trỏ sang bản il2cpp riêng qua biến môi trường `UNITY_IL2CPP_PATH` (PokiBuild đặt trong lúc build, trả lại sau):
  - `Library/PokiIl2cpp/<bản Unity>/il2cpp` = bản chép il2cpp của Editor, `libil2cpp/vm/MetadataLoader.cpp` thay bằng bản biết giải mã (tệp thô vẫn nạp như cũ). Chỉ thay khi tệp gốc đúng băm SHA-256 đã soát (6000.0.73f1); đổi bản Unity mà tệp khác thì bỏ qua, log cảnh báo, metadata để thô.
  - Có biến môi trường, Unity 6 coi thư mục là **cây mã nguồn il2cpp**: tìm `<gốc>/<công cụ>/bin/*/*/<công cụ>.exe` (il2cpp, UnityLinker, il2cpp-compile, Analytics), `<gốc>/<thư viện>/bin/**/<tfm>/<thư viện>.dll` (6 thư viện Bee), `<gốc>/build/tests/BCLExtensions/net471` (đọc từ IL của `IL2CPPUtils`). Dựng bằng hard link tới `build/deploy` (~2450 link, 2 giây, không tốn chỗ), một lần mỗi bản Unity (`poki_layout.txt`).
- Sau khi Unity sinh project Gradle (`IPostGenerateGradleAndroidProject`): chỉ mã hoá khi mọi `libil2cpp.so` trong `jniLibs` mang dấu bản vá (`Il2CppMetaLdr/2`); mã hoá xong giải lại so từng byte. iOS: kiểm mã nguồn `MetadataLoader.cpp` trong project Xcode rồi mới mã hoá (chưa build thử iOS).
- Định dạng: `PKM1` | nonce 8 | độ dài 4 | dữ liệu XOR dòng khoá splitmix64. Không phải mã mạnh (khoá nằm trong libil2cpp.so): chặn công cụ kéo-thả (Il2CppDumper, AssetStudio); muốn moi phải mổ .so hoặc dump bộ nhớ trên máy root.
- **Test ngoài Unity:** `py -3 -I ArtGen/BaoMat/test_metadata.py` — dựng đoạn C++ giải mã (DLL không CRT bằng MSVC), mã hoá global-metadata thật bằng C#, giải bằng C++ so từng byte + 40 ca độ dài lẻ + tệp cụt; soát bản vá biên dịch với header libil2cpp thật bằng clang NDK (arm64, armv7). ĐẠT.
- **Đã chạy thật 11-30:** build xong, log `Đã mã hoá global-metadata (9.7 MB, 1 libil2cpp.so đã vá)`; đục thử: metadata `PKM1`. **Chưa cài lên máy thật** — cần người dùng cài thử: game mở được là bản vá chạy đúng (hỏng thì văng ngay màn đầu).

### Lớp 1b — Atlas tướng .atomik (2026-11-25)
- Trước: atlas là `Texture2D` con của file `.atomik` (sub-asset của `AtomikImporter`) → vào bản build/gói Addressables nguyên, AssetStudio rip thẳng 135 dạng tướng tự vẽ.
- Giờ (`AtomikImporter` **bản 9**): nén atlas như cũ (ASTC 8x8 mobile / DXT5 PC) → bóc raw → `TexBlob` → `PokiCrypt` nhãn `texture` → lưu vào `AtomikAsset.encAtlas`; **không còn Texture2D con**; material con không gắn texture. `atlasSize` ghi cỡ để test/công cụ khỏi giải.
- Lúc chạy: `AtomikAsset.Atlas` giải một lần rồi giữ (huỷ khi asset bị gỡ, `OnDisable`); `AtomikAsset.Material` gắn Atlas vào material con. Nơi dùng đã đổi: `AolaActor` (`rig.Atlas`), `AtomikPlayer` (`asset.Material`), menu Hải Long. Rig nhập trước bản 9 (còn `atlas`) vẫn chạy.
- Luôn bật, cả Editor (Editor và bản build chạy cùng một đường, ngày nào cũng được thử). Không có bước build riêng, không dời file.
- Test: `AtomikKeysTests.ImportedRigsArePackedWithoutIcon` kiểm không còn Texture2D trong asset + blob giải được, đúng cỡ.
- Giá: mỗi rig đang dùng giữ thêm blob (~cỡ atlas ASTC, vài trăm KB) trong bộ nhớ; giải AES ~1 ms mỗi atlas lúc nạp dạng.
- **Đã kiểm (2026-11-25, máy DESKTOP-8AQQGSU):** biên dịch sạch; nhập lại đủ 135 file; `SaveTests` + `AtomikKeysTests` 18/18 đạt; menu `Tướng/Chụp thử dạng .atomik (mọi clip)` (đi qua AolaActor như game) chụp 11 dạng đúng hình, không lỗi giải mã. **Còn:** xem trên máy Android thật (ASTC chạy GPU thật) ở lần build tới; mở APK/gói bằng AssetStudio → không còn atlas tướng .atomik.
- Máy kia: kéo code về, Unity tự nhập lại 135 file .atomik (importer bản 9), mất vài phút.

---

## ✅ VIỆC CÒN LẠI

### A. Cài APK thử lên máy Android thật (ưu tiên 1)
Bản 30/11 chạy đủ lớp 1a, 2, 3, 3+ nhưng chưa ai mở trên máy. Kiểm: (a) game mở qua màn đầu (Lớp 2: libil2cpp vá giải được metadata); (b) vào trận, tướng hiện đúng hình + chân dung (1a, 1b); (c) màn đảo, ải, thẻ, rơi mảnh đúng như Editor (3+); (d) kinh tế, rương, máy bi đúng số (3). Hỏng chỗ nào thì gửi log `adb logcat -s Unity`.

### B. Lớp 5 — Chống repack
1. **Tạo keystore phát hành trước** (hiện `AndroidKeystoreName` trống): Player Settings > Publishing Settings. Bắt buộc cho Google Play dù sao.
2. Implement kiểm chữ ký APK lúc chạy: lấy SHA-256 cert của app (PackageManager) so với hash cert phát hành; lệch → APK bị ký lại (đục) → từ chối chạy / gắn cờ. Cần device để test.
> Chưa làm vì phụ thuộc keystore của bạn.

### C. Đổi tên lớp / hàm (bổ sung cho Lớp 2)
Lớp 2 chặn đọc tĩnh; công cụ dump lúc chạy (Zygisk-Il2CppDumper trên máy root) vẫn lấy được tên. Muốn giấu cả khi dump thì đổi tên (Obfuz…), nhưng rủi ro cao: field `[Serializable]` / ScriptableObject / JsonUtility (cả SecureDb) đổi tên là vỡ; `NotebookDev` và `SecureDb.Fix` tra field theo tên bằng reflection. Chỉ làm khi có whitelist kỹ + test trên máy.

### D. 20 atlas `goc_*` trong gói tải sau
`Heroes/Forms/goc_*/goc_*_atlas.png` nằm trong nhóm Addressables `noi_dung_*`, `AolaAnim.LoadAtlas` lấy qua `ContentPacks`. Muốn che phải mã hoá kiểu 1b (blob trong asset `AolaAnim`, bỏ texture khỏi nhóm). Ảnh aola gốc của quái, giá trị thấp nhất.

### E. Lỗi cũ còn lại
- **Lớp 3 lệch Editor** (E1 cũ): `Resolve()` ưu tiên `enc` cả trong Editor → `BalanceWindow.WriteRingHits` ghi `cfg` nhưng game không dùng; mỗi lần "Nhập dữ liệu" `enc` đổi (IV ngẫu nhiên) → diff git. Chưa sửa (đổi đường đọc số trong Editor, ảnh hưởng mọi phiên).
- ~~E2 `ArtEncryptStrip.Restore`~~: đã sửa 11-30.

---

## Lưu ý
- Khoá đối xứng trong app luôn recover được bởi cao thủ. Lớp 2 (đã làm 11-30) giấu chỗ xử lý khoá của Lớp 1/3/4 khỏi công cụ đọc tĩnh.
- Lớp 2 phụ thuộc cách Unity 6 tìm il2cpp (`IL2CPPUtils`); đổi bản Unity thì chạy lại `ArtGen/BaoMat/test_metadata.py` và soát log build (`[Bảo mật] Android thử: … global-metadata …`).
- Tiến độ/quyết định chi tiết: memory `bao-mat-mahoa-build` của Claude.
- Lệnh test lõi crypto ngoài Unity: xem đầu doc.
