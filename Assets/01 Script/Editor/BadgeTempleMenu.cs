// Màn Đền Huy Hiệu bản sân khấu (BadgesScene, người dùng 2026-11-30: "sáng tạo hơn trong thiết kế đi tôi thấy cái này chưa đẹp, cần thì
// tạo hẳn scene riêng"). Menu "PokiClash/Prefab/Nhà và side meta/Đền Huy Hiệu: dựng sân khấu" (chạy lại được) dựng lại Screens/Badges tại
// chỗ: giữ canvas và BadgesScene, bỏ trang giấy cũ (bàn gỗ, trang, khung cuộn, khung giới thiệu, 5 bệ).
// - Sân khấu dưới Canvas/Nen (rộng 1080, neo mép trên, cao bằng ảnh nền 1144 x 2048 thu về bề ngang 1080; BadgesScene dời xuống theo tai
//   thỏ, phóng cho vừa màn): lớp trần (màu mép trên ảnh đền), ảnh đền kế (chỉ hiện lúc lướt sang đền khác), mặt đền (ảnh đền, bảng đá: tên
//   bậc + phần cộng, hốc tròn: huy hiệu + biểu tượng hệ / ổ khoá, 3 chỗ đứng địch, thẻ khoá), vùng vuốt trên sân, hai mũi tên đổi đền.
//   Ảnh: Assets/03 Art/Den (ArtGen/Den/dua_vao_unity.py), số đo bảng đá, hốc tròn và lòng kem từng huy hiệu đọc từ den.json.
// - Khung an toàn (vùng nội dung mới "den"): thanh trên (‹ huy hiệu nhỏ · bậc ›, thẻ sao cả đền + icon quà mốc kế, rãnh 12 nút trận có 3
//   sao dưới nút, mũi tên trận đang xem, rương xong bậc + đá ở cuối rãnh), dải đáy (5 ô hệ: huy hiệu, chữ bậc, ổ khoá, chấm mới; thẻ 3 sao
//   của trận, nút chính danh_tran, thẻ thưởng trận).
// Phần màn dài hơn ảnh tô màu đáy ảnh đền (nen_hai_ben, đổi theo đền lúc chạy). Dựng xong mở scene Badges gỡ phần đè của bản sao prefab.
// Bản 2026-12-02: thanh trên cao hơn, nút đổi bậc 92 nền vàng chevron mực (bản 60 chữ "<" nhỏ, sợ người chơi không thấy); băng màu hệ sau
// tên bảng đá; cụm "chon" (quầng UIRadiantGlow + viền sáng) sau ô hệ đang chọn ở dải đáy; mũi tên đổi đền cũng dùng chevron.
// Cờ Temp/badge_temple_build.flag: dựng khi Unity rảnh (không Play, không biên dịch). Hộp danh sách trận, bệ, hàng trận bản cũ
// (BadgeListDialog, BadgePedestal, BadgeStageRow) không còn màn nào mở; giữ prefab cho UiFullAudit / SideMetaUiMenu.
using System.Collections.Generic;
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
    public static class BadgeTempleMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/Badges.prefab";
        const string ScenePath = "Assets/00 Scenes/Badges.unity";
        const string ArtDir = "Assets/03 Art/Den/";
        const string CaveDir = "Assets/03 Art/Cave/";

        const float ImgW = 1144, ImgH = 2048, K = 1080f / ImgW;
        // thanh trên (khung an toàn, y tính từ đỉnh thanh): đỉnh, rộng, cao, dòng đầu, tâm nút, mũi tên, khoảng sao dưới nút
        const float BandTop = 152, BandW = 1048, BandH = 250, HeadY = 54, NodeY = 170, MarkY = 116, StarDy = 50;
        // nút đổi bậc (cỡ, tâm x nút trước / sau), huy hiệu nhỏ, chữ bậc
        const float TierBtn = 92, TierPrevX = 62, TierNextX = 512, HeadMedalX = 160, HeadTextX = 204, HeadTextW = 256;
        const float RailL = -464, RailR = 354, PrizeX = 444; // khớp BadgesScene.RailL / RailR
        const int Nodes = 12; // bậc nhiều trận nhất (Thần Thoại 12)
        // sân (y sân khấu): vùng vuốt, mũi tên, thẻ khoá
        const float SwipeTop = 960, SwipeH = 560, ArrowY = 1110, ArrowX = 476, LockCardY = 1215;
        // dải đáy (khung an toàn, tính từ đáy): hàng hệ, hàng nút
        const float TabsY = 14, TabsH = 166, TabW = 192, TabH = 148, TabGap = 204, RowY = 214;
        static readonly Color Cream = new Color32(0xff, 0xf6, 0xdf, 0xff), Band = new Color(0.13f, 0.11f, 0.21f, 0.92f);

        static readonly Vector2 Top = new Vector2(0.5f, 1), Bottom = new Vector2(0.5f, 0), Mid = new Vector2(0.5f, 0.5f),
            LeftTop = new Vector2(0, 1), Left = new Vector2(0, 0.5f);

        static RectTransform N(Transform p, string n, params System.Type[] t) => HomeSceneMenu.Node(p, n, t);
        static RectTransform At(RectTransform rt, Vector2 a, Vector2 pos, Vector2 size, Vector2 pivot) => HomeSceneMenu.At(rt, a, pos, size, pivot);
        static Image Img(Transform p, string n, Sprite s, Color c, bool ray = false, bool sliced = false) => HomeSceneMenu.Img(p, n, s, c, ray, sliced);
        static TextMeshProUGUI Txt(Transform p, string n, float size, Color c) => HomeSceneMenu.Text(p, n, size, c);

        static T Load<T>() where T : Object =>
            AssetDatabase.FindAssets("t:" + typeof(T).Name).Select(g => AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(a => a);

        static TextMeshProUGUI Auto(TextMeshProUGUI t, float min)
        {
            t.enableAutoSizing = true;
            t.fontSizeMin = min;
            t.fontSizeMax = t.fontSize;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            return t;
        }

        // chữ sáng viền mực (tiêu đề, số trên nền tối)
        static TextMeshProUGUI Light(Transform p, string n, float size, Material outline, TMP_FontAsset font = null)
        {
            var t = Txt(p, n, size, Color.white);
            if (font) t.font = font;
            if (outline) t.fontSharedMaterial = outline;
            return t;
        }

        // ảnh: nhập lại nếu ảnh vào Assets trước khi ArtImporter có luật (nền đền 2048, huy hiệu có mipmap)
        static Sprite Art(string path, bool big = false, bool mip = false)
        {
            if (AssetImporter.GetAtPath(path) is TextureImporter ti && (big && ti.maxTextureSize < 2048 || mip && !ti.mipmapEnabled))
                AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            var s = AssetDatabase.LoadAssetAtPath<Sprite>(path);
            if (s || !File.Exists(path)) return s;
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        static Image Icon(Transform p, string n, Sprite s, float size)
        {
            var img = Img(p, n, s, Color.white);
            img.preserveAspect = true;
            img.rectTransform.sizeDelta = new Vector2(size, size);
            return img;
        }

        // vùng nhận chạm trong suốt
        static ClickCatcher Hit(Transform p, string n, Vector2 size)
        {
            var img = Img(p, n, null, new Color(1, 1, 1, 0), true);
            At(img.rectTransform, Mid, Vector2.zero, size, Mid);
            return img.gameObject.AddComponent<ClickCatcher>();
        }

        // dấu tích xanh trên đĩa kem viền mực
        static GameObject Check(Transform p, string n, Vector2 pos, float size, Sprite check)
        {
            var ring = Img(p, n, Sketch.Dot, Theme.Ink);
            At(ring.rectTransform, Mid, pos, new Vector2(size, size), Mid);
            var fill = Img(ring.transform, "loi", Sketch.Dot, Cream);
            At(fill.rectTransform, Mid, Vector2.zero, new Vector2(size - 8, size - 8), Mid);
            var tick = Icon(ring.transform, "dau", check, size - 10);
            At(tick.rectTransform, Mid, new Vector2(1, 0), new Vector2(size - 10, size - 10), Mid);
            return ring.gameObject;
        }

        // huy hiệu (pivot, cỡ do BadgesScene.PlaceMedal đặt lúc chạy) + biểu tượng hệ con
        static Image Medal(Transform p, string n, Vector2 pos, Sprite s, out Image elem)
        {
            var img = Img(p, n, s, Color.white);
            At(img.rectTransform, Mid, pos, new Vector2(80, 96), Mid);
            elem = Img(img.transform, "he", null, Color.white);
            elem.preserveAspect = true;
            At(elem.rectTransform, Mid, Vector2.zero, new Vector2(40, 40), Mid);
            return img;
        }

        // một nút trận: vòng mực, lõi (tô theo trạng thái), số trận hoặc icon boss, 3 sao dưới nút, vùng chạm
        static BadgesScene.Node Node(Transform parent, int i, Sprite star, Material outline)
        {
            var root = N(parent, "tran_" + (i + 1));
            At(root, Top, new Vector2(RailL + i * (RailR - RailL) / (Nodes - 1), -NodeY), new Vector2(70, 70), Mid);
            var ring = Img(root, "vien", Sketch.Dot, Theme.Ink);
            At(ring.rectTransform, Mid, Vector2.zero, new Vector2(70, 70), Mid);
            var disc = Img(root, "loi", Sketch.Dot, Color.white);
            At(disc.rectTransform, Mid, Vector2.zero, new Vector2(58, 58), Mid);
            var icon = Icon(root, "boss", null, 46);
            At(icon.rectTransform, Mid, Vector2.zero, new Vector2(46, 46), Mid);
            var num = Txt(root, "so", 34, Theme.Ink);
            num.font = Theme.Title;
            num.alignment = TextAlignmentOptions.Center;
            num.textWrappingMode = TextWrappingModes.NoWrap;
            At(num.rectTransform, Mid, new Vector2(0, 1), new Vector2(60, 50), Mid);
            var stars = new Image[3];
            for (int k = 0; k < 3; k++)
            {
                stars[k] = Icon(root, "sao_" + k, star, 24);
                At(stars[k].rectTransform, Mid, new Vector2((k - 1) * 22, -StarDy + (k == 1 ? -3 : 0)), new Vector2(24, 24), Mid);
            }
            var click = Hit(root, "cham", new Vector2(72, 150));
            click.GetComponent<RectTransform>().anchoredPosition = new Vector2(0, -16);
            return new BadgesScene.Node { root = root, ring = ring, disc = disc, icon = icon, num = num, stars = stars, click = click };
        }

        // chỗ đứng một địch trên sân: gốc ở chân (BadgesScene đặt lại), chân dung tĩnh, chỗ gắn sticker, thẻ cấp dưới chân
        static BadgesScene.Spot Spot(UiKit kit, Transform squad, string name, bool boss, Sprite bossIcon, Color paper)
        {
            var root = N(squad, name);
            At(root, Top, new Vector2(0, -1300), Vector2.zero, Mid);
            var por = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, root)).GetComponent<HeroPortrait>();
            por.name = "chan_dung";
            var prt = por.Rect;
            prt.anchorMin = prt.anchorMax = prt.pivot = Bottom;
            foreach (var g in por.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
            var body = N(root, "than");
            At(body, Mid, Vector2.zero, Vector2.zero, Mid);
            float w = boss ? 168 : 124;
            var tag = Img(root, "the_cap", Sketch.Pill, paper, false, true);
            At(tag.rectTransform, Mid, new Vector2(0, -10), new Vector2(w, 48), Top);
            float textX = 14;
            if (boss)
            {
                var bi = Icon(tag.transform, "icon_boss", bossIcon, 34);
                At(bi.rectTransform, Left, new Vector2(12, 0), new Vector2(34, 34), Left);
                textX = 50;
            }
            var text = Auto(Txt(tag.transform, "cap", 28, Theme.Ink), 18);
            text.font = Theme.Title;
            text.alignment = TextAlignmentOptions.Midline;
            At(text.rectTransform, Left, new Vector2(textX, 0), new Vector2(w - textX - 12, 40), Left);
            return new BadgesScene.Spot { root = root, body = body, portrait = por, tag = tag.gameObject, tagText = text };
        }

        static SketchButton Round(UiKit kit, Transform p, string n, string label, Vector2 anchor, Vector2 pos, float size)
        {
            var b = ((GameObject)PrefabUtility.InstantiatePrefab(kit.buttonRound.gameObject, p)).GetComponent<SketchButton>();
            b.name = n;
            b.SetRole(BtnColor.Paper);
            if (b.Label) b.SetText(label);
            At(b.Rect, anchor, pos, new Vector2(size, size), Mid);
            return b;
        }

        // nút mũi tên tròn: chevron mực (icon "back", lật cho hướng sau) thay chữ "<" ">"; CanvasGroup để BadgesScene làm mờ hẳn khi không đi được
        static SketchButton Arrow(UiKit kit, Transform p, string n, int dir, Vector2 anchor, Vector2 pos, float size, BtnColor role, Sprite chevron)
        {
            var b = Round(kit, p, n, "", anchor, pos, size);
            b.SetRole(role);
            if (!b.GetComponent<CanvasGroup>()) b.gameObject.AddComponent<CanvasGroup>();
            float s = size * 0.5f;
            var ic = Icon(b.transform, "mui", chevron, s);
            At(ic.rectTransform, Mid, Vector2.zero, new Vector2(s, s), Mid);
            ic.raycastTarget = false;
            if (dir > 0) ic.rectTransform.localScale = new Vector3(-1, 1, 1);
            return b;
        }

        static Color Hex(string h) => ColorUtility.TryParseHtmlString(h, out var c) ? c : Color.gray;

        static float[] Nums(object o) => J.Arr(o).Select(System.Convert.ToSingle).ToArray();

        [MenuItem("PokiClash/Prefab/Nhà và side meta/Đền Huy Hiệu: dựng sân khấu", priority = 64)]
        public static void Build()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var kit = assets.prefabs;
            var art = Load<ArtLibrary>();
            Sprite Ic(string n) => art ? art.Icon(n) : null;
            string jsonPath = ArtDir + "den.json";
            if (!File.Exists(jsonPath))
            {
                Debug.LogError("[Đền] Thiếu " + jsonPath + " (chạy ArtGen/Den/dua_vao_unity.py).");
                return;
            }
            var M = J.Obj(MiniJson.Parse(File.ReadAllText(jsonPath)));
            var zonesJ = J.Obj(M, "zones");
            var shrines = new Sprite[5];
            var tops = new Color[5];
            var bottoms = new Color[5];
            for (int i = 0; i < 5; i++)
            {
                string key = Keys.Of((Elem)i);
                shrines[i] = Art(ArtDir + "den_nen_" + key + ".jpg", big: true);
                var zj = J.Obj(zonesJ, key);
                tops[i] = Hex(J.Str(zj, "top"));
                bottoms[i] = Hex(J.Str(zj, "bottom"));
                if (!shrines[i]) { Debug.LogError("[Đền] Thiếu ảnh đền " + key); return; }
            }
            var medalJ = J.Arr(M, "medals");
            var medals = new Sprite[medalJ.Count];
            var holes = new Vector3[medalJ.Count];
            for (int t = 0; t < medals.Length; t++)
            {
                medals[t] = Art(ArtDir + $"den_huy_hieu_{t + 1}.png", mip: true);
                var mj = J.Obj(medalJ[t]);
                holes[t] = new Vector3((float)J.Num(mj, "cx"), (float)J.Num(mj, "cy"), (float)J.Num(mj, "r"));
                if (!medals[t]) { Debug.LogError("[Đền] Thiếu huy hiệu bậc " + (t + 1)); return; }
            }
            // số đo trên ảnh 2k (đền Thủy; 5 đền trùng nhau trong vài px)
            var zt = J.Obj(zonesJ, "thuy");
            var signR = Nums(J.Get(zt, "sign"));
            var disc = Nums(J.Get(zt, "disc"));
            var evoSp = Art(CaveDir + "hang_da_tien_hoa.png");
            var crystalSp = Art(CaveDir + "hang_da_tinh.png");
            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                var scene = root.GetComponent<BadgesScene>();
                if (!scene) { Debug.LogError("[Đền] " + ScreenPath + " không có BadgesScene."); return; }
                var view = scene.View ? scene.View : root.GetComponentInChildren<PokiCanvas>(true);
                var nen = root.transform.Find("Canvas/Nen") as RectTransform;
                var safe = root.transform.Find("Canvas/An toan/Khung") as RectTransform;
                if (!nen || !safe) { Debug.LogError("[Đền] " + ScreenPath + " thiếu Canvas/Nen hoặc Canvas/An toan/Khung."); return; }
                // bỏ trang giấy cũ: mọi lớp nền trừ nen_hai_ben (tô màu đáy ảnh đền), mọi thứ trong khung an toàn
                foreach (Transform c in nen.Cast<Transform>().ToList())
                    if (c.name != "nen_hai_ben") Object.DestroyImmediate(c.gameObject);
                var side = nen.Find("nen_hai_ben")?.GetComponent<Image>();
                if (side)
                {
                    side.sprite = null;
                    side.color = bottoms[(int)Elem.Thuy];
                }
                foreach (Transform c in safe.Cast<Transform>().ToList()) Object.DestroyImmediate(c.gameObject);

                var paper = new Color(1f, 0.98f, 0.92f, 0.96f);
                var outline = Theme.Outlined(Theme.Title, 0.22f);
                float stageH = ImgH * K;
                var thuy = (int)Elem.Thuy;

                // ---------- sân khấu ----------
                var stage = N(nen, "san_khau");
                At(stage, Top, Vector2.zero, new Vector2(1080, stageH), Top);
                var ceil = Img(stage, "tran", null, tops[thuy]);
                At(ceil.rectTransform, Top, Vector2.zero, new Vector2(1080, 600), Bottom); // phủ phần lộ ra trên đỉnh ảnh khi dời theo tai thỏ
                var bgNext = Img(stage, "nen_den_ke", shrines[thuy], Color.white);
                At(bgNext.rectTransform, Top, Vector2.zero, new Vector2(1080, stageH), Top);
                bgNext.gameObject.SetActive(false);
                var face = N(stage, "mat_den");
                At(face, Top, Vector2.zero, new Vector2(1080, stageH), Top);
                var bg = Img(face, "nen_den", shrines[thuy], Color.white);
                At(bg.rectTransform, Top, Vector2.zero, new Vector2(1080, stageH), Top);

                // bảng đá: hệ · bậc, phần cộng
                var sign = N(face, "bang_da");
                At(sign, Top, new Vector2(((signR[0] + signR[2]) / 2 - ImgW / 2) * K, -(signR[1] + signR[3]) / 2 * K),
                    new Vector2((signR[2] - signR[0]) * K, (signR[3] - signR[1]) * K), Mid);
                var signTap = Hit(sign, "cham", sign.sizeDelta);
                var signBand = Img(sign, "bang_mau", Sketch.Pill, Theme.Of(Elem.Thuy), false, true);
                At(signBand.rectTransform, Top, new Vector2(0, -10), new Vector2(sign.sizeDelta.x - 96, 64), Top);
                var signTitle = Auto(Txt(sign, "ten", 48, Color.white), 26);
                signTitle.font = Theme.Title;
                if (outline) signTitle.fontSharedMaterial = outline;
                signTitle.alignment = TextAlignmentOptions.Center;
                At(signTitle.rectTransform, Top, new Vector2(0, -12), new Vector2(sign.sizeDelta.x - 60, 62), Top);
                var signSub = Auto(Txt(sign, "cong", 27, Theme.Hex("#7a5a3c")), 16);
                signSub.alignment = TextAlignmentOptions.Center;
                At(signSub.rectTransform, Bottom, new Vector2(0, 14), new Vector2(sign.sizeDelta.x - 70, 38), Bottom);

                // hốc tròn: huy hiệu + biểu tượng hệ, ổ khoá (dãy chưa mở)
                float r = disc[2] * K;
                var socket = N(face, "hoc");
                At(socket, Top, new Vector2((disc[0] - ImgW / 2) * K, -disc[1] * K), new Vector2(2 * r, 2 * r), Mid);
                var socketTap = Hit(socket, "cham", new Vector2(2 * r, 2 * r));
                var medal = Medal(socket, "huy_hieu", Vector2.zero, medals[0], out var medalElem);
                var lockRoot = N(socket, "khoa");
                At(lockRoot, Mid, Vector2.zero, Vector2.zero, Mid);
                var lockIc = Icon(lockRoot, "icon", Ic("lock"), 150);
                At(lockIc.rectTransform, Mid, Vector2.zero, new Vector2(150, 150), Mid);
                lockRoot.gameObject.SetActive(false);

                // địch: tướng phụ (sau) vẽ trước, boss vẽ sau cùng
                var squad = N(face, "doi_dich", typeof(CanvasGroup));
                At(squad, Top, Vector2.zero, Vector2.zero, Top);
                var squadCg = squad.GetComponent<CanvasGroup>();
                squadCg.blocksRaycasts = squadCg.interactable = false;
                var spots = new BadgesScene.Spot[3];
                spots[1] = Spot(kit, squad, "phu_trai", false, null, paper);
                spots[2] = Spot(kit, squad, "phu_phai", false, null, paper);
                spots[0] = Spot(kit, squad, "boss", true, Ic("boss"), paper);

                // thẻ điều kiện mở (dãy chưa mở)
                var lockCard = Img(face, "the_khoa", Sketch.Pill, paper, false, true);
                At(lockCard.rectTransform, Top, new Vector2(0, -LockCardY), new Vector2(760, 80), Mid);
                var lockText = Auto(Txt(lockCard.transform, "chu", 30, Theme.Ink), 18);
                HomeSceneMenu.Fill(lockText.rectTransform);
                lockText.rectTransform.offsetMin = new Vector2(24, 4);
                lockText.rectTransform.offsetMax = new Vector2(-24, -4);
                lockCard.gameObject.SetActive(false);

                // vùng vuốt phủ sân (không theo mặt đền), mũi tên đổi đền
                var swipeImg = Img(stage, "vuot", null, new Color(1, 1, 1, 0), true);
                At(swipeImg.rectTransform, Top, new Vector2(0, -SwipeTop), new Vector2(1080, SwipeH), Top);
                var swipe = swipeImg.gameObject.AddComponent<SwipeArea>();
                var prev = Arrow(kit, stage, "den_truoc", -1, Top, new Vector2(-ArrowX, -ArrowY), 96, BtnColor.Paper, Ic("back"));
                var next = Arrow(kit, stage, "den_sau", 1, Top, new Vector2(ArrowX, -ArrowY), 96, BtnColor.Paper, Ic("back"));

                // ---------- khung an toàn ----------
                var page = HomeSceneMenu.Fill(N(safe, "den"));

                // thanh trên: không phóng theo sân khấu
                var band = Img(page, "thanh_tren", Sketch.PanelThin, Band, false, true);
                At(band.rectTransform, Top, new Vector2(0, -BandTop), new Vector2(BandW, BandH), Top);
                var bt = band.transform;
                var tierPrev = Arrow(kit, bt, "bac_truoc", -1, LeftTop, new Vector2(TierPrevX, -HeadY), TierBtn, BtnColor.Yellow, Ic("back"));
                var headHolder = N(bt, "huy_hieu_nho");
                At(headHolder, LeftTop, new Vector2(HeadMedalX, -HeadY - 2), Vector2.zero, Mid);
                var headMedal = Medal(headHolder, "huy_hieu", Vector2.zero, medals[0], out var headElem);
                var headText = Auto(Light(bt, "bac", 42, outline, Theme.Title), 24);
                headText.alignment = TextAlignmentOptions.MidlineLeft;
                At(headText.rectTransform, LeftTop, new Vector2(HeadTextX, -HeadY), new Vector2(HeadTextW, 58), Left);
                var tierNext = Arrow(kit, bt, "bac_sau", 1, LeftTop, new Vector2(TierNextX, -HeadY), TierBtn, BtnColor.Yellow, Ic("back"));
                // thẻ sao cả đền: sao, "đã có / mốc kế", icon quà của mốc
                var starPill = Img(bt, "sao_den", Sketch.Pill, Cream, false, true);
                At(starPill.rectTransform, LeftTop, new Vector2(BandW - 160, -HeadY), new Vector2(270, 48), Mid);
                var starIc = Icon(starPill.transform, "sao", Ic("star"), 54);
                At(starIc.rectTransform, Left, new Vector2(-12, 2), new Vector2(54, 54), Left);
                var starText = Auto(Txt(starPill.transform, "so", 30, Theme.Ink), 18);
                starText.font = Theme.Title;
                starText.alignment = TextAlignmentOptions.MidlineLeft;
                At(starText.rectTransform, Left, new Vector2(46, 0), new Vector2(150, 40), Left);
                var giftIcon = Icon(starPill.transform, "qua", Ic("chest"), 64);
                At(giftIcon.rectTransform, Left, new Vector2(204, 4), new Vector2(64, 64), Left);
                var starTap = Hit(starPill.transform, "cham", new Vector2(270, 60));

                // rãnh trận
                var rail = Img(bt, "ray", Sketch.Pill, new Color(0.05f, 0.04f, 0.09f, 0.95f), false, true);
                At(rail.rectTransform, Top, new Vector2((RailL + RailR) / 2, -NodeY), new Vector2(RailR - RailL + 30, 22), Mid);
                var fill = Img(bt, "ray_da_qua", Sketch.Pill, Theme.Yellow, false, true);
                At(fill.rectTransform, Top, new Vector2(RailL, -NodeY), new Vector2(0, 14), Left);
                var nodeRoot = N(bt, "nut");
                HomeSceneMenu.Fill(nodeRoot);
                var nodes = new BadgesScene.Node[Nodes];
                for (int i = 0; i < Nodes; i++) nodes[i] = Node(nodeRoot, i, Ic("star"), outline);
                var marker = Icon(bt, "dang_xem", Ic("down"), 30);
                At(marker.rectTransform, Top, new Vector2(RailL, -MarkY), new Vector2(30, 30), Mid);

                // cuối rãnh: rương xong bậc, đá tiến hóa, đá tinh, dấu đã nhận
                var prize = N(bt, "thuong_bac");
                At(prize, Top, new Vector2(PrizeX, -NodeY + 2), new Vector2(120, 120), Mid);
                var prizeChest = Icon(prize, "ruong", Ic("chest"), 96);
                At(prizeChest.rectTransform, Mid, new Vector2(0, 8), new Vector2(96, 96), Mid);
                GameObject Tag(string n, Sprite icon, float x, out TextMeshProUGUI num)
                {
                    var pill = Img(prize, n, Sketch.Pill, Cream, false, true);
                    At(pill.rectTransform, Mid, new Vector2(x, -46), new Vector2(66, 34), Mid);
                    var ic = Icon(pill.transform, "icon", icon, 34);
                    At(ic.rectTransform, Left, new Vector2(-8, 0), new Vector2(34, 34), Left);
                    num = Auto(Txt(pill.transform, "so", 24, Theme.Ink), 14);
                    num.font = Theme.Title;
                    num.alignment = TextAlignmentOptions.MidlineLeft;
                    At(num.rectTransform, Left, new Vector2(26, 0), new Vector2(38, 30), Left);
                    return pill.gameObject;
                }
                var evoTag = Tag("da_tien_hoa", evoSp, -30, out var evoText);
                var crystalTag = Tag("da_tinh", crystalSp, 38, out var crystalText);
                var prizeDone = Check(prize, "da_nhan", new Vector2(36, -20), 38, Ic("check"));
                var prizeTap = Hit(prize, "cham", new Vector2(120, 130));

                // ---------- dải đáy ----------
                // hàng hệ: ô trơn tô màu hệ lúc chạy, huy hiệu bậc cao nhất của dãy, chữ bậc sáng viền mực
                var tabsBg = Img(page, "hang_he", Sketch.PanelThin, Band, false, true);
                At(tabsBg.rectTransform, Bottom, new Vector2(0, TabsY), new Vector2(BandW, TabsH), Bottom);
                // cụm làm nổi ô hệ đang chọn: quầng toả (material đặt lúc chạy) + viền sáng; nằm trước các ô trong cây nên vẽ sau ô
                var tabSel = N(tabsBg.transform, "chon");
                At(tabSel, Mid, Vector2.zero, Vector2.zero, Mid);
                var tabGlow = Img(tabSel, "quang", null, Theme.Of(Elem.Thuy));
                At(tabGlow.rectTransform, Mid, Vector2.zero, new Vector2(TabW + 254, TabH + 314), Mid);
                var radiant = AssetDatabase.LoadAssetAtPath<Material>("Assets/Resources/UIRadiantGlow.mat");
                if (radiant) tabGlow.material = radiant;
                var tabRim = Img(tabSel, "vien_sang", Sketch.PanelThin, Color.white, false, true);
                At(tabRim.rectTransform, Mid, Vector2.zero, new Vector2(TabW * 1.12f + 14, TabH * 1.12f + 14), Mid);
                var tabs = new BadgesScene.Tab[5];
                for (int k = 0; k < tabs.Length; k++)
                {
                    var tbg = Img(tabsBg.transform, "den_" + k, Sketch.PanelThin, Color.white, true, true);
                    At(tbg.rectTransform, Mid, new Vector2((k - 2) * TabGap, 0), new Vector2(TabW, TabH), Mid);
                    var holder = N(tbg.transform, "huy_hieu_cho");
                    At(holder, Mid, new Vector2(0, 26), Vector2.zero, Mid);
                    var tm = Medal(holder, "huy_hieu", Vector2.zero, medals[0], out var te);
                    tm.raycastTarget = false;
                    var lb = Auto(Light(tbg.transform, "bac", 28, outline, Theme.Title), 18);
                    At(lb.rectTransform, Mid, new Vector2(0, -50), new Vector2(TabW - 14, 38), Mid);
                    var lk = Icon(tbg.transform, "khoa", Ic("lock"), 44);
                    At(lk.rectTransform, Mid, new Vector2(62, 34), new Vector2(44, 44), Mid);
                    var dot = Img(tbg.transform, "moi", Sketch.Dot, Theme.Hex("#e8453c"));
                    At(dot.rectTransform, Mid, new Vector2(76, 56), new Vector2(26, 26), Mid);
                    var b = tbg.gameObject.AddComponent<SketchButton>();
                    b.Setup(tbg, lb, false, Sketch.PanelThin, Sketch.PanelThin, outline, null);
                    b.SetColor(Color.white);
                    tabs[k] = new BadgesScene.Tab { button = b, medal = tm, elem = te, label = lb, lockMark = lk.gameObject, dot = dot.gameObject };
                }
                var go = HomeSceneMenu.Button(assets, page, "danh_tran", Loc.T("Đánh"), BtnColor.Green, new Vector2(340, 124));
                At(go.Rect, Bottom, new Vector2(0, RowY), new Vector2(340, 124), Bottom);
                // thẻ 3 sao của trận đang xem
                var starsBg = Img(page, "sao_tran", Sketch.Pill, paper, false, true);
                At(starsBg.rectTransform, Bottom, new Vector2(-372, RowY + 22), new Vector2(264, 80), Bottom);
                var fightStars = new Image[3];
                for (int k = 0; k < 3; k++)
                {
                    fightStars[k] = Icon(starsBg.transform, "sao_" + k, Ic("star"), 62);
                    At(fightStars[k].rectTransform, Mid, new Vector2((k - 1) * 72, k == 1 ? 4 : 0), new Vector2(62, 62), Mid);
                }
                var starsTap = Hit(starsBg.transform, "cham", new Vector2(264, 80));
                // thẻ thưởng trận: bi (trận đang đánh) hoặc "Lấy sao" (đánh lại)
                var rewardBg = Img(page, "thuong_tran", Sketch.Pill, paper, false, true);
                At(rewardBg.rectTransform, Bottom, new Vector2(380, RowY + 26), new Vector2(264, 72), Bottom);
                var rewardIcon = Icon(rewardBg.transform, "icon", Ic("ball"), 52);
                At(rewardIcon.rectTransform, Left, new Vector2(18, 0), new Vector2(52, 52), Left);
                var rewardText = Auto(Txt(rewardBg.transform, "chu", 32, Theme.Ink), 18);
                rewardText.font = Theme.Title;
                rewardText.alignment = TextAlignmentOptions.MidlineLeft;
                At(rewardText.rectTransform, Left, new Vector2(80, 0), new Vector2(170, 48), Left);

                scene.SetupView(view, page);
                scene.SetupStage(stage, face, ceil, bg, bgNext, side, shrines, tops, bottoms);
                scene.SetupShrine(sign, signTitle, signSub, signTap, socket, medal, medalElem, lockRoot.gameObject, socketTap, medals, holes);
                scene.SetupBand(rail.rectTransform, fill.rectTransform, marker.rectTransform, nodes, tierPrev, tierNext,
                    headMedal, headElem, headText, starText, giftIcon, starTap, prize, prizeChest, prizeDone, evoTag, evoText, crystalTag, crystalText, prizeTap);
                scene.SetupSquad(squad, squadCg, spots, lockCard.gameObject, lockText, swipe, prev, next);
                scene.SetupBottom(tabs, go, starsBg.gameObject, fightStars, starsTap, rewardBg.gameObject, rewardIcon, rewardText);
                scene.SetupIcons(Ic("ball"), Ic("star"), evoSp, crystalSp, Ic("boss"));
                scene.SetupHighlight(signBand, tabSel, tabGlow, tabRim);
                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
            RevertScene();
            AssetDatabase.SaveAssets();
            Debug.Log("[Đền] Đã dựng sân khấu " + ScreenPath);
        }

        // scene Badges: gỡ phần đè của bản sao prefab (các lần nướng cũ) để prefab mới hiện đúng
        static void RevertScene()
        {
            if (!File.Exists(ScenePath)) return;
            var open = SceneManager.GetSceneByPath(ScenePath);
            bool wasOpen = open.IsValid() && open.isLoaded;
            var scene = wasOpen ? open : EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Additive);
            foreach (var go in scene.GetRootGameObjects())
                if (PrefabUtility.IsPartOfPrefabInstance(go))
                    PrefabUtility.RevertPrefabInstance(PrefabUtility.GetOutermostPrefabInstanceRoot(go), InteractionMode.AutomatedAction);
            EditorSceneManager.SaveScene(scene);
            if (!wasOpen) EditorSceneManager.CloseScene(scene, true);
        }

        // ---------- cờ dựng (khi Unity rảnh) ----------

        static double nextPoll;
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/badge_temple_build.flag"));

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (!File.Exists(Flag)) return;
            File.Delete(Flag);
            Build();
        }
    }
}
