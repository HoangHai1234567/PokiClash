// Sổ thẻ nền tối kiểu cửa hàng, kệ trưng bày theo độ hiếm (người dùng 2026-11-30: "phần sổ thẻ này tôi muốn màu sắc như trong shop, rõ
// thông tin, nền tối màu để nổi bật các thẻ"; "trong này cũng hiện luôn shader thẻ như trong combat"; "thiết kế kiểu này chưa đủ ấn
// tượng" → chọn "Kệ theo độ hiếm" + "Ánh kim Sử thi + HT"). Menu "PokiClash/Prefab/Hộp thoại và màn/Sổ thẻ: nền tối, viền độ hiếm" (chạy
// lại được, sửa tại chỗ giữ fileID):
// - nền cả màn tối, không viền gỗ (người dùng 2026-11-30: "để nền tối đi, không có phần gỗ gỗ viền nữa"): bàn gỗ Canvas/Nen/ban_go thành
//   caro chàm của cửa hàng (Shop/v3/nen_trang, như ShopPageMenu) lát kín màn, tắt hẳn trang giấy (Khung/trang: khung, ô kẻ, lề đỏ);
// - khung "Cách xếp thẻ": lòng chàm tối, chữ kem, tiêu đề vàng viền mực (không chữ đen đậm làm tiêu đề);
// - sprite Assets/03 Art/SoThe (ArtGen/SoThe/ve_so_the.py): đặt viền 9 mảnh nen_ke (64), bang_ke (44);
// - material ánh kim anh_kim_Epic / _Legend (shader PokiClash/UICardFoil) trong Assets/03 Art/Shaders;
// - prefab mục: Items/KeThe (CardShelf: nền mục, tia xoay, lấp lánh, băng tên, lớp viền, hàng), Items/HangKe (tấm kệ + ô thẻ thu 0,94),
//   Items/LungThe (CardBack: lưng thẻ + viên "Mở ở cấp n"), Items/AnhKimThe (Image ánh kim);
// - Screens/Cards: khối ke (xếp dọc các kệ) thay chỗ lưới luoi, tắt lưới và 5 viên chú giải (băng tên kệ đã ghi độ hiếm + trọng số);
//   viền lửa độ hiếm dùng Items/VienHiemThe + the_aura_<độ hiếm> của trận (menu "PokiClash/Prefab/Trận/Bộ bài tráo: lớp + viền độ hiếm").
// UiRefreshMenu (bàn gỗ, trang sổ) gọi lại Apply sau khi dựng lại trang giấy, để chạy menu đó không trả Sổ thẻ về giấy sáng.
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
    public static class CardsDarkMenu
    {
        const string PrefabPath = "Assets/04 Prefabs/Screens/Cards.prefab";
        const string ItemsDir = "Assets/04 Prefabs/Items/";
        const string AuraItemPath = ItemsDir + "VienHiemThe.prefab";
        const string ShelfPath = ItemsDir + "KeThe.prefab", RowPath = ItemsDir + "HangKe.prefab", BackPath = ItemsDir + "LungThe.prefab",
            FoilPath = ItemsDir + "AnhKimThe.prefab";
        const string ArtDir = "Assets/03 Art/SoThe/";
        const string ShaderDir = "Assets/03 Art/Shaders/";
        static readonly string[] Keys = { "thuong", "kha", "hiem", "suthi", "huyenthoai" }; // Thường → Huyền thoại (ve_so_the.py)
        static string MatPath(Rarity r) => $"{ShaderDir}the_aura_{r}.mat";

        static readonly Color PanelBg = Theme.Hex("#2e2b4f"); // lòng khung chàm tối, sáng hơn nền một bậc
        static readonly Color Cream = Theme.Hex("#f3ead6");
        static readonly Color Muted = Theme.Hex("#aca7c9");
        static readonly Color Gold = Theme.Hex("#ffd84a"); // tiêu đề mục cửa hàng (ShopPageMenu.Gold)
        static readonly Color Navy = Theme.Hex("#16142a");

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Sổ thẻ: nền tối, viền độ hiếm", priority = 70)]
        static void Build()
        {
            if (!Apply()) return;
            AssetDatabase.SaveAssets();
            Debug.Log("[Sổ thẻ] Đã dựng nền tối, kệ theo độ hiếm, lưng thẻ, viền lửa, ánh kim (Screens/Cards, Items/KeThe, HangKe, LungThe, AnhKimThe).");
        }

        public static bool Apply()
        {
            var ua = AssetDatabase.FindAssets("t:UiAssets");
            if (ua.Length > 0) Theme.Init(AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(ua[0])));
            var caro = ShopPageMenu.V3Sprite("nen_trang", Vector4.zero);
            var auraItem = AssetDatabase.LoadAssetAtPath<GameObject>(AuraItemPath);
            var auraImg = auraItem ? auraItem.GetComponent<Image>() : null;
            var mats = new[] { Rarity.Rare, Rarity.Epic, Rarity.Legend }.Select(r => AssetDatabase.LoadAssetAtPath<Material>(MatPath(r))).ToArray();
            if (!auraImg || mats.Any(m => !m))
            {
                Debug.LogError("[Sổ thẻ] Thiếu Items/VienHiemThe hoặc material the_aura_*: chạy menu \"PokiClash/Prefab/Trận/Bộ bài tráo: lớp + viền độ hiếm\" trước.");
                return false;
            }
            var backs = Keys.Select(k => ArtSprite("lung_" + k, Vector4.zero)).ToArray();
            var planks = Keys.Select(k => ArtSprite("ke_" + k, Vector4.zero)).ToArray();
            var panel = ArtSprite("nen_ke", new Vector4(64, 64, 64, 64));
            var band = ArtSprite("bang_ke", new Vector4(44, 44, 44, 44));
            if (backs.Any(s => !s) || planks.Any(s => !s) || !panel || !band)
            {
                Debug.LogError("[Sổ thẻ] Thiếu ảnh " + ArtDir + " (lung_*, ke_*, nen_ke, bang_ke): chạy py -3 -I ArtGen/SoThe/ve_so_the.py --assets rồi refresh.");
                return false;
            }
            var foilMats = new[] { FoilMat(Rarity.Epic), FoilMat(Rarity.Legend) };
            if (foilMats.Any(m => !m)) return false;
            // ảnh dùng chung của cửa hàng bản 3: tải thẳng, không đổi viền (viền do ShopPageMenu đặt)
            var rays = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Shop/v3/tia_xoay.png");
            var spark = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Shop/v3/lap_lanh.png");
            var pill = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Shop/v3/vien.png");

            var row = BuildRow(planks[0]);
            var shelf = BuildShelf(panel, band, rays, spark);
            var back = BuildBack(backs[0], pill);
            var foil = BuildFoil(foilMats[0]);
            if (!row || !shelf || !back || !foil) return false;

            var root = PrefabUtility.LoadPrefabContents(PrefabPath);
            try
            {
                var scene = root.GetComponent<CardsScene>();
                var frame = root.transform.Find("Canvas/An toan/Khung");
                if (!scene || !frame || !scene.Grid)
                {
                    Debug.LogError("[Sổ thẻ] Screens/Cards: không thấy CardsScene, Canvas/An toan/Khung hoặc lưới thẻ.");
                    return false;
                }
                StylePage(root.transform, frame, caro);
                var content = scene.Grid.parent; // noi_dung: cách xếp, chú giải, lưới, chú thích cuối
                StyleTexts(content);

                // lưới cũ: lớp viền (dùng khi chưa có kệ), rồi tắt cùng 5 viên chú giải
                var grid = scene.Grid;
                var layer = grid.Find("vien_hiem") as RectTransform;
                if (!layer)
                {
                    layer = new GameObject("vien_hiem", typeof(RectTransform)).GetComponent<RectTransform>();
                    layer.SetParent(grid, false);
                }
                var le = layer.GetComponent<LayoutElement>();
                if (!le) le = layer.gameObject.AddComponent<LayoutElement>();
                le.ignoreLayout = true;
                layer.SetAsFirstSibling();
                Stretch(layer);
                layer.pivot = grid.pivot;
                // Huyền thoại: viền sáng cam mịn (UICardGlow) thay viền lửa + tia gãy khúc của trận (2026-11-30)
                var legendGlow = CardUnlockMenu.LegendGlowMat();
                if (legendGlow) mats[2] = legendGlow;
                scene.SetupAura(layer, auraImg, mats);
                grid.gameObject.SetActive(false);
                var legend = content.Find("chu_giai");
                if (legend) legend.gameObject.SetActive(false);

                // khối kệ: chỗ của lưới cũ trong noi_dung
                var ke = content.Find("ke") as RectTransform;
                if (!ke)
                {
                    ke = new GameObject("ke", typeof(RectTransform)).GetComponent<RectTransform>();
                    ke.SetParent(content, false);
                }
                ke.SetSiblingIndex(grid.GetSiblingIndex());
                var vl = ke.GetComponent<VerticalLayoutGroup>();
                if (!vl) vl = ke.gameObject.AddComponent<VerticalLayoutGroup>();
                vl.spacing = 44;
                vl.childAlignment = TextAnchor.UpperCenter;
                vl.childControlWidth = vl.childControlHeight = true;
                vl.childForceExpandWidth = true;
                vl.childForceExpandHeight = false;
                vl.padding = new RectOffset(0, 0, 0, 0);
                scene.SetupShelves(ke, shelf, row, back, backs, planks, foil, foilMats);
                EditorUtility.SetDirty(scene);
                PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
                return true;
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // ---------- trang, chữ ----------

        // nền cả màn: caro chàm lát kín (lớp bàn gỗ đổi ảnh), không còn trang giấy nằm trên mặt gỗ
        static void StylePage(Transform root, Transform frame, Sprite caro)
        {
            var wood = root.Find("Canvas/Nen/ban_go");
            var wi = wood ? wood.GetComponent<Image>() : null;
            if (wi && caro)
            {
                Theme.SetSprite(wi, caro);
                wi.type = Image.Type.Tiled;
                wi.pixelsPerUnitMultiplier = 1;
                wi.preserveAspect = false;
                wi.color = Color.white;
                wood.gameObject.SetActive(true);
            }
            else Debug.LogWarning("[Sổ thẻ] Không thấy nền bàn gỗ (Canvas/Nen/ban_go): chạy menu Giao diện: bàn gỗ, trang sổ trước.");
            var page = frame.Find("trang");
            if (page) page.gameObject.SetActive(false);
        }

        static void StyleTexts(Transform content)
        {
            // khung "Cách xếp thẻ": chữ lớn nhất là tiêu đề
            var how = content.Find("cach_xep");
            if (how)
            {
                Panel(how);
                var texts = how.GetComponentsInChildren<TextMeshProUGUI>(true);
                var head = texts.OrderByDescending(t => t.fontSize).FirstOrDefault();
                foreach (var t in texts)
                    if (t == head) Title(t);
                    else t.color = Cream;
            }
            // 5 viên chú giải (lưới cũ; kệ thì tắt): chấm màu độ hiếm giữ nguyên, chữ tự co
            var legend = content.Find("chu_giai");
            if (legend)
                foreach (Transform pillT in legend)
                {
                    Panel(pillT);
                    foreach (var t in pillT.GetComponentsInChildren<TextMeshProUGUI>(true))
                    {
                        float size = t.enableAutoSizing ? t.fontSizeMax : t.fontSize;
                        t.color = Cream;
                        t.enableAutoSizing = true;
                        t.fontSizeMax = size;
                        t.fontSizeMin = Mathf.Round(size * 0.6f);
                        t.textWrappingMode = TextWrappingModes.NoWrap;
                    }
                }
            // chú thích cuối trang ("Thẻ riêng của tướng xem ở mục Tướng.")
            foreach (Transform c in content)
                if (c.TryGetComponent<TextMeshProUGUI>(out var note))
                    note.color = Muted;
        }

        static void Panel(Transform t)
        {
            var img = t.GetComponent<Image>();
            if (img) img.color = PanelBg;
        }

        // tiêu đề: vàng viền mực mỏng (material viền nướng sẵn của phông)
        static void Title(TextMeshProUGUI t)
        {
            t.color = Gold;
            var m = Theme.Outlined(t.font, 0.22f);
            if (m) t.fontSharedMaterial = m;
        }

        // ---------- ảnh, material ----------

        static Sprite ArtSprite(string name, Vector4 border)
        {
            string path = ArtDir + name + ".png";
            var ti = AssetImporter.GetAtPath(path) as TextureImporter;
            if (!ti) return null;
            bool dirty = false;
            if (ti.textureType != TextureImporterType.Sprite)
            {
                ti.textureType = TextureImporterType.Sprite;
                dirty = true;
            }
            if (ti.spriteBorder != border)
            {
                ti.spriteBorder = border;
                dirty = true;
            }
            if (dirty) ti.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        // ánh kim: Sử thi nguội (tím, lam, bạc hà), Huyền thoại ấm (vàng, đào, hồng), Huyền thoại đậm hơn, vệt kem rõ hơn
        static Material FoilMat(Rarity r)
        {
            var shader = Shader.Find("PokiClash/UICardFoil");
            if (!shader)
            {
                Debug.LogError("[Sổ thẻ] Không thấy shader PokiClash/UICardFoil (Assets/03 Art/Shaders/UICardFoil.shader).");
                return null;
            }
            string path = $"{ShaderDir}anh_kim_{r}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m)
            {
                m = new Material(shader) { name = "anh_kim_" + r };
                AssetDatabase.CreateAsset(m, path);
            }
            m.shader = shader;
            bool legend = r == Rarity.Legend;
            string[] cols = legend
                ? new[] { "#ffe27a", "#ffb48a", "#ff9ad5", "#9ff0c4", "#9fd8ff" }
                : new[] { "#c9a6ff", "#9fd0ff", "#a4f0d0", "#ffb0e0", "#e8e0ff" };
            for (int i = 0; i < 5; i++) m.SetColor("_C" + (i + 1), Theme.Hex(cols[i]));
            m.SetFloat("_Alpha", legend ? 0.27f : 0.22f);
            m.SetFloat("_Period", legend ? 480f : 560f);
            m.SetFloat("_Speed", legend ? 0.08f : 0.06f);
            m.SetFloat("_Sheen", legend ? 0.62f : 0.45f);
            m.SetFloat("_SheenW", legend ? 0.04f : 0.03f);
            m.SetFloat("_SheenPeriod", 900f);
            m.SetFloat("_SheenSpeed", legend ? 0.36f : 0.28f);
            m.SetFloat("_Hatch", 0.35f);
            EditorUtility.SetDirty(m);
            return m;
        }

        // ---------- prefab mục ----------

        // hàng: tấm kệ ke (đáy hàng) rồi ô thẻ o_the (đỉnh hàng, thu 0,94, thẻ đứng trên mặt kệ)
        static RectTransform BuildRow(Sprite plank)
        {
            var go = new GameObject("HangKe", typeof(RectTransform), typeof(LayoutElement));
            try
            {
                var rt = (RectTransform)go.transform;
                rt.sizeDelta = new Vector2(1000, CardShelf.RowH);
                var le = go.GetComponent<LayoutElement>();
                le.preferredHeight = CardShelf.RowH;
                le.flexibleWidth = 1;
                var ke = Img("ke", rt, plank, Color.white);
                var krt = ke.rectTransform;
                krt.anchorMin = new Vector2(0, 0);
                krt.anchorMax = new Vector2(1, 0);
                krt.pivot = new Vector2(0.5f, 0);
                krt.offsetMin = new Vector2(-10, 0);
                krt.offsetMax = new Vector2(10, 140);
                ke.preserveAspect = false;
                var slots = new GameObject("o_the", typeof(RectTransform), typeof(HorizontalLayoutGroup)).GetComponent<RectTransform>();
                slots.SetParent(rt, false);
                slots.anchorMin = new Vector2(0.5f, 1);
                slots.anchorMax = new Vector2(0.5f, 1);
                slots.pivot = new Vector2(0.5f, 1);
                slots.anchoredPosition = Vector2.zero;
                slots.sizeDelta = new Vector2(3 * UiCard.NormalSize.x + 2 * 26, UiCard.NormalSize.y);
                slots.localScale = new Vector3(CardShelf.CardScale, CardShelf.CardScale, 1);
                var hl = slots.GetComponent<HorizontalLayoutGroup>();
                hl.spacing = 26;
                hl.childAlignment = TextAnchor.UpperCenter;
                hl.childControlWidth = hl.childControlHeight = false;
                hl.childForceExpandWidth = hl.childForceExpandHeight = false;
                PrefabUtility.SaveAsPrefabAsset(go, RowPath);
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
            var p = AssetDatabase.LoadAssetAtPath<GameObject>(RowPath);
            return p ? (RectTransform)p.transform : null;
        }

        static CardShelf BuildShelf(Sprite panel, Sprite band, Sprite rays, Sprite spark)
        {
            var go = new GameObject("KeThe", typeof(RectTransform), typeof(LayoutElement), typeof(CardShelf));
            try
            {
                var rt = (RectTransform)go.transform;
                rt.sizeDelta = new Vector2(1000, CardShelf.Height(2));
                var le = go.GetComponent<LayoutElement>();
                le.preferredHeight = CardShelf.Height(2);
                le.flexibleWidth = 1;
                var bg = Img("nen", rt, panel, Color.white);
                bg.type = Image.Type.Sliced;
                Stretch(bg.rectTransform);
                // hiệu ứng nền, cắt theo khung mục
                var fx = new GameObject("hieu_ung", typeof(RectTransform), typeof(RectMask2D)).GetComponent<RectTransform>();
                fx.SetParent(rt, false);
                Stretch(fx, 10);
                // quầng sáng mịn sau thẻ Huyền thoại (UIRadialGlow như màn mở thẻ mới, tự xoay trong shader)
                var tia = Img("tia", fx, null, new Color(1f, 0.82f, 0.4f, 0.42f));
                tia.material = CardUnlockMenu.GlowMat();
                var trt = tia.rectTransform;
                trt.anchorMin = trt.anchorMax = new Vector2(0.5f, 1);
                trt.pivot = new Vector2(0.5f, 0.5f);
                trt.anchoredPosition = new Vector2(0, -CardShelf.Header - 230);
                trt.sizeDelta = new Vector2(1500, 1500);
                Vector2[] at = { new(0.06f, 0.82f), new(0.95f, 0.7f), new(0.5f, 0.93f), new(0.04f, 0.3f), new(0.96f, 0.22f), new(0.36f, 0.5f), new(0.66f, 0.12f) };
                var sparks = new Image[at.Length];
                for (int i = 0; i < at.Length; i++)
                {
                    var s = Img("lap_" + i, fx, spark, Color.white);
                    var srt = s.rectTransform;
                    srt.anchorMin = srt.anchorMax = at[i];
                    srt.pivot = new Vector2(0.5f, 0.5f);
                    srt.anchoredPosition = Vector2.zero;
                    srt.sizeDelta = new Vector2(i % 2 == 0 ? 64 : 48, i % 2 == 0 ? 64 : 48);
                    sparks[i] = s;
                }
                // băng tên mục
                var bang = Img("bang", rt, band, Color.white);
                bang.type = Image.Type.Sliced;
                var brt = bang.rectTransform;
                brt.anchorMin = new Vector2(0, 1);
                brt.anchorMax = new Vector2(1, 1);
                brt.pivot = new Vector2(0.5f, 1);
                brt.offsetMin = new Vector2(22, -116);
                brt.offsetMax = new Vector2(-22, -16);
                var outline = Theme.Outlined(Theme.Bold, 0.25f);
                var ten = Txt("ten", brt, 40, TextAlignmentOptions.MidlineLeft, outline);
                var trt2 = ten.rectTransform;
                trt2.anchorMin = Vector2.zero;
                trt2.anchorMax = Vector2.one;
                trt2.offsetMin = new Vector2(34, 6);
                trt2.offsetMax = new Vector2(-170, -6);
                var dem = Txt("dem", brt, 38, TextAlignmentOptions.MidlineRight, outline);
                var drt = dem.rectTransform;
                drt.anchorMin = new Vector2(1, 0);
                drt.anchorMax = new Vector2(1, 1);
                drt.pivot = new Vector2(1, 0.5f);
                drt.offsetMin = new Vector2(-170, 6);
                drt.offsetMax = new Vector2(-30, -6);
                // lớp viền lửa độ hiếm: sau tấm kệ và thẻ
                var aura = new GameObject("vien_hiem", typeof(RectTransform)).GetComponent<RectTransform>();
                aura.SetParent(rt, false);
                Stretch(aura);
                // các hàng
                var rows = new GameObject("hang", typeof(RectTransform), typeof(VerticalLayoutGroup)).GetComponent<RectTransform>();
                rows.SetParent(rt, false);
                Stretch(rows);
                var vl = rows.GetComponent<VerticalLayoutGroup>();
                vl.padding = new RectOffset(0, 0, Mathf.RoundToInt(CardShelf.Header), 0);
                vl.spacing = CardShelf.RowGap;
                vl.childAlignment = TextAnchor.UpperCenter;
                vl.childControlWidth = vl.childControlHeight = true;
                vl.childForceExpandWidth = true;
                vl.childForceExpandHeight = false;
                brt.SetAsLastSibling(); // băng tên trên cùng: lửa viền hàng đầu bốc lên không đè chữ
                go.GetComponent<CardShelf>().Setup(bg, bang, tia, ten, dem, sparks, aura, rows, le);
                PrefabUtility.SaveAsPrefabAsset(go, ShelfPath);
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
            var p = AssetDatabase.LoadAssetAtPath<GameObject>(ShelfPath);
            return p ? p.GetComponent<CardShelf>() : null;
        }

        static CardBack BuildBack(Sprite back, Sprite pill)
        {
            var go = new GameObject("LungThe", typeof(RectTransform), typeof(Image), typeof(CardBack));
            try
            {
                var rt = (RectTransform)go.transform;
                rt.sizeDelta = UiCard.NormalSize;
                var img = go.GetComponent<Image>();
                Theme.SetSprite(img, back);
                img.color = Color.white;
                img.raycastTarget = true;
                var khoa = Img("khoa", rt, pill, new Color(Navy.r, Navy.g, Navy.b, 0.9f));
                khoa.type = Image.Type.Sliced;
                var krt = khoa.rectTransform;
                krt.anchorMin = krt.anchorMax = new Vector2(0.5f, 0);
                krt.pivot = new Vector2(0.5f, 0);
                krt.anchoredPosition = new Vector2(0, 36);
                krt.sizeDelta = new Vector2(252, 60);
                var chu = Txt("chu", krt, 28, TextAlignmentOptions.Center, null);
                chu.font = Theme.Body;
                chu.fontSharedMaterial = Theme.Body ? Theme.Body.material : chu.fontSharedMaterial;
                chu.color = Cream;
                chu.enableAutoSizing = true;
                chu.fontSizeMin = 18;
                chu.fontSizeMax = 28;
                var crt = chu.rectTransform;
                crt.anchorMin = Vector2.zero;
                crt.anchorMax = Vector2.one;
                crt.offsetMin = new Vector2(14, 4);
                crt.offsetMax = new Vector2(-14, -4);
                go.GetComponent<CardBack>().Setup(img, chu);
                PrefabUtility.SaveAsPrefabAsset(go, BackPath);
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
            var p = AssetDatabase.LoadAssetAtPath<GameObject>(BackPath);
            return p ? p.GetComponent<CardBack>() : null;
        }

        static Image BuildFoil(Material mat)
        {
            var go = new GameObject("AnhKimThe", typeof(RectTransform), typeof(Image));
            try
            {
                var img = go.GetComponent<Image>();
                img.material = mat;
                img.raycastTarget = false;
                ((RectTransform)go.transform).sizeDelta = new Vector2(272, 170);
                PrefabUtility.SaveAsPrefabAsset(go, FoilPath);
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
            var p = AssetDatabase.LoadAssetAtPath<GameObject>(FoilPath);
            return p ? p.GetComponent<Image>() : null;
        }

        // ---------- tiện ích ----------

        static Image Img(string name, Transform parent, Sprite sprite, Color color)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            var img = go.GetComponent<Image>();
            if (sprite) Theme.SetSprite(img, sprite);
            img.color = color;
            img.raycastTarget = false;
            return img;
        }

        static TextMeshProUGUI Txt(string name, Transform parent, float size, TextAlignmentOptions align, Material mat)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(TextMeshProUGUI));
            go.transform.SetParent(parent, false);
            var t = go.GetComponent<TextMeshProUGUI>();
            t.font = Theme.Bold;
            if (mat) t.fontSharedMaterial = mat;
            t.fontSize = size;
            t.enableAutoSizing = true;
            t.fontSizeMin = Mathf.Round(size * 0.6f);
            t.fontSizeMax = size;
            t.alignment = align;
            t.color = Color.white;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.raycastTarget = false;
            return t;
        }

        static void Stretch(RectTransform rt, float inset = 0)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = new Vector2(inset, inset);
            rt.offsetMax = new Vector2(-inset, -inset);
            rt.localScale = Vector3.one;
        }
    }
}
