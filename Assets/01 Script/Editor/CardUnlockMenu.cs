// Màn mở thẻ mới (App/CardUnlockView, người dùng 2026-11-30: "khi unlock thẻ nào phải có pop up thông báo đã unlock như kiểu unlock
// tướng, có thể 1 thẻ hoặc nhiều thẻ 1 lúc"). Menu "PokiClash/Prefab/Hộp thoại và màn/Màn mở thẻ mới (MoKhoaThe)" dựng prefab
// Assets/04 Prefabs/Items/MoKhoaThe và gán UiKit.cardUnlock (chạy lại được). Cần chạy trước menu Sổ thẻ (CardsDarkMenu: Items/LungThe,
// AnhKimThe, ảnh lung_*, material anh_kim_*) và menu bộ bài trận (Items/VienHiemThe, the_aura_*).
// Canvas riêng thứ tự 460 như màn mở khoá tướng, từ dưới lên: nền tối kiểu cửa hàng + caro mờ, tia xoay, vùng chạm (lật hết ngay),
// lớp viền lửa, lớp thẻ, sao trắng, ruy băng "THẺ MỚI!" (ảnh ruy băng của màn mở khoá tướng), dòng "Đã vào bộ rút thẻ", nút Tiếp,
// nút Xem Sổ thẻ.
// Xem thử (đang Play): "PokiClash/Thử/Màn mở thẻ mới: 1 thẻ / 3 thẻ / 6 thẻ" lấy ngẫu nhiên thẻ chung, không ghi gì vào bản lưu.
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class CardUnlockMenu
    {
        const string PrefabPath = "Assets/04 Prefabs/Items/MoKhoaThe.prefab";
        const string ItemsDir = "Assets/04 Prefabs/Items/";
        static readonly string[] Keys = { "thuong", "kha", "hiem", "suthi", "huyenthoai" };
        static readonly Color Navy = Theme.Hex("#16142a"), Cream = Theme.Hex("#f3ead6");

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Màn mở thẻ mới (MoKhoaThe)", priority = 72)]
        static void Build()
        {
            var ua = AssetDatabase.FindAssets("t:UiAssets");
            if (ua.Length == 0)
            {
                Debug.LogError("[Mở thẻ] Không thấy UiAssets.");
                return;
            }
            var assets = AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(ua[0]));
            Theme.Init(assets);
            var kit = Theme.Prefabs;
            var back = Load<CardBack>(ItemsDir + "LungThe.prefab");
            var aura = Load<Image>(ItemsDir + "VienHiemThe.prefab");
            var foil = Load<Image>(ItemsDir + "AnhKimThe.prefab");
            var auraMats = new[] { Rarity.Rare, Rarity.Epic, Rarity.Legend }.Select(r => AssetDatabase.LoadAssetAtPath<Material>($"Assets/03 Art/Shaders/the_aura_{r}.mat")).ToArray();
            auraMats[2] = LegendGlowMat(); // Huyền thoại: viền sáng cam mịn thay viền lửa của trận
            var foilMats = new[] { Rarity.Epic, Rarity.Legend }.Select(r => AssetDatabase.LoadAssetAtPath<Material>($"Assets/03 Art/Shaders/anh_kim_{r}.mat")).ToArray();
            var backs = Keys.Select(k => AssetDatabase.LoadAssetAtPath<Sprite>($"Assets/03 Art/SoThe/lung_{k}.png")).ToArray();
            var rays = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Shop/v3/tia_xoay.png");
            var spark = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Shop/v3/lap_lanh.png");
            var caro = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Shop/v3/nen_trang.png");
            var ribbonArt = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Pachinko/pk_ruy_bang.png");
            if (!kit || !back || !aura || !foil || auraMats.Any(m => !m) || foilMats.Any(m => !m) || backs.Any(s => !s))
            {
                Debug.LogError("[Mở thẻ] Thiếu Items/LungThe, VienHiemThe, AnhKimThe, material the_aura_* / anh_kim_* hoặc ảnh lung_*: chạy menu \"Sổ thẻ: nền tối, viền độ hiếm\" trước.");
                return;
            }

            var root = new GameObject("MoKhoaThe", typeof(RectTransform), typeof(Canvas), typeof(GraphicRaycaster), typeof(CanvasGroup), typeof(CardUnlockView));
            try
            {
                var rt = (RectTransform)root.transform;
                rt.sizeDelta = new Vector2(1080, 1920);
                var cv = root.GetComponent<Canvas>();
                cv.overrideSorting = true;
                cv.sortingOrder = 460;

                // nền tối đục như màn mở khoá tướng (màu Linear: alpha dưới 1 vẫn lộ nét sảnh)
                var bg = Img("nen", rt, null, Navy);
                Stretch(bg.rectTransform);
                if (caro)
                {
                    var c = Img("caro", rt, caro, new Color(1, 1, 1, 0.1f));
                    c.type = Image.Type.Tiled;
                    Stretch(c.rectTransform);
                }
                // quầng sáng mịn sau thẻ (UIRadialGlow, tự xoay, thở); màu theo độ hiếm cao nhất lúc chạy
                var tia = Img("tia", rt, null, new Color(1, 0.8f, 0.4f, 0.55f));
                tia.material = GlowMat();
                Place(tia.rectTransform, new Vector2(0, 60), new Vector2(1500, 1500));

                var catcher = Img("cham", rt, null, new Color(0, 0, 0, 0));
                catcher.raycastTarget = true;
                Stretch(catcher.rectTransform);
                var btn = catcher.gameObject.AddComponent<Button>();
                btn.transition = Selectable.Transition.None;
                btn.targetGraphic = catcher;

                var auraLayer = Layer("vien_hiem", rt);
                var cardLayer = Layer("the", rt);
                var fx = Layer("sao", rt);
                var stars = new Image[18];
                for (int i = 0; i < stars.Length; i++)
                {
                    var s = Img("sao_" + i, fx, spark, Color.white);
                    Place(s.rectTransform, Vector2.zero, new Vector2(i % 3 == 0 ? 64 : 46, i % 3 == 0 ? 64 : 46));
                    s.gameObject.SetActive(false);
                    stars[i] = s;
                }

                // đốm sáng tròn tụ vào thẻ (Sử thi, Huyền thoại): viên thuốc vien 48×48 thành hình tròn
                var pill = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/03 Art/Shop/v3/vien.png");
                var orbs = new Image[24];
                for (int i = 0; i < orbs.Length; i++)
                {
                    var o = Img("dom_" + i, fx, pill, Color.white);
                    o.type = Image.Type.Sliced;
                    Place(o.rectTransform, Vector2.zero, new Vector2(48, 48));
                    o.gameObject.SetActive(false);
                    orbs[i] = o;
                }
                // chớp trắng: tấm phủ thẻ (cỡ đặt lúc chạy), chớp cả màn
                var cardFlash = Img("chop_the", fx, null, new Color(1, 1, 1, 0));
                Place(cardFlash.rectTransform, Vector2.zero, new Vector2(320, 464));
                cardFlash.gameObject.SetActive(false);
                var screenFlash = Img("chop_man", rt, null, new Color(1, 1, 1, 0));
                Stretch(screenFlash.rectTransform);
                screenFlash.gameObject.SetActive(false);

                var ribbon = Img("ruy_bang", rt, ribbonArt, Color.white);
                ribbon.preserveAspect = true;
                var rrt = ribbon.rectTransform;
                rrt.anchorMin = rrt.anchorMax = new Vector2(0.5f, 1);
                rrt.pivot = new Vector2(0.5f, 1);
                rrt.anchoredPosition = new Vector2(0, -190);
                rrt.sizeDelta = new Vector2(700, 150);
                var ribbonText = Txt("chu", rrt, 46, Theme.Title, Color.white, Theme.Outlined(Theme.Title, 0.22f));
                ribbonText.rectTransform.anchorMin = Vector2.zero;
                ribbonText.rectTransform.anchorMax = Vector2.one;
                ribbonText.rectTransform.offsetMin = new Vector2(90, 40);
                ribbonText.rectTransform.offsetMax = new Vector2(-90, -22);

                var sub = Txt("dong_chu", rt, 38, Theme.Body, Cream, Theme.Body ? Theme.Body.material : null);
                Place(sub.rectTransform, new Vector2(0, -480), new Vector2(940, 70));

                var next = Ui.Spawn(kit.buttonNormal, rt);
                next.name = "nut_tiep";
                Place(next.Rect, new Vector2(0, -610), next.Rect.sizeDelta);
                var view = Ui.Spawn(kit.buttonSmall, rt);
                view.name = "nut_xem";
                Place(view.Rect, new Vector2(0, -740), view.Rect.sizeDelta);

                root.GetComponent<CardUnlockView>().Setup(new CardUnlockView.Parts
                {
                    catcher = btn, rays = tia, auraLayer = auraLayer, cardLayer = cardLayer, fx = fx, stars = stars,
                    orbs = orbs, cardFlash = cardFlash, screenFlash = screenFlash,
                    ribbon = ribbon, ribbonText = ribbonText, subtitle = sub, next = next, view = view,
                    backPrefab = back, auraPrefab = aura, auraMats = auraMats, foilPrefab = foil, foilMats = foilMats, backs = backs,
                });
                var saved = PrefabUtility.SaveAsPrefabAsset(root, PrefabPath);
                kit.cardUnlock = saved.GetComponent<CardUnlockView>();
                EditorUtility.SetDirty(kit);
                AssetDatabase.SaveAssets();
                Debug.Log("[Mở thẻ] Đã dựng Items/MoKhoaThe và gán UiKit.cardUnlock.");
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        [MenuItem("PokiClash/Thử/Màn mở thẻ mới: 1 thẻ", priority = 149)]
        static void Try1() => Try(1);

        [MenuItem("PokiClash/Thử/Màn mở thẻ mới: 3 thẻ", priority = 149)]
        static void Try3() => Try(3);

        [MenuItem("PokiClash/Thử/Màn mở thẻ mới: 6 thẻ", priority = 149)]
        static void Try6() => Try(6);

        // đang Play: lấy ngẫu nhiên thẻ chung (ưu tiên có cả thẻ hiếm để thấy viền, ánh kim), không ghi bản lưu
        static void Try(int n)
        {
            if (!Application.isPlaying || App.I == null || App.Data == null)
            {
                Debug.LogWarning("[Mở thẻ] Bấm Play (vào tới sảnh) rồi chọn lại menu này.");
                return;
            }
            var pool = App.Data.Pool.OrderBy(_ => Random.value).ToList();
            var pick = pool.Where(c => c.rarity >= Rarity.Epic).Take(n >= 3 ? 1 : 0).Concat(pool).Distinct().Take(n).ToList();
            CardUnlockView.Play(pick);
        }


        // quầng sáng mịn sau thẻ (shader PokiClash/UIRadialGlow; người dùng 2026-11-30 "glow ánh sáng mịn hơn, đều hơn"): một material
        // dùng chung, màu + độ mạnh theo màu Image lúc chạy
        internal static Material GlowMat()
        {
            const string path = "Assets/03 Art/Shaders/hao_quang_the.mat";
            var shader = Shader.Find("PokiClash/UIRadialGlow");
            if (!shader)
            {
                Debug.LogError("[Mở thẻ] Không thấy shader PokiClash/UIRadialGlow.");
                return null;
            }
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m)
            {
                m = new Material(shader) { name = "hao_quang_the" };
                AssetDatabase.CreateAsset(m, path);
            }
            m.shader = shader;
            m.SetFloat("_Core", 0.85f);
            m.SetFloat("_CoreSize", 0.42f);
            m.SetFloat("_Rays", 14);
            m.SetFloat("_RaySharp", 3f);
            m.SetFloat("_RayStrength", 0.6f);
            m.SetFloat("_RayReach", 0.95f);
            m.SetFloat("_Speed", 0.035f);
            m.SetFloat("_Pulse", 0.1f);
            m.SetFloat("_Flicker", 0.45f); // ba lớp tia quay khác chiều, từng tia bập bùng (2026-11-30)
            EditorUtility.SetDirty(m);
            return m;
        }

        // viền sáng cam quanh thẻ Huyền thoại (shader PokiClash/UICardGlow; người dùng 2026-11-30: "glow sát thẻ legend không đẹp, làm thành
        // shader ánh sáng cam fade dần bám xung quanh thẻ") thay the_aura_Legend ở màn mở thẻ và Sổ thẻ; trong trận vẫn là the_aura_Legend
        internal static Material LegendGlowMat()
        {
            const string path = "Assets/03 Art/Shaders/vien_sang_huyen_thoai.mat";
            var shader = Shader.Find("PokiClash/UICardGlow");
            if (!shader)
            {
                Debug.LogError("[Mở thẻ] Không thấy shader PokiClash/UICardGlow.");
                return null;
            }
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m)
            {
                m = new Material(shader) { name = "vien_sang_huyen_thoai" };
                AssetDatabase.CreateAsset(m, path);
            }
            m.shader = shader;
            var size = DraftDeck.AuraSize;
            m.SetColor("_GlowColor", Theme.Hex("#ff9a2e"));
            m.SetVector("_Card", new Vector4(UiCard.NormalSize.x / 2, UiCard.NormalSize.y / 2, 20, 0));
            m.SetVector("_Size", new Vector4(size.x, size.y, 0, 0));
            // mỏng, bám sát mép (2026-11-30 "dày quá ... hơi vuông", rồi "vẫn dày, fade nhiều hơn, mỏng hơn"): rơi hàm mũ 15 px, mũ 1,4,
            // sáng 0,6 (không bão hoà)
            m.SetFloat("_Width", 15);
            m.SetFloat("_Power", 1.4f);
            m.SetFloat("_Strength", 0.6f);
            m.SetFloat("_Wobble", 4);
            m.SetFloat("_Flicker", 0.14f);
            EditorUtility.SetDirty(m);
            return m;
        }

        // ---------- tiện ích ----------

        static T Load<T>(string path) where T : Component
        {
            var go = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            return go ? go.GetComponent<T>() : null;
        }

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

        static TextMeshProUGUI Txt(string name, Transform parent, float size, TMP_FontAsset font, Color color, Material mat)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(TextMeshProUGUI));
            go.transform.SetParent(parent, false);
            var t = go.GetComponent<TextMeshProUGUI>();
            if (font) t.font = font;
            if (mat) t.fontSharedMaterial = mat;
            t.fontSize = size;
            t.enableAutoSizing = true;
            t.fontSizeMin = Mathf.Round(size * 0.6f);
            t.fontSizeMax = size;
            t.alignment = TextAlignmentOptions.Center;
            t.color = color;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            t.raycastTarget = false;
            return t;
        }

        static RectTransform Layer(string name, Transform parent)
        {
            var rt = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>();
            rt.SetParent(parent, false);
            Stretch(rt);
            return rt;
        }

        static void Place(RectTransform rt, Vector2 pos, Vector2 size)
        {
            rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f);
            rt.anchoredPosition = pos;
            rt.sizeDelta = size;
            rt.localScale = Vector3.one;
        }

        static void Stretch(RectTransform rt)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.localScale = Vector3.one;
        }
    }
}
