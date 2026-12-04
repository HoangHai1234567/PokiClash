// Dựng giao diện chung các lều may rủi đảo Casino (CasinoTableHud; người dùng 2026-12-04: UI lều Máy Quả "không đẹp, nhìn không rõ chức
// năng, thiết kế lại cho rõ ràng các thông tin, làm thành pop up to hơn cũng được"). Đêm Bài, Vòng Xoay (phiên assets-d5), Trường đua gọi
// chung hàm Build ở cuối hàm dựng lều của mình. Bộ hình nền tối của cửa hàng bản 3 (Assets/03 Art/Shop/v3: to_toi, vien, muc_bang, o_mon)
// cho cùng tông popup cửa hàng; chữ sáng viền mực trên nền tối (không chữ đen đậm làm tiêu đề).
// Toạ độ (khung an toàn "leu", rộng 1080, neo đáy giữa, y tính từ mép dưới):
//   tấm điều khiển tối cao ConsoleH; bộ cược tâm (BetX, MainY); nút chính của lều tâm (0, MainY) cỡ MainW x MainH (lều tự dựng, BtnColor.Green);
//   vùng nút phụ bên phải tâm x SideX (rộng ~300); dải kết quả đáy ở ResultY, rộng ResultW; chip Hũ bàn neo trên trái dưới thanh trên.
// Build xoá bảng gập cũ (thong_tin, bang_thong_tin của CasinoTablesMenu.CommonCompact) và hud cũ rồi dựng lại; gọi scene.SetupTable(null...)
// để CasinoTableScene không còn giữ tham chiếu bảng cũ, scene.SetupHud(hud).
using System;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class CasinoTableHudMenu
    {
        public const float ConsoleH = 236, MainY = 118, MainW = 400, MainH = 150, BetX = -358, SideX = 362, ResultY = 254, ResultW = 920;
        public const float JarChipY = -196; // từ mép trên khung an toàn (dưới thanh trên)

        public sealed class Opt
        {
            public string extraLabel;          // chữ nút phụ trong prefab (lúc chạy lều tự đặt lại)
            public string extraName;           // nút phụ trong popup (tên GameObject: "bang_tra" Máy Quả, "bat_goi_y" Đêm Bài); null: không có
            public bool console = true;        // có tấm điều khiển tối ở đáy
            public float resultY = ResultY;    // đáy dải kết quả (lều có bàn thấp thì nâng lên)
        }

        internal static readonly Color Navy = Theme.Hex("#120f24"), Cream = Theme.Hex("#fff3d6"), Gold = Theme.Hex("#ffd84a"),
            Lav = Theme.Hex("#d9d0ff"), LavD = Theme.Hex("#a99fe0"), Tile = new Color(1, 1, 1, 0.09f);
        internal static readonly Vector2 Top = new Vector2(0.5f, 1), Bottom = new Vector2(0.5f, 0), Mid = new Vector2(0.5f, 0.5f);

        internal static RectTransform N(Transform p, string n, params Type[] t) => HomeSceneMenu.Node(p, n, t);
        internal static RectTransform At(RectTransform rt, Vector2 a, Vector2 pos, Vector2 size, Vector2 pivot) => HomeSceneMenu.At(rt, a, pos, size, pivot);
        internal static Image Img(Transform p, string n, Sprite s, Color c, bool ray = false, bool sliced = false) => HomeSceneMenu.Img(p, n, s, c, ray, sliced);
        internal static Sprite V3(string n, float b) => ShopPageMenu.V3Sprite(n, new Vector4(b, b, b, b));
        internal static Sprite Pill => V3("vien", 24);
        internal static Sprite Dark => V3("to_toi", 44);
        static Sprite Icon(ArtLibrary art, string n) => art ? art.Icon(n) : null;

        // chữ đậm (số, tiêu đề) sáng, viền mực mỏng
        internal static TextMeshProUGUI Bold(Transform p, string n, float size, Color c, float min = 0, TextAlignmentOptions align = TextAlignmentOptions.Center)
        {
            var t = HomeSceneMenu.Text(p, n, size, c, align);
            t.font = Theme.Bold;
            var m = Theme.Outlined(Theme.Bold, 0.22f);
            if (m) t.fontSharedMaterial = m;
            t.enableAutoSizing = true;
            t.fontSizeMax = size;
            t.fontSizeMin = min > 0 ? min : size * 0.6f;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            return t;
        }

        // chữ thường (chú thích) phông Body, không viền
        internal static TextMeshProUGUI Body(Transform p, string n, float size, Color c, TextAlignmentOptions align = TextAlignmentOptions.Center, bool wrap = false)
        {
            var t = HomeSceneMenu.Text(p, n, size, c, align);
            t.font = Theme.Body;
            t.fontSharedMaterial = Theme.Body ? Theme.Body.material : t.fontSharedMaterial;
            t.enableAutoSizing = true;
            t.fontSizeMax = size;
            t.fontSizeMin = size * 0.7f;
            t.textWrappingMode = wrap ? TextWrappingModes.Normal : TextWrappingModes.NoWrap;
            return t;
        }

        internal static SketchButton KitButton(UiAssets a, Transform p, string n, string label, BtnColor c, Vector2 size, BtnSize kind = BtnSize.Small)
        {
            var src = kind == BtnSize.Round ? a.prefabs.buttonRound : kind == BtnSize.Big ? a.prefabs.buttonBig : kind == BtnSize.Normal ? a.prefabs.buttonNormal : a.prefabs.buttonSmall;
            var b = ((GameObject)PrefabUtility.InstantiatePrefab(src.gameObject, p)).GetComponent<SketchButton>();
            b.name = n;
            b.SetRole(c);
            b.SetText(label);
            ((RectTransform)b.transform).sizeDelta = size;
            return b;
        }

        static Image IconIn(Transform p, string n, Sprite s, Vector2 pos, float size, Vector2 anchor)
        {
            var i = Img(p, n, s, Color.white);
            i.preserveAspect = true;
            At(i.rectTransform, anchor, pos, new Vector2(size, size), Mid);
            return i;
        }

        // nút tròn đỏ có icon X ở góc trên phải của một tấm
        internal static SketchButton CloseButton(UiAssets a, ArtLibrary art, Transform panel)
        {
            var b = KitButton(a, panel, "dong", "", BtnColor.Red, new Vector2(96, 96), BtnSize.Round);
            At((RectTransform)b.transform, new Vector2(1, 1), new Vector2(-6, -6), new Vector2(96, 96), Mid);
            IconIn(b.transform, "x", Icon(art, "close"), Vector2.zero, 52, Mid);
            return b;
        }

        // popup nền tối dựng chung (thông tin lều, bảng trả máy quả): nền mờ chạm để đóng, tấm to_toi, băng tên tím mép trên, nút X
        internal static (RectTransform root, RectTransform panel, CanvasGroup group, ClickCatcher dim, TextMeshProUGUI title, SketchButton close)
            Popup(UiAssets a, ArtLibrary art, Transform page, string name, Vector2 size)
        {
            var root = HomeSceneMenu.Fill(N(page, name, typeof(CanvasGroup)));
            var group = root.GetComponent<CanvasGroup>();
            var dim = Img(root, "nen_mo", null, new Color(0.04f, 0.02f, 0.09f, 0.86f), true);
            HomeSceneMenu.Fill(dim.rectTransform).offsetMin = new Vector2(-400, -400);
            dim.rectTransform.offsetMax = new Vector2(400, 400);
            var catcher = dim.gameObject.AddComponent<ClickCatcher>();
            var panel = Img(root, "khung", Dark, Color.white, true, true);
            At(panel.rectTransform, Mid, new Vector2(0, -10), size, Mid);
            var band = Img(panel.transform, "bang_ten", V3("muc_bang", 30), Color.white, false, true);
            At(band.rectTransform, Top, new Vector2(0, 46), new Vector2(size.x - 120, 112), Top);
            var title = Bold(band.transform, "ten", 52, Cream, 30);
            HomeSceneMenu.Fill(title.rectTransform).offsetMin = new Vector2(30, 8);
            title.rectTransform.offsetMax = new Vector2(-30, -8);
            var close = CloseButton(a, art, panel.transform);
            root.gameObject.SetActive(false);
            return (root, panel.rectTransform, group, catcher, title, close);
        }

        static TextMeshProUGUI Caption(Transform p, string n, string text, float y, float x = -450)
        {
            var t = Body(p, n, 28, LavD, TextAlignmentOptions.MidlineLeft);
            At(t.rectTransform, Top, new Vector2(x, y), new Vector2(560, 40), new Vector2(0, 1));
            t.text = text;
            return t;
        }

        static void Set(SerializedObject so, string field, Object v)
        {
            var p = so.FindProperty(field);
            if (p == null) { Debug.LogError("[Lều Casino] CasinoTableHud thiếu trường " + field); return; }
            p.objectReferenceValue = v;
        }

        static void SetArr<T>(SerializedObject so, string field, IList<T> v) where T : Object
        {
            var p = so.FindProperty(field);
            if (p == null) { Debug.LogError("[Lều Casino] CasinoTableHud thiếu trường " + field); return; }
            p.arraySize = v.Count;
            for (int i = 0; i < v.Count; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = v[i];
        }

        /// <summary>Dựng HUD chung vào khung an toàn của lều (page = "leu"), gắn vào scene. Gọi ở CUỐI hàm dựng lều (sau các nút của lều):
        /// tấm điều khiển và dải kết quả tự xuống dưới cùng, popup tự lên trên cùng.</summary>
        public static CasinoTableHud Build(UiAssets assets, CasinoTableScene scene, RectTransform page, Opt opt = null)
        {
            opt ??= new Opt();
            var art = AssetDatabase.FindAssets("t:ArtLibrary").Select(g => AssetDatabase.LoadAssetAtPath<ArtLibrary>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(x => x);
            foreach (var old in new[] { "thong_tin", "bang_thong_tin", "hud", "hud_popup" })
            {
                var t = page.Find(old);
                if (t) Object.DestroyImmediate(t.gameObject);
            }
            var root = HomeSceneMenu.Fill(N(page, "hud", typeof(CasinoTableHud)));
            root.SetAsFirstSibling();
            var hud = root.GetComponent<CasinoTableHud>();
            var so = new SerializedObject(hud);

            // ---- tấm điều khiển ----
            if (opt.console)
            {
                var plate = Img(root, "ban_dieu_khien", Dark, Color.white, true, true);
                At(plate.rectTransform, Bottom, new Vector2(0, -40), new Vector2(1140, ConsoleH + 40), Bottom);
                var trim = Img(plate.transform, "vien_vang", Pill, new Color(1f, 0.85f, 0.35f, 0.9f), false, true);
                At(trim.rectTransform, Top, new Vector2(0, -6), new Vector2(1080, 10), Top);
            }

            // ---- bộ cược ----
            var bet = N(root, "bo_cuoc", typeof(CanvasGroup));
            At(bet, Bottom, new Vector2(BetX, MainY), new Vector2(300, 170), Mid);
            var cap = Body(bet, "chu_cuoc", 30, Lav);
            At(cap.rectTransform, Mid, new Vector2(0, 52), new Vector2(200, 36), Mid);
            cap.text = Loc.T("Cược");
            var minus = KitButton(assets, bet, "bot", "−", BtnColor.Paper, new Vector2(80, 80), BtnSize.Round);
            At((RectTransform)minus.transform, Mid, new Vector2(-106, -16), new Vector2(80, 80), Mid);
            var plus = KitButton(assets, bet, "them", "+", BtnColor.Paper, new Vector2(80, 80), BtnSize.Round);
            At((RectTransform)plus.transform, Mid, new Vector2(106, -16), new Vector2(80, 80), Mid);
            var vplate = Img(bet, "o_so", Pill, Navy, false, true);
            At(vplate.rectTransform, Mid, new Vector2(0, -16), new Vector2(124, 86), Mid);
            IconIn(vplate.transform, "bi", Icon(art, "ball"), new Vector2(0, 26), 34, Mid);
            var val = Bold(vplate.transform, "so", 44, Gold, 26);
            At(val.rectTransform, Mid, new Vector2(0, -10), new Vector2(112, 50), Mid);
            var tagBg = Img(bet, "nhan_che_do", Pill, Theme.Hex("#3f9a3a"), false, true);
            At(tagBg.rectTransform, Mid, new Vector2(0, 92), new Vector2(270, 40), Mid);
            var tag = Body(tagBg.transform, "chu", 24, Color.white);
            HomeSceneMenu.Fill(tag.rectTransform).offsetMin = new Vector2(12, 2);
            tag.rectTransform.offsetMax = new Vector2(-12, -2);
            tagBg.gameObject.SetActive(false);
            Set(so, "betRoot", bet);
            Set(so, "betGroup", bet.GetComponent<CanvasGroup>());
            Set(so, "betMinus", minus);
            Set(so, "betPlus", plus);
            Set(so, "betValue", val);
            Set(so, "betCaption", cap);
            Set(so, "betTag", tag);
            Set(so, "betTagBg", tagBg);

            // ---- chip Hũ bàn (mở popup thông tin) ----
            // 2026-12-04 người dùng chê chip giấy kem cũ ("xấu quá": chữ xám nhỏ, % vàng trên nền kem, thanh mảnh, chữ i chòi ra ngoài đè cờ /
            // sao Máy Quả). Bản mới: tấm tối to_toi cùng tông tấm điều khiển và popup; rương to chòi lên, sang trái; thanh dày có viền tím nhạt,
            // % chữ trắng viền mực nằm giữa thanh; dòng "Còn N ván" màu Lav; icon info đính góc dưới phải rương (hình tròn Sketch.Round có đuôi
            // nét, nằm trên tấm tối thành vạch xám). Phải tấm x 330 (sao trên đầu Máy Quả từ x ~345). Nút tô Custom: CasinoTableHud.SetOpen
            // không tô lại màu giấy / vàng.
            const float ChipX = 34, ChipW = 296, ChipH = 96, ChipTx = 94, ChipTw = 188;
            var chipImg = Img(root, "chip_hu", Dark, Color.white, true, true);
            // góc to_toi 44 px trên tấm cao 96: đoạn giữa mép bị ép 212 dòng ảnh còn 8 px, viền rung nhoè thành vạch xám chòi ra; vẽ góc nửa cỡ
            chipImg.pixelsPerUnitMultiplier = 2;
            var chipRt = At(chipImg.rectTransform, new Vector2(0, 1), new Vector2(ChipX, JarChipY - 6), new Vector2(ChipW, ChipH), new Vector2(0, 1));
            var chip = chipImg.gameObject.AddComponent<SketchButton>();
            chip.Setup(chipImg, null, false, Dark, Dark, null, null);
            chip.SetColor(Color.white);
            var LeftMid = new Vector2(0, 0.5f);
            var chest = IconIn(chipRt, "ruong", Icon(art, "chest"), new Vector2(30, 12), 108, LeftMid);
            chest.rectTransform.localEulerAngles = new Vector3(0, 0, 8);
            var rim = Img(chipRt, "vien_thanh", Pill, new Color(LavD.r, LavD.g, LavD.b, 0.75f), false, true);
            At(rim.rectTransform, LeftMid, new Vector2(ChipTx - 3, 15), new Vector2(ChipTw + 6, 44), LeftMid);
            var track = Img(chipRt, "thanh", Pill, new Color(0.03f, 0.02f, 0.07f, 1f), false, true);
            At(track.rectTransform, LeftMid, new Vector2(ChipTx, 15), new Vector2(ChipTw, 38), LeftMid);
            var fill = Img(track.transform, "day", Pill, Gold, false, true);
            HomeSceneMenu.Fill(fill.rectTransform).offsetMin = new Vector2(4, 4);
            fill.rectTransform.offsetMax = new Vector2(-4, -4);
            var pct = Bold(track.transform, "phan_tram", 28, Color.white, 18);
            HomeSceneMenu.Fill(pct.rectTransform).offsetMin = new Vector2(6, 0);
            pct.rectTransform.offsetMax = new Vector2(-6, 2);
            var left = Body(chipRt, "con_van", 24, Lav, TextAlignmentOptions.MidlineLeft);
            At(left.rectTransform, LeftMid, new Vector2(ChipTx + 2, -26), new Vector2(ChipTw + 4, 30), LeftMid);
            IconIn(chipRt, "i", Icon(art, "info"), new Vector2(76, -28), 38, LeftMid);
            Set(so, "infoBtn", chip);
            Set(so, "jarFill", fill);
            Set(so, "jarPct", pct);
            Set(so, "playsLeft", left);

            // ---- dải kết quả ----
            var res = N(root, "dai_ket_qua");
            At(res, Bottom, new Vector2(0, opt.resultY), new Vector2(ResultW, 104), Bottom);
            var resPlate = Img(res, "nen", Pill, new Color(0.07f, 0.05f, 0.13f, 0.9f), false, true);
            HomeSceneMenu.Fill(resPlate.rectTransform);
            var resMain = Bold(res, "chu", 54, Cream, 30);
            At(resMain.rectTransform, Mid, Vector2.zero, new Vector2(ResultW - 60, 74), Mid);
            var resSub = Body(res, "phu", 30, Lav, TextAlignmentOptions.Center, true);
            At(resSub.rectTransform, Bottom, new Vector2(0, 12), new Vector2(ResultW - 60, 66), Bottom);
            resSub.gameObject.SetActive(false);
            Set(so, "resultRoot", res);
            Set(so, "resultPlate", resPlate);
            Set(so, "resultMain", resMain);
            Set(so, "resultSub", resSub);

            // ---- popup thông tin ----
            var (pop, panel, group, dim, title, close) = Popup(assets, art, page, "hud_popup", new Vector2(980, 1380));
            Set(so, "popup", pop);
            Set(so, "popupPanel", panel);
            Set(so, "popupGroup", group);
            Set(so, "popupDim", dim);
            Set(so, "popupClose", close);
            Set(so, "pTitle", title);
            var timer = Img(panel, "dong_ho", Pill, Theme.Hex("#d9483a"), false, true);
            At(timer.rectTransform, Top, new Vector2(0, -96), new Vector2(400, 62), Top);
            IconIn(timer.transform, "icon", Icon(art, "clock"), new Vector2(-160, 0), 44, Mid);
            var timerText = Bold(timer.transform, "chu", 34, Color.white, 22);
            At(timerText.rectTransform, Mid, new Vector2(24, 0), new Vector2(320, 50), Mid);
            Set(so, "pTimer", timerText);

            // khách mời
            var guest = Img(panel, "khach_moi", Pill, Tile, false, true);
            At(guest.rectTransform, Top, new Vector2(0, -186), new Vector2(900, 172), Top);
            var ring = Img(guest.transform, "khung_mat", Sketch.Round, Cream);
            At(ring.rectTransform, new Vector2(0, 0.5f), new Vector2(92, 0), new Vector2(146, 146), Mid);
            var face = Img(ring.transform, "mat", null, Color.white);
            face.preserveAspect = true;
            At(face.rectTransform, Mid, Vector2.zero, new Vector2(126, 126), Mid);
            var gcap = Body(guest.transform, "chu_khach", 24, LavD, TextAlignmentOptions.MidlineLeft);
            At(gcap.rectTransform, new Vector2(0, 0.5f), new Vector2(190, 50), new Vector2(680, 32), new Vector2(0, 0.5f));
            gcap.text = Loc.T("Tướng khách mời");
            var gname = Bold(guest.transform, "ten", 44, Gold, 26, TextAlignmentOptions.MidlineLeft);
            At(gname.rectTransform, new Vector2(0, 0.5f), new Vector2(190, 8), new Vector2(680, 52), new Vector2(0, 0.5f));
            var gnote = Body(guest.transform, "ghi_chu", 28, Lav, TextAlignmentOptions.MidlineLeft);
            At(gnote.rectTransform, new Vector2(0, 0.5f), new Vector2(190, -44), new Vector2(680, 38), new Vector2(0, 0.5f));
            Set(so, "pGuestRow", guest.rectTransform);
            Set(so, "pGuestFace", face);
            Set(so, "pGuestName", gname);
            Set(so, "pGuestNote", gnote);

            // hôm nay: ba ô số
            Caption(panel, "chu_hom_nay", Loc.T("Hôm nay"), -374);
            string[] icons = { "ball", "trophy", "star" };
            string[] caps = { Loc.T("Đã cược"), Loc.T("Đã thắng"), Loc.T("Ván có thưởng còn") };
            string[] fields = { "pBet", "pWon", "pLeft" };
            for (int i = 0; i < 3; i++)
            {
                var tile = Img(panel, "o_" + i, Pill, Tile, false, true);
                At(tile.rectTransform, Top, new Vector2((i - 1) * 302, -418), new Vector2(288, 176), Top);
                IconIn(tile.transform, "icon", Icon(art, icons[i]), new Vector2(0, -38), 54, Top);
                var num = Bold(tile.transform, "so", 46, Gold, 28);
                At(num.rectTransform, Mid, new Vector2(0, -6), new Vector2(260, 56), Mid);
                var c = Body(tile.transform, "chu", 24, Lav);
                At(c.rectTransform, Bottom, new Vector2(0, 12), new Vector2(270, 32), Bottom);
                c.text = caps[i];
                Set(so, fields[i], num);
            }

            // Hũ bàn
            Caption(panel, "chu_hu", Loc.T("Hũ bàn"), -616);
            var jpct = Bold(panel, "phan_tram_hu", 36, Gold, 24, TextAlignmentOptions.MidlineRight);
            At(jpct.rectTransform, Top, new Vector2(450, -612), new Vector2(200, 46), new Vector2(1, 1));
            var jtrack = Img(panel, "thanh_hu", Pill, Navy, false, true);
            At(jtrack.rectTransform, Top, new Vector2(0, -664), new Vector2(900, 48), Top);
            var jfill = Img(jtrack.transform, "day", Pill, Gold, false, true);
            HomeSceneMenu.Fill(jfill.rectTransform).offsetMin = new Vector2(5, 5);
            jfill.rectTransform.offsetMax = new Vector2(-5, -5);
            var jnote = Body(panel, "ghi_chu_hu", 26, Lav, TextAlignmentOptions.MidlineLeft);
            At(jnote.rectTransform, Top, new Vector2(0, -722), new Vector2(900, 36), Top);
            Set(so, "pJarFill", jfill);
            Set(so, "pJarPct", jpct);
            Set(so, "pJarNote", jnote);
            var jarIcons = new Image[4];
            var jarCounts = new TextMeshProUGUI[4];
            var slot = V3("o_mon", 0);
            for (int i = 0; i < 4; i++)
            {
                var o = Img(panel, "qua_" + i, slot, Color.white);
                At(o.rectTransform, Top, new Vector2((i - 1.5f) * 176, -768), new Vector2(156, 156), Top);
                jarIcons[i] = IconIn(o.transform, "icon", null, new Vector2(0, 16), 90, Mid);
                jarCounts[i] = Bold(o.transform, "so", 32, Color.white, 20);
                At(jarCounts[i].rectTransform, Bottom, new Vector2(0, 4), new Vector2(146, 40), Bottom);
            }
            SetArr(so, "pJarIcons", jarIcons);
            SetArr(so, "pJarCounts", jarCounts);

            // mức cược
            Caption(panel, "chu_muc_cuoc", Loc.T("Mức cược"), -948);
            var tiers = new SketchButton[4];
            var tierLabels = new TextMeshProUGUI[4];
            var tierLocks = new Image[4];
            var tierBalls = new Image[4];
            for (int i = 0; i < 4; i++)
            {
                var b = KitButton(assets, panel, "bac_" + i, "", BtnColor.Paper, new Vector2(206, 100));
                At((RectTransform)b.transform, Top, new Vector2((i - 1.5f) * 222, -992), new Vector2(206, 100), Top);
                var ball = IconIn(b.transform, "bi", Icon(art, "ball"), new Vector2(-64, 2), 42, Mid);
                var l = Bold(b.transform, "so", 36, Theme.Ink, 22, TextAlignmentOptions.MidlineLeft);
                l.fontSharedMaterial = Theme.Bold ? Theme.Bold.material : l.fontSharedMaterial;
                At(l.rectTransform, Mid, new Vector2(-36, 2), new Vector2(124, 50), new Vector2(0, 0.5f));
                var lk = IconIn(b.transform, "khoa", Icon(art, "lock"), new Vector2(-64, 2), 46, Mid); // bậc khoá: ổ khoá thế chỗ viên bi
                lk.gameObject.SetActive(false);
                tiers[i] = b;
                tierLabels[i] = l;
                tierLocks[i] = lk;
                tierBalls[i] = ball;
            }
            SetArr(so, "pTiers", tiers);
            SetArr(so, "pTierLabels", tierLabels);
            SetArr(so, "pTierLocks", tierLocks);
            SetArr(so, "pTierBalls", tierBalls);
            Set(so, "art", art);
            var mode = Body(panel, "che_do", 26, Theme.Hex("#a6ff6e"));
            At(mode.rectTransform, Top, new Vector2(0, -1110), new Vector2(900, 36), Top);
            Set(so, "pMode", mode);

            // nút đáy: Cách chơi (+ nút phụ của lều)
            bool two = !string.IsNullOrEmpty(opt.extraName);
            var how = KitButton(assets, panel, "cach_choi", Loc.T("Cách chơi"), BtnColor.Blue, new Vector2(two ? 410 : 520, 116), BtnSize.Normal);
            At((RectTransform)how.transform, Bottom, new Vector2(two ? -222 : 0, 44), new Vector2(two ? 410 : 520, 116), Bottom);
            Set(so, "howTo", how);
            if (two)
            {
                var ex = KitButton(assets, panel, opt.extraName, string.IsNullOrEmpty(opt.extraLabel) ? "?" : opt.extraLabel, BtnColor.Paper, new Vector2(410, 116), BtnSize.Normal);
                At((RectTransform)ex.transform, Bottom, new Vector2(222, 44), new Vector2(410, 116), Bottom);
                Set(so, "extra", ex);
            }
            else Set(so, "extra", null);
            so.ApplyModifiedPropertiesWithoutUndo();
            pop.SetAsLastSibling();

            scene.SetupTable(null, null, null, null, null, null, null);
            scene.SetupInfo(null, null);
            scene.SetupHud(hud);
            return hud;
        }
    }
}
