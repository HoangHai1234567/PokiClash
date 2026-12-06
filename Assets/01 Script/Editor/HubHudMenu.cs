// Sảnh bản 4 (người dùng 2026-12-02, gửi ảnh sảnh Clash Royale: "thiết kế lại UI phần đảo chính này cho gọn gàng": có thanh kinh nghiệm ở
// trên; ô level thành banner (tạm vài banner tĩnh), chạm hiện profile; icon nhận quà và icon bên phải đơn giản, ít chi tiết, màu nổi, dễ
// nhìn; nút setting ba gạch ngang trong ô vuông bo góc đồng bộ với các icon; nút AFK để chỗ khác). Ảnh: ArtGen/Hud/sanh_v4 (Codex):
// Assets/03 Art/Icons/v4_<tên>.png, Hud/v4/nen_bo + khung_bo, Hud/ho_so_nen.png, PlayerBanners/Resources/PlayerBanners/<id>.png.
// Menu "PokiClash/Prefab/Sảnh và đảo/Sảnh bản 4: thanh EXP, banner, icon gọn" (App.prefab) và "Sảnh bản 4: hồ sơ người chơi"
// (Dialogs/HoSo + UiKit.dialogs), hoặc cờ Temp/sanh_v4_build.flag (cả hai) / sanh_v4_hoso.flag (chỉ hồ sơ); chạy khi Unity không Play, không
// biên dịch. Chạy lại được.
// - Thanh Hud (TopBars): tắt hàng layout; THANH EXP ngang ở góc trái (lòng tối, vạch xanh lá, chữ "EXP / EXP lên cấp"), SAO CẤP tím
//   có số cấp đè đầu thanh (huy hiệu cấp tròn cũ ẩn lúc chạy, 2026-12-02 người dùng bảo bỏ); nút ≡ ô vuông góc phải thay nút bánh răng Sổ tay (TopBars.notebookBtn); chip bi (chỉ hiện ở máy bi / Casino)
//   neo phải cạnh nút ≡; BANNER người chơi dưới hàng trên (ảnh banner, dải tối + tên, chạm mở hồ sơ).
// - Nút AFK: bỏ viên đồng hồ ở thanh trên, thành ô vuông đầu cột trái (đồng hồ cát, số bi / giờ ở đáy ô, chấm đỏ rương AFK); nhóm ưu đãi
//   lùi xuống một ô khi ô AFK hiện (TopBars.afkShift).
// - Hai cột ô (cột trái HubShop: Lọ Bi + ưu đãi; cột phải LobbyDock: công trình): ô nhỏ lại (T), xếp sát hơn (Step); lòng ô màu phẳng có vân
//   sáp (nen_bo) thay lòng tia + caro; hình đơn giản nằm gọn trong ô (không tràn mép, không chữ ở ô công trình); ưu đãi chọn icon theo mã
//   lúc chạy (HubShop.hubIcons).
// Menu dựng lại hai cột kiểu cũ (Nút sảnh: ô vuông hai cột, Cửa hàng: dựng hết, Nút sảnh: huy hiệu) đè kiểu này: chạy menu này sau chúng.
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class HubHudMenu
    {
        const string AppPath = "Assets/04 Prefabs/App/App.prefab";
        const string SheetBase = "Assets/04 Prefabs/Dialogs/HopThoai.prefab";
        const string DialogPath = "Assets/04 Prefabs/Dialogs/HoSo.prefab";
        const string V4 = "Assets/03 Art/Hud/v4/";
        const string IconDir = "Assets/03 Art/Icons/";
        const string BannerDir = "Assets/03 Art/PlayerBanners/Resources/PlayerBanners/";
        const string BgPath = "Assets/03 Art/Hud/ho_so_nen.png";
        const string BadgeArt = "Assets/03 Art/Hud/huy_hieu_cap.png";

        // hàng trên, toạ độ trong Hud (1040 rộng neo giữa màn 1080: mép trái Hud ở x 20 của màn)
        // thanh EXP nét v2 (2026-12-06): 580 x 46 -> 600 x 68, sao cấp 104 -> 112
        const float RowY = -62, BadgeScale = 0.62f, BadgeX = 62, BarX = 58, BarW = 600, BarH = 68, MenuSize = 104, StarSize = 112;
        // banner: ảnh trên (ArtH), dải tên dưới: mảng đen mờ nối liền mép dưới khung, mép phải nối tiếp đường chéo (người dùng 2026-12-02 tô đỏ),
        // tên trái, khiên bậc Đấu Trường phải
        // bản 2 (người dùng 2026-12-02: "thiết kế lại banner thành hình như tôi tô đỏ, vót tròn góc nhưng cho dày hơn, dài hơn", "banner họ lúc
        // nào cũng có outline dày"): ảnh 680 x 200 (~3,4:1) tràn qua mép trái màn (Hud lệch 20 + 30 px tràn: chỉ thấy góc bo bên phải),
        // khung xiên khung_xien (viền mực dày)
        const float BannerX = -50, BannerY = -128, BannerW = 680, ArtH = BannerW / XienK;
        // ảnh dải duoi_xien (ve_khung.py): cùng thang khung 1360 px ngang, đỉnh ở y DuoiY0 của khung (nằm dưới viền), cao DuoiPx; mép dưới khung ở y 397
        const float XienPx = 1360, DuoiY0 = 368, DuoiPx = 160, DayPx = 397, DuoiK = BannerW / XienPx;
        const float DuoiTop = DuoiY0 * DuoiK, DuoiH = DuoiPx * DuoiK, DuoiIn = (DayPx - DuoiY0) * DuoiK, RankSz = 88, NameLeft = 64;
        static Sprite DuoiXien => Spr(V4 + "duoi_xien.png", Vector4.zero);
        // mép phải (đường chéo) của dải ở độ sâu y tính từ đỉnh dải, theo đơn vị banner
        static float DuoiEdge(float y) => ((XienPx - 3) - 0.89f * (DuoiY0 + y / DuoiK - 3)) * DuoiK;
        // hai cột ô: cạnh ô, bước; cột trái (cua_hang_san) và cột phải (cot_cong_trinh) tính từ mép trên
        const float T = 132, Step = 150, LeftX = 24, LeftTop = -430, RightTop = -150;

        static readonly Color Navy = Theme.Hex("#3b4f9a"), BarBg = Theme.Hex("#2b2340"), BarFill = Theme.Hex("#7ed13c"),
            Strip = new Color(0.12f, 0.09f, 0.2f, 0.74f), Panel = Theme.Hex("#2e2347"), Muted = Theme.Hex("#cfc3e6"),
            NamePanel = new Color(0.17f, 0.13f, 0.27f, 0.94f), BarRim = Theme.Hex("#e6dcf5");
        const string RankArt = "Assets/03 Art/Icons/arena_hang_1.png";

        // icon công trình (HubScene.Buildings) -> icon v4, màu lòng ô (tương phản với hình)
        static readonly (string icon, string sprite, Color hue)[] Side =
        {
            ("crown", "v4_den", ShopHue.Sky.fill), ("rock", "v4_hang", ShopHue.Mint.fill), ("pencil", "v4_so_phep", ShopHue.Gold.fill),
            ("cards", "v4_so_the", ShopHue.Grape.fill),
        };

        // icon ưu đãi ở cột sảnh theo mã (HubShop.hubIcons)
        static readonly string[] OfferKeys =
            { "offer", "nhap_mon", "khoi_hanh", "lo_bi", "chain", "flash", "hot", "relief", "companion", "nearstar", "jump", "newisle", "comeback" };

        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/sanh_v4_build.flag"));
        static string FlagProfile => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/sanh_v4_hoso.flag")); // chỉ dựng lại hồ sơ
        static double nextPoll;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (File.Exists(FlagProfile))
            {
                File.Delete(FlagProfile);
                BuildProfile();
                return;
            }
            if (!File.Exists(Flag)) return;
            File.Delete(Flag);
            BuildHud();
            BuildProfile();
        }

        static UiAssets Init()
        {
            if (!BakedArt.Current)
            {
                var guid = AssetDatabase.FindAssets("t:BakedArt").FirstOrDefault();
                if (guid != null) BakedArt.Current = AssetDatabase.LoadAssetAtPath<BakedArt>(AssetDatabase.GUIDToAssetPath(guid));
            }
            var ua = AssetDatabase.FindAssets("t:UiAssets").Select(g => AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(g)))
                .FirstOrDefault(a => a);
            if (ua) Theme.Init(ua);
            return ua;
        }

        static Sprite Spr(string path, Vector4? border = null)
        {
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (!ti)
            {
                Debug.LogError("[Sảnh bản 4] Thiếu " + path + " (ArtGen/Hud/sanh_v4: cat_v4.py, ve_khung.py)");
                return null;
            }
            bool dirty = false;
            if (ti.textureType != TextureImporterType.Sprite)
            {
                ti.textureType = TextureImporterType.Sprite;
                dirty = true;
            }
            if (border.HasValue && ti.spriteBorder != border.Value)
            {
                ti.spriteBorder = border.Value;
                dirty = true;
            }
            if (dirty) ti.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        static Sprite IconV4(string name) => Spr(IconDir + "v4_" + name + ".png");
        static Sprite NenBo => Spr(V4 + "nen_bo.png", new Vector4(70, 70, 70, 70));
        static Sprite KhungBo => Spr(V4 + "khung_bo.png", new Vector4(80, 80, 80, 80));
        // khung banner viền mực dày + mặt nạ cùng hình (ArtGen/Hud/sanh_v4/ve_khung.py khung_day)
        static Sprite KhungDay => Spr(V4 + "khung_day.png", new Vector4(64, 64, 64, 64));
        static Sprite MatDay => Spr(V4 + "mat_day.png", new Vector4(64, 64, 64, 64));
        // khung banner hình thang theo hình người dùng tô đỏ (2026-12-02): mép trái tràn khỏi màn, mép trên ngang, mép phải xiên xuống trái
        // (dịch 0,89 x cao), vót tròn góc, viền mực dày; ảnh đơn 1360 x 400 (3,4:1), mọi chỗ dùng đúng tỉ lệ đó (ve_khung.py khung_xien)
        static Sprite KhungXien => Spr(V4 + "khung_xien.png", Vector4.zero);
        static Sprite MatXien => Spr(V4 + "mat_xien.png", Vector4.zero);
        const float XienK = 1360f / 400f;
        // mép dưới của khung xiên dừng ở ~0,74 bề ngang (góc dưới phải)
        const float XienDay = 0.74f;

        // ảnh banner trong mặt nạ: phủ kín khung giữ tỉ lệ ảnh (BannerView đặt tỉ lệ theo ảnh đang dùng)
        static Image BannerArt(Transform mask)
        {
            var art = HomeSceneMenu.Img(mask, "anh", Spr(BannerDir + "ban_do.png"), Color.white);
            art.rectTransform.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(960, 300), new Vector2(0.5f, 0.5f));
            var fit = art.gameObject.AddComponent<AspectRatioFitter>();
            fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            fit.aspectRatio = 3.2f;
            return art;
        }

        // ---------- ô vuông chung ----------

        // mặt ô: lòng màu phẳng có vân (nen_bo), viền trắng giấy (khung_bo), hình gọn giữa ô (chừa đáy nếu có chữ); trả hình
        static Image Face(RectTransform tile, Sprite icon, Color hue, bool label)
        {
            float s = tile.sizeDelta.x;
            var nen = Child(tile, "nen_o");
            Theme.SetSprite(nen, NenBo);
            nen.type = Image.Type.Simple;
            nen.color = hue;
            nen.raycastTarget = false;
            nen.rectTransform.Stretch();
            nen.transform.SetSiblingIndex(0);
            var vien = Child(tile, "vien_o");
            Theme.SetSprite(vien, KhungBo);
            vien.type = Image.Type.Simple;
            vien.color = Color.white;
            vien.raycastTarget = false;
            vien.rectTransform.Stretch();
            vien.transform.SetSiblingIndex(1);
            var hinh = Child(tile, "hinh");
            Theme.SetSprite(hinh, icon);
            hinh.type = Image.Type.Simple;
            hinh.preserveAspect = true;
            hinh.color = Color.white;
            hinh.raycastTarget = false;
            hinh.rectTransform.Place(new Vector2(0.5f, 0.5f), new Vector2(0, label ? s * 0.07f : 0), new Vector2(s * (label ? 0.66f : 0.72f), s * (label ? 0.62f : 0.72f)),
                new Vector2(0.5f, 0.5f));
            hinh.transform.SetSiblingIndex(2);
            var day = tile.Find("day_o");
            if (day) day.gameObject.SetActive(label);
            return hinh;
        }

        static Image Child(RectTransform parent, string name)
        {
            var t = parent.Find(name);
            var img = t ? t.GetComponent<Image>() : null;
            if (!img) img = HomeSceneMenu.Img(parent, name, null, Color.white);
            img.transform.localEulerAngles = Vector3.zero;
            img.transform.localScale = Vector3.one;
            return img;
        }

        // ô vuông mới (nút ≡, ô AFK): vùng chạm là ô (SketchButton lún, nảy), chữ đáy ô nếu label
        static SketchButton NewTile(Transform parent, string name, Sprite icon, Color hue, float size, bool label, out TextMeshProUGUI text, out GameObject dot)
        {
            var old = parent.Find(name);
            if (old) Object.DestroyImmediate(old.gameObject);
            var bg = HomeSceneMenu.Img(parent, name, null, new Color(1, 1, 1, 0), true);
            bg.rectTransform.sizeDelta = new Vector2(size, size);
            Face(bg.rectTransform, icon, hue, label);
            text = null;
            if (label)
            {
                var day = HomeSceneMenu.Img(bg.transform, "day_o", ShopPageMenu.V3Sprite("o_san_day", Vector4.zero), Color.white);
                day.rectTransform.Stretch();
                day.transform.SetSiblingIndex(3);
                text = HomeSceneMenu.Text(bg.transform, "chu", 30, Color.white);
                text.rectTransform.anchorMin = new Vector2(0, 0);
                text.rectTransform.anchorMax = new Vector2(1, 0);
                text.rectTransform.pivot = new Vector2(0.5f, 0);
                text.rectTransform.offsetMin = new Vector2(6, 8);
                text.rectTransform.offsetMax = new Vector2(-6, 8 + 40);
                text.enableAutoSizing = true;
                text.fontSizeMin = 16;
                text.fontSizeMax = 30;
                text.textWrappingMode = TextWrappingModes.NoWrap;
                ShopPageMenu.Ink(text, 0.28f);
            }
            var d = HomeSceneMenu.Img(bg.transform, "cham", Sketch.InkDot, Theme.Hex("#e8453c"));
            d.rectTransform.Place(new Vector2(1, 1), new Vector2(-12, -12), new Vector2(30, 30), new Vector2(0.5f, 0.5f));
            d.gameObject.SetActive(false);
            dot = d.gameObject;
            var (outlined, plain) = ShopPageMenu.KitLabelMats();
            var b = bg.gameObject.AddComponent<SketchButton>();
            b.Setup(bg, text, false, null, null, outlined, plain);
            b.SetColor(new Color(1, 1, 1, 0));
            foreach (var g in bg.GetComponentsInChildren<Graphic>(true))
                if (g != bg) g.raycastTarget = false;
            return b;
        }

        // ---------- App.prefab: thanh trên, banner, hai cột ----------

        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Sảnh bản 4: thanh EXP, banner, icon gọn")]
        public static void BuildHud()
        {
            if (!Init()) return;
            ForceBannerImport();
            var contents = PrefabUtility.LoadPrefabContents(AppPath);
            try
            {
                var bars = contents.GetComponentInChildren<TopBars>(true);
                if (!bars)
                {
                    Debug.LogError("[Sảnh bản 4] App.prefab không có TopBars");
                    return;
                }
                var so = new SerializedObject(bars);
                var hud = (RectTransform)so.FindProperty("hud").objectReferenceValue;
                foreach (var lg in hud.GetComponents<LayoutGroup>()) lg.enabled = false;
                foreach (var f in hud.GetComponents<ContentSizeFitter>()) f.enabled = false;

                // huy hiệu cấp: vòng tròn của huy hiệu (thấp hơn tâm khung ~30) trùng tâm hàng
                var ring = hud.Find("vong_cap") as RectTransform;
                if (ring)
                {
                    Ignore(ring);
                    ring.anchorMin = ring.anchorMax = new Vector2(0, 1);
                    ring.pivot = new Vector2(0.5f, 0.5f);
                    ring.localScale = Vector3.one * BadgeScale;
                    ring.anchoredPosition = new Vector2(BadgeX, RowY + 30 * BadgeScale);
                }

                // thanh EXP + sao cấp (dưới huy hiệu, sao đè đầu thanh)
                var (frt, expText, star, starNum, fillMax) = BuildExpBar(hud, ring);

                // nút ≡ (Sổ tay): ô vuông góc phải
                var oldNb = so.FindProperty("notebookBtn").objectReferenceValue as SketchButton;
                var menu = NewTile(hud, "nut_menu", IconV4("menu"), Navy, MenuSize, false, out _, out _);
                Ignore(menu.Rect);
                menu.Rect.Place(new Vector2(1, 1), new Vector2(-MenuSize / 2 - 6, RowY), new Vector2(MenuSize, MenuSize), new Vector2(0.5f, 0.5f));
                so.FindProperty("notebookBtn").objectReferenceValue = menu;
                if (oldNb && oldNb.gameObject != menu.gameObject) Object.DestroyImmediate(oldNb.gameObject);

                // chip bi (máy bi / Casino): neo phải, cạnh nút ≡
                var balls = so.FindProperty("ballsText").objectReferenceValue as TextMeshProUGUI;
                var chip = balls ? (RectTransform)(balls.transform.parent ? balls.transform.parent : balls.transform) : null;
                if (chip && chip.parent == hud)
                {
                    Ignore(chip);
                    chip.anchorMin = chip.anchorMax = new Vector2(1, 1);
                    chip.pivot = new Vector2(1, 0.5f);
                    chip.anchoredPosition = new Vector2(-MenuSize - 30, RowY);
                }

                // banner người chơi
                var (bannerRt, art, name, rank, click, view) = BuildBanner(hud);

                // ô AFK đầu cột trái; nhóm ưu đãi lùi khi ô AFK hiện
                var shop = contents.GetComponentInChildren<HubShop>(true);
                RectTransform shift = null;
                if (shop)
                {
                    var holder = (RectTransform)shop.transform;
                    holder.anchorMin = holder.anchorMax = new Vector2(0, 1);
                    holder.pivot = new Vector2(0, 1);
                    holder.anchoredPosition = new Vector2(LeftX, LeftTop);
                    holder.sizeDelta = new Vector2(T + 16, Step * 5);
                    var sso = new SerializedObject(shop);
                    var rootGo = sso.FindProperty("root").objectReferenceValue as GameObject;
                    shift = rootGo ? (RectTransform)rootGo.transform : null;
                    var oldAfk = so.FindProperty("afkBtn").objectReferenceValue as SketchButton;
                    var afk = NewTile(holder, "o_afk", IconV4("afk"), ShopHue.Sunset.fill, T, true, out _, out var dot);
                    afk.Rect.Place(new Vector2(0.5f, 1), Vector2.zero, new Vector2(T, T), new Vector2(0.5f, 1));
                    so.FindProperty("afkBtn").objectReferenceValue = afk;
                    so.FindProperty("afkDot").objectReferenceValue = dot;
                    if (oldAfk && oldAfk.gameObject != afk.gameObject) Object.DestroyImmediate(oldAfk.gameObject);
                    LeftColumn(shop, sso, shift);
                }
                else Debug.LogError("[Sảnh bản 4] App.prefab không có HubShop (cột trái)");

                so.ApplyModifiedPropertiesWithoutUndo();
                bars.SetupV4(frt, expText, bannerRt, art, name, click, shift, Step);
                bars.SetLevelStar(star.rectTransform, starNum);
                bars.SetExpBar(frt, expText, fillMax);
                bars.SetBannerRank(rank);
                bars.SetBannerView(view);
                EditorUtility.SetDirty(bars);

                RightColumn(contents);
                PrefabUtility.SaveAsPrefabAsset(contents, AppPath);
                Debug.Log("[Sảnh bản 4] Đã dựng thanh EXP, banner, nút ≡, ô AFK, hai cột ô gọn ở " + AppPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        // ---------- thanh EXP + sao cấp ----------

        // Bản nét v2 (người dùng 2026-12-06: "thanh kinh nghiệm bạn gen lại 1 thanh mới cho to hơn đẹp hơn, rõ ràng hơn"; gen Magnific GPT 2.6,
        // ArtGen/Hud/xu_exp/cat_xu_exp.py --game): khung viên thuốc viền mực dày + vành kem + rãnh tím sẫm (exp_khung), ruột xanh (exp_day),
        // cấp tối đa ruột vàng (exp_day_vang, TopBars đổi lúc chạy); cả ba 9-slice ngang, đầu 70 px trên ảnh cao 128. Lòng chứa ruột ("lo")
        // phủ cả nét mực trong của rãnh để nét ruột trùng nét rãnh (không thành hai lớp). Thiếu ảnh thì như bản cũ (viên thuốc Sketch.Pill tô màu).
        const string ExpDir = "Assets/03 Art/Hud/";
        const float ExpPx = 128, ExpCap = 70;
        static readonly Vector4 ExpLo = new Vector4(24, 25, 25, 23); // lề lòng chứa ruột trong ảnh khung (px): trái, trên, phải, dưới

        static (RectTransform fill, TextMeshProUGUI text, Image star, TextMeshProUGUI num, Sprite fillMax) BuildExpBar(RectTransform hud, Transform ring)
        {
            var border = new Vector4(ExpCap, 0, ExpCap, 0);
            var khung = Spr(ExpDir + "exp_khung.png", border);
            var day = Spr(ExpDir + "exp_day.png", border);
            var vang = Spr(ExpDir + "exp_day_vang.png", border);
            bool v2 = khung && day;
            float k = BarH / ExpPx; // đơn vị UI trên một px ảnh thanh

            var oldBar = hud.Find("thanh_exp");
            if (oldBar) Object.DestroyImmediate(oldBar.gameObject);
            var bar = HomeSceneMenu.Node(hud, "thanh_exp");
            Ignore(bar);
            bar.Place(new Vector2(0, 1), new Vector2(BarX, RowY), new Vector2(BarW, BarH), new Vector2(0, 0.5f));
            var nen = HomeSceneMenu.Img(bar, "nen", v2 ? khung : Sketch.Pill, v2 ? Color.white : BarBg, false, true);
            nen.rectTransform.Stretch();
            if (v2) nen.pixelsPerUnitMultiplier = 1 / k;
            var lo = HomeSceneMenu.Node(bar, "lo", typeof(RectMask2D));
            if (v2) lo.Stretch(ExpLo.x * k, ExpLo.y * k, ExpLo.z * k, ExpLo.w * k);
            else lo.Stretch(6, 6, 6, 6);
            var fill = HomeSceneMenu.Img(lo, "day", v2 ? day : Sketch.Pill, v2 ? Color.white : BarFill, false, true);
            if (v2) fill.pixelsPerUnitMultiplier = ExpPx / (BarH - (ExpLo.y + ExpLo.w) * k); // đầu ruột tròn theo bề cao lòng
            var frt = fill.rectTransform;
            frt.anchorMin = new Vector2(0, 0);
            frt.anchorMax = new Vector2(0, 1);
            frt.pivot = new Vector2(0, 0.5f);
            frt.anchoredPosition = Vector2.zero;
            frt.sizeDelta = new Vector2(BarW * 0.4f, 0);
            var expText = HomeSceneMenu.Text(bar, "chu", v2 ? 34 : 28, Color.white);
            expText.rectTransform.Stretch(StarSize * 0.5f + 8, 0, v2 ? 18 : 12, 2); // chừa chỗ sao cấp đè đầu thanh
            expText.enableAutoSizing = true;
            expText.fontSizeMin = 16;
            expText.fontSizeMax = v2 ? 34 : 28;
            expText.textWrappingMode = TextWrappingModes.NoWrap;
            ShopPageMenu.Ink(expText, v2 ? 0.34f : 0.3f);
            if (ring) bar.SetSiblingIndex(ring.GetSiblingIndex());

            // sao cấp tím đè đầu thanh EXP, số cấp ở giữa (huy hiệu tròn vong_cap ẩn lúc chạy, TopBars)
            var oldStar = hud.Find("sao_cap");
            if (oldStar) Object.DestroyImmediate(oldStar.gameObject);
            var star = HomeSceneMenu.Img(hud, "sao_cap", IconV4("sao_cap"), Color.white);
            Ignore(star.rectTransform);
            star.preserveAspect = true;
            star.rectTransform.Place(new Vector2(0, 1), new Vector2(BarX + 4, RowY + 2), new Vector2(StarSize, StarSize), new Vector2(0.5f, 0.5f));
            star.transform.SetSiblingIndex(bar.GetSiblingIndex() + 1);
            var starNum = HomeSceneMenu.Text(star.transform, "so", 42, Color.white);
            starNum.rectTransform.Place(new Vector2(0.5f, 0.5f), new Vector2(0, -5), new Vector2(StarSize * 0.56f, StarSize * 0.4f), new Vector2(0.5f, 0.5f));
            starNum.enableAutoSizing = true;
            starNum.fontSizeMin = 18;
            starNum.fontSizeMax = 42;
            starNum.textWrappingMode = TextWrappingModes.NoWrap;
            ShopPageMenu.Ink(starNum, 0.32f);
            return (frt, expText, star, starNum, v2 ? vang : null);
        }

        // chỉ dựng lại thanh EXP + sao cấp trong App.prefab (không đụng banner, cột ô, nút như menu "Sảnh bản 4")
        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Sảnh: thanh EXP nét v2")]
        public static void PatchExpBar()
        {
            if (!Init()) return;
            var contents = PrefabUtility.LoadPrefabContents(AppPath);
            try
            {
                var bars = contents.GetComponentInChildren<TopBars>(true);
                if (!bars)
                {
                    Debug.LogError("[Sảnh] App.prefab không có TopBars");
                    return;
                }
                var hud = new SerializedObject(bars).FindProperty("hud").objectReferenceValue as RectTransform;
                if (!hud)
                {
                    Debug.LogError("[Sảnh] TopBars chưa có hud");
                    return;
                }
                var (fill, text, star, num, fillMax) = BuildExpBar(hud, hud.Find("vong_cap"));
                bars.SetExpBar(fill, text, fillMax);
                bars.SetLevelStar(star.rectTransform, num);
                EditorUtility.SetDirty(bars);
                PrefabUtility.SaveAsPrefabAsset(contents, AppPath);
                Debug.Log("[Sảnh] Đã dựng thanh EXP nét v2 + sao cấp ở " + AppPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        static void Ignore(RectTransform rt)
        {
            if (!rt.TryGetComponent<LayoutElement>(out var le)) le = rt.gameObject.AddComponent<LayoutElement>();
            le.ignoreLayout = true;
        }

        // banner: thẻ ảnh (mặt nạ bo góc + ảnh + viền trắng giấy) ở trên, dải tối riêng ở dưới (tên trái, khiên bậc Đấu Trường phải) như
        // sảnh Clash Royale; chạm cả khối (ClickCatcher) mở hồ sơ
        // tướng tiền cảnh: tâm chân cách mép trái banner FgX, cao FgH (nhô khỏi mép trên dải ảnh ~FgH - ArtH)
        const float FgX = 230, FgH = 236;

        static (RectTransform root, Image art, TextMeshProUGUI name, Image rank, ClickCatcher click, BannerView view) BuildBanner(RectTransform hud)
        {
            var old = hud.Find("banner_nguoi_choi");
            if (old) Object.DestroyImmediate(old.gameObject);
            var root = HomeSceneMenu.Img(hud, "banner_nguoi_choi", null, new Color(1, 1, 1, 0), true);
            Ignore(root.rectTransform);
            root.rectTransform.Place(new Vector2(0, 1), new Vector2(BannerX, BannerY), new Vector2(BannerW, DuoiTop + DuoiH), new Vector2(0, 1));
            var card = HomeSceneMenu.Node(root.transform, "the_anh");
            card.anchorMin = new Vector2(0, 1);
            card.anchorMax = new Vector2(1, 1);
            card.pivot = new Vector2(0.5f, 1);
            card.anchoredPosition = Vector2.zero;
            card.sizeDelta = new Vector2(0, ArtH);
            var mat = HomeSceneMenu.Img(card, "mat", MatXien, Color.white, false, false);
            mat.rectTransform.Stretch();
            mat.gameObject.AddComponent<Mask>().showMaskGraphic = false;
            var art = BannerArt(mat.transform);
            var fxLayer = HomeSceneMenu.Node(mat.transform, "hieu_ung");
            fxLayer.Stretch();
            var vien = HomeSceneMenu.Img(card, "vien", KhungXien, Color.white, false, false);
            vien.rectTransform.Stretch();
            var fgRoot = HomeSceneMenu.Node(root.transform, "tien_canh");
            fgRoot.Place(new Vector2(0, 1), new Vector2(FgX, -ArtH + 6), new Vector2(10, 10), new Vector2(0.5f, 0));
            var fgArt = FgArtLayer(root.transform);
            var (panel, name, rank) = NameStrip(root.transform, 36, RankSz);
            panel.sprite = DuoiXien;
            panel.type = Image.Type.Simple;
            panel.pixelsPerUnitMultiplier = 1;
            panel.color = new Color(0.04f, 0.03f, 0.07f, 0.86f); // người dùng 2026-12-02: "đậm hơn"
            panel.transform.SetAsFirstSibling(); // sau thẻ ảnh: mép trên dải nằm dưới viền khung, liền một khối
            panel.rectTransform.Place(new Vector2(0, 1), new Vector2(0, -DuoiTop), new Vector2(BannerW, DuoiH), new Vector2(0, 1));
            float band = DuoiH - DuoiIn; // phần dải lộ dưới khung
            // khiên bậc Đấu Trường to (người dùng 2026-12-02: "làm to hơn và rõ hơn"): cao hơn dải, đè lên mép dưới khung như huy hiệu, nên là con
            // của banner vẽ sau cùng (trên khung); sát đường chéo, đáy khiên không lấn ra mép xiên
            float rankX = DuoiEdge(DuoiH) - RankSz / 2 + 2, rankY = -(DuoiTop + DuoiIn + band / 2);
            rank.transform.SetParent(root.transform, false);
            rank.transform.SetAsLastSibling();
            rank.rectTransform.Place(new Vector2(0, 1), new Vector2(rankX, rankY), new Vector2(RankSz, RankSz), new Vector2(0.5f, 0.5f));
            name.rectTransform.Stretch(NameLeft, DuoiIn + 2, BannerW - (rankX - RankSz / 2 - 10), 2);
            var click = root.gameObject.AddComponent<ClickCatcher>();
            var view = root.gameObject.AddComponent<BannerView>();
            view.Setup(art, fxLayer, fgRoot, FgH, fgArt);
            return (root.rectTransform, art, name, rank, click, view);
        }

        // lớp tiền cảnh vẽ riêng (BannerDef.art, vd Tí Tách lướt sóng): ảnh ngoài mặt nạ, trên viền (nhô qua viền như nhân vật banner của
        // họ); BannerView căn theo khung ảnh nền mỗi khung, bật khi tiền cảnh đang dùng có ảnh vẽ
        static Image FgArtLayer(Transform parent)
        {
            var img = HomeSceneMenu.Img(parent, "tien_canh_ve", null, Color.white);
            img.rectTransform.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(100, 100), new Vector2(0.30f, 0.24f));
            img.gameObject.SetActive(false);
            return img;
        }

        // dải tối tên người chơi: tên chữ sáng viền mực bên trái, khiên bậc Đấu Trường bên phải
        static (Image panel, TextMeshProUGUI name, Image rank) NameStrip(Transform parent, float size, float rankSize)
        {
            var panel = HomeSceneMenu.Img(parent, "dai_ten", Sketch.Panel, NamePanel, false, true);
            panel.pixelsPerUnitMultiplier = 1.4f;
            var name = HomeSceneMenu.Text(panel.transform, "ten", size, Color.white, TextAlignmentOptions.MidlineLeft);
            name.rectTransform.Stretch(22, 4, rankSize + 30, 4);
            name.enableAutoSizing = true;
            name.fontSizeMin = size * 0.55f;
            name.fontSizeMax = size;
            name.textWrappingMode = TextWrappingModes.NoWrap;
            ShopPageMenu.Ink(name, 0.28f);
            var rank = HomeSceneMenu.Img(panel.transform, "hang_dau_truong", Spr(RankArt), Color.white);
            rank.preserveAspect = true;
            rank.rectTransform.Place(new Vector2(1, 0.5f), new Vector2(-rankSize / 2 - 12, 0), new Vector2(rankSize, rankSize), new Vector2(0.5f, 0.5f));
            return (panel, name, rank);
        }

        // cột trái: Lọ Bi + 3 ưu đãi trong nhóm (lùi theo ô AFK), ô nhỏ hơn, hình gọn trong ô, icon ưu đãi theo mã
        static void LeftColumn(HubShop shop, SerializedObject sso, RectTransform group)
        {
            var piggy = sso.FindProperty("piggy").objectReferenceValue as SketchButton;
            var bubbles = sso.FindProperty("bubbles");
            var tiles = new System.Collections.Generic.List<RectTransform>();
            if (piggy) tiles.Add(piggy.Rect);
            for (int i = 0; i < bubbles.arraySize; i++)
            {
                var b = bubbles.GetArrayElementAtIndex(i).FindPropertyRelative("button").objectReferenceValue as SketchButton;
                if (b) tiles.Add(b.Rect);
            }
            for (int i = 0; i < tiles.Count; i++)
            {
                var rt = tiles[i];
                rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 1);
                rt.sizeDelta = new Vector2(T, T);
                rt.anchoredPosition = new Vector2(0, -i * Step);
                rt.localEulerAngles = Vector3.zero;
                bool isPiggy = piggy && rt == piggy.Rect;
                var hinh = rt.Find("hinh") as RectTransform;
                var icon = hinh ? hinh.GetComponent<Image>() : null;
                var face = Face(rt, isPiggy ? IconV4("lo_bi") : icon ? icon.sprite : null, Color.white, true);
                // ưu đãi: màu lòng ô do HubShop tô lúc chạy (bubbles[i].tile); Lọ Bi giữ màu trời
                var nenImg = rt.Find("nen_o").GetComponent<Image>();
                nenImg.color = isPiggy ? ShopHue.Sky.fill : ShopHue.Gold.fill;
                if (icon && icon != face) Object.DestroyImmediate(icon.gameObject);
                // nhịp thở nhẹ cho hình (người dùng 2026-11-27 dặn ưu đãi phải thở)
                var br = face.GetComponent<Breathe>();
                if (!br) br = face.gameObject.AddComponent<Breathe>();
                br.amount = 0.05f;
                br.period = 1.8f;
                br.phase = i * 0.31f;
                // chữ đồng hồ / số đáy ô: nhỏ lại theo ô
                foreach (var t in rt.GetComponentsInChildren<TextMeshProUGUI>(true))
                {
                    t.fontSizeMax = Mathf.Min(t.fontSizeMax > 0 ? t.fontSizeMax : 28, 26);
                    t.transform.SetAsLastSibling();
                }
                var dotT = rt.Find("cham");
                if (dotT) dotT.SetAsLastSibling();
            }
            // trỏ lại hình / lòng ô của từng ưu đãi
            for (int i = 0; i < bubbles.arraySize; i++)
            {
                var el = bubbles.GetArrayElementAtIndex(i);
                var b = el.FindPropertyRelative("button").objectReferenceValue as SketchButton;
                if (!b) continue;
                el.FindPropertyRelative("icon").objectReferenceValue = b.Rect.Find("hinh").GetComponent<Image>();
                el.FindPropertyRelative("tile").objectReferenceValue = b.Rect.Find("nen_o").GetComponent<Image>();
            }
            sso.ApplyModifiedPropertiesWithoutUndo();
            // thanh Lọ Bi trong đáy ô: theo bề ngang ô mới
            if (piggy)
                foreach (Transform c in piggy.Rect)
                    if (c.name.StartsWith("thanh"))
                    {
                        var crt = (RectTransform)c;
                        crt.sizeDelta = new Vector2(T - 30, crt.sizeDelta.y);
                        c.SetAsLastSibling();
                    }
            if (group)
            {
                group.anchorMin = Vector2.zero;
                group.anchorMax = Vector2.one;
                group.offsetMin = Vector2.zero;
                group.offsetMax = Vector2.zero;
            }
            shop.SetHubIcons(OfferKeys.Select(k => new HubShop.HubIcon { key = k, sprite = IconV4(k) }).Where(h => h.sprite).ToArray());
            EditorUtility.SetDirty(shop);
        }

        // cột phải: công trình thành ô gọn, hình v4 giữa ô, không chữ
        static void RightColumn(GameObject contents)
        {
            var dock = contents.GetComponentInChildren<LobbyDock>(true);
            if (!dock)
            {
                Debug.LogError("[Sảnh bản 4] App.prefab không có LobbyDock (cột phải)");
                return;
            }
            var items = HubScene.Buildings;
            var list = dock.Buildings;
            RectTransform col = null;
            for (int i = 0; i < list.Length && i < items.Length; i++)
            {
                var b = list[i];
                if (!b) continue;
                var slot = (RectTransform)b.transform;
                col = (RectTransform)slot.parent;
                slot.anchorMin = slot.anchorMax = slot.pivot = new Vector2(0.5f, 1);
                slot.sizeDelta = new Vector2(T, T);
                slot.anchoredPosition = new Vector2(0, -i * Step);
                slot.localEulerAngles = Vector3.zero;
                var card = Side.FirstOrDefault(c => c.icon == items[i].icon);
                if (card.sprite == null) continue; // Nhà, Cây bi: ẩn ở cột
                // lòng ô = vùng chạm cũ (b.Bg, ClickCatcher + nhún HubBuildingPress), hình = b.Icon
                var bg = b.Bg;
                var brt = bg.rectTransform;
                brt.SetParent(slot, false);
                brt.Stretch();
                brt.localEulerAngles = Vector3.zero;
                Theme.SetSprite(bg, NenBo);
                bg.type = Image.Type.Simple;
                bg.color = card.hue;
                bg.raycastTarget = true;
                var vien = bg.transform.Find("vien_o") as RectTransform;
                if (!vien) vien = HomeSceneMenu.Img(bg.transform, "vien_o", KhungBo, Color.white).rectTransform;
                var vi = vien.GetComponent<Image>();
                Theme.SetSprite(vi, KhungBo);
                vi.raycastTarget = false;
                vien.Stretch();
                vien.SetSiblingIndex(0);
                var icon = b.Icon;
                Theme.SetSprite(icon, IconV4(card.sprite.Substring(3)));
                icon.preserveAspect = true;
                icon.color = Color.white;
                icon.raycastTarget = false;
                var irt = icon.rectTransform;
                irt.SetParent(bg.transform, false);
                irt.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(T * 0.72f, T * 0.72f), new Vector2(0.5f, 0.5f));
                irt.localEulerAngles = Vector3.zero;
                irt.SetSiblingIndex(1);
                var br = icon.GetComponent<Breathe>();
                if (br) Object.DestroyImmediate(br);
                var day = bg.transform.Find("day_o");
                if (day) day.gameObject.SetActive(false);
                if (b.Label) b.Label.gameObject.SetActive(false); // ô công trình chỉ có hình (người dùng: ít chi tiết, dễ nhìn)
                var drt = b.Dot.rectTransform;
                drt.anchorMin = drt.anchorMax = new Vector2(1, 1);
                drt.anchoredPosition = new Vector2(-12, -12);
                drt.SetAsLastSibling();
                b.SetTile(true, card.hue);
                EditorUtility.SetDirty(b);
            }
            if (col)
            {
                col.anchorMin = col.anchorMax = col.pivot = new Vector2(1, 1);
                col.anchoredPosition = new Vector2(-8, RightTop);
                col.sizeDelta = new Vector2(T + 16, Step * list.Length);
            }
        }

        // ảnh banner: Sprite, có mipmap (ArtImporter); ép nhập lại lần đầu (ảnh chép vào trước khi luật nhập có thư mục này)
        static void ForceBannerImport()
        {
            foreach (var b in Profile.Banners)
            {
                var path = BannerDir + b.id + ".png";
                var ti = AssetImporter.GetAtPath(path) as TextureImporter;
                if (ti && (!ti.mipmapEnabled || ti.textureType != TextureImporterType.Sprite))
                    AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            }
        }

        // ---------- Dialogs/HoSo ----------

        const float Bleed = 40, HeaderH = 330, PanelH = 520;
        // bản tối (người dùng 2026-12-04: "thiết kế lại profile background ít chi tiết đi, phối màu tối, làm nổi bật banner và các tướng cùng
        // các chỉ số lên"): nền ho_so_nen tối, ít chi tiết (ArtGen/Hud/sanh_v4/gui_gpt/ho_so_nen_toi.txt, nen_ho_so_toi.py). Trên nền tối
        // nét mực của khung chìm mất: banner có vành kem giấy (như viền sticker của tướng), dải tên / bảng số có vành tím sáng, viên lực
        // chiến vành vàng; 5 chỉ số là 5 ô sáng hơn bảng, icon và số to hơn
        static readonly Color ProfPanel = Theme.Hex("#2c2350"), ProfRim = Theme.Hex("#6c5bb0"), StatTile = Theme.Hex("#3d3170"),
            BannerRim = Theme.Hex("#fff1d2"), PowerRim = Theme.Hex("#e8b84a"), PowerFill = Theme.Hex("#1f1838");
        // BannerVanhPx: vành kem quanh banner theo px ảnh khung 1360 (khung_xien_vanh.png nở đúng bấy nhiêu, nen_ho_so_toi.py VANH)
        const float RimPx = 5, BannerVanhPx = 12;
        // chân tướng / viên lực chiến theo px ảnh nền 1024 x 1536 (đo trên ho_so_nen_toi: mặt bục elip tâm y 1006, rộng 604; mặt trước
        // 1066..1165). Viên lực chiến đè mép trước mặt bục: thấp hơn thì máy 16:9 bị bảng số che
        const float StageY = 1000, PowerY = 1062;

        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Sảnh bản 4: hồ sơ người chơi")]
        public static void BuildProfile()
        {
            var ua = Init();
            if (!ua) return;
            var kit = ua.prefabs;
            var root = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(SheetBase));
            try
            {
                root.name = "HoSo";
                var view = root.GetComponent<ModalSheet>();
                view.Configure(1080, false, true);
                var sheet = view.Sheet;
                foreach (var f in sheet.GetComponents<ContentSizeFitter>()) Object.DestroyImmediate(f);
                foreach (var l in sheet.GetComponents<LayoutGroup>()) Object.DestroyImmediate(l);
                sheet.anchorMin = Vector2.zero;
                sheet.anchorMax = Vector2.one;
                sheet.pivot = new Vector2(0.5f, 0.5f);
                sheet.offsetMin = new Vector2(-Bleed, -Bleed);
                sheet.offsetMax = new Vector2(Bleed, Bleed);
                view.SetFlat(true);
                var tape = sheet.Find("bang_keo");
                if (tape) tape.gameObject.SetActive(false);
                var page = HomeSceneMenu.Node(sheet, "noi_dung");
                page.Stretch(Bleed, Bleed, Bleed, Bleed);
                page.SetAsLastSibling();

                // nền tối (bản 2026-12-04, trước là phòng chiến tích cam): phủ kín (giữ tỉ lệ, cắt hai bên trên màn dài), chân tướng ở StageY
                var bgFrame = HomeSceneMenu.Node(page, "khung_nen", typeof(RectMask2D));
                bgFrame.Stretch(-Bleed, -Bleed, -Bleed, -Bleed);
                var bg = HomeSceneMenu.Img(bgFrame, "nen", Spr(BgPath), Color.white, true);
                bg.rectTransform.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(1024, 1536), new Vector2(0.5f, 0.5f));
                var fit = bg.gameObject.AddComponent<AspectRatioFitter>();
                fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
                fit.aspectRatio = 1024f / 1536f;
                // bục: 3 chỗ đứng (giữa, trái, phải; ProfileDialog.Team xếp theo số con trong đội), mỗi chỗ một chân dung chờ
                var stage = HomeSceneMenu.Node(bg.transform, "san_khau");
                stage.Place(new Vector2(0.5f, 1 - StageY / 1536f), Vector2.zero, new Vector2(10, 10), new Vector2(0.5f, 0));
                var slots = new ProfileDialog.Slot[3];
                for (int i = 0; i < 3; i++)
                {
                    var spot = HomeSceneMenu.Node(stage, "cho_" + i);
                    spot.Place(new Vector2(0.5f, 0), Vector2.zero, new Vector2(10, 10), new Vector2(0.5f, 0));
                    var portrait = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, spot)).GetComponent<HeroPortrait>();
                    portrait.name = "chan_dung";
                    var prt = (RectTransform)portrait.transform;
                    prt.anchorMin = prt.anchorMax = new Vector2(0.5f, 0);
                    prt.anchoredPosition = Vector2.zero;
                    slots[i] = new ProfileDialog.Slot { root = spot, portrait = portrait };
                }

                var body = HomeSceneMenu.Node(page, "an_toan", typeof(SafeArea));
                body.Stretch();
                // nút đóng của tờ giấy gốc nằm trong prefab lồng (không dời được) và bị lớp nội dung đè: ẩn, dựng nút X riêng ở vùng an toàn
                view.Close.gameObject.SetActive(false);

                // ---- đầu màn: banner chỉ ảnh (chạm mở bảng chọn banner); dải tên riêng dưới: huy hiệu cấp, tên, khiên bậc Đấu Trường,
                // nút đổi tên, nút đổi banner (người dùng 2026-12-02: tên tách khỏi banner, góc phải rank Đấu Trường)
                var ban = HomeSceneMenu.Img(body, "banner", null, new Color(1, 1, 1, 0), true);
                ban.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -14), new Vector2(1040, 1040 / XienK), new Vector2(0.5f, 1));
                Rim(ban.rectTransform, Spr(V4 + "khung_xien_vanh.png", Vector4.zero), BannerRim, BannerVanhPx * 1040 / XienPx, false);
                var mat = HomeSceneMenu.Img(ban.transform, "mat", MatXien, Color.white, false, false);
                mat.rectTransform.Stretch();
                mat.gameObject.AddComponent<Mask>().showMaskGraphic = false;
                var art = BannerArt(mat.transform);
                var headFx = HomeSceneMenu.Node(mat.transform, "hieu_ung");
                headFx.Stretch();
                var vien = HomeSceneMenu.Img(ban.transform, "vien", KhungXien, Color.white, false, false);
                vien.rectTransform.Stretch();
                // tướng tiền cảnh: chân ở mép dưới banner, lệch trái, nhô lên trên mép banner
                var headFg = HomeSceneMenu.Node(ban.transform, "tien_canh");
                headFg.Place(new Vector2(0, 0), new Vector2(250, 8), new Vector2(10, 10), new Vector2(0.5f, 0));
                var headFgArt = FgArtLayer(ban.transform);
                var headView = ban.gameObject.AddComponent<BannerView>();
                headView.Setup(art, headFx, headFg, 340, headFgArt);
                var bannerBtn = ban.gameObject.AddComponent<SketchButton>();
                var (outlined, plain) = ShopPageMenu.KitLabelMats();
                bannerBtn.Setup(ban, null, false, null, null, outlined, plain);
                bannerBtn.SetColor(new Color(1, 1, 1, 0));
                var (strip, name, rankImg) = NameStrip(body, 54, 88);
                strip.raycastTarget = true;
                strip.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -14 - 1040 / XienK - 8), new Vector2(1040, 112), new Vector2(0.5f, 1));
                strip.color = new Color(NamePanel.r, NamePanel.g, NamePanel.b, 1); // đặc: vành sau không lộ qua
                Rim(strip.rectTransform, Sketch.Panel, ProfRim, RimPx, true).pixelsPerUnitMultiplier = strip.pixelsPerUnitMultiplier;
                name.rectTransform.offsetMin = new Vector2(200, 4);
                name.rectTransform.offsetMax = new Vector2(-330, -4);
                rankImg.rectTransform.anchoredPosition = new Vector2(-276, 0);
                // huy hiệu cấp + số: to, nhô ra trên dưới dải (người dùng 2026-12-02: "phóng to logo này lên cho dễ thấy và nhìn rõ level")
                var badge = HomeSceneMenu.Img(strip.transform, "huy_hieu", Spr(BadgeArt), Color.white);
                badge.preserveAspect = true;
                badge.rectTransform.Place(new Vector2(0, 0.5f), new Vector2(100, 6), new Vector2(180, 210), new Vector2(0.5f, 0.5f));
                // số cấp lấp kín vòng tròn kem của huy hiệu (vòng ~43% bề ngang ảnh, tâm cao hơn tâm khung ~1,5%; người dùng 2026-12-02: "text
                // chưa fit trong ô tròn vàng, cho to ra nữa")
                var lv = HomeSceneMenu.Text(badge.transform, "so", 72, Theme.Ink);
                lv.rectTransform.Place(new Vector2(0.5f, 0.5f), new Vector2(0, 4), new Vector2(84, 62), new Vector2(0.5f, 0.5f));
                lv.margin = Vector4.zero;
                lv.characterSpacing = -4;
                lv.textWrappingMode = TextWrappingModes.NoWrap;
                lv.enableAutoSizing = true;
                lv.fontSizeMin = 28;
                lv.fontSizeMax = 72;
                var rename = NewTile(strip.transform, "doi_ten", IconV4("pen"), ShopHue.Gold.fill, 80, false, out _, out _);
                rename.Rect.Place(new Vector2(1, 0.5f), new Vector2(-166, 0), new Vector2(80, 80), new Vector2(0.5f, 0.5f));
                var pick = NewTile(strip.transform, "doi_banner", IconV4("crown"), ShopHue.Grape.fill, 80, false, out _, out _);
                pick.Rect.Place(new Vector2(1, 0.5f), new Vector2(-66, 0), new Vector2(80, 80), new Vector2(0.5f, 0.5f));

                // ---- giữa: đội hình trên bục, viên lực chiến đội dưới bục (người dùng 2026-12-02: 3 tướng đội hiện tại, lực chiến theo đội)
                var plate = Pill(bg.transform, "luc_chien_doi", AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Fallback/Icons/sword.png"), out var teamPower);
                plate.Place(new Vector2(0.5f, 1 - PowerY / 1536f), Vector2.zero, new Vector2(320, 80), new Vector2(0.5f, 0.5f));
                plate.GetComponent<Image>().color = PowerFill;
                Rim(plate, Sketch.Pill, PowerRim, RimPx, true);
                teamPower.fontSizeMax = 46;

                // ---- dưới: bảng số + 5 đảo
                var panel = HomeSceneMenu.Img(body, "bang_so", Sketch.Panel, ProfPanel, true, true);
                panel.rectTransform.Place(new Vector2(0.5f, 0), new Vector2(0, 20), new Vector2(1040, PanelH), new Vector2(0.5f, 0));
                Rim(panel.rectTransform, Sketch.Panel, ProfRim, RimPx, true);
                var cups = StatCell(panel.rectTransform, "cup", IconV4("cup"), 0);
                var power = StatCell(panel.rectTransform, "luc_chien", AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Fallback/Icons/sword.png") ?? IconV4("crown"), 1);
                var heroes = StatCell(panel.rectTransform, "tuong", IconV4("so_the"), 2);
                var badges = StatCell(panel.rectTransform, "huy_hieu", IconV4("den"), 3);
                var wins = StatCell(panel.rectTransform, "thang", IconV4("crown"), 4);
                var islesTitle = HomeSceneMenu.Text(panel.transform, "tieu_de_dao", 34, Color.white, TextAlignmentOptions.MidlineLeft);
                islesTitle.rectTransform.Place(new Vector2(0, 1), new Vector2(110, -250), new Vector2(800, 50), new Vector2(0, 0.5f));
                ShopPageMenu.Ink(islesTitle, 0.22f);
                var flagIcon = HomeSceneMenu.Img(panel.transform, "co", IconV4("flag"), Color.white);
                flagIcon.preserveAspect = true;
                flagIcon.rectTransform.Place(new Vector2(0, 1), new Vector2(62, -250), new Vector2(64, 64), new Vector2(0.5f, 0.5f));
                var isles = new ProfileDialog.Isle[5];
                for (int i = 0; i < 5; i++) isles[i] = IsleChip(panel.rectTransform, i);

                var closeBtn = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonRound.gameObject, body)).GetComponent<SketchButton>();
                closeBtn.name = "dong_ho_so";
                closeBtn.SetRole(BtnColor.Red);
                closeBtn.SetText("");
                closeBtn.Rect.Place(new Vector2(1, 1), new Vector2(-58, -52), new Vector2(92, 92), new Vector2(0.5f, 0.5f));

                // ---- bảng chọn banner
                var (bannerPanel, bannerTitle, bannerClose, bannerList, rowTpl) = BannerPanel(page, kit);
                // ---- bảng đổi tên
                var (renamePanel, renameTitle, input, ok, cancel) = RenamePanel(page, kit);

                var dlg = root.AddComponent<ProfileDialog>();
                dlg.Setup(new ProfileDialog.Parts
                {
                    slots = slots, teamPower = teamPower, bannerArt = art, name = name, level = lv, rank = rankImg, bannerView = headView, sectionTpl = sectionTpl,
                    rename = rename, bannerBtn = pick, bannerTap = bannerBtn,
                    cups = cups, power = power, heroes = heroes, badges = badges, wins = wins, islesTitle = islesTitle, isles = isles,
                    bannerPanel = bannerPanel, bannerTitle = bannerTitle, bannerClose = bannerClose, bannerList = bannerList, rowTpl = rowTpl,
                    renamePanel = renamePanel, renameTitle = renameTitle, input = input, renameOk = ok, renameCancel = cancel, close = closeBtn,
                });
                var saved = PrefabUtility.SaveAsPrefabAsset(root, DialogPath).GetComponent<ProfileDialog>();
                var kitAsset = ua.prefabs;
                if (!kitAsset.dialogs.Any(x => x is ProfileDialog))
                {
                    kitAsset.dialogs.Add(saved);
                    EditorUtility.SetDirty(kitAsset);
                }
                AssetDatabase.SaveAssets();
                Debug.Log("[Sảnh bản 4] Đã dựng " + DialogPath + " (UiKit.dialogs)");
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        // vành sau một ảnh (cùng neo, rộng hơn px mỗi phía, nằm ngay sau nó): trên nền tối nét mực của khung chìm, vành sáng làm nổi khối
        static Image Rim(RectTransform target, Sprite s, Color c, float px, bool sliced)
        {
            var img = HomeSceneMenu.Img(target.parent, target.name + "_vanh", s, c, false, sliced);
            var r = img.rectTransform;
            r.anchorMin = target.anchorMin;
            r.anchorMax = target.anchorMax;
            r.pivot = target.pivot;
            r.sizeDelta = target.sizeDelta + Vector2.one * (2 * px);
            r.anchoredPosition = target.anchoredPosition + new Vector2(px * (2 * target.pivot.x - 1), px * (2 * target.pivot.y - 1));
            r.SetSiblingIndex(target.GetSiblingIndex());
            return img;
        }

        // viên tối có icon + chữ sáng
        static RectTransform Pill(Transform parent, string name, Sprite icon, out TextMeshProUGUI text)
        {
            var pill = HomeSceneMenu.Img(parent, name, Sketch.Pill, Strip, false, true);
            text = HomeSceneMenu.Text(pill.transform, "chu", 34, Color.white);
            text.rectTransform.Stretch(icon ? 70 : 20, 4, 20, 4);
            text.enableAutoSizing = true;
            text.fontSizeMin = 18;
            text.fontSizeMax = 34;
            text.textWrappingMode = TextWrappingModes.NoWrap;
            ShopPageMenu.Ink(text, 0.24f);
            if (icon)
            {
                var ic = HomeSceneMenu.Img(pill.transform, "icon", icon, Color.white);
                ic.preserveAspect = true;
                ic.rectTransform.Place(new Vector2(0, 0.5f), new Vector2(42, 0), new Vector2(64, 64), new Vector2(0.5f, 0.5f));
            }
            return pill.rectTransform;
        }

        // ô số: ô sáng hơn bảng (bản tối 2026-12-04), icon trên, số to, nhãn nhỏ (5 ô một hàng)
        static ProfileDialog.Stat StatCell(RectTransform panel, string name, Sprite icon, int i)
        {
            const float w = 196;
            var cell = HomeSceneMenu.Node(panel, "o_" + name);
            cell.Place(new Vector2(0.5f, 1), new Vector2((i - 2) * (w + 6), -24), new Vector2(w, 204), new Vector2(0.5f, 1));
            var tile = HomeSceneMenu.Img(cell, "nen", Sketch.Panel, StatTile, false, true);
            tile.pixelsPerUnitMultiplier = 1.6f;
            tile.rectTransform.Stretch(3, 0, 3, 0);
            var ic = HomeSceneMenu.Img(cell, "icon", icon, Color.white);
            ic.preserveAspect = true;
            ic.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -10), new Vector2(84, 84), new Vector2(0.5f, 1));
            var v = HomeSceneMenu.Text(cell, "so", 50, Color.white);
            v.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -94), new Vector2(w - 16, 60), new Vector2(0.5f, 1));
            v.enableAutoSizing = true;
            v.fontSizeMin = 24;
            v.fontSizeMax = 50;
            v.textWrappingMode = TextWrappingModes.NoWrap;
            ShopPageMenu.Ink(v, 0.22f);
            var l = HomeSceneMenu.Text(cell, "nhan", 24, Muted);
            l.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -152), new Vector2(w - 16, 46), new Vector2(0.5f, 1));
            l.enableAutoSizing = true;
            l.fontSizeMin = 14;
            l.fontSizeMax = 24;
            l.font = Theme.Body;
            return new ProfileDialog.Stat { value = v, label = l };
        }

        // ô đảo: đĩa màu hệ + icon hệ, thanh tiến độ bo tròn (lòng tối, vạch đầy đổi bề rộng chứ không kéo giãn: người dùng chê thanh Filled
        // bị giãn), số ải, dấu tích xanh khi chinh phục
        static ProfileDialog.Isle IsleChip(RectTransform panel, int i)
        {
            const float w = 196;
            var cell = HomeSceneMenu.Node(panel, "dao_" + i);
            cell.Place(new Vector2(0.5f, 1), new Vector2((i - 2) * (w + 6), -296), new Vector2(w, 200), new Vector2(0.5f, 1));
            var disk = HomeSceneMenu.Img(cell, "dia", Sketch.InkDot, Color.white);
            disk.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, 0), new Vector2(108, 108), new Vector2(0.5f, 1));
            var icon = HomeSceneMenu.Img(disk.transform, "icon", null, Color.white);
            icon.preserveAspect = true;
            icon.rectTransform.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(70, 70), new Vector2(0.5f, 0.5f));
            // vành sáng sau lòng thanh (người dùng 2026-12-03: "viền mờ quá, không rõ ràng": lòng BarBg gần trùng màu tờ, nét mực chìm
            // vào nền tối) — rộng hơn lòng 5 px mỗi phía: nét mực ngoài, vành sáng, lòng tối
            var rim = HomeSceneMenu.Img(cell, "vien", Sketch.Pill, BarRim, false, true);
            rim.pixelsPerUnitMultiplier = 2.4f;
            rim.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -119), new Vector2(160, 40), new Vector2(0.5f, 1));
            var track = HomeSceneMenu.Img(cell, "thanh", Sketch.Pill, BarBg, false, true);
            track.pixelsPerUnitMultiplier = 2.4f;
            track.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -124), new Vector2(150, 30), new Vector2(0.5f, 1));
            var lo = HomeSceneMenu.Node(track.transform, "lo", typeof(RectMask2D));
            lo.Stretch(5, 5, 5, 5);
            var fill = HomeSceneMenu.Img(lo, "day", Sketch.Pill, BarFill, false, true);
            fill.pixelsPerUnitMultiplier = 3.2f;
            var frt = fill.rectTransform;
            frt.anchorMin = new Vector2(0, 0);
            frt.anchorMax = new Vector2(0, 1);
            frt.pivot = new Vector2(0, 0.5f);
            frt.anchoredPosition = Vector2.zero;
            frt.sizeDelta = new Vector2(70, 0);
            var text = HomeSceneMenu.Text(cell, "so", 28, Color.white);
            text.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -158), new Vector2(w, 40), new Vector2(0.5f, 1));
            ShopPageMenu.Ink(text, 0.22f);
            var check = HomeSceneMenu.Img(cell, "tich", AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Fallback/Icons/check.png"), Theme.Hex("#5fc23a"));
            check.preserveAspect = true;
            check.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(44, 6), new Vector2(54, 54), new Vector2(0.5f, 1));
            check.gameObject.SetActive(false);
            return new ProfileDialog.Isle { disk = disk, icon = icon, fill = frt, fillImg = fill, text = text, check = check.gameObject };
        }

        // bảng chọn banner: nền tối, tờ tối trượt từ đáy, tiêu đề, nút đóng, danh sách cuộn (dòng mẫu ẩn)
        static TextMeshProUGUI sectionTpl; // dòng tiêu đề mục mẫu của bảng chọn banner (BannerPanel dựng, BuildProfile gắn)

        static (GameObject panel, TextMeshProUGUI title, SketchButton close, RectTransform list, ProfileDialog.Row tpl) BannerPanel(RectTransform page, UiKit kit)
        {
            var root = HomeSceneMenu.Img(page, "bang_banner", null, new Color(0, 0, 0, 0.55f), true);
            root.rectTransform.Stretch(-Bleed, -Bleed, -Bleed, -Bleed);
            // tờ giữa màn (người dùng 2026-12-02: "pop up đổi banner để giữa màn đi")
            var sheet = HomeSceneMenu.Img(root.transform, "to", Sketch.Panel, Panel, true, true);
            sheet.rectTransform.Place(new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(1000, 1180), new Vector2(0.5f, 0.5f));
            var title = HomeSceneMenu.Text(sheet.transform, "tieu_de", 46, Color.white);
            title.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -24), new Vector2(700, 70), new Vector2(0.5f, 1));
            ShopPageMenu.Ink(title, 0.24f);
            var close = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonRound.gameObject, sheet.transform)).GetComponent<SketchButton>();
            close.name = "dong";
            close.SetRole(BtnColor.Red);
            close.SetText("");
            // tâm nút sát góc tờ, đè lên mép (người dùng 2026-12-03: "neo lại nút tắt ra góc hẳn"; cũ -60, -58 nằm lọt trong tờ)
            close.Rect.Place(new Vector2(1, 1), new Vector2(-14, -14), new Vector2(84, 84), new Vector2(0.5f, 0.5f));
            var scrollGo = HomeSceneMenu.Node(sheet.transform, "cuon", typeof(CanvasRenderer), typeof(Image), typeof(ScrollRect)).gameObject;
            var srt = (RectTransform)scrollGo.transform;
            srt.Stretch(20, 110, 20, 20);
            scrollGo.GetComponent<Image>().color = new Color(1, 1, 1, 0);
            var scroll = scrollGo.GetComponent<ScrollRect>();
            scroll.horizontal = false;
            scroll.vertical = true;
            scroll.scrollSensitivity = 30;
            var viewport = HomeSceneMenu.Node(scrollGo.transform, "khung", typeof(RectMask2D));
            viewport.Stretch();
            var content = HomeSceneMenu.Node(viewport, "danh_sach", typeof(VerticalLayoutGroup), typeof(ContentSizeFitter));
            content.anchorMin = new Vector2(0, 1);
            content.anchorMax = new Vector2(1, 1);
            content.pivot = new Vector2(0.5f, 1);
            content.anchoredPosition = Vector2.zero;
            content.sizeDelta = Vector2.zero;
            var vl = content.GetComponent<VerticalLayoutGroup>();
            vl.spacing = 24;
            vl.padding = new RectOffset(0, 0, 10, 30);
            vl.childAlignment = TextAnchor.UpperCenter;
            vl.childControlWidth = false;
            vl.childControlHeight = false;
            vl.childForceExpandWidth = false;
            vl.childForceExpandHeight = false;
            content.GetComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            scroll.viewport = viewport;
            scroll.content = content;

            // dòng mẫu: banner khung xiên 920 x 271, dải tối tên + điều kiện (chữ dừng trước mép xiên), ổ khoá, dấu đang dùng
            const float rowW = 920, rowH = rowW / XienK;
            var row = HomeSceneMenu.Img(content, "dong_mau", null, new Color(1, 1, 1, 0), true);
            row.rectTransform.sizeDelta = new Vector2(rowW, rowH);
            var le = row.gameObject.AddComponent<LayoutElement>();
            le.preferredWidth = rowW;
            le.preferredHeight = rowH;
            var m = HomeSceneMenu.Img(row.transform, "mat", MatXien, Color.white, false, false);
            m.rectTransform.Stretch();
            m.gameObject.AddComponent<Mask>().showMaskGraphic = false;
            var art = BannerArt(m.transform);
            // dòng tiền cảnh: ảnh thẻ tướng bên trái trên nền
            var heroImg = HomeSceneMenu.Img(m.transform, "tuong", null, Color.white);
            heroImg.preserveAspect = true;
            heroImg.rectTransform.Place(new Vector2(0, 0.5f), new Vector2(150, 14), new Vector2(200, 250), new Vector2(0.5f, 0.5f));
            heroImg.gameObject.SetActive(false);
            var dim = HomeSceneMenu.Img(m.transform, "toi", null, new Color(0.08f, 0.06f, 0.14f, 0.62f));
            dim.rectTransform.Stretch();
            var strip = HomeSceneMenu.Img(m.transform, "dai", null, Strip);
            strip.rectTransform.anchorMin = new Vector2(0, 0);
            strip.rectTransform.anchorMax = new Vector2(1, 0);
            strip.rectTransform.pivot = new Vector2(0.5f, 0);
            // viền dưới khung xiên (khung_xien hàng 353–397 / 400) che ~32 px đáy dòng: dải bắt đầu dưới viền (mặt nạ cắt), chữ căn giữa phần
            // còn thấy 52 px trên viền (người dùng 2026-12-03 "bug tên bị che": dải 70 px sát đáy, nửa dưới chữ nằm dưới viền)
            float hid = rowH * 47f / 400f, band = 52;
            strip.rectTransform.offsetMin = Vector2.zero;
            strip.rectTransform.offsetMax = new Vector2(0, hid + band);
            var nm = HomeSceneMenu.Text(strip.transform, "ten", 38, Color.white, TextAlignmentOptions.MidlineLeft);
            float stripEnd = rowW * XienDay - 20; // mép xiên cắt dải ở ~0,74 bề ngang
            nm.rectTransform.Stretch(40, 0, rowW - stripEnd + 250, hid);
            nm.enableAutoSizing = true;
            nm.fontSizeMin = 20;
            nm.fontSizeMax = 38;
            nm.textWrappingMode = TextWrappingModes.NoWrap;
            ShopPageMenu.Ink(nm, 0.24f);
            var need = HomeSceneMenu.Text(strip.transform, "dieu_kien", 28, Theme.Yellow, TextAlignmentOptions.MidlineRight);
            need.rectTransform.Stretch(stripEnd - 250, 0, rowW - stripEnd, hid);
            need.enableAutoSizing = true;
            need.fontSizeMin = 16;
            need.fontSizeMax = 28;
            need.textWrappingMode = TextWrappingModes.NoWrap;
            ShopPageMenu.Ink(need, 0.24f);
            var v = HomeSceneMenu.Img(row.transform, "vien", KhungXien, Color.white, false, false);
            v.rectTransform.Stretch();
            var lockIcon = HomeSceneMenu.Img(row.transform, "khoa", AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Fallback/Icons/lock.png"), Color.white);
            lockIcon.preserveAspect = true;
            lockIcon.rectTransform.Place(new Vector2(0.5f, 0.5f), new Vector2(0, 24), new Vector2(110, 110), new Vector2(0.5f, 0.5f));
            var check = HomeSceneMenu.Img(row.transform, "dang_dung", IconV4("fav"), Color.white);
            check.preserveAspect = true;
            check.rectTransform.Place(new Vector2(1, 1), new Vector2(-120, -58), new Vector2(76, 76), new Vector2(0.5f, 0.5f));
            var click = row.gameObject.AddComponent<ClickCatcher>();
            var tpl = new ProfileDialog.Row
            {
                root = row.rectTransform, art = art, dim = dim, hero = heroImg, name = nm, need = need, lockIcon = lockIcon.gameObject, check = check.gameObject,
                click = click,
            };
            // dòng tiêu đề mục mẫu (NỀN / TIỀN CẢNH), ẩn
            var section = HomeSceneMenu.Text(content, "muc_mau", 40, Color.white, TextAlignmentOptions.MidlineLeft);
            section.rectTransform.sizeDelta = new Vector2(920, 64);
            var sle = section.gameObject.AddComponent<LayoutElement>();
            sle.preferredWidth = 920;
            sle.preferredHeight = 64;
            ShopPageMenu.Ink(section, 0.24f);
            section.gameObject.SetActive(false);
            sectionTpl = section;
            root.gameObject.SetActive(false);
            return (root.gameObject, title, close, content, tpl);
        }

        // bảng đổi tên: nền tối, thẻ giữa màn: tiêu đề, ô nhập, Lưu / Thôi
        static (GameObject panel, TextMeshProUGUI title, TMP_InputField input, SketchButton ok, SketchButton cancel) RenamePanel(RectTransform page, UiKit kit)
        {
            var root = HomeSceneMenu.Img(page, "bang_doi_ten", null, new Color(0, 0, 0, 0.55f), true);
            root.rectTransform.Stretch(-Bleed, -Bleed, -Bleed, -Bleed);
            var card = HomeSceneMenu.Img(root.transform, "the", Sketch.Panel, Panel, true, true);
            card.rectTransform.Place(new Vector2(0.5f, 0.5f), new Vector2(0, 160), new Vector2(900, 470), new Vector2(0.5f, 0.5f));
            var title = HomeSceneMenu.Text(card.transform, "tieu_de", 46, Color.white);
            title.rectTransform.Place(new Vector2(0.5f, 1), new Vector2(0, -28), new Vector2(700, 70), new Vector2(0.5f, 1));
            ShopPageMenu.Ink(title, 0.24f);
            var field = HomeSceneMenu.Node(card.transform, "o_nhap", typeof(CanvasRenderer), typeof(Image), typeof(TMP_InputField));
            field.Place(new Vector2(0.5f, 1), new Vector2(0, -130), new Vector2(760, 110), new Vector2(0.5f, 1));
            var fimg = field.GetComponent<Image>();
            Theme.SetSprite(fimg, Sketch.Panel);
            fimg.type = Image.Type.Sliced;
            fimg.color = Theme.Paper;
            var area = HomeSceneMenu.Node(field, "vung", typeof(RectMask2D));
            area.Stretch(28, 12, 28, 12);
            var ph = HomeSceneMenu.Text(area, "goi_y", 44, new Color(Theme.Ink2.r, Theme.Ink2.g, Theme.Ink2.b, 0.5f), TextAlignmentOptions.MidlineLeft);
            ph.rectTransform.Stretch();
            ph.textWrappingMode = TextWrappingModes.NoWrap;
            var tx = HomeSceneMenu.Text(area, "chu", 44, Theme.Ink, TextAlignmentOptions.MidlineLeft);
            tx.rectTransform.Stretch();
            tx.textWrappingMode = TextWrappingModes.NoWrap;
            tx.richText = false;
            var input = field.GetComponent<TMP_InputField>();
            input.textViewport = area;
            input.textComponent = tx;
            input.placeholder = ph;
            input.targetGraphic = fimg;
            input.lineType = TMP_InputField.LineType.SingleLine;
            input.characterLimit = Profile.NameMax;
            input.richText = false;
            var ok = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonBig.gameObject, card.transform)).GetComponent<SketchButton>();
            ok.name = "luu";
            ok.SetRole(BtnColor.Green);
            ok.SetText("");
            ok.Rect.Place(new Vector2(0.5f, 0), new Vector2(170, 40), new Vector2(300, 110), new Vector2(0.5f, 0));
            var cancel = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonBig.gameObject, card.transform)).GetComponent<SketchButton>();
            cancel.name = "thoi";
            cancel.SetRole(BtnColor.Paper);
            cancel.SetText("");
            cancel.Rect.Place(new Vector2(0.5f, 0), new Vector2(-170, 40), new Vector2(300, 110), new Vector2(0.5f, 0));
            root.gameObject.SetActive(false);
            return (root.gameObject, title, input, ok, cancel);
        }
    }
}
