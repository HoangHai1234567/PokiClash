// Scene Chợ đen của đảo Casino (GD_Claude/29_DaoCasino.md mục 6.4, mốc C6; mỗi trò một scene). Menu
// "PokiClash/Prefab/Đảo Casino/Chợ đen: dựng scene" (chạy lại được): Screens/CasinoMarket (lần đầu chép từ Screens/Cave, thay bằng
// MarketScene), scene CasinoMarket + Build Settings.
// Bản sân khấu (người dùng 2026-12-04 "chợ đen nhìn vẫn xấu, sáng tạo lên"): ảnh ArtGen/Casino/cho_den/v2 (dua_vao_unity.py cắt sẵn):
// vali mở + thành trước (q_vali_mo, q_vali_mo_truoc), thẻ giá kraft (q_the_gia), khung dấu mộc (q_dau_moc), giỏ cá (q_gio_ca), đuôi bóng
// thoại (q_duoi_thoai). Lão Quạ có xương (người dùng 2026-12-04 "có thể rig xương vào làm animation cho nó thì sao?"; ArtGen/Casino/
// cho_den/rig, rig/dua_vao_unity.py): nền hẻm trống (cho_nen_quay), vali đóng riêng (q_vali_dong), rig lao_qua.bytes vẽ bằng DealerRig
// hai lớp: lớp sau (áo lót, vạt áo, thân, đầu) và lớp trước (mặt trước 6 túi, hai bàn tay; tiền tố slot "tui_", "ban_tay_"). Sân khấu
// san_khau ở Canvas/Nen, lớp từ dưới lên: nền → lão Quạ lớp sau → món túi (ô 0–5, bám xương tui_i lúc chạy) → lão Quạ lớp trước → vali
// đóng / vali mở → món vali (ô 6–7) → thành trước vali → thẻ giá / số / dấu mộc → nhãn trăng → bóng thoại.
// Vùng an toàn: đồng hồ trên trái; hàng nút dưới (Tỉ lệ, Làm mới, Thu mua); tờ thu mua (popup nền tối dùng chung).
// Cờ Temp/casino_market_build.flag (dựng), Temp/casino_market_tour.flag (vào Play, chụp ban ngày, mua một ô, chụp ban đêm giả lập,
// mở Quán trọ trên đảo; chụp Temp/PokiShots/casino_cho/; bản lưu sao lưu, trả lại).
using System.Collections;
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class CasinoMarketMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/CasinoMarket.prefab";
        const string BaseScreenPath = "Assets/04 Prefabs/Screens/Cave.prefab";
        const string ScenePath = "Assets/00 Scenes/CasinoMarket.unity";
        const string TilePath = "Assets/04 Prefabs/Items/OThuong.prefab";
        const string ChoDir = "Assets/03 Art/Casino/Cho/";
        const string BgArt = ChoDir + "cho_nen.jpg";
        // nền đêm nướng từ nền ngày (ArtGen/Casino/cho_den/nen_dem.py): bản sân khấu chỉ lộ hai bên ở máy bè (tablet)
        const string BgNight = ChoDir + "cho_nen_dem.jpg";
        const string StageArt = ChoDir + "cho_nen_quay.jpg";
        const int Slots = 8;
        static readonly Vector2 TopC = new Vector2(0.5f, 1), BotC = new Vector2(0.5f, 0), LeftMid = new Vector2(0, 0.5f), Mid = new Vector2(0.5f, 0.5f),
            TL = new Vector2(0, 1);

        // ---- toạ độ trên nền cho_nen_quay (điểm ảnh 1144 x 2044; ArtGen/Casino/cho_den/v2/cho_quay.json) ----
        const float NenW = 1144;
        static float K => MarketScene.StageW / NenW;
        static Vector2 Pt(float x, float y) => new Vector2(x * K, -y * K);
        // lão Quạ có xương: 1 px rig = RigS điểm ảnh nền; chân lão (ảnh gốc y 1460, trong rig y = RigLift: rig nâng lên cho mọi mảnh nằm
        // trên mép bàn DealerRig.TableY, lớp trước mới có viền sticker) đứng ở (RigX, RigFeetY) trên nền, sau vali đóng
        const string RigArt = ChoDir + "lao_qua.bytes";
        const float RigS = 0.95f, RigX = 572, RigFeetY = 1600, RigLift = 520, RigFeetPx = 1460, RigMidPx = 512;
        // điểm ảnh ảnh gốc rig (1024 x 1536) -> điểm ảnh nền
        static Vector2 RigPx(float px, float py) => new Vector2(RigX + (px - RigMidPx) * RigS, RigFeetY - (RigFeetPx - py) * RigS);
        // túi trên ảnh gốc rig (ArtGen/Casino/cho_den/rig/atom/geo.json "tui"; xương tui_i đặt đúng tâm x, vành): tâm x, vành. Ô 0–2 vạt
        // trái, 3–5 vạt phải; món cắm từ vành xuống bị mặt trước túi (lớp trước của rig) che
        static readonly int[,] Pocket = { { 255, 586 }, { 251, 848 }, { 249, 1110 }, { 767, 589 }, { 770, 848 }, { 773, 1110 } };
        // vali đóng (q_vali_dong cắt từ nền cũ đúng chỗ): x, y, rộng, cao trên nền
        const float CaseShutX = 317, CaseShutY = 1492, CaseShutW = 493, CaseShutH = 340;
        // vali mở ban đêm: tờ q_vali_mo (623 x 545, nắp đã ép) thu 0,8 đặt đè vali đóng trên nền (323, 1498, 481 x 324) thẳng đáy, giữa;
        // tâm ngăn trái / phải trên tờ x 195,5 / 438; vành thành trước y 302 trên tờ
        const float CaseX = 314, CaseY = 1386, CaseS = 0.8f, CaseW = 623, CaseH = 545, CaseCut = 302;
        static readonly float[] CaseCx = { 195.5f, 438f };
        const float CaseMidX = 563, CaseBadgeY = 1745;
        // khung món nhô trên vành túi / thành vali (điểm ảnh nền; túi trên cách vành túi dưới ~96, món chạm khẽ mép túi trên); mỗi món
        // nghiêng một chút như nhét vội
        const float ItemUp = 100, TileS = 1f;
        static readonly float[] Tilt = { -4, 3, -3, 4, -3, 3, -3, 3 };
        // thẻ giá: rộng (điểm ảnh nền), tâm dưới vành bao nhiêu; tờ q_the_gia 389 x 232, ghim băng ở 55 px trên cùng
        const float TagW = 168, TagDown = 80, TagSprW = 389, TagSprH = 232, TagPin = 55;
        // bóng thoại cạnh mỏ (chóp mỏ ~ 735, 529 trên nền; vành mũ phải tới ~757, 403; bàn tay phải từ y 566): khung x, y, rộng, cao;
        // máy dài cắt hai bên tới ~x 1045 nên khung không quá đó. Lúc chạy bóng bám theo đầu (MarketScene, xương head)
        const float BubX = 786, BubY = 344, BubW = 256, BubH = 184;
        static readonly Color BubbleCream = new Color32(249, 228, 195, 255); // cùng màu giấy đuôi q_duoi_thoai

        static Sprite V3(string n, Vector4 b) => ShopPageMenu.V3Sprite(n, b);
        static Sprite Plate => CasinoTableHudMenu.Dark;
        static Sprite Spr(string path) => AssetDatabase.LoadAssetAtPath<Sprite>(path);
        static TextMeshProUGUI Bold(Transform p, string n, float size, Color c, float min = 0) => CasinoTableHudMenu.Bold(p, n, size, c, min);
        static TextMeshProUGUI Body(Transform p, string n, float size, Color c, TextAlignmentOptions a = TextAlignmentOptions.Center, bool wrap = false) =>
            CasinoTableHudMenu.Body(p, n, size, c, a, wrap);

        // nút tấm v3 (nut_gia) tô màu col; nhãn của SketchButton là SỐ, nằm trong hàng [chữ][icon][số] căn giữa (HorizontalLayoutGroup):
        // người dùng 2026-12-04 "không dùng balls, dùng luôn icon ball để người chơi hiểu ngay"
        static (SketchButton b, MarketScene.PriceRow row) RowButton(Transform p, string name, Vector2 size, Color col, Sprite icon, float font, bool verb)
        {
            var b = ShopPageMenu.PriceButton(p, name, size.x, size.y, font);
            b.SetColor(col);
            var label = b.Label;
            var row = N(b.transform, "hang", typeof(HorizontalLayoutGroup));
            row.anchorMin = Vector2.zero;
            row.anchorMax = Vector2.one;
            row.offsetMin = new Vector2(14, 18); // chừa môi tối dưới của nut_gia
            row.offsetMax = new Vector2(-14, -8);
            var h = row.GetComponent<HorizontalLayoutGroup>();
            h.childAlignment = TextAnchor.MiddleCenter;
            h.spacing = 8;
            h.childControlWidth = h.childControlHeight = true;
            h.childForceExpandWidth = h.childForceExpandHeight = false;
            TextMeshProUGUI vt = null;
            if (verb)
            {
                vt = Object.Instantiate(label.gameObject, row, false).GetComponent<TextMeshProUGUI>();
                vt.name = "chu_dong";
                vt.enableAutoSizing = false;
                vt.fontSize = font;
                vt.text = "";
            }
            var ic = Img(row, "icon", icon, Color.white);
            ic.preserveAspect = true;
            var le = ic.gameObject.AddComponent<LayoutElement>();
            le.preferredWidth = le.preferredHeight = font * 1.35f;
            label.transform.SetParent(row, false);
            label.enableAutoSizing = false;
            label.fontSize = font;
            label.raycastTarget = false;
            return (b, new MarketScene.PriceRow { verb = vt, icon = ic });
        }

        static T Load<T>() where T : Object =>
            AssetDatabase.FindAssets("t:" + typeof(T).Name).Select(g => AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(a => a);

        static RectTransform N(Transform p, string n, params System.Type[] t) => HomeSceneMenu.Node(p, n, t);
        static RectTransform At(RectTransform rt, Vector2 a, Vector2 pos, Vector2 size, Vector2 pivot) => HomeSceneMenu.At(rt, a, pos, size, pivot);
        static Image Img(Transform p, string n, Sprite s, Color c, bool ray = false, bool sliced = false) => HomeSceneMenu.Img(p, n, s, c, ray, sliced);
        static TextMeshProUGUI Txt(Transform p, string n, float size, Color c) => HomeSceneMenu.Text(p, n, size, c);

        static TextMeshProUGUI Auto(TextMeshProUGUI t, float min)
        {
            t.enableAutoSizing = true;
            t.fontSizeMin = min;
            t.fontSizeMax = t.fontSize;
            return t;
        }

        [MenuItem("PokiClash/Prefab/Đảo Casino/Chợ đen: dựng scene", priority = 75)]
        public static void Build()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var tilePrefab = AssetDatabase.LoadAssetAtPath<GameObject>(TilePath);
            if (!tilePrefab || !tilePrefab.GetComponent<RewardTile>()) { Debug.LogError("[Đảo Casino] Thiếu " + TilePath); return; }
            var stageSp = Spr(StageArt);
            if (!stageSp) { Debug.LogError("[Đảo Casino] Thiếu " + StageArt + " (chạy ArtGen/Casino/cho_den/v2/dua_vao_unity.py)"); return; }
            if (!File.Exists(ScreenPath))
            {
                if (!AssetDatabase.CopyAsset(BaseScreenPath, ScreenPath)) { Debug.LogError("[Đảo Casino] Không chép được " + BaseScreenPath); return; }
                AssetDatabase.ImportAsset(ScreenPath);
            }
            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                root.name = "CasinoMarket";
                var scene = root.GetComponent<MarketScene>();
                RectTransform content;
                if (!scene)
                {
                    var old = root.GetComponent<SceneRoot>();
                    PokiCanvas view = null;
                    content = null;
                    if (old)
                    {
                        var so = new SerializedObject(old);
                        view = so.FindProperty("view").objectReferenceValue as PokiCanvas;
                        content = so.FindProperty("content").objectReferenceValue as RectTransform;
                        Object.DestroyImmediate(old);
                    }
                    scene = root.AddComponent<MarketScene>();
                    scene.SetupView(view ? view : root.GetComponentInChildren<PokiCanvas>(true), content);
                }
                else content = scene.Content;
                var nen = root.transform.Find("Canvas/Nen") as RectTransform;
                var safe = root.transform.Find("Canvas/An toan/Khung") as RectTransform;
                if (!nen || !safe) { Debug.LogError("[Đảo Casino] Screens/CasinoMarket thiếu Canvas/Nen hoặc Canvas/An toan/Khung."); return; }
                foreach (Transform c in nen) c.gameObject.SetActive(c.name == "nen_hai_ben");
                if (nen.Find("nen_hai_ben")?.GetComponent<Image>() is Image si) { si.sprite = null; si.color = Theme.Hex("#1f1a2e"); }
                foreach (var n in new[] { "nen_cho", "san_khau" })
                {
                    var old = nen.Find(n);
                    if (old) Object.DestroyImmediate(old.gameObject);
                }
                // nền chợ đêm cũ phủ kín màn: chỉ lộ ra hai bên ở máy bè (tablet), khi sân khấu co theo chiều cao không phủ hết bề ngang
                var fillSp = Spr(BgNight) ?? Spr(BgArt);
                if (fillSp)
                {
                    var bg = Img(nen, "nen_cho", fillSp, Color.white);
                    HomeSceneMenu.Fill(bg.rectTransform);
                    var fit = bg.gameObject.AddComponent<AspectRatioFitter>();
                    fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
                    fit.aspectRatio = fillSp.rect.width / fillSp.rect.height;
                }
                foreach (Transform c in safe.Cast<Transform>().ToList()) if (c != content) Object.DestroyImmediate(c.gameObject);
                if (content) foreach (Transform c in content.Cast<Transform>().ToList()) Object.DestroyImmediate(c.gameObject);

                var art = Load<ArtLibrary>();
                Sprite Ic(string n) => art ? art.Icon(n) : null;
                var ball = Ic("ball");
                var cream = CasinoTableHudMenu.Cream;
                var gold = CasinoTableHudMenu.Gold;
                var outline = Theme.Outlined(Theme.Bold, 0.3f);
                var ink = new Color(0.05f, 0.03f, 0.1f, 0.92f);

                // ---------- sân khấu (Canvas/Nen/san_khau, 1080 x 1930, MarketScene.FitStage co theo màn) ----------
                var stage = N(nen, "san_khau");
                At(stage, Mid, Vector2.zero, new Vector2(MarketScene.StageW, MarketScene.StageH), Mid);
                var quay = Img(stage, "nen_quay", stageSp, Color.white);
                HomeSceneMenu.Fill(quay.rectTransform);
                Image Layer(string n, string file, float x, float y, float w, float h)
                {
                    var img = Img(stage, n, Spr(ChoDir + file), Color.white);
                    At(img.rectTransform, TL, Pt(x, y), new Vector2(w * K, h * K), TL);
                    return img;
                }
                // lão Quạ: hai lớp DealerLayer cùng gốc rig (giữa hai chân, hạ RigLift px rig dưới bàn chân), món túi kẹp giữa
                var rigPos = Pt(RigX, RigFeetY + RigLift * RigS);
                DealerLayer RigLayer(string n)
                {
                    var rt = N(stage, n, typeof(DealerLayer));
                    At(rt, TL, rigPos, new Vector2(1000, 1400), new Vector2(0.5f, 0));
                    return rt.GetComponent<DealerLayer>();
                }
                var rigBack = RigLayer("lao_qua_sau");
                var monLayer = HomeSceneMenu.Fill(N(stage, "mon"));
                var rigFront = RigLayer("lao_qua_truoc");
                var caseShut = Layer("vali_dong", "q_vali_dong.png", CaseShutX, CaseShutY, CaseShutW, CaseShutH);
                var caseOpen = Layer("vali_mo", "q_vali_mo.png", CaseX, CaseY, CaseW * CaseS, CaseH * CaseS);
                var monCase = HomeSceneMenu.Fill(N(stage, "mon_vali"));
                var caseFront = Layer("vali_mo_truoc", "q_vali_mo_truoc.png", CaseX, CaseY, CaseW * CaseS, CaseH * CaseS);
                var rigHolder = N(stage, "lao_qua");
                At(rigHolder, TL, Vector2.zero, Vector2.zero, TL);
                var rig = rigHolder.gameObject.AddComponent<DealerRig>();
                var rigFile = AssetDatabase.LoadAssetAtPath<TextAsset>(RigArt);
                if (!rigFile) Debug.LogError("[Đảo Casino] Thiếu " + RigArt + " (chạy ArtGen/Casino/cho_den/rig/dua_vao_unity.py)");
                rig.Setup(rigFile, rigBack, rigFront, RigS * K);
                var rso = new SerializedObject(rig);
                var pre = rso.FindProperty("frontPrefixes");
                pre.arraySize = 2;
                pre.GetArrayElementAtIndex(0).stringValue = "tui_";
                pre.GetArrayElementAtIndex(1).stringValue = "ban_tay_";
                rso.ApplyModifiedPropertiesWithoutUndo();
                var matLayer = HomeSceneMenu.Fill(N(stage, "mat"));
                var tagSp = Spr(ChoDir + "q_the_gia.png");
                var stampSp = Spr(ChoDir + "q_dau_moc.png");
                var slots = new MarketScene.Slot[Slots];
                for (int i = 0; i < Slots; i++)
                {
                    // ô 0–5: túi lót áo; ô 6–7: hai ngăn vali mở (hàng đêm)
                    var rp = i < 6 ? RigPx(Pocket[i, 0], Pocket[i, 1]) : Vector2.zero;
                    float cx = i < 6 ? rp.x : CaseX + CaseCx[i - 6] * CaseS;
                    float rim = i < 6 ? rp.y : CaseY + CaseCut * CaseS;
                    // món: vùng chạm trong suốt cỡ ô thưởng, gốc ở vành túi (nghiêng, nảy quanh miệng túi); phần dưới khuất sau mặt trước túi
                    float tw = RewardTile.W * TileS, th = RewardTile.H * TileS;
                    var holder = Img(i < 6 ? monLayer : monCase, "mon_" + i, null, new Color(1, 1, 1, 0), true);
                    At(holder.rectTransform, TL, Pt(cx, rim), new Vector2(tw, th), new Vector2(0.5f, 1 - ItemUp * K / th));
                    holder.rectTransform.localEulerAngles = new Vector3(0, 0, Tilt[i]);
                    var pick = holder.gameObject.AddComponent<SketchButton>();
                    pick.Setup(holder, null, false, null, null, null, null);
                    pick.SetColor(new Color(1, 1, 1, 0));
                    pick.NoMotion = true;
                    var tile = ((GameObject)PrefabUtility.InstantiatePrefab(tilePrefab, holder.transform)).GetComponent<RewardTile>();
                    tile.name = "o_thuong";
                    At(tile.Rect, TopC, Vector2.zero, new Vector2(RewardTile.W, RewardTile.H), TopC);
                    tile.Rect.localScale = Vector3.one * TileS;
                    foreach (var g in tile.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;

                    var mat = N(matLayer, "mat_" + i);
                    At(mat, TL, Pt(cx, rim), Vector2.zero, Mid);
                    // số lượng: chữ trắng viền mực ngồi trên mép túi, bên phải món (vạch số của ô thưởng khuất trong túi)
                    var count = Bold(mat, "so_luong", 40, Color.white, 24);
                    if (outline) count.fontSharedMaterial = outline;
                    At(count.rectTransform, Mid, new Vector2(72 * K, 18 * K), new Vector2(100, 50), Mid);
                    count.rectTransform.localEulerAngles = new Vector3(0, 0, Tilt[i]);
                    count.text = "×5";
                    // thẻ giá kraft ghim lên mặt túi: [icon bi][giá] mực nâu; bấm để mua
                    float tagW = TagW * K, tagH = tagW * TagSprH / TagSprW;
                    var tagImg = Img(mat, "the_gia", tagSp, Color.white, true);
                    At(tagImg.rectTransform, Mid, new Vector2(0, -TagDown * K), new Vector2(tagW, tagH), Mid);
                    tagImg.rectTransform.localEulerAngles = new Vector3(0, 0, -Tilt[i] * 0.5f);
                    var label = HomeSceneMenu.Text(tagImg.transform, "so", 44, MarketScene.PriceInk);
                    label.font = Theme.Bold;
                    if (Theme.Bold) label.fontSharedMaterial = Theme.Bold.material;
                    var buy = tagImg.gameObject.AddComponent<SketchButton>();
                    buy.Setup(tagImg, label, false, tagSp, tagSp, null, null);
                    buy.SetColor(Color.white);
                    var row = N(tagImg.transform, "hang", typeof(HorizontalLayoutGroup));
                    row.anchorMin = Vector2.zero;
                    row.anchorMax = Vector2.one;
                    row.offsetMin = new Vector2(12, 6);
                    row.offsetMax = new Vector2(-12, -TagPin / TagSprH * tagH);
                    var hl = row.GetComponent<HorizontalLayoutGroup>();
                    hl.childAlignment = TextAnchor.MiddleCenter;
                    hl.spacing = 6;
                    hl.childControlWidth = hl.childControlHeight = true;
                    hl.childForceExpandWidth = hl.childForceExpandHeight = false;
                    var ic = Img(row, "icon", ball, Color.white);
                    ic.preserveAspect = true;
                    var le = ic.gameObject.AddComponent<LayoutElement>();
                    le.preferredWidth = le.preferredHeight = 44;
                    label.transform.SetParent(row, false);
                    label.enableAutoSizing = false;
                    label.fontSize = 44;
                    label.raycastTarget = false;
                    label.textWrappingMode = TextWrappingModes.NoWrap;
                    buy.SetText("330");
                    // dấu mộc "Đã bán" đóng chéo lên mặt túi (ẩn tới khi mua)
                    var stamp = Img(mat, "dau_moc", stampSp, Color.white);
                    At(stamp.rectTransform, Mid, new Vector2(0, -TagDown * K * 0.7f), new Vector2(210 * K, 210 * K * 200 / 354f), Mid);
                    stamp.rectTransform.localEulerAngles = new Vector3(0, 0, i % 2 == 0 ? -9 : 8);
                    var stampText = HomeSceneMenu.Text(stamp.transform, "chu", 40, Theme.Hex("#c8312a"));
                    stampText.font = Theme.Bold;
                    if (Theme.Bold) stampText.fontSharedMaterial = Theme.Bold.material;
                    HomeSceneMenu.Fill(stampText.rectTransform).offsetMin = new Vector2(18, 10);
                    stampText.rectTransform.offsetMax = new Vector2(-18, -10);
                    Auto(stampText, 22);
                    stampText.textWrappingMode = TextWrappingModes.NoWrap;
                    stampText.text = Loc.T("Đã bán").ToUpperInvariant();
                    stamp.gameObject.SetActive(false);
                    slots[i] = new MarketScene.Slot
                    {
                        root = holder.gameObject, tile = tile, pick = pick, front = mat.gameObject, buy = buy, count = count, sold = stamp.gameObject,
                        soldText = stampText,
                    };
                }
                // nhãn trăng trên vali khoá ban ngày: thẻ kraft ghim lên vali [trăng][giờ tới lúc vali mở] (bản đầu viên tối: trăng tím
                // oải hương chìm vào nền tối)
                float bw = 230 * K, bh = bw * TagSprH / TagSprW;
                var badge = Img(stage, "nhan_trang", tagSp, Color.white);
                At(badge.rectTransform, TL, Pt(CaseMidX, CaseBadgeY), new Vector2(bw, bh), Mid);
                badge.rectTransform.localEulerAngles = new Vector3(0, 0, 3);
                var brow = N(badge.transform, "hang", typeof(HorizontalLayoutGroup));
                brow.anchorMin = Vector2.zero;
                brow.anchorMax = Vector2.one;
                brow.offsetMin = new Vector2(12, 6);
                brow.offsetMax = new Vector2(-12, -TagPin / TagSprH * bh);
                var bhl = brow.GetComponent<HorizontalLayoutGroup>();
                bhl.childAlignment = TextAnchor.MiddleCenter;
                bhl.spacing = 6;
                bhl.childControlWidth = bhl.childControlHeight = true;
                bhl.childForceExpandWidth = bhl.childForceExpandHeight = false;
                var moon = Img(brow, "trang", Ic("moon"), Color.white); // trăng tím oải hương sẵn màu
                moon.preserveAspect = true;
                var mle = moon.gameObject.AddComponent<LayoutElement>();
                mle.preferredWidth = mle.preferredHeight = 50;
                var badgeText = HomeSceneMenu.Text(brow, "gio", 35, MarketScene.PriceInk);
                badgeText.font = Theme.Bold;
                if (Theme.Bold) badgeText.fontSharedMaterial = Theme.Bold.material;
                badgeText.enableAutoSizing = false;
                badgeText.textWrappingMode = TextWrappingModes.NoWrap;
                badgeText.raycastTarget = false;
                badgeText.text = "05:30:12";
                // bóng thoại cạnh mỏ: giấy kem viền mực mảnh (như bóng thoại Lão Mực ở lều), đuôi giấy chĩa về mỏ
                var bub = Img(stage, "bong_thoai", Sketch.PanelThin, BubbleCream, false, true);
                At(bub.rectTransform, TL, Pt(BubX, BubY), new Vector2(BubW * K, BubH * K), TL);
                var tail = Img(bub.transform, "duoi", Spr(ChoDir + "q_duoi_thoai.png"), Color.white);
                tail.preserveAspect = true;
                // đuôi ở mép trái gần đáy, chĩa ngang về mỏ (xoay -90°: cạnh hở dựng đứng dọc mép khung), lấn vào khung 8 px = bề dày viền:
                // giấy đuôi đè mất nét viền chỗ nối mà nét mực của đuôi không thò vào trong khung (bản xoay xiên thò ~20 px)
                At(tail.rectTransform, new Vector2(0, 0.14f), new Vector2(8, 0), new Vector2(60, 58), new Vector2(0.5f, 0.92f));
                tail.rectTransform.localEulerAngles = new Vector3(0, 0, -90);
                var talk = HomeSceneMenu.Text(bub.transform, "loi", 26, Theme.Ink);
                HomeSceneMenu.Fill(talk.rectTransform).offsetMin = new Vector2(18, 12);
                talk.rectTransform.offsetMax = new Vector2(-18, -12);
                Auto(talk, 18);
                talk.textWrappingMode = TextWrappingModes.Normal;
                talk.text = Loc.T("Hàng mới về! Mảnh tướng biết trước, hơi chát thôi.");

                // ---------- vùng an toàn ----------
                var page = HomeSceneMenu.Fill(N(safe, "cho_den"));
                // đồng hồ tới lượt hàng sau (trên trái, dưới thanh trên)
                var clockBg = Img(page, "dong_ho", CasinoTableHudMenu.Pill, ink, false, true);
                At(clockBg.rectTransform, TL, new Vector2(20, -SceneRoot.BarHeight - 6), new Vector2(250, 58), TL);
                var clockIc = Img(clockBg.transform, "icon", Ic("clock"), Color.white);
                clockIc.preserveAspect = true;
                At(clockIc.rectTransform, LeftMid, new Vector2(8, 0), new Vector2(44, 44), LeftMid);
                var clock = Bold(clockBg.transform, "gio", 32, gold, 20);
                HomeSceneMenu.Fill(clock.rectTransform).offsetMin = new Vector2(56, 2);
                clock.rectTransform.offsetMax = new Vector2(-12, -2);
                clock.text = "04:20:20";

                // hàng nút dưới: [xúc xắc: Tỉ lệ túi lậu][LÀM MỚI bi giá + số lượt còn][giỏ cá THU MUA + chấm đỏ]
                const float RowY = 26, RowH = 108;
                void BigIcon(SketchButton b, float px)
                {
                    var le2 = b.transform.Find("hang/icon")?.GetComponent<LayoutElement>();
                    if (le2) le2.preferredWidth = le2.preferredHeight = px;
                }
                var (odds, _) = RowButton(page, "ti_le", new Vector2(120, RowH), ShopHue.Slate.fill, Ic("dice"), 40, false);
                At(odds.Rect, BotC, new Vector2(-460, RowY), new Vector2(120, RowH), BotC);
                BigIcon(odds, 66);
                odds.SetText("");
                odds.Label.gameObject.SetActive(false);
                var (restock, restockRow) = RowButton(page, "lam_moi", new Vector2(480, RowH), ShopHue.Gold.fill, ball, 36, true);
                At(restock.Rect, BotC, new Vector2(-136, RowY), new Vector2(480, RowH), BotC);
                var leftBg = Img(restock.transform, "luot", CasinoTableHudMenu.Pill, ink, false, true);
                At(leftBg.rectTransform, new Vector2(1, 1), new Vector2(12, 14), new Vector2(54, 54), new Vector2(1, 1));
                var leftT = Bold(leftBg.transform, "so", 30, gold, 18);
                HomeSceneMenu.Fill(leftT.rectTransform);
                leftT.text = "5";
                var (sellOpen, _) = RowButton(page, "thu_mua", new Vector2(400, RowH), ShopHue.Lime, Spr(ChoDir + "q_gio_ca.png"), 36, false);
                At(sellOpen.Rect, BotC, new Vector2(320, RowY), new Vector2(400, RowH), BotC);
                BigIcon(sellOpen, 80);
                sellOpen.SetText(Loc.T("Thu mua"));
                var dot = Img(sellOpen.transform, "cham", CasinoTableHudMenu.Pill, Theme.Hex("#e8412c"), false, true);
                At(dot.rectTransform, new Vector2(1, 1), new Vector2(10, 12), new Vector2(44, 44), new Vector2(1, 1));
                var dotT = Bold(dot.transform, "chu", 30, Color.white, 18);
                HomeSceneMenu.Fill(dotT.rectTransform);
                dotT.text = "!";
                dot.gameObject.SetActive(false);

                // tờ thu mua (popup nền tối dùng chung): giỏ cá → bán lấy bi; bản sao thẻ thừa → đổi đá tiềm năng
                var (popRoot, panel, _, dim, title, close) = CasinoTableHudMenu.Popup(assets, art, page, "to_thu_mua", new Vector2(980, 500));
                title.text = Loc.T("Lái buôn thu mua");
                (TextMeshProUGUI, SketchButton, MarketScene.PriceRow) SellRow(string n, float y, Sprite pic, Sprite btnIcon)
                {
                    var line = Img(panel, n, CasinoTableHudMenu.Pill, new Color(1, 1, 1, 0.07f), false, true);
                    At(line.rectTransform, TopC, new Vector2(0, y), new Vector2(910, 176), TopC);
                    var p = Img(line.transform, "hinh", pic, Color.white);
                    p.preserveAspect = true;
                    At(p.rectTransform, LeftMid, new Vector2(14, 0), new Vector2(140, 140), LeftMid);
                    var t = Body(line.transform, "chu", 30, cream, TextAlignmentOptions.MidlineLeft, true);
                    At(t.rectTransform, LeftMid, new Vector2(168, 0), new Vector2(400, 160), LeftMid);
                    var (b, r) = RowButton(line.transform, "nut", new Vector2(310, 98), ShopHue.Lime, btnIcon, 34, true);
                    At(b.Rect, new Vector2(1, 0.5f), new Vector2(-18, 0), new Vector2(310, 98), new Vector2(1, 0.5f));
                    return (t, b, r);
                }
                var (fishText, sellFish, fishRow) = SellRow("dong_ca", -96, Spr(ChoDir + "q_gio_ca.png"), ball);
                var (spareText, sellSpare, spareRow) = SellRow("dong_the", -288, Ic("cards"), Ic("rock"));

                // tờ mua (người dùng 2026-12-04: "tap vào item hiện pop up hình ảnh, số bi để icon kèm số, ít chữ thôi"): băng tên = tên
                // món ngắn, ô thưởng to ở giữa (số lượng in trên ô), nút xanh [icon bi][giá]; thiếu bi thì nút xám
                var (buyRoot, buyPanel, _, buyDim, buyTitle, buyClose) = CasinoTableHudMenu.Popup(assets, art, page, "to_mua", new Vector2(640, 660));
                buyTitle.text = Loc.T("Túi hàng lậu");
                var bigTile = ((GameObject)PrefabUtility.InstantiatePrefab(tilePrefab, buyPanel)).GetComponent<RewardTile>();
                bigTile.name = "o_thuong";
                At(bigTile.Rect, Mid, new Vector2(0, 36), new Vector2(RewardTile.W, RewardTile.H), Mid);
                bigTile.Rect.localScale = Vector3.one * 1.75f;
                foreach (var g in bigTile.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
                var (buyBtn, buyRow) = RowButton(buyPanel, "nut_mua", new Vector2(340, 116), ShopHue.Lime, ball, 50, false);
                At(buyBtn.Rect, BotC, new Vector2(0, 38), new Vector2(340, 116), BotC);
                BigIcon(buyBtn, 66);
                buyBtn.SetText("360");

                scene.Setup(new MarketScene.Parts
                {
                    stage = stage, talk = talk, clock = clock, slots = slots, rig = rig, caseShut = caseShut.gameObject, bubble = bub.rectTransform,
                    caseOpen = caseOpen.gameObject, caseFront = caseFront.gameObject, caseBadge = badge.gameObject, caseBadgeText = badgeText,
                    refresh = restock, odds = odds, sellOpen = sellOpen, refreshRow = restockRow, refreshLeft = leftT, sellDot = dot.gameObject,
                    sellPanel = popRoot.gameObject, sellClose = close, sellDim = dim,
                    fishText = fishText, spareText = spareText, sellFish = sellFish, sellSpare = sellSpare, fishRow = fishRow, spareRow = spareRow,
                    buyPanel = buyRoot.gameObject, buyTile = bigTile, buyTitle = buyTitle, buyBtn = buyBtn, buyRow = buyRow, buyClose = buyClose,
                    buyDim = buyDim,
                });
                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
            MakeScene();
            AssetDatabase.SaveAssets();
            Debug.Log("[Đảo Casino] Đã dựng " + ScreenPath + ", " + ScenePath);
        }

        static void MakeScene()
        {
            if (!File.Exists(ScenePath))
            {
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive);
                var prev = SceneManager.GetActiveScene();
                SceneManager.SetActiveScene(scene);
                ((GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(ScreenPath))).name = SceneIds.CasinoMarket;
                SceneManager.SetActiveScene(prev);
                EditorSceneManager.SaveScene(scene, ScenePath);
                EditorSceneManager.CloseScene(scene, true);
            }
            else
            {
                var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Additive);
                foreach (var go in scene.GetRootGameObjects())
                    if (PrefabUtility.IsPartOfPrefabInstance(go))
                        PrefabUtility.RevertPrefabInstance(PrefabUtility.GetOutermostPrefabInstanceRoot(go), InteractionMode.AutomatedAction);
                EditorSceneManager.SaveScene(scene);
                EditorSceneManager.CloseScene(scene, true);
            }
            var list = EditorBuildSettings.scenes.ToList();
            if (list.All(x => x.path != ScenePath))
            {
                list.Add(new EditorBuildSettingsScene(ScenePath, true));
                EditorBuildSettings.scenes = list.ToArray();
            }
        }

        // ---------- chụp thử ----------

        static string ShotDir => Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "casino_cho");

        static IEnumerator Wait(string id)
        {
            float t0 = Time.realtimeSinceStartup;
            while ((App.Router.Busy || App.Router.Current != id) && Time.realtimeSinceStartup - t0 < 30) yield return null;
        }

        static IEnumerator Run()
        {
            var path = App.Save.FilePath;
            string backup = File.Exists(path) ? File.ReadAllText(path) : null;
            Directory.CreateDirectory(ShotDir);
            foreach (var f in Directory.GetFiles(ShotDir, "*.jpg")) File.Delete(f);
            try
            {
                var s = App.Save.Data;
                var d = App.Data;
                s.level = Mathf.Max(s.level, 60);
                s.balls = Mathf.Max(s.balls, 5000);
                foreach (var h in d.Heroes.Where(h => !h.minion).Take(8)) s.Hero(h.id).owned = true;
                var st = Casino.Of(s);
                st.intro = true;
                CasinoGuide.SkipAll(s); // tour: không hiện lời dẫn của Lão Mực (chặn chạm)
                // giỏ có 3 con cá, một thẻ tối đa cấp có bản sao thừa: để tờ thu mua có việc
                var fish = d.Cfg.casino.fishing.fish.Take(3).ToList();
                foreach (var f in fish) st.creel.Add(new CaughtFish { id = f.id, size = f.max });
                var hp = s.Hero(d.Heroes.First(h => !h.minion).id);
                hp.Card(Core.Progress.Slots[0]).lv = d.Cfg.cardMax;
                hp.Card(Core.Progress.Slots[0]).copies = 45;
                // nhiệm vụ quán trọ: xong một việc để thấy nút Nhận
                double now = Game.SaveService.Now();
                var qs = Casino.InnToday(s, d, now);
                if (qs.Count > 0) Casino.Track(s, d, qs[0].kind, qs[0].n, now);
                App.Router.Go(SceneIds.Casino);
                yield return Wait(SceneIds.Casino);
                yield return new WaitForSecondsRealtime(1.2f);
                App.Modals.CloseAll();
                CasinoGames.Open(Casino.Inn, null);
                yield return new WaitForSecondsRealtime(0.8f);
                yield return Shot("1_quan_tro");
                var inn = Object.FindAnyObjectByType<InnDialog>();
                var claim = inn ? inn.GetComponentsInChildren<SketchButton>(true).FirstOrDefault(b => b.name == "hanh_dong" && !b.Locked && b.gameObject.activeInHierarchy) : null;
                if (claim)
                {
                    claim.SimulateClick();
                    yield return new WaitForSecondsRealtime(0.6f);
                    yield return Shot("2_quan_tro_nhan");
                }
                App.Modals.CloseAll();
                yield return new WaitForSecondsRealtime(0.3f);
                CasinoGames.Open(Casino.Market, null);
                yield return Wait(SceneIds.CasinoMarket);
                yield return new WaitForSecondsRealtime(1.0f);
                App.Modals.CloseAll();
                yield return Shot("3_cho_den");
                var sc = Object.FindAnyObjectByType<MarketScene>();
                if (sc && sc.BuyFirstForTest("shards"))
                {
                    yield return new WaitForSecondsRealtime(0.5f);
                    yield return Shot("4_mua_manh");
                }
                if (sc && sc.BuyFirstForTest("mystery"))
                {
                    yield return new WaitForSecondsRealtime(1.6f);
                    yield return Shot("5_tui_lau");
                    App.Modals.CloseAll();
                    yield return new WaitForSecondsRealtime(0.3f);
                }
                var oddsBtn = sc ? sc.GetComponentsInChildren<SketchButton>(true).FirstOrDefault(b => b.name == "ti_le") : null;
                if (oddsBtn)
                {
                    oddsBtn.SimulateClick();
                    yield return new WaitForSecondsRealtime(0.6f);
                    yield return Shot("6_ti_le");
                    App.Modals.CloseAll();
                }
                Debug.Log("[Thử] Xong Chợ đen + Quán trọ: " + Path.GetFullPath(ShotDir));
            }
            finally
            {
                if (backup != null)
                {
                    File.WriteAllText(path, backup);
                    App.Save.Load();
                }
            }
            App.Router.Go(SceneIds.Hub);
        }

        static IEnumerator Shot(string name)
        {
            yield return new WaitForEndOfFrame();
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            if (!tex) yield break;
            File.WriteAllBytes(Path.Combine(ShotDir, name + ".jpg"), tex.EncodeToJPG(82));
            Object.DestroyImmediate(tex);
        }

        static double nextPoll, tourStart;
        static bool tourRunning;
        static string Flag(string n) => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/" + n));

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var build = Flag("casino_market_build.flag");
            if (!EditorApplication.isPlayingOrWillChangePlaymode && File.Exists(build))
            {
                File.Delete(build);
                CasinoInnMenu.Build();
                Build();
                return;
            }
            var tour = Flag("casino_market_tour.flag");
            if (File.Exists(tour) && !tourRunning)
            {
                if (!EditorApplication.isPlaying)
                {
                    if (!EditorApplication.isPlayingOrWillChangePlaymode) EditorApplication.isPlaying = true;
                    return;
                }
                Application.runInBackground = true; // Unity nằm nền thì vòng game đứng
                if (App.I == null || App.Router == null || App.Router.Busy || App.Router.Current == null) return;
                File.Delete(tour);
                tourRunning = true;
                tourStart = EditorApplication.timeSinceStartup;
                App.I.StartCoroutine(TourThenStop());
                return;
            }
            if (tourRunning && EditorApplication.timeSinceStartup - tourStart > 150)
            {
                tourRunning = false;
                EditorApplication.isPlaying = false;
            }
        }

        static IEnumerator TourThenStop()
        {
            yield return new WaitForSecondsRealtime(3f);
            yield return Run();
            yield return new WaitForSecondsRealtime(1f);
            tourRunning = false;
            EditorApplication.isPlaying = false;
        }
    }
}
