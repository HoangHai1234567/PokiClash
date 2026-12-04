// Ba hộp Đảo Đấu Trường bản 2 (người dùng 2026-12-04: "thiết kế lại 3 pop up này cho đẹp hơn, nhìn phải ra chất luôn, hiện nhìn quá đơn
// giản và xấu quá"). Menu "PokiClash/Prefab/Đảo Đấu Trường/Hộp bản 2: Bảng vàng, Quầy, Bục" (chạy lại được, không cần Play; cờ
// Temp/arena_hop_build.flag: dựng rồi chụp xem trước, Editor/ArenaPopupPreview.cs) dựng ba biến thể tờ giấy gốc Dialogs/HopThoai, ẩn tờ giấy, thêm vào UiKit.dialogs:
// - khung chung: tấm tối to_toi của cửa hàng bản 3 (caro chàm, viền mực tay), viền vàng trong (hop_vien_sang), băng tên tím muc_bang chữ vàng
//   viền mực chồm qua mép trên, huy hiệu đầu (icon trên vầng tia xoay, thở) chồm góc trái băng tên, nút đóng đỏ góc phải, viên số liệu đen;
// - Dialogs/DauTruongBangVang (ArenaHallDialog): bục ba khối hop_buc (vàng giữa cao 244, bạc trái 200, đồng phải 180, đáy cùng y −600),
//   huy chương số trên đai, viên quà top, tên + cúp dưới bục, ArenaSquad 3 chỗ trên mặt bục, vương miện, vầng tia + nguyệt quế + lấp lánh
//   sau hạng 1; danh sách cuộn dòng mẫu ArenaHallRow cao 112; dòng của bạn ghim đáy;
// - Dialogs/DauTruongQuay (ArenaExchangeDialog): viên số xu to, viên đồng hồ, lưới 3 cột thẻ ArenaWareCard 300 x 470 (o_nen + o_tia, ô thưởng
//   200 px, viên lượt, nút giá nut_gia [icon xu][giá], dấu HẾT), dòng nhắc cách kiếm xu;
// - Dialogs/DauTruongBuc (ArenaPodiumDialog): thẻ bậc hiện tại (huy hiệu 200 trên tia + nguyệt quế, tên, cúp, thanh, huy hiệu bậc sau),
//   danh sách cuộn: thẻ vàng quà mùa trước, dòng mẫu ArenaTierRow cao 170 (trục, huy hiệu, tấm, ô thưởng ×0,6), dải "thưởng thêm theo hạng".
// Ảnh mới: Assets/03 Art/Arena/hop (ArtGen/Arena/hop/ve_hop.py --assets). Chữ trong prefab là chữ mẫu: hộp gán lại bằng Loc lúc chạy.
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class ArenaPopupMenu
    {
        const string SheetBase = "Assets/04 Prefabs/Dialogs/HopThoai.prefab";
        const string TilePath = "Assets/04 Prefabs/Items/OThuong.prefab";
        const string HallPath = "Assets/04 Prefabs/Dialogs/DauTruongBangVang.prefab";
        const string ShopPath = "Assets/04 Prefabs/Dialogs/DauTruongQuay.prefab";
        const string PodiumPath = "Assets/04 Prefabs/Dialogs/DauTruongBuc.prefab";
        const string HopDir = "Assets/03 Art/Arena/hop/";
        const string KitDir = "Assets/03 Art/Kit/OThuong/";
        const float W = 1000;

        static readonly Vector2 Top = new Vector2(0.5f, 1), Bottom = new Vector2(0.5f, 0), Mid = new Vector2(0.5f, 0.5f), Left = new Vector2(0, 0.5f),
            Right = new Vector2(1, 0.5f), TopLeft = new Vector2(0, 1);
        static readonly Vector4 RowBorder = new Vector4(34, 42, 34, 34), GlowBorder = new Vector4(34, 34, 34, 34), BlockBorder = new Vector4(40, 40, 40, 112),
            TileBorder = new Vector4(34, 104, 34, 34);
        static readonly Color Cream = Theme.Hex("#fff3d6"), Gold = Theme.Hex("#ffd84a"), GoldTrim = new Color(1f, 0.83f, 0.33f, 0.85f),
            Lav = Theme.Hex("#d9d0ff"), LavD = Theme.Hex("#a99fe0"), ChipBg = new Color(0.05f, 0.04f, 0.1f, 0.9f), Inset = new Color(0.04f, 0.03f, 0.09f, 0.5f),
            RowA = Theme.Hex("#3a3468"), Lime = Theme.Hex("#8de02e"), Laurel = Theme.Hex("#ffcf4a"), CardBg = Theme.Hex("#2b2652"), Track = Theme.Hex("#120f24"),
            ClaimBg = Theme.Hex("#8a5a1c"), Stamp = Theme.Hex("#d8224e");

        static UiAssets assets;
        static ArtLibrary art;

        static T Load<T>() where T : Object =>
            AssetDatabase.FindAssets("t:" + typeof(T).Name).Select(g => AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(a => a);

        static RectTransform N(Transform p, string n, params System.Type[] t) => HomeSceneMenu.Node(p, n, t);
        static RectTransform At(RectTransform rt, Vector2 a, Vector2 pos, Vector2 size, Vector2 pivot) => HomeSceneMenu.At(rt, a, pos, size, pivot);
        static RectTransform Fill(RectTransform rt) => HomeSceneMenu.Fill(rt);
        static Image Img(Transform p, string n, Sprite s, Color c, bool ray = false, bool sliced = false) => HomeSceneMenu.Img(p, n, s, c, ray, sliced);
        static TextMeshProUGUI Bold(Transform p, string n, float size, Color c, float min = 0, TextAlignmentOptions a = TextAlignmentOptions.Center) =>
            CasinoTableHudMenu.Bold(p, n, size, c, min, a);
        static TextMeshProUGUI Body(Transform p, string n, float size, Color c, TextAlignmentOptions a = TextAlignmentOptions.Center, bool wrap = false) =>
            CasinoTableHudMenu.Body(p, n, size, c, a, wrap);
        static Sprite V3(string n, float b) => ShopPageMenu.V3Sprite(n, new Vector4(b, b, b, b));
        static Sprite V3(string n, Vector4 b) => ShopPageMenu.V3Sprite(n, b);
        static Sprite Pill => V3("vien", 24);
        static Sprite Ic(string n) => art ? art.Icon(n) : null;
        static Sprite Emb(int k) => art ? art.Get("arena_hang_" + (k + 1)) : null;

        // ảnh của bộ hộp (ArtGen/Arena/hop/ve_hop.py --assets), đặt viền 9 mảnh (trái, dưới, phải, trên)
        static Sprite Hop(string name, Vector4 border)
        {
            string path = HopDir + name + ".png";
            if (!(AssetImporter.GetAtPath(path) is TextureImporter ti))
            {
                Debug.LogError($"[Đảo Đấu Trường] Thiếu {path}: chạy ArtGen/Arena/hop/ve_hop.py --assets");
                return null;
            }
            if (ti.spriteBorder != border || ti.textureType != TextureImporterType.Sprite)
            {
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                ti.spriteBorder = border;
                ti.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        static TextMeshProUGUI TitleText(Transform p, string n, float size, Color c, float min = 0, TextAlignmentOptions a = TextAlignmentOptions.Center)
        {
            var t = HomeSceneMenu.Text(p, n, size, c, a);
            t.font = Theme.Title;
            var m = Theme.Outlined(Theme.Title, 0.26f);
            if (m) t.fontSharedMaterial = m;
            t.enableAutoSizing = true;
            t.fontSizeMax = size;
            t.fontSizeMin = min > 0 ? min : size * 0.55f;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            return t;
        }

        static Image Icon(Transform p, string n, Sprite s, Vector2 a, Vector2 pos, float size, Color? c = null)
        {
            var i = Img(p, n, s, c ?? Color.white);
            i.preserveAspect = true;
            At(i.rectTransform, a, pos, new Vector2(size, size), Mid);
            return i;
        }

        static bool Init()
        {
            assets = Load<UiAssets>();
            if (!assets)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu UiAssets");
                return false;
            }
            Theme.Init(assets);
            if (!BakedArt.Current)
            {
                var guid = AssetDatabase.FindAssets("t:BakedArt").FirstOrDefault();
                if (guid != null) BakedArt.Current = AssetDatabase.LoadAssetAtPath<BakedArt>(AssetDatabase.GUIDToAssetPath(guid));
            }
            art = Load<ArtLibrary>();
            return true;
        }

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Hộp bản 2: Bảng vàng, Quầy, Bục", priority = 83)]
        public static void Build()
        {
            if (!Init()) return;
            var tile = AssetDatabase.LoadAssetAtPath<GameObject>(TilePath)?.GetComponent<RewardTile>();
            if (!tile)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + TilePath);
                return;
            }
            var kit = assets.prefabs;
            var hall = BuildHall();
            var shop = BuildShop(tile);
            var podium = BuildPodium(tile);
            kit.dialogs.RemoveAll(x => !x || (x is ArenaHallDialog && x != hall) || (x is ArenaExchangeDialog && x != shop) || (x is ArenaPodiumDialog && x != podium));
            foreach (Dialog d in new Dialog[] { hall, shop, podium })
                if (d && !kit.dialogs.Contains(d)) kit.dialogs.Add(d);
            EditorUtility.SetDirty(kit);
            AssetDatabase.SaveAssets();
            Debug.Log("[Đảo Đấu Trường] Hộp bản 2: đã dựng " + HallPath + ", " + ShopPath + ", " + PodiumPath);
        }

        // ---------- khung chung ----------

        static (GameObject root, RectTransform page, TextMeshProUGUI title) Frame(string name, float h, Sprite headIcon, float iconSize)
        {
            var root = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(SheetBase));
            root.name = name;
            var view = root.GetComponent<ModalSheet>();
            view.Configure(W, false, false);
            view.SetFlat(true); // khung thẳng, không nghiêng như tờ giấy
            var dc = view.Dim.color;
            view.Dim.color = new Color(dc.r, dc.g, dc.b, 0.82f);
            var sheet = view.Sheet;
            foreach (var f in sheet.GetComponents<ContentSizeFitter>()) Object.DestroyImmediate(f);
            foreach (var l in sheet.GetComponents<LayoutGroup>()) Object.DestroyImmediate(l);
            var paper = sheet.GetComponent<Image>();
            if (paper) paper.enabled = false;
            var close = (RectTransform)view.Close.transform;
            foreach (Transform c in sheet)
                if (c != close) c.gameObject.SetActive(false);
            sheet.anchorMin = sheet.anchorMax = Mid;
            sheet.pivot = Mid;
            sheet.anchoredPosition = new Vector2(0, -34);
            sheet.sizeDelta = new Vector2(W, h);

            // tấm tối caro + viền vàng trong (chạm vào tấm không đóng hộp)
            var frame = Img(sheet, "khung", V3("to_toi", 44), Color.white, true, true);
            Fill(frame.rectTransform);
            var trim = Img(frame.transform, "vien_vang", Hop("hop_vien_sang", GlowBorder), GoldTrim, false, true);
            Fill(trim.rectTransform).offsetMin = new Vector2(13, 13);
            trim.rectTransform.offsetMax = new Vector2(-13, -13);

            var page = Fill(N(sheet, "noi_dung"));
            // băng tên tím chồm qua mép trên
            var band = Img(page, "bang_ten", V3("muc_bang", 30), Color.white, false, true);
            At(band.rectTransform, Top, new Vector2(0, 58), new Vector2(660, 118), Top);
            var title = TitleText(band.transform, "ten", 58, Gold, 30);
            Fill(title.rectTransform).offsetMin = new Vector2(70, 14);
            title.rectTransform.offsetMax = new Vector2(-40, -10);
            // huy hiệu đầu: icon trên vầng tia xoay, chồm góc trái băng tên
            var head = N(page, "huy_hieu_dau");
            At(head, Top, new Vector2(-348, 4), new Vector2(180, 180), Mid);
            head.localEulerAngles = new Vector3(0, 0, 8);
            var rays = Img(head, "tia", V3("tia_xoay", 0), new Color(1f, 0.88f, 0.45f, 0.6f));
            At(rays.rectTransform, Mid, Vector2.zero, new Vector2(300, 300), Mid);
            rays.gameObject.AddComponent<Spin>().speed = 14;
            var ic = Icon(head, "icon", headIcon, Mid, Vector2.zero, iconSize);
            var br = ic.gameObject.AddComponent<Breathe>();
            br.amount = 0.05f;
            br.period = 2.1f;
            br.lift = 3;
            close.SetParent(sheet, false);
            close.SetAsLastSibling();
            At(close, new Vector2(1, 1), new Vector2(-10, -6), close.sizeDelta, Mid);
            return (root, page, title);
        }

        // viên số liệu đen: icon chồm trái + chữ sáng
        static TextMeshProUGUI Chip(Transform p, string n, Sprite icon, Vector2 pos, float w, out RectTransform iconRt, float h = 60, float font = 30)
        {
            var bg = Img(p, n, Pill, ChipBg, false, true);
            At(bg.rectTransform, Top, pos, new Vector2(w, h), Mid);
            var ic = Img(bg.transform, "icon", icon, Color.white);
            ic.preserveAspect = true;
            At(ic.rectTransform, Left, new Vector2(-4, 0), new Vector2(h * 1.15f, h * 1.15f), Left);
            var t = Bold(bg.transform, "chu", font, Cream, font * 0.6f, TextAlignmentOptions.MidlineLeft);
            At(t.rectTransform, Left, new Vector2(h * 1.15f + 6, 0), new Vector2(w - h * 1.15f - 22, h - 8), Left);
            iconRt = ic.rectTransform;
            return t;
        }

        // nhãn lá nghiêng (BẠN)
        static GameObject Tag(Transform p, string n, Vector2 a, Vector2 pos, float rot)
        {
            var bg = Img(p, n, Pill, Lime, false, true);
            At(bg.rectTransform, a, pos, new Vector2(104, 38), Mid);
            bg.rectTransform.localEulerAngles = new Vector3(0, 0, rot);
            var t = Bold(bg.transform, "chu", 26, Color.white, 16);
            Fill(t.rectTransform).offsetMin = new Vector2(8, 2);
            t.rectTransform.offsetMax = new Vector2(-8, -2);
            t.text = "BẠN";
            return bg.gameObject;
        }

        // danh sách cuộn trên nền lõm tối
        static (ScrollRect sr, RectTransform list) Scroll(Transform page, float top, float bottom, float spacing, RectOffset pad)
        {
            var inset = Img(page, "nen_danh_sach", Pill, Inset, false, true);
            inset.rectTransform.anchorMin = new Vector2(0, 0);
            inset.rectTransform.anchorMax = new Vector2(1, 1);
            inset.rectTransform.offsetMin = new Vector2(22, bottom - 8);
            inset.rectTransform.offsetMax = new Vector2(-22, -top + 8);
            var rt = N(page, "cuon", typeof(ScrollRect));
            rt.anchorMin = new Vector2(0, 0);
            rt.anchorMax = new Vector2(1, 1);
            rt.offsetMin = new Vector2(30, bottom);
            rt.offsetMax = new Vector2(-30, -top);
            var viewport = Fill(N(rt, "khung", typeof(RectMask2D), typeof(Image)));
            var vp = viewport.GetComponent<Image>();
            vp.color = new Color(1, 1, 1, 0);
            vp.raycastTarget = true;
            var list = N(viewport, "danh_sach", typeof(VerticalLayoutGroup), typeof(ContentSizeFitter));
            list.anchorMin = new Vector2(0, 1);
            list.anchorMax = new Vector2(1, 1);
            list.pivot = new Vector2(0.5f, 1);
            list.anchoredPosition = Vector2.zero;
            list.sizeDelta = Vector2.zero;
            var vl = list.GetComponent<VerticalLayoutGroup>();
            vl.spacing = spacing;
            vl.padding = pad;
            vl.childControlWidth = vl.childControlHeight = true;
            vl.childForceExpandWidth = true;
            vl.childForceExpandHeight = false;
            vl.childAlignment = TextAnchor.UpperCenter;
            list.GetComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            var sr = rt.GetComponent<ScrollRect>();
            sr.viewport = viewport;
            sr.content = list;
            sr.horizontal = false;
            sr.vertical = true;
            sr.movementType = ScrollRect.MovementType.Elastic;
            sr.scrollSensitivity = 30;
            return (sr, list);
        }

        static RectTransform RowRoot(Transform parent, string name, float h)
        {
            var root = N(parent, name, typeof(CanvasGroup), typeof(LayoutElement));
            root.sizeDelta = new Vector2(900, h);
            var le = root.GetComponent<LayoutElement>();
            le.preferredHeight = le.minHeight = h;
            var cg = root.GetComponent<CanvasGroup>();
            cg.blocksRaycasts = true;
            return root;
        }

        static T Save<T>(GameObject root, string path) where T : Component
        {
            try
            {
                return PrefabUtility.SaveAsPrefabAsset(root, path).GetComponent<T>();
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        // ---------- Bảng vàng ----------

        const float BlockBottom = -600, BlockW = 280;

        static ArenaHallDialog BuildHall()
        {
            const float H = 1600;
            var (root, page, title) = Frame("DauTruongBangVang", H, Ic("trophy"), 150);
            var rank = Chip(page, "vien_hang", Ic("trophy"), new Vector2(-256, -110), 370, out _);
            rank.text = "Hạng 19/50";
            var clock = Chip(page, "vien_dong_ho", Ic("clock"), new Vector2(256, -110), 370, out _);
            clock.text = "2 ngày 12 giờ";

            // bục: hạng 1 giữa, 2 trái, 3 phải; nằm dưới băng tên và các viên (vầng tia không đè lên chữ)
            var zone = N(page, "buc");
            At(zone, Top, Vector2.zero, Vector2.zero, Top);
            zone.SetAsFirstSibling();
            var rays = Img(zone, "tia", V3("tia_xoay", 0), new Color(1f, 0.86f, 0.4f, 0.5f));
            At(rays.rectTransform, Top, new Vector2(0, -292), new Vector2(560, 560), Mid);
            rays.gameObject.AddComponent<Spin>().speed = 9;
            var laurel = Img(zone, "nguyet_que", Hop("hop_nguyet_que", Vector4.zero), Laurel);
            laurel.preserveAspect = true;
            At(laurel.rectTransform, Top, new Vector2(0, -290), new Vector2(380, 285), Mid);
            Sparkles(zone, new Vector2(0, -280), new Vector2(760, 300), 7);

            float[] xs = { 0, -292, 292 }, hs = { 244, 200, 180 }, heroH = { 205, 185, 175 };
            var spots = new ArenaHallDialog.Spot[3];
            var stand = new Vector3[3];
            for (int i = 0; i < 3; i++)
            {
                float top = BlockBottom + hs[i];
                var col = ArenaUi.PlaceColor[i];
                var block = Img(zone, "khoi_" + (i + 1), Hop("hop_buc", BlockBorder), col, false, true);
                At(block.rectTransform, Top, new Vector2(xs[i], BlockBottom), new Vector2(BlockW, hs[i]), Bottom);
                var medal = Img(block.transform, "huy_chuong", Hop("hop_huy_chuong", Vector4.zero), Color.Lerp(col, Color.white, 0.2f));
                At(medal.rectTransform, Top, new Vector2(0, -86), new Vector2(84, 84), Mid);
                var num = TitleText(medal.transform, "so", 50, Cream, 30);
                Fill(num.rectTransform).offsetMin = new Vector2(6, 8);
                num.rectTransform.offsetMax = new Vector2(-6, -2);
                num.text = (i + 1).ToString();
                // viên quà top dưới huy chương
                var gift = Img(block.transform, "qua_top", Pill, ChipBg, false, true);
                At(gift.rectTransform, Top, new Vector2(0, -150), new Vector2(150, 36), Mid);
                Icon(gift.transform, "icon", Ic("arena_coin"), Left, new Vector2(18, 0), 40);
                var giftT = Bold(gift.transform, "chu", 24, Gold, 16, TextAlignmentOptions.MidlineLeft);
                At(giftT.rectTransform, Left, new Vector2(42, 0), new Vector2(100, 32), Left);
                giftT.text = "+150";
                var me = Tag(block.transform, "nhan_ban", TopLeft, new Vector2(30, -8), 8);
                me.SetActive(false);
                // tên + cúp dưới bục
                var name = Bold(zone, "ten_" + (i + 1), 30, Cream, 18);
                At(name.rectTransform, Top, new Vector2(xs[i], BlockBottom - 30), new Vector2(BlockW - 10, 40), Mid);
                name.text = "Player" + (i + 1);
                var ptsRow = N(zone, "cup_" + (i + 1), typeof(HorizontalLayoutGroup));
                At(ptsRow, Top, new Vector2(xs[i], BlockBottom - 70), new Vector2(BlockW, 40), Mid);
                var hl = ptsRow.GetComponent<HorizontalLayoutGroup>();
                hl.childAlignment = TextAnchor.MiddleCenter;
                hl.spacing = 6;
                hl.childControlWidth = hl.childControlHeight = true;
                hl.childForceExpandWidth = hl.childForceExpandHeight = false;
                var cup = Img(ptsRow, "icon", Ic("trophy"), Color.white);
                cup.preserveAspect = true;
                var cle = cup.gameObject.AddComponent<LayoutElement>();
                cle.preferredWidth = cle.preferredHeight = 36;
                var pts = Bold(ptsRow, "so", 30, Gold);
                pts.enableAutoSizing = false;
                pts.text = "1.2k";
                spots[i] = new ArenaHallDialog.Spot { block = block.rectTransform, name = name, pts = pts, gift = giftT, giftRoot = gift.gameObject, me = me };
                stand[i] = new Vector3(xs[i], top - 34, heroH[i]);
            }
            var squad = Squad(zone);
            var crown = Icon(zone, "vuong_mien", Ic("crown"), Top, new Vector2(0, BlockBottom + hs[0] - 34 + heroH[0] + 4), 86).rectTransform;
            crown.localEulerAngles = new Vector3(0, 0, -8);
            crown.pivot = new Vector2(0.5f, 0);

            // danh sách hạng 4..n, dòng của bạn ghim đáy
            const float ListTop = 708, MineH = 116, ListBottom = MineH + 54;
            var (sr, list) = Scroll(page, ListTop, ListBottom, 8, new RectOffset(4, 4, 6, 6));
            var row = HallRow(list, "dong_mau", 112);
            row.gameObject.SetActive(false);
            var line = Img(page, "vach_ghim", Pill, GoldTrim, false, true);
            At(line.rectTransform, Bottom, new Vector2(0, MineH + 40), new Vector2(880, 6), Mid);
            var mine = HallRow(page, "dong_cua_ban", MineH);
            Object.DestroyImmediate(mine.GetComponent<LayoutElement>());
            At(mine.Rt, Bottom, new Vector2(0, 30), new Vector2(W - 64, MineH), Bottom);

            var dlg = root.AddComponent<ArenaHallDialog>();
            dlg.Setup(title, rank, clock, squad, spots, stand, crown, sr, list, row, mine);
            return Save<ArenaHallDialog>(root, HallPath);
        }

        // lấp lánh (Twinkle): sao bốn cánh dựng sẵn làm con
        static void Sparkles(Transform p, Vector2 pos, Vector2 size, int n)
        {
            var area = N(p, "lap_lanh");
            At(area, Top, pos, size, Mid);
            var stars = new Image[n];
            for (int i = 0; i < n; i++)
            {
                stars[i] = Img(area, "sao_" + i, V3("lap_lanh", 0), Color.white);
                stars[i].preserveAspect = true;
                At(stars[i].rectTransform, Mid, Vector2.zero, new Vector2(40, 40), Mid);
            }
            var tw = area.gameObject.AddComponent<Twinkle>();
            tw.stars = stars;
            tw.size = new Vector2(22, 46);
            tw.period = 1.4f;
            tw.color = Theme.Hex("#fff4c8");
        }

        // ba chỗ đứng rig (ArenaSquad) trên mặt bục, theo toạ độ đỉnh khung
        static ArenaSquad Squad(Transform zone)
        {
            var kit = assets.prefabs;
            var rt = N(zone, "tuong", typeof(CanvasGroup));
            At(rt, Top, Vector2.zero, Vector2.zero, Top);
            var cg = rt.GetComponent<CanvasGroup>();
            cg.blocksRaycasts = cg.interactable = false;
            var spots = new ArenaSquad.Spot[3];
            for (int i = 0; i < 3; i++)
            {
                var root = N(rt, "cho_" + i);
                At(root, Top, new Vector2(0, -400), Vector2.zero, Mid);
                var por = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, root)).GetComponent<HeroPortrait>();
                por.name = "chan_dung";
                por.Rect.anchorMin = por.Rect.anchorMax = por.Rect.pivot = Bottom;
                foreach (var g in por.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
                var body = N(root, "than");
                At(body, Mid, Vector2.zero, Vector2.zero, Mid);
                spots[i] = new ArenaSquad.Spot { root = root, body = body, portrait = por };
                root.gameObject.SetActive(false);
            }
            var sq = rt.gameObject.AddComponent<ArenaSquad>();
            sq.Setup(spots, cg);
            return sq;
        }

        static ArenaHallRow HallRow(Transform parent, string name, float h)
        {
            var kit = assets.prefabs;
            var root = RowRoot(parent, name, h);
            var inner = Fill(N(root, "noi_dung"));
            var plate = Img(inner, "tam", Hop("hop_dong", RowBorder), RowA, false, true);
            Fill(plate.rectTransform);
            var glow = Img(inner, "vien_sang", Hop("hop_vien_sang", GlowBorder), Gold, false, true);
            Fill(glow.rectTransform).offsetMin = new Vector2(-5, -5);
            glow.rectTransform.offsetMax = new Vector2(5, 5);
            glow.gameObject.SetActive(false);
            float cy = 5; // chữ, hình lệch lên khỏi môi tối dưới
            var medal = Img(inner, "huy_chuong", Hop("hop_huy_chuong", Vector4.zero), ArenaUi.PlaceColor[0]);
            At(medal.rectTransform, Left, new Vector2(62, cy), new Vector2(78, 78), Mid);
            medal.gameObject.SetActive(false);
            var rank = TitleText(inner, "hang", 40, Cream, 24);
            At(rank.rectTransform, Left, new Vector2(62, cy + 2), new Vector2(84, 56), Mid);
            rank.text = "4";
            // mặt tướng trong khung màu bậc
            var box = Img(inner, "o_mat", Pill, Theme.Hex("#1b1836"), false, true);
            At(box.rectTransform, Left, new Vector2(160, cy), new Vector2(84, 84), Mid);
            var mask = Fill(N(box.transform, "khung", typeof(RectMask2D)));
            mask.offsetMin = new Vector2(5, 5);
            mask.offsetMax = new Vector2(-5, -5);
            var face = Img(mask, "mat", null, Color.white);
            At(face.rectTransform, Mid, Vector2.zero, new Vector2(74, 74), Mid);
            var por = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, mask)).GetComponent<HeroPortrait>();
            por.name = "chan_dung";
            por.Rect.anchorMin = por.Rect.anchorMax = por.Rect.pivot = Mid;
            foreach (var g in por.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
            var frame = Img(box.transform, "vien", AssetDatabase.LoadAssetAtPath<Sprite>(KitDir + "ot_khung.png"), Color.white);
            frame.preserveAspect = true;
            Fill(frame.rectTransform).offsetMin = new Vector2(-7, -7);
            frame.rectTransform.offsetMax = new Vector2(7, 7);
            var nameT = Bold(inner, "ten", 32, Cream, 18, TextAlignmentOptions.MidlineLeft);
            At(nameT.rectTransform, Left, new Vector2(220, cy + 20), new Vector2(390, 44), Left);
            nameT.text = "Player";
            var emblem = Icon(inner, "huy_hieu", Emb(0), Left, new Vector2(238, cy - 22), 40);
            var tier = Bold(inner, "bac", 24, LavD, 15, TextAlignmentOptions.MidlineLeft);
            At(tier.rectTransform, Left, new Vector2(264, cy - 22), new Vector2(300, 34), Left);
            tier.text = "Đồng";
            Icon(inner, "icon_cup", Ic("trophy"), Right, new Vector2(-200, cy), 48);
            var pts = Bold(inner, "cup", 38, Gold, 22, TextAlignmentOptions.MidlineRight);
            At(pts.rectTransform, Right, new Vector2(-28, cy), new Vector2(150, 52), Right);
            pts.text = "97";
            var me = Tag(inner, "nhan_ban", new Vector2(1, 1), new Vector2(-40, -2), 5);
            me.SetActive(false);
            var view = root.gameObject.AddComponent<ArenaHallRow>();
            view.Setup(inner, root.GetComponent<CanvasGroup>(), plate, glow, medal, emblem, face, frame, por, mask, rank, nameT, tier, pts, me);
            return view;
        }

        // ---------- Quầy đổi xu ----------

        static ArenaExchangeDialog BuildShop(RewardTile tile)
        {
            const float H = 1300, CellW = 300, CellH = 470;
            var (root, page, title) = Frame("DauTruongQuay", H, Ic("arena_coin"), 140);
            var coins = Chip(page, "vien_xu", Ic("arena_coin"), new Vector2(-150, -116), 540, out var coinIc, 92, 58);
            coins.color = Gold;
            coins.text = "1.240";
            var clock = Chip(page, "vien_dong_ho", Ic("clock"), new Vector2(300, -116), 330, out _);
            clock.text = "2 ngày 12 giờ";
            var grid = N(page, "luoi", typeof(GridLayoutGroup));
            At(grid, Top, new Vector2(0, -192), new Vector2(3 * CellW + 2 * 20, 2 * CellH + 20), Top);
            var gl = grid.GetComponent<GridLayoutGroup>();
            gl.cellSize = new Vector2(CellW, CellH);
            gl.spacing = new Vector2(20, 20);
            gl.constraint = GridLayoutGroup.Constraint.FixedColumnCount;
            gl.constraintCount = 3;
            gl.childAlignment = TextAnchor.UpperCenter;
            var card = WareCard(grid, CellW, CellH);
            card.gameObject.SetActive(false);
            var note = Body(page, "nhac", 26, LavD);
            At(note.rectTransform, Bottom, new Vector2(0, 40), new Vector2(880, 40), Bottom);
            note.text = "Kiếm xu: thắng trận, mốc thắng trong ngày, quà mùa";
            var dlg = root.AddComponent<ArenaExchangeDialog>();
            dlg.Setup(title, coins, clock, note, coinIc, grid, card, tile);
            return Save<ArenaExchangeDialog>(root, ShopPath);
        }

        static ArenaWareCard WareCard(Transform parent, float w, float h)
        {
            var root = N(parent, "the_mau", typeof(CanvasGroup));
            root.sizeDelta = new Vector2(w, h);
            var inner = Fill(N(root, "noi_dung"));
            var bg = Img(inner, "nen", V3("o_nen", TileBorder), ShopHue.Grape.fill, false, true);
            Fill(bg.rectTransform);
            var rays = Img(inner, "sao_no", V3("o_tia", TileBorder), ShopHue.Grape.rays, false, true);
            Fill(rays.rectTransform);
            var title = TitleText(inner, "ten", 32, Cream, 18);
            At(title.rectTransform, Top, new Vector2(0, -16), new Vector2(w - 28, 46), Top);
            title.text = "Đá tiến hóa";
            var box = N(inner, "o_mon");
            At(box, Top, new Vector2(0, -98), new Vector2(200, 200), Top);
            // viên lượt vẽ SAU ô món (đè lên mép khung ô thưởng, không bị khung che)
            var lim = Img(inner, "vien_luot", Pill, ChipBg, false, true);
            At(lim.rectTransform, Top, new Vector2(-(w / 2 - 60), -90), new Vector2(92, 38), Mid);
            var limT = Bold(lim.transform, "chu", 24, Cream, 15);
            Fill(limT.rectTransform).offsetMin = new Vector2(8, 2);
            limT.rectTransform.offsetMax = new Vector2(-8, -2);
            limT.text = "2/2";
            var buy = PriceButton(inner, "nut_gia", new Vector2(w - 40, 90), Ic("arena_coin"), 40);
            At((RectTransform)buy.transform, Bottom, new Vector2(0, 10), new Vector2(w - 40, 90), Bottom);
            buy.SetText("60");
            var restock = Body(inner, "hang_moi", 24, Lav, TextAlignmentOptions.Center, true);
            At(restock.rectTransform, Bottom, new Vector2(0, 14), new Vector2(w - 30, 76), Bottom);
            restock.text = "Hàng mới sau 2 ngày 12 giờ";
            restock.gameObject.SetActive(false);
            var sold = Img(inner, "het", Pill, Stamp, false, true);
            At(sold.rectTransform, Top, new Vector2(0, -200), new Vector2(240, 72), Mid);
            sold.rectTransform.localEulerAngles = new Vector3(0, 0, -14);
            var soldT = TitleText(sold.transform, "chu", 40, Cream, 22);
            Fill(soldT.rectTransform).offsetMin = new Vector2(14, 6);
            soldT.rectTransform.offsetMax = new Vector2(-14, -4);
            soldT.text = "HẾT";
            sold.gameObject.SetActive(false);
            var view = root.gameObject.AddComponent<ArenaWareCard>();
            view.Setup(inner, root.GetComponent<CanvasGroup>(), bg, rays, title, limT, restock, box, buy, sold.gameObject);
            return view;
        }

        // nút tấm v3 (nut_gia) xanh lá; nhãn của SketchButton là SỐ, nằm trong hàng [icon][số] căn giữa (như Chợ đen)
        static SketchButton PriceButton(Transform p, string name, Vector2 size, Sprite icon, float font)
        {
            var b = ShopPageMenu.PriceButton(p, name, size.x, size.y, font);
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
            var ic = Img(row, "icon", icon, Color.white);
            ic.preserveAspect = true;
            var le = ic.gameObject.AddComponent<LayoutElement>();
            le.preferredWidth = le.preferredHeight = font * 1.35f;
            label.transform.SetParent(row, false);
            label.enableAutoSizing = false;
            label.fontSize = font;
            label.raycastTarget = false;
            return b;
        }

        // ---------- Bục vinh quang ----------

        static ArenaPodiumDialog BuildPodium(RewardTile tile)
        {
            const float H = 1600;
            var (root, page, title) = Frame("DauTruongBuc", H, Ic("crown"), 140);
            var rank = Chip(page, "vien_hang", Ic("trophy"), new Vector2(-232, -110), 400, out _);
            rank.text = "Hạng 19";
            var clock = Chip(page, "vien_dong_ho", Ic("clock"), new Vector2(232, -110), 400, out _);
            clock.text = "2 ngày 12 giờ";

            // thẻ bậc hiện tại
            var card = Img(page, "the_bac", Hop("hop_dong", RowBorder), CardBg, false, true);
            At(card.rectTransform, Top, new Vector2(0, -156), new Vector2(940, 292), Top);
            float ex = 168, ey = 8;
            var rays = Img(card.transform, "tia", V3("tia_xoay", 0), new Color(1f, 0.86f, 0.4f, 0.5f));
            At(rays.rectTransform, Left, new Vector2(ex, ey), new Vector2(380, 380), Mid);
            rays.gameObject.AddComponent<Spin>().speed = 10;
            var laurel = Img(card.transform, "nguyet_que", Hop("hop_nguyet_que", Vector4.zero), Laurel);
            laurel.preserveAspect = true;
            At(laurel.rectTransform, Left, new Vector2(ex, ey - 6), new Vector2(320, 240), Mid);
            var emblem = Icon(card.transform, "huy_hieu", Emb(0), Left, new Vector2(ex, ey + 6), 196);
            var tierName = TitleText(card.transform, "ten_bac", 58, ArenaUi.TierColor(0), 30, TextAlignmentOptions.MidlineLeft);
            At(tierName.rectTransform, Left, new Vector2(330, 78), new Vector2(570, 66), Left);
            tierName.text = "Đồng";
            Icon(card.transform, "icon_cup", Ic("trophy"), Left, new Vector2(356, 10), 54);
            var pts = Bold(card.transform, "cup", 50, Cream, 28, TextAlignmentOptions.MidlineLeft);
            At(pts.rectTransform, Left, new Vector2(392, 10), new Vector2(360, 62), Left);
            pts.text = "97";
            var track = Img(card.transform, "thanh", Pill, Track, false, true);
            At(track.rectTransform, Left, new Vector2(330, -72), new Vector2(440, 46), Left);
            var fill = Img(track.transform, "day", Pill, ArenaUi.TierColor(0), false, true);
            At(fill.rectTransform, Left, Vector2.zero, new Vector2(200, 46), Left);
            var barT = Bold(track.transform, "chu", 26, Cream, 16);
            Fill(barT.rectTransform).offsetMin = new Vector2(12, 2);
            barT.rectTransform.offsetMax = new Vector2(-12, -2);
            barT.text = "97 / 200";
            var next = Icon(card.transform, "bac_sau", Emb(1), Left, new Vector2(852, -40), 96);
            var nextName = Bold(card.transform, "ten_bac_sau", 22, LavD, 14);
            At(nextName.rectTransform, Left, new Vector2(852, -106), new Vector2(150, 30), Mid);
            nextName.text = "Bạc";
            var status = new ArenaPodiumDialog.Status
            {
                emblem = emblem, next = next, barFill = fill, barTrack = track.rectTransform, tier = tierName, pts = pts, bar = barT, nextName = nextName,
            };

            // danh sách: quà mùa trước, thang bậc, quà top
            var (sr, list) = Scroll(page, 470, 34, 0, new RectOffset(0, 0, 8, 14));
            var claim = ClaimCard(list);
            var row = TierRow(list, "dong_mau", 170);
            row.gameObject.SetActive(false);
            var head = RowRoot(list, "dai_thuong_hang", 100);
            var hb = Img(head, "bang", V3("muc_bang", 30), Color.white, false, true);
            At(hb.rectTransform, Mid, new Vector2(0, -6), new Vector2(660, 76), Mid);
            var hbT = Bold(hb.transform, "chu", 30, Cream, 18);
            Fill(hbT.rectTransform).offsetMin = new Vector2(30, 8);
            hbT.rectTransform.offsetMax = new Vector2(-30, -6);
            hbT.text = "Thưởng thêm theo hạng cuối mùa";

            var dlg = root.AddComponent<ArenaPodiumDialog>();
            dlg.Setup(title, rank, clock, status, claim, sr, list, head, row, tile);
            return Save<ArenaPodiumDialog>(root, PodiumPath);
        }

        static ArenaPodiumDialog.Claim ClaimCard(Transform list)
        {
            var root = RowRoot(list, "qua_mua_truoc", 262);
            var inner = Fill(N(root, "noi_dung"));
            var plate = Img(inner, "tam", Hop("hop_dong", RowBorder), ClaimBg, false, true);
            Fill(plate.rectTransform).offsetMin = new Vector2(0, 14);
            plate.rectTransform.offsetMax = new Vector2(0, -6);
            var glow = Img(inner, "vien_sang", Hop("hop_vien_sang", GlowBorder), Gold, false, true);
            Fill(glow.rectTransform).offsetMin = new Vector2(-5, 9);
            glow.rectTransform.offsetMax = new Vector2(5, -1);
            var rays = Img(inner, "tia", V3("tia_xoay", 0), new Color(1f, 0.9f, 0.5f, 0.6f));
            At(rays.rectTransform, Left, new Vector2(110, 6), new Vector2(280, 280), Mid);
            rays.gameObject.AddComponent<Spin>().speed = 16;
            var emblem = Icon(inner, "huy_hieu", Emb(2), Left, new Vector2(110, 10), 150);
            var title = TitleText(inner, "ten", 44, Gold, 26, TextAlignmentOptions.MidlineLeft);
            At(title.rectTransform, Left, new Vector2(204, 70), new Vector2(420, 54), Left);
            title.text = "Quà mùa trước";
            var sub = Bold(inner, "phu", 28, Cream, 18, TextAlignmentOptions.MidlineLeft);
            At(sub.rectTransform, Left, new Vector2(204, 24), new Vector2(420, 40), Left);
            sub.text = "Vàng · hạng 5";
            var tiles = TileRow(inner, Left, new Vector2(204, -52), new Vector2(0, 0.5f), 0.5f);
            var btn = CasinoTableHudMenu.KitButton(assets, inner, "nhan", "Nhận", BtnColor.Green, new Vector2(230, 110), BtnSize.Normal);
            ShopHue.Paint(btn, BtnColor.Green);
            At((RectTransform)btn.transform, Right, new Vector2(-26, 4), new Vector2(230, 110), Right);
            root.gameObject.SetActive(false);
            return new ArenaPodiumDialog.Claim { root = root, tiles = tiles, emblem = emblem, title = title, sub = sub, button = btn };
        }

        // hàng ô thưởng thu nhỏ (khung ô = RewardTile.Frame, dòng tên dưới khung ẩn): neo a, gốc pivot
        static RectTransform TileRow(Transform p, Vector2 a, Vector2 pos, Vector2 pivot, float scale)
        {
            var row = N(p, "o_thuong", typeof(HorizontalLayoutGroup));
            At(row, a, pos, new Vector2(4 * RewardTile.W + 3 * 14, RewardTile.H), pivot);
            row.localScale = new Vector3(scale, scale, 1);
            var h = row.GetComponent<HorizontalLayoutGroup>();
            h.childAlignment = pivot.x > 0.5f ? TextAnchor.MiddleRight : TextAnchor.MiddleLeft;
            h.spacing = 14;
            h.childControlWidth = h.childControlHeight = false;
            h.childForceExpandWidth = h.childForceExpandHeight = false;
            return row;
        }

        static ArenaTierRow TierRow(Transform parent, string name, float h)
        {
            var root = RowRoot(parent, name, h);
            var inner = Fill(N(root, "noi_dung"));
            const float Ax = 78;
            var up = Img(inner, "truc_tren", Pill, Theme.Hex("#ffd24a"), false, true);
            At(up.rectTransform, Left, new Vector2(Ax, 0), new Vector2(16, h / 2 + 2), new Vector2(0.5f, 0));
            var down = Img(inner, "truc_duoi", Pill, Theme.Hex("#ffd24a"), false, true);
            At(down.rectTransform, Left, new Vector2(Ax, 0), new Vector2(16, h / 2 + 2), new Vector2(0.5f, 1));
            var plate = Img(inner, "tam", Hop("hop_dong", RowBorder), Theme.Hex("#342f5e"), false, true);
            var prt = plate.rectTransform;
            prt.anchorMin = new Vector2(0, 0.5f);
            prt.anchorMax = new Vector2(1, 0.5f);
            prt.pivot = new Vector2(0, 0.5f);
            prt.sizeDelta = new Vector2(-162, 150);
            prt.anchoredPosition = new Vector2(156, 0);
            var glow = Img(plate.transform, "vien_sang", Hop("hop_vien_sang", GlowBorder), Gold, false, true);
            Fill(glow.rectTransform).offsetMin = new Vector2(-5, -5);
            glow.rectTransform.offsetMax = new Vector2(5, 5);
            glow.gameObject.SetActive(false);
            var emblem = Icon(inner, "huy_hieu", Emb(0), Left, new Vector2(Ax, 0), 130);
            var check = Img(inner, "da_qua", Pill, Lime, false, true);
            At(check.rectTransform, Left, new Vector2(Ax + 44, -44), new Vector2(44, 44), Mid);
            Icon(check.transform, "icon", Ic("check"), Mid, Vector2.zero, 32);
            check.gameObject.SetActive(false);
            float cy = 4;
            var title = TitleText(plate.transform, "ten", 40, ArenaUi.TierColor(0), 24, TextAlignmentOptions.MidlineLeft);
            At(title.rectTransform, Left, new Vector2(26, cy + 28), new Vector2(330, 52), Left);
            title.text = "Đồng";
            var cup = Icon(plate.transform, "icon_cup", Ic("trophy"), Left, new Vector2(44, cy - 26), 36);
            var sub = Bold(plate.transform, "phu", 26, LavD, 16, TextAlignmentOptions.MidlineLeft);
            At(sub.rectTransform, Left, new Vector2(68, cy - 26), new Vector2(270, 38), Left);
            sub.text = "200+";
            // ô thưởng ×0,6 sát mép phải tấm; khung ô cao hơn tâm ô (RewardTile.H − Frame) / 2 nên hạ hàng xuống cho khung vào giữa tấm
            var tiles = TileRow(plate.transform, Right, new Vector2(-18, cy - (RewardTile.H - RewardTile.Frame) / 2f * 0.6f), Right, 0.6f);
            var me = Tag(inner, "nhan_ban", Left, new Vector2(Ax, -64), -4); // dải dưới huy hiệu: "bạn đang ở đây"
            me.SetActive(false);
            var view = root.gameObject.AddComponent<ArenaTierRow>();
            view.Setup(inner, root.GetComponent<CanvasGroup>(), plate, glow, emblem, check, up, down, cup, title, sub, me, tiles);
            return view;
        }
    }
}
