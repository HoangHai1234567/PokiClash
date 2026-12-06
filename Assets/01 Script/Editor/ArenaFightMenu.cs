// Đảo Đấu Trường (GD_Claude/40_DaoDauTruong_PvP.md mục 5): menu dựng phần còn lại ngoài màn đảo (ArenaSceneMenu). Chạy lại được.
// - "Sân đấu: dựng scene": Screens/ArenaFight (lần đầu chép từ Screens/CasinoUnderground, thay bằng ArenaFightScene), scene ArenaFight +
//   Build Settings. Sân khấu dưới Canvas/Nen (rộng 1080, neo mép trên, cao bằng ảnh nền 1146 x 2048 thu về bề ngang 1080): nền đấu trường
//   (03 Art/Arena/arena_san.jpg, khung đo ở arena_san.json), bảng điểm (huy hiệu bậc, tên bậc, cúp, thanh tới bậc sau), hai đội (ArenaSquad:
//   đội mình, đối thủ; 3 chỗ đứng mỗi đội), vùng chạm sàn, bảng tìm trận phủ cổng (vòng quay, huy hiệu, chữ, đồng hồ), hai bảng tên + dấu VS
//   (03 Art/BattleIntro/.../vs_no.png) + dòng cúp được / mất. Lớp động (ArtGen/Arena/tach_lop.py → 03 Art/Arena/lop/arena_lop.json): nền đã vá
//   arena_san_dong.jpg; khán giả (bản 2: ảnh gen riêng xếp lên hàng ghế trống) = các đoạn RawImage cắt từ atlas lop/arena_kg_atlas.png sau
//   lớp cờ (arena_truoc) + hàng đầu trước hai đội, gắn ArenaCrowd (giãn từ mép dưới); cổng sắt = khung Mask theo lòng vòm + song; người
//   dẫn trận (ArenaAnnouncer: 4 tư thế lop/arena_mc_0..3 ở mép ban công trái, bong bóng lời giữa đáy bảng điểm và đỉnh cổng). Khung an toàn: vé + nút quảng cáo, đồng hồ mùa, thanh mốc thắng ngày (icon
//   quà); dải đáy (đội mình, Đổi đội, Tìm trận).
// - "Sân tập: dựng scene" (bản 2 2026-12-04: ván chọn hệ có khiên, thanh độ mạnh có núm, sprite 03 Art/Arena/tap từ ArtGen/Arena/tap/ve_tap.py):
//   Screens/ArenaTraining (ArenaTrainingScene), scene ArenaTraining: nền bãi tập (03 Art/Arena/arena_tap.jpg, khung ở
//   arena_tap.json), bảng gỗ (icon hệ, tên đội tập, độ mạnh · lực chiến), hai đội, vùng vuốt, năm chip hệ, ba chip Yếu / Ngang / Mạnh, dòng
//   chế độ tập; dải đáy (đội mình, Đổi đội, Đấu tập).
// - "Hộp danh sách": Dialogs/DauTruong (ArenaListDialog): bản sao tờ giấy gốc Dialogs/HopThoai, rộng 1000 cao 1500, băng tiêu đề màu, dòng
//   phụ, danh sách cuộn với dòng mẫu ẩn (ArenaRowView), nút cuối; đăng ký vào UiKit.dialogs.
//   Từ 2026-12-04 ba hộp của đảo mở bản 2 (Editor/ArenaPopupMenu.cs: DauTruongBangVang / DauTruongQuay / DauTruongBuc); hộp danh sách
//   này không còn ai mở.
// - "Sảnh: nút Đấu trường, Sổ thẻ": vá App.prefab (LobbyDock): ô thứ 4 hàng đáy đổi icon arena + chữ "Đấu trường"; thêm thẻ the_Sổ thẻ cuối
//   cột công trình (nhân từ thẻ Sổ Phép) rồi dựng lại cột kiểu ô vuông (HubTileMenu, hình Icons/san_so_the).
// - "Trận: đồng hồ, đồng xu": Dialogs/TranDauTruong (ArenaBattleHud): vòng đồng hồ lượt giữa mép dưới sân trận, màn tung đồng xu; đăng ký
//   vào UiKit.dialogs để BattleController tra prefab theo kiểu rồi đặt lên BattleView.Overlay (không mở như hộp thoại).
// - "Dựng tất cả": Nhập dữ liệu, Dựng lại danh mục ảnh, đảo, sân đấu, sân tập, hộp, kệ sảnh (cờ Temp/arena_build.flag chạy cái này).
using System.IO;
using System.Linq;
using System.Reflection;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class ArenaFightMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/ArenaFight.prefab";
        const string BaseScreenPath = "Assets/04 Prefabs/Screens/CasinoUnderground.prefab";
        const string ScenePath = "Assets/00 Scenes/ArenaFight.unity";
        const string TrainScreenPath = "Assets/04 Prefabs/Screens/ArenaTraining.prefab";
        const string TrainScenePath = "Assets/00 Scenes/ArenaTraining.unity";
        const string VsPath = "Assets/03 Art/BattleIntro/Resources/BattleIntro/vs_no.png";
        const string HudPath = "Assets/04 Prefabs/Dialogs/TranDauTruong.prefab";
        const string PickerPath = "Assets/04 Prefabs/Dialogs/ChonDoi.prefab";
        const string SheetBase = "Assets/04 Prefabs/Dialogs/HopThoai.prefab";
        const string DialogPath = "Assets/04 Prefabs/Dialogs/DauTruong.prefab";
        const string ArtDir = "Assets/03 Art/Arena/";
        const string IconDir = "Assets/03 Art/Fallback/Icons/";

        // ảnh nền 1146 x 2048 (arena_san.json); bảng điểm, cổng đọc từ json lúc dựng
        const float ImgW = 1146, ImgH = 2048, K = 1080f / ImgW;
        const float PlateY = 1530, PlateW = 500, StakesY = 1660, PitTop = 1000, PitH = 520, ElemY = 1505, LevelY = 1640;
        const float W = 1040, MineH = 176, FaceSize = 96;
        // sân tập bản 2: tâm ván chọn hệ, hàng khiên, thanh độ mạnh (toạ độ sân khấu); khoảng cách khiên; cỡ khiên; độ nhô khiên chọn
        // (khớp ArenaTrainingScene.Raise)
        const float TBoardY = 1486, TElemY = 1478, TLevelY = 1668, TElemGap = 186, TShield = 150, TLevelGap = 224, TRaise = 12;
        const string TapDir = "Assets/03 Art/Arena/tap/";

        static Sprite Tap(string name, Vector4 border)
        {
            string path = TapDir + name + ".png";
            if (!(AssetImporter.GetAtPath(path) is TextureImporter ti))
            {
                Debug.LogError($"[Đảo Đấu Trường] Thiếu {path}: chạy ArtGen/Arena/tap/ve_tap.py --assets");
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
        static readonly Vector2 Top = new Vector2(0.5f, 1), Bottom = new Vector2(0.5f, 0), Mid = new Vector2(0.5f, 0.5f);

        static T Load<T>() where T : Object =>
            AssetDatabase.FindAssets("t:" + typeof(T).Name).Select(g => AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g))).FirstOrDefault(a => a);

        static RectTransform N(Transform p, string n, params System.Type[] t) => HomeSceneMenu.Node(p, n, t);
        static RectTransform At(RectTransform rt, Vector2 a, Vector2 pos, Vector2 size, Vector2 pivot) => HomeSceneMenu.At(rt, a, pos, size, pivot);
        static Image Img(Transform p, string n, Sprite s, Color c, bool ray = false, bool sliced = false) => HomeSceneMenu.Img(p, n, s, c, ray, sliced);

        static TextMeshProUGUI Txt(Transform p, string n, float size, Color c, TextAlignmentOptions align = TextAlignmentOptions.Center)
        {
            var t = HomeSceneMenu.Text(p, n, size, c, align);
            t.enableAutoSizing = true;
            t.fontSizeMin = Mathf.Max(14, size * 0.6f);
            t.fontSizeMax = size;
            t.textWrappingMode = TextWrappingModes.NoWrap;
            return t;
        }

        static Sprite Icon(string n) => AssetDatabase.LoadAssetAtPath<Sprite>(IconDir + n + ".png");

        static Sprite Big(string file, int max = 2048)
        {
            string path = ArtDir + file;
            AssetDatabase.ImportAsset(path);
            if (AssetImporter.GetAtPath(path) is TextureImporter ti && (ti.maxTextureSize < max || ti.textureType != TextureImporterType.Sprite))
            {
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                ti.maxTextureSize = max;
                ti.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Sprite>(path);
        }

        // khung trên ảnh nền (px) → đơn vị sân khấu, neo mép trên giữa
        static Rect Box(string file, string key, Rect def)
        {
            string path = ArtDir + file;
            if (!File.Exists(path)) return def;
            var a = J.Arr(J.Obj(MiniJson.Parse(File.ReadAllText(path))), key);
            if (a.Count != 4) return def;
            float x0 = (float)(double)a[0], y0 = (float)(double)a[1], x1 = (float)(double)a[2], y1 = (float)(double)a[3];
            return Rect.MinMaxRect((x0 - ImgW / 2) * K, y0 * K, (x1 - ImgW / 2) * K, y1 * K);
        }

        static string BottomHex(string file)
        {
            string path = ArtDir + file;
            return File.Exists(path) ? J.Str(J.Obj(MiniJson.Parse(File.ReadAllText(path))), "bottom_color", "#3a2a3a") : "#3a2a3a";
        }

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Dựng tất cả", priority = 79)]
        public static void BuildAll()
        {
            if (!DataImporter.Run(false)) Debug.LogError("[Đảo Đấu Trường] Nhập dữ liệu lỗi.");
            ArtImporter.BuildLibrary();
            ArenaSceneMenu.Build();
            BuildFight();
            BuildTraining();
            BuildList();
            ArenaPopupMenu.Build(); // hộp bản 2: Bảng vàng, Quầy đổi xu, Bục vinh quang (2026-12-04)
            BuildBattleHud();
            PatchDock();
            AssetDatabase.SaveAssets();
            Debug.Log("[Đảo Đấu Trường] Dựng tất cả: xong");
        }

        // ---------- sân đấu ----------

        static ArenaFightScene.Face Face(UiKit kit, Transform parent, int k)
        {
            var frame = Img(parent, "tuong_" + k, Sketch.PanelThin, Theme.CardFill, false, true);
            At(frame.rectTransform, new Vector2(0, 0.5f), new Vector2(18 + k * (FaceSize + 6), 18), new Vector2(FaceSize, FaceSize), new Vector2(0, 0.5f));
            var mask = N(frame.transform, "khung", typeof(RectMask2D));
            HomeSceneMenu.Fill(mask);
            mask.offsetMin = new Vector2(8, 8);
            mask.offsetMax = new Vector2(-8, -8);
            var art = HomeSceneMenu.Fill(N(mask, "hinh"));
            var por = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, art)).GetComponent<HeroPortrait>();
            por.name = "chan_dung";
            por.Rect.anchorMin = por.Rect.anchorMax = por.Rect.pivot = Mid;
            foreach (var g in por.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
            return new ArenaFightScene.Face { root = frame.gameObject, frame = frame, art = art, portrait = por };
        }

        static ArenaSquad.Spot Spot(UiKit kit, Transform squad, int i)
        {
            var root = N(squad, "cho_" + i);
            At(root, Top, new Vector2(0, -1370), Vector2.zero, Mid);
            var por = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, root)).GetComponent<HeroPortrait>();
            por.name = "chan_dung";
            por.Rect.anchorMin = por.Rect.anchorMax = por.Rect.pivot = Bottom;
            foreach (var g in por.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
            var body = N(root, "than");
            At(body, Mid, Vector2.zero, Vector2.zero, Mid);
            return new ArenaSquad.Spot { root = root, body = body, portrait = por };
        }

        // một đội trên sân: ba chỗ, tướng đại diện (chỗ 0) vẽ sau cùng (gần máy nhất)
        static ArenaSquad Squad(UiKit kit, Transform stage, string name)
        {
            var rt = N(stage, name, typeof(CanvasGroup));
            At(rt, Top, Vector2.zero, Vector2.zero, Top);
            var cg = rt.GetComponent<CanvasGroup>();
            cg.blocksRaycasts = cg.interactable = false;
            var spots = new ArenaSquad.Spot[3];
            foreach (int i in new[] { 1, 2, 0 }) spots[i] = Spot(kit, rt, i);
            var sq = rt.gameObject.AddComponent<ArenaSquad>();
            sq.Setup(spots, cg);
            return sq;
        }

        static Image Hit(Transform p, string n) => Img(p, n, null, new Color(1, 1, 1, 0), true);

        // hàng đầu (bóng lớn ở đáy): phần giãn cao nhất lúc reo; người dẫn trận cao (đơn vị canvas, dáng đứng)
        const float CrowdFront = 0.06f, McStand = 300;

        // phần còn lại của arena_lop.json (đoạn khán giả, hàng đầu, người dẫn trận)
        static System.Collections.Generic.Dictionary<string, object> LopJson()
        {
            string path = ArtDir + "lop/arena_lop.json";
            return File.Exists(path) ? J.Obj(MiniJson.Parse(File.ReadAllText(path))) : null;
        }

        static float F(object o) => o is double v ? (float)v : 0;

        // các lớp động tách từ nền (khung px ảnh 1146 x 2048)
        static System.Collections.Generic.Dictionary<string, Rect> Layers()
        {
            var d = new System.Collections.Generic.Dictionary<string, Rect>();
            string path = ArtDir + "lop/arena_lop.json";
            if (!File.Exists(path)) return d;
            foreach (var kv in J.Obj(J.Obj(MiniJson.Parse(File.ReadAllText(path))), "pieces") ?? new System.Collections.Generic.Dictionary<string, object>())
            {
                var a = J.Arr(kv.Value);
                if (a.Count != 4) continue;
                float x0 = (float)(double)a[0], y0 = (float)(double)a[1], x1 = (float)(double)a[2], y1 = (float)(double)a[3];
                d[kv.Key] = Rect.MinMaxRect(x0, y0, x1, y1);
            }
            return d;
        }

        // một lớp đặt đè đúng chỗ của nó trên nền
        static Image Piece(Transform stage, string name, Rect box)
        {
            var img = Img(stage, name, Big("lop/" + name + ".png"), Color.white);
            At(img.rectTransform, Top, new Vector2((box.center.x - ImgW / 2) * K, -box.yMin * K), new Vector2(box.width * K, box.height * K), Top);
            return img;
        }

        // chữ sáng viền mực (tiêu đề, chữ trên nền tối: không dùng chữ đen đậm làm tiêu đề)
        static TextMeshProUGUI Light(Transform p, string n, float size, Color c, TMP_FontAsset font, TextAlignmentOptions align = TextAlignmentOptions.Center)
        {
            var t = Txt(p, n, size, c, align);
            t.font = font;
            var ol = Theme.Outlined(font, 0.25f);
            if (ol) t.fontSharedMaterial = ol;
            return t;
        }

        // mở prefab màn (lần đầu chép từ Screens/CasinoUnderground), thay SceneRoot bằng T, dọn nền / khung an toàn cũ
        static bool Prepare<T>(GameObject root, string name, string bottomHex, out T scene, out RectTransform nen, out RectTransform safe,
            out RectTransform content) where T : SceneRoot
        {
            root.name = name;
            scene = root.GetComponent<T>();
            content = null;
            if (!scene)
            {
                var old = root.GetComponent<SceneRoot>();
                PokiCanvas view = null;
                if (old)
                {
                    var so = new SerializedObject(old);
                    view = so.FindProperty("view").objectReferenceValue as PokiCanvas;
                    content = so.FindProperty("content").objectReferenceValue as RectTransform;
                    Object.DestroyImmediate(old);
                }
                scene = root.AddComponent<T>();
                scene.SetupView(view ? view : root.GetComponentInChildren<PokiCanvas>(true), content);
            }
            else content = scene.Content;
            // thành phần riêng của Hầm đấu còn trên gốc (bản chép)
            foreach (var mb in root.GetComponents<MonoBehaviour>())
                if (mb && !(mb is SceneRoot) && mb.GetType().Namespace == "PokiClash" && mb.GetType().Name.StartsWith("Pit")) Object.DestroyImmediate(mb);
            nen = root.transform.Find("Canvas/Nen") as RectTransform;
            safe = root.transform.Find("Canvas/An toan/Khung") as RectTransform;
            if (!nen || !safe)
            {
                Debug.LogError($"[Đảo Đấu Trường] {name} thiếu Canvas/Nen hoặc Canvas/An toan/Khung.");
                return false;
            }
            var oldStage = nen.Find("san_khau");
            if (oldStage) Object.DestroyImmediate(oldStage.gameObject);
            foreach (Transform c in nen) c.gameObject.SetActive(c.name == "nen_hai_ben");
            if (nen.Find("nen_hai_ben")?.GetComponent<Image>() is Image si)
            {
                si.sprite = null;
                si.color = Theme.Hex(bottomHex);
            }
            foreach (Transform c in safe.Cast<Transform>().ToList())
                if (c != content) Object.DestroyImmediate(c.gameObject);
            if (content)
                foreach (Transform c in content.Cast<Transform>().ToList()) Object.DestroyImmediate(c.gameObject);
            return true;
        }

        static bool CopyBase(string screenPath)
        {
            if (File.Exists(screenPath)) return true;
            if (!AssetDatabase.CopyAsset(BaseScreenPath, screenPath))
            {
                Debug.LogError("[Đảo Đấu Trường] Không chép được " + BaseScreenPath);
                return false;
            }
            AssetDatabase.ImportAsset(screenPath);
            return true;
        }

        // dải đáy: đội mình (3 ô mặt, lực chiến), Đổi đội, nút chính
        static (ArenaFightScene.Face[] faces, TextMeshProUGUI power, SketchButton team, SketchButton main) Strip(UiAssets assets, RectTransform page,
            string mainLabel, BtnColor mainColor)
        {
            var kit = assets.prefabs;
            var mine = Img(page, "doi_minh", Sketch.PanelThin, Paper, false, true);
            At(mine.rectTransform, Bottom, new Vector2(0, 24), new Vector2(W, MineH), Bottom);
            var faces = new ArenaFightScene.Face[3];
            for (int k = 0; k < 3; k++) faces[k] = Face(kit, mine.transform, k);
            var myIc = Img(mine.transform, "icon_luc_chien", Icon("sword"), Color.white);
            myIc.preserveAspect = true;
            At(myIc.rectTransform, new Vector2(0, 0.5f), new Vector2(24, -56), new Vector2(34, 34), new Vector2(0, 0.5f));
            var myPower = Txt(mine.transform, "luc_chien", 32, Theme.Ink, TextAlignmentOptions.MidlineLeft);
            myPower.font = Theme.Title;
            At(myPower.rectTransform, new Vector2(0, 0.5f), new Vector2(64, -56), new Vector2(240, 44), new Vector2(0, 0.5f));
            var team = HomeSceneMenu.Button(assets, mine.transform, "doi_doi", Loc.T("Đổi đội"), BtnColor.Yellow, new Vector2(170, 92));
            At((RectTransform)team.transform, new Vector2(1, 0.5f), new Vector2(-352, 0), new Vector2(170, 92), new Vector2(1, 0.5f));
            var main = HomeSceneMenu.Button(assets, mine.transform, "danh", mainLabel, mainColor, new Vector2(320, 124));
            At((RectTransform)main.transform, new Vector2(1, 0.5f), new Vector2(-14, 0), new Vector2(320, 124), new Vector2(1, 0.5f));
            return (faces, myPower, team, main);
        }

        static readonly Color Paper = new Color(1f, 0.98f, 0.92f, 0.96f);
        static readonly Color Dark = new Color(0.17f, 0.12f, 0.18f, 0.92f);
        static readonly Color Cream = new Color(1f, 0.95f, 0.84f, 1f);

        // bảng tên một bên lúc ghép trận (huy hiệu ở mép ngoài, chữ tránh mép trong nơi dấu VS đè lên)
        static ArenaFightScene.Plate Plate(Transform stage, string name, float x, Color tint, bool right)
        {
            var bg = Img(stage, name, Sketch.PanelThin, tint, false, true);
            At(bg.rectTransform, Top, new Vector2(x, -PlateY), new Vector2(PlateW, 140), Mid);
            var outer = right ? new Vector2(1, 0.5f) : new Vector2(0, 0.5f);
            float sx = right ? -1 : 1;
            var em = Img(bg.transform, "huy_hieu", null, Color.white);
            em.preserveAspect = true;
            At(em.rectTransform, outer, new Vector2(16 * sx, 0), new Vector2(104, 104), outer);
            var align = right ? TextAlignmentOptions.MidlineRight : TextAlignmentOptions.MidlineLeft;
            float tx = 132, tw = PlateW - 132 - 100;
            var nm = Light(bg.transform, "ten", 32, Color.white, Theme.Bold, align);
            At(nm.rectTransform, outer, new Vector2(tx * sx, 38), new Vector2(tw, 44), outer);
            var sub = Txt(bg.transform, "phu", 22, Cream, align);
            At(sub.rectTransform, outer, new Vector2(tx * sx, -2), new Vector2(tw, 32), outer);
            var sword = Img(bg.transform, "icon_luc_chien", Icon("sword"), Color.white);
            sword.preserveAspect = true;
            At(sword.rectTransform, outer, new Vector2(tx * sx, -40), new Vector2(34, 34), outer);
            var pw = Light(bg.transform, "luc_chien", 30, Theme.Yellow, Theme.Title, align);
            At(pw.rectTransform, outer, new Vector2((tx + 42) * sx, -40), new Vector2(tw - 42, 40), outer);
            // dấu Sẵn sàng ở góc trên phía ngoài (giữa mép trên là chân tướng đại diện)
            var ready = Img(bg.transform, "san_sang", Sketch.Pill, Theme.Hex("#5fbf4a"), false, true);
            At(ready.rectTransform, right ? new Vector2(1, 1) : new Vector2(0, 1), new Vector2(125 * sx, 0), new Vector2(210, 50), Mid);
            var rIc = Img(ready.transform, "icon", Icon("check"), Color.white);
            rIc.preserveAspect = true;
            At(rIc.rectTransform, new Vector2(0, 0.5f), new Vector2(10, 0), new Vector2(38, 38), new Vector2(0, 0.5f));
            var rTx = Light(ready.transform, "chu", 26, Color.white, Theme.Bold);
            At(rTx.rectTransform, new Vector2(0, 0.5f), new Vector2(52, 0), new Vector2(150, 40), new Vector2(0, 0.5f));
            rTx.text = Loc.T("Sẵn sàng");
            ready.gameObject.SetActive(false);
            bg.gameObject.SetActive(false);
            return new ArenaFightScene.Plate { root = bg.rectTransform, emblem = em, name = nm, sub = sub, power = pw, ready = ready.gameObject };
        }

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Sân đấu: dựng scene", priority = 81)]
        public static void BuildFight()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var kit = assets.prefabs;
            // nền đã vá lòng vòm cổng (song là lớp rời); chưa tách lớp thì dùng nền gốc, cổng không động
            var nenSp = File.Exists(ArtDir + "arena_san_dong.jpg") ? Big("arena_san_dong.jpg") : Big("arena_san.jpg");
            if (!nenSp)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + ArtDir + "arena_san.jpg (chạy ArtGen/Arena/xu_ly.py).");
                return;
            }
            var layers = Layers();
            if (layers.Count == 0) Debug.LogWarning("[Đảo Đấu Trường] Chưa có lớp động (chạy ArtGen/Arena/tach_lop.py): cổng, khán giả đứng yên.");
            if (!CopyBase(ScreenPath)) return;
            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                if (!Prepare<ArenaFightScene>(root, "ArenaFight", BottomHex("arena_san.json"), out var scene, out var nen, out var safe, out _)) return;
                float stageH = ImgH * K;

                // ---------- sân khấu ----------
                var stage = N(nen, "san_khau");
                At(stage, Top, Vector2.zero, new Vector2(1080, stageH), Top);
                var bg = Img(stage, "nen_san", nenSp, Color.white);
                At(bg.rectTransform, Top, Vector2.zero, new Vector2(1080, stageH), Top);

                // khán giả trên các hàng ghế (nhún): đoạn RawImage từ atlas, neo mép dưới; rồi lớp cờ / nguyệt quế / mép cột đè lên
                var lop = LopJson();
                var crowdPieces = new System.Collections.Generic.List<ArenaCrowd.Piece>();
                var atlasSp = File.Exists(ArtDir + "lop/arena_kg_atlas.png") ? Big("lop/arena_kg_atlas.png") : null;
                if (lop != null && atlasSp)
                {
                    var tex = atlasSp.texture;
                    var crowdRoot = N(stage, "khan_gia");
                    At(crowdRoot, Top, Vector2.zero, Vector2.zero, Top);
                    int ci = 0;
                    foreach (var o in J.Arr(lop, "crowd"))
                    {
                        var c = J.Obj(o);
                        var at = J.Arr(c, "atlas");
                        var bx = J.Arr(c, "box");
                        float ax = F(at[0]), ay = F(at[1]), aw = F(at[2]), ah = F(at[3]);
                        float x0 = F(bx[0]), y1 = F(bx[3]), w = F(bx[2]) - F(bx[0]), h = F(bx[3]) - F(bx[1]);
                        var raw = N(crowdRoot, "doan_" + ci++, typeof(RawImage)).GetComponent<RawImage>();
                        raw.texture = tex;
                        raw.uvRect = new Rect(ax / tex.width, 1 - (ay + ah) / tex.height, aw / tex.width, ah / tex.height);
                        raw.raycastTarget = false;
                        At(raw.rectTransform, Top, new Vector2((x0 + w / 2 - ImgW / 2) * K, -y1 * K), new Vector2(w * K, h * K), Bottom);
                        crowdPieces.Add(new ArenaCrowd.Piece { rt = raw.rectTransform, amp = (float)J.Num(c, "amp", 0.06) });
                    }
                }
                if (layers.TryGetValue("arena_truoc", out var fgBox))
                    Piece(stage, "arena_truoc", fgBox).raycastTarget = false;

                // bảng điểm (khung lòng bảng trống trên ảnh)
                var bb = Box("arena_san.json", "bang", Rect.MinMaxRect(-198, 386, 198, 617));
                var board = N(stage, "bang_diem");
                At(board, Top, new Vector2(bb.center.x, -bb.yMin), new Vector2(bb.width, bb.height), Top);
                var boardHit = Hit(board, "cham");
                HomeSceneMenu.Fill(boardHit.rectTransform);
                var boardTap = boardHit.gameObject.AddComponent<ClickCatcher>();
                float em = Mathf.Min(bb.height - 30, 150);
                var emblem = Img(board, "huy_hieu", null, Color.white);
                emblem.preserveAspect = true;
                At(emblem.rectTransform, new Vector2(0, 0.5f), new Vector2(14, 0), new Vector2(em, em), new Vector2(0, 0.5f));
                float colX = 14 + em + 10, colW = bb.width - colX - 14;
                var tierName = Txt(board, "ten_bac", 40, Theme.Hex("#4a2c17"), TextAlignmentOptions.MidlineLeft);
                tierName.font = Theme.Title;
                At(tierName.rectTransform, new Vector2(0, 1), new Vector2(colX, -10), new Vector2(colW, 52), new Vector2(0, 1));
                var pts = Txt(board, "diem", 30, Theme.Ink, TextAlignmentOptions.MidlineLeft);
                pts.font = Theme.Bold;
                At(pts.rectTransform, new Vector2(0, 1), new Vector2(colX, -62), new Vector2(colW, 40), new Vector2(0, 1));
                var tierBar = ((GameObject)PrefabUtility.InstantiatePrefab(kit.bar.gameObject, board)).GetComponent<UiBar>();
                tierBar.name = "thanh_bac";
                tierBar.SetKind(UiBar.Kind.Exp);
                At((RectTransform)tierBar.transform, new Vector2(0, 1), new Vector2(colX, -110), new Vector2(colW, 34), new Vector2(0, 1));
                var nextTier = Txt(board, "bac_sau", 22, Theme.Ink2, TextAlignmentOptions.MidlineLeft);
                At(nextTier.rectTransform, new Vector2(0, 1), new Vector2(colX, -152), new Vector2(colW, 32), new Vector2(0, 1));

                // cổng sắt: khung mặt nạ theo lòng vòm (nền đã vá trống), song là con, trượt lên để mở
                RectTransform gateBars = null;
                if (layers.TryGetValue("arena_cong_mat_na", out var gateBox) && layers.ContainsKey("arena_cong_song"))
                {
                    var gateMask = Piece(stage, "arena_cong_mat_na", gateBox);
                    gateMask.gameObject.name = "cong";
                    gateMask.gameObject.AddComponent<Mask>().showMaskGraphic = false;
                    var bars = Img(gateMask.transform, "song", Big("lop/arena_cong_song.png"), Color.white);
                    At(bars.rectTransform, Top, Vector2.zero, new Vector2(gateBox.width * K, gateBox.height * K), Top);
                    gateBars = bars.rectTransform;
                }

                // người dẫn trận: mép ban công trái (chân ở mc.place), 4 tư thế cùng khung; chạm vào nói mẹo
                ArenaAnnouncer announcer = null;
                RectTransform mcBody = null;
                Image mcImg = null;
                Sprite[] mcPoses = null;
                ClickCatcher mcTap = null;
                var mcj = lop != null ? J.Obj(lop, "mc") : null;
                if (mcj != null)
                {
                    var names = J.Arr(mcj, "poses");
                    mcPoses = names.Select(n => Big("lop/" + (string)n + ".png")).ToArray();
                    var size = J.Arr(mcj, "size");
                    var foot = J.Arr(mcj, "foot");
                    var place = J.Arr(mcj, "place");
                    float mw = F(size[0]), mh = F(size[1]), s = McStand / Mathf.Max(1, (float)J.Num(mcj, "stand", mh));
                    var holder = N(stage, "dan_tran");
                    At(holder, Top, new Vector2((F(place[0]) - ImgW / 2) * K, -F(place[1]) * K), Vector2.zero, Mid);
                    mcImg = Img(holder, "than", mcPoses.Length > 0 ? mcPoses[0] : null, Color.white, true);
                    mcBody = mcImg.rectTransform;
                    At(mcBody, Mid, Vector2.zero, new Vector2(mw * s, mh * s), new Vector2(F(foot[0]) / mw, 1 - F(foot[1]) / mh));
                    mcTap = mcImg.gameObject.AddComponent<ClickCatcher>();
                    announcer = holder.gameObject.AddComponent<ArenaAnnouncer>();
                }

                // sàn cát: chạm đổi đội; hai đội (đối thủ sau, đội mình trước)
                var sandImg = Hit(stage, "cham_san");
                At(sandImg.rectTransform, Top, new Vector2(0, -PitTop), new Vector2(1080, PitH), Top);
                var sandTap = sandImg.gameObject.AddComponent<ClickCatcher>();
                var foe = Squad(kit, stage, "doi_thu");
                var mine = Squad(kit, stage, "doi_minh");

                // khán giả hàng đầu (nhún, neo mép dưới): trước hai đội, sau bảng tên / VS
                foreach (var kv in layers.Where(x => x.Key.StartsWith("arena_kg_truoc_")).OrderBy(x => x.Key))
                {
                    var img = Piece(stage, kv.Key, kv.Value);
                    img.raycastTarget = false;
                    var rt = img.rectTransform;
                    var b = kv.Value;
                    At(rt, Top, new Vector2((b.center.x - ImgW / 2) * K, -b.yMax * K), new Vector2(b.width * K, b.height * K), Bottom);
                    crowdPieces.Add(new ArenaCrowd.Piece { rt = rt, amp = CrowdFront });
                }
                ArenaCrowd arenaCrowd = null;
                if (crowdPieces.Count > 0)
                {
                    arenaCrowd = stage.gameObject.AddComponent<ArenaCrowd>();
                    arenaCrowd.Setup(crowdPieces.ToArray());
                }

                // bảng tìm trận phủ lên cổng
                var cg = Box("arena_san.json", "cong", Rect.MinMaxRect(-130, 714, 135, 988));
                var search = Img(stage, "tim_tran", Sketch.PanelThin, Dark, false, true);
                At(search.rectTransform, Top, new Vector2(0, -cg.center.y), new Vector2(700, 250), Mid);
                var searchGroup = search.gameObject.AddComponent<CanvasGroup>();
                searchGroup.blocksRaycasts = searchGroup.interactable = false;
                var spinBox = N(search.transform, "vong");
                At(spinBox, new Vector2(0, 0.5f), new Vector2(28, 0), new Vector2(196, 196), new Vector2(0, 0.5f));
                var spin = Img(spinBox, "quay", Sketch.DashRing, Theme.Yellow);
                HomeSceneMenu.Fill(spin.rectTransform);
                var sEm = Img(spinBox, "huy_hieu", null, Color.white);
                sEm.preserveAspect = true;
                At(sEm.rectTransform, Mid, Vector2.zero, new Vector2(128, 128), Mid);
                float sx = 28 + 196 + 22, sw = 700 - sx - 24;
                var sTitle = Light(search.transform, "tieu_de", 38, Color.white, Theme.Title, TextAlignmentOptions.MidlineLeft);
                At(sTitle.rectTransform, new Vector2(0, 0.5f), new Vector2(sx, 66), new Vector2(sw, 56), new Vector2(0, 0.5f));
                var sTime = Light(search.transform, "gio", 54, Theme.Yellow, Theme.Title, TextAlignmentOptions.MidlineLeft);
                At(sTime.rectTransform, new Vector2(0, 0.5f), new Vector2(sx, 2), new Vector2(sw, 66), new Vector2(0, 0.5f));
                var sHint = Txt(search.transform, "phu", 24, Cream, TextAlignmentOptions.MidlineLeft);
                At(sHint.rectTransform, new Vector2(0, 0.5f), new Vector2(sx, -64), new Vector2(sw, 36), new Vector2(0, 0.5f));
                search.gameObject.SetActive(false);

                // ghép trận: hai bảng tên, dấu VS đè giữa, dòng cúp được / mất
                var myPlate = Plate(stage, "bang_ten_minh", -(PlateW / 2 + 32), Theme.Hex("#2f4a78"), false);
                var foePlate = Plate(stage, "bang_ten_doi_thu", PlateW / 2 + 32, Theme.Hex("#7a3030"), true);
                var vs = Img(stage, "vs", AssetDatabase.LoadAssetAtPath<Sprite>(VsPath), Color.white);
                vs.preserveAspect = true;
                At(vs.rectTransform, Top, new Vector2(0, -PlateY), new Vector2(236, 214), Mid);
                vs.rectTransform.localRotation = Quaternion.Euler(0, 0, -6);
                vs.gameObject.SetActive(false);
                var stakesBg = Img(stage, "cuoc", Sketch.Pill, Dark, false, true);
                At(stakesBg.rectTransform, Top, new Vector2(0, -StakesY), new Vector2(600, 60), Mid);
                var stakes = Txt(stakesBg.transform, "chu", 26, Cream);
                HomeSceneMenu.Fill(stakes.rectTransform);
                stakes.rectTransform.offsetMin = new Vector2(20, 4);
                stakes.rectTransform.offsetMax = new Vector2(-20, -4);
                stakesBg.gameObject.SetActive(false);

                // bong bóng lời người dẫn trận: bên phải đầu, giữa đáy bảng điểm và đỉnh cổng (không đè bảng tìm trận)
                if (announcer)
                {
                    var bub = Img(stage, "loi_dan_tran", Sketch.PanelThin, Paper, false, true);
                    At(bub.rectTransform, Top, new Vector2(-262, -(bb.yMax + 6)), new Vector2(480, 96), new Vector2(0, 1));
                    var bcg = bub.gameObject.AddComponent<CanvasGroup>();
                    bcg.blocksRaycasts = bcg.interactable = false;
                    var tail = Img(bub.transform, "duoi", Sketch.White, Paper);
                    At(tail.rectTransform, new Vector2(0, 0.5f), new Vector2(-6, -14), new Vector2(26, 26), Mid);
                    tail.rectTransform.localRotation = Quaternion.Euler(0, 0, 45);
                    tail.rectTransform.SetAsFirstSibling();
                    var line = Txt(bub.transform, "chu", 28, Theme.Ink);
                    line.textWrappingMode = TextWrappingModes.Normal;
                    line.fontSizeMin = 20;
                    HomeSceneMenu.Fill(line.rectTransform);
                    line.rectTransform.offsetMin = new Vector2(18, 8);
                    line.rectTransform.offsetMax = new Vector2(-18, -8);
                    bub.gameObject.SetActive(false);
                    announcer.Setup(mcBody, mcImg, mcPoses, bub.rectTransform, bcg, line, mcTap);
                }

                // ---------- khung an toàn ----------
                var page = HomeSceneMenu.Fill(N(safe, "dau_truong"));
                float top0 = SceneRoot.BarHeight + 8;
                var ticketBg = Img(page, "ve", Sketch.Pill, Paper, false, true);
                At(ticketBg.rectTransform, new Vector2(0, 1), new Vector2(18, -top0), new Vector2(230, 64), new Vector2(0, 1));
                var ticketIc = Img(ticketBg.transform, "icon", Icon("arena_ticket"), Color.white);
                ticketIc.preserveAspect = true;
                At(ticketIc.rectTransform, new Vector2(0, 0.5f), new Vector2(10, 0), new Vector2(54, 54), new Vector2(0, 0.5f));
                var tickets = Txt(ticketBg.transform, "chu", 30, Theme.Ink, TextAlignmentOptions.MidlineLeft);
                tickets.font = Theme.Bold;
                At(tickets.rectTransform, new Vector2(0, 0.5f), new Vector2(72, 0), new Vector2(150, 50), new Vector2(0, 0.5f));
                var adBtn = HomeSceneMenu.Button(assets, page, "ve_quang_cao", Loc.T("+1 vé"), BtnColor.Yellow, new Vector2(230, 80));
                At((RectTransform)adBtn.transform, new Vector2(0, 1), new Vector2(258, -top0 + 6), new Vector2(230, 80), new Vector2(0, 1));
                var clockBg = Img(page, "dong_ho", Sketch.Pill, Paper, false, true);
                At(clockBg.rectTransform, new Vector2(1, 1), new Vector2(-18, -top0), new Vector2(330, 56), new Vector2(1, 1));
                var clock = Txt(clockBg.transform, "chu", 22, Theme.BlueD);
                HomeSceneMenu.Fill(clock.rectTransform);
                clock.rectTransform.offsetMin = new Vector2(16, 4);
                clock.rectTransform.offsetMax = new Vector2(-16, -4);

                // thanh mốc thắng ngày: icon quà trên thanh (thưởng là icon, không viết dòng chữ)
                var day = N(page, "moc_ngay");
                At(day, Top, new Vector2(0, -(top0 + 128)), new Vector2(620, 40), Mid);
                var dayBar = ((GameObject)PrefabUtility.InstantiatePrefab(kit.bar.gameObject, day)).GetComponent<UiBar>();
                dayBar.name = "thanh";
                dayBar.SetKind(UiBar.Kind.Exp);
                At((RectTransform)dayBar.transform, Mid, Vector2.zero, new Vector2(560, 38), Mid);
                var outline = Theme.Outlined(Theme.Bold, 0.3f);
                var gifts = new ArenaFightScene.Gift[3];
                for (int i = 0; i < 3; i++)
                {
                    var gr = N(dayBar.transform, "qua_" + i);
                    At(gr, Mid, new Vector2(-280 + i * 200, 2), new Vector2(64, 64), Mid);
                    var gi = Img(gr, "icon", Icon("arena_coin"), Color.white);
                    gi.preserveAspect = true;
                    HomeSceneMenu.Fill(gi.rectTransform);
                    var done = Img(gr, "da_nhan", Icon("check"), Color.white);
                    done.preserveAspect = true;
                    At(done.rectTransform, new Vector2(1, 0), new Vector2(8, -8), new Vector2(34, 34), Mid);
                    var need = Txt(gr, "so", 22, Theme.Ink);
                    need.font = Theme.Bold;
                    if (outline) need.fontSharedMaterial = outline;
                    need.color = Color.white;
                    At(need.rectTransform, new Vector2(0.5f, 0), new Vector2(0, -16), new Vector2(60, 30), Mid);
                    gifts[i] = new ArenaFightScene.Gift { root = gr, icon = gi, done = done.gameObject, need = need };
                }

                var strip = Strip(assets, page, Loc.T("Tìm trận"), BtnColor.Green);
                var picker = AssetDatabase.LoadAssetAtPath<GameObject>(PickerPath)?.GetComponent<TeamPickerDialog>();
                if (!picker) Debug.LogWarning("[Đảo Đấu Trường] Thiếu " + PickerPath + ": nút Đổi đội không mở được hộp chọn đội.");
                scene.SetupBoard(emblem, tierName, pts, nextTier, tierBar, boardTap);
                scene.SetupField(stage, mine, foe, sandTap);
                scene.SetupGate(gateBars, arenaCrowd, announcer);
                scene.SetupSearch(search.rectTransform, spin.rectTransform, searchGroup, sEm, sTitle, sTime, sHint);
                scene.SetupMatch(vs.rectTransform, myPlate, foePlate, stakesBg.rectTransform, stakes);
                scene.SetupSafe(tickets, clock, adBtn, dayBar, gifts, strip.faces, strip.power, strip.team, strip.main, picker);
                DarkScreensMenu.Arena(root); // tông tối như popup cửa hàng (2026-12-04)
                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
            ArenaSceneMenu.MakeScene(ScenePath, ScreenPath, SceneIds.ArenaFight);
            AssetDatabase.SaveAssets();
            Debug.Log("[Đảo Đấu Trường] Đã dựng " + ScreenPath + ", " + ScenePath);
        }

        // ---------- sân tập ----------

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Sân tập: dựng scene", priority = 81)]
        public static void BuildTraining()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var kit = assets.prefabs;
            var nenSp = Big("arena_tap.jpg");
            if (!nenSp)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + ArtDir + "arena_tap.jpg (chạy ArtGen/Arena/xu_ly.py tap).");
                return;
            }
            if (!CopyBase(TrainScreenPath)) return;
            var root = PrefabUtility.LoadPrefabContents(TrainScreenPath);
            try
            {
                if (!Prepare<ArenaTrainingScene>(root, "ArenaTraining", BottomHex("arena_tap.json"), out var scene, out var nen, out var safe, out _)) return;
                float stageH = ImgH * K;
                var stage = N(nen, "san_khau");
                At(stage, Top, Vector2.zero, new Vector2(1080, stageH), Top);
                var bg = Img(stage, "nen_bai_tap", nenSp, Color.white);
                At(bg.rectTransform, Top, Vector2.zero, new Vector2(1080, stageH), Top);

                // bảng gỗ: icon hệ, tên đội tập, độ mạnh · lực chiến
                var bb = Box("arena_tap.json", "bang", Rect.MinMaxRect(-187, 272, 194, 513));
                var sign = N(stage, "bang_go");
                At(sign, Top, new Vector2(bb.center.x, -bb.yMin), new Vector2(bb.width, bb.height), Top);
                float ic = Mathf.Min(bb.height - 40, 130);
                var signIcon = Img(sign, "icon_he", null, Color.white);
                signIcon.preserveAspect = true;
                At(signIcon.rectTransform, new Vector2(0, 0.5f), new Vector2(18, 0), new Vector2(ic, ic), new Vector2(0, 0.5f));
                float colX = 18 + ic + 12, colW = bb.width - colX - 18;
                var signName = Light(sign, "ten", 40, Color.white, Theme.Title, TextAlignmentOptions.MidlineLeft);
                At(signName.rectTransform, new Vector2(0, 0.5f), new Vector2(colX, 30), new Vector2(colW, 56), new Vector2(0, 0.5f));
                signName.enableAutoSizing = true;
                signName.fontSizeMin = 24;
                signName.fontSizeMax = 40;
                // hàng 2: viên độ mạnh (màu theo Yếu / Ngang / Mạnh) + kiếm + lực chiến đội tập
                var lvFill = Img(sign, "do_manh", Sketch.Pill, Theme.Hex("#ffd04a"), false, true);
                At(lvFill.rectTransform, new Vector2(0, 0.5f), new Vector2(colX, -32), new Vector2(122, 46), new Vector2(0, 0.5f));
                var lvText = Light(lvFill.transform, "chu", 26, Color.white, Theme.Title);
                HomeSceneMenu.Fill(lvText.rectTransform).offsetMin = new Vector2(8, 2);
                lvText.rectTransform.offsetMax = new Vector2(-8, -2);
                lvText.enableAutoSizing = true;
                lvText.fontSizeMin = 16;
                lvText.fontSizeMax = 26;
                lvText.text = ArenaTrainingScene.LevelName(1);
                var swordIc = Img(sign, "icon_luc_chien", Icon("sword"), Color.white);
                swordIc.preserveAspect = true;
                At(swordIc.rectTransform, new Vector2(0, 0.5f), new Vector2(colX + 134, -32), new Vector2(36, 36), new Vector2(0, 0.5f));
                var signPower = Txt(sign, "luc_chien", 32, Theme.Hex("#4a2c17"), TextAlignmentOptions.MidlineLeft);
                signPower.font = Theme.Title;
                At(signPower.rectTransform, new Vector2(0, 0.5f), new Vector2(colX + 176, -32), new Vector2(Mathf.Max(60, colW - 176), 46), new Vector2(0, 0.5f));
                signPower.text = "657k";

                // bãi: vuốt đổi hệ, chạm xem đội tập; hai đội (đội tập sau, đội mình trước)
                var yard = Box("arena_tap.json", "san", Rect.MinMaxRect(-540, 861, 540, 1415));
                var swipeImg = Hit(stage, "vuot");
                At(swipeImg.rectTransform, Top, new Vector2(0, -yard.yMin), new Vector2(1080, yard.height), Top);
                var swipe = swipeImg.gameObject.AddComponent<SwipeArea>();
                var partner = Squad(kit, stage, "doi_tap");
                var mine = Squad(kit, stage, "doi_minh");

                // ván chọn hệ: năm khiên tròn (lòng tô màu, vành, icon); vầng tia sau khiên đang chọn, băng rôn tên hệ phía dưới (trượt theo)
                var board = Img(stage, "van_chon_he", Tap("tap_tam_go", new Vector4(44, 44, 44, 44)), Theme.Hex("#a86d3e"), false, true);
                At(board.rectTransform, Top, new Vector2(0, -TBoardY), new Vector2(1000, 190), Mid);
                var rays = Img(stage, "tia_chon", ShopPageMenu.V3Sprite("tia_xoay", Vector4.zero), new Color(1f, 0.9f, 0.6f, 0.8f));
                At(rays.rectTransform, Top, new Vector2(0, -(TElemY - TRaise)), new Vector2(250, 250), Mid); // mép trên dừng dưới chân tướng đứng trước
                rays.gameObject.AddComponent<Spin>().speed = 18;
                var elems = new ArenaTrainingScene.Chip[ArenaTrainingScene.Elems.Length];
                var discSp = Tap("tap_khien", Vector4.zero);
                var rimSp = Tap("tap_vanh", Vector4.zero);
                for (int i = 0; i < elems.Length; i++)
                {
                    var cr = N(stage, "he_" + i);
                    At(cr, Top, new Vector2((i - (elems.Length - 1) / 2f) * TElemGap, -TElemY), new Vector2(TShield, TShield), Mid);
                    var hit = Hit(cr, "cham");
                    HomeSceneMenu.Fill(hit.rectTransform);
                    var click = hit.gameObject.AddComponent<ClickCatcher>();
                    var fill = Img(cr, "nen", discSp, Theme.Hex("#f6ead2"));
                    HomeSceneMenu.Fill(fill.rectTransform);
                    var rim = Img(cr, "vanh", rimSp, Theme.Hex("#9a6436"));
                    HomeSceneMenu.Fill(rim.rectTransform);
                    var icon = Img(cr, "icon", null, Color.white);
                    icon.preserveAspect = true;
                    At(icon.rectTransform, Mid, Vector2.zero, new Vector2(80, 80), Mid);
                    elems[i] = new ArenaTrainingScene.Chip { root = cr, fill = fill, icon = icon, rim = rim, click = click };
                }
                var tag = Img(stage, "bang_ten_he", Tap("tap_bang_ten", new Vector4(64, 10, 64, 10)), Theme.Hex("#3c8ce6"), false, true);
                At(tag.rectTransform, Top, new Vector2(0, -(TElemY + 96)), new Vector2(236, 62), Mid);
                var tagText = Light(tag.transform, "chu", 32, Color.white, Theme.Title);
                HomeSceneMenu.Fill(tagText.rectTransform).offsetMin = new Vector2(40, 16);
                tagText.rectTransform.offsetMax = new Vector2(-40, 0);
                tagText.enableAutoSizing = true;
                tagText.fontSizeMin = 18;
                tagText.fontSizeMax = 32;
                tagText.text = "Thủy";

                // thanh độ mạnh: ván sẫm, núm màu trượt tới nấc chọn, ba chữ Yếu / Ngang / Mạnh
                var bar = Img(stage, "thanh_do_manh", Tap("tap_tam_go", new Vector4(44, 44, 44, 44)), Theme.Hex("#6e4527"), false, true);
                At(bar.rectTransform, Top, new Vector2(0, -TLevelY), new Vector2(TLevelGap * 3 + 30, 86), Mid);
                var knob = Img(stage, "num_do_manh", Tap("tap_nut", new Vector4(40, 40, 40, 40)), Theme.Hex("#ffd04a"), false, true);
                At(knob.rectTransform, Top, new Vector2(0, -(TLevelY - 2)), new Vector2(TLevelGap - 6, 70), Mid);
                var levels = new ArenaTrainingScene.Chip[3];
                for (int i = 0; i < 3; i++)
                {
                    var cr = N(stage, "do_manh_" + i);
                    At(cr, Top, new Vector2((i - 1) * TLevelGap, -TLevelY), new Vector2(TLevelGap, 86), Mid);
                    var hit = Hit(cr, "cham");
                    HomeSceneMenu.Fill(hit.rectTransform);
                    var click = hit.gameObject.AddComponent<ClickCatcher>();
                    var label = Light(cr, "chu", 32, Color.white, Theme.Title);
                    HomeSceneMenu.Fill(label.rectTransform).offsetMin = new Vector2(14, 8);
                    label.rectTransform.offsetMax = new Vector2(-14, -2);
                    label.enableAutoSizing = true;
                    label.fontSizeMin = 18;
                    label.fontSizeMax = 32;
                    label.text = ArenaTrainingScene.LevelName(i);
                    levels[i] = new ArenaTrainingScene.Chip { root = cr, label = label, click = click };
                }

                // ---------- khung an toàn ----------
                var page = HomeSceneMenu.Fill(N(safe, "san_tap"));
                float top0 = SceneRoot.BarHeight + 8;
                var modeBg = Img(page, "che_do", Sketch.Pill, Theme.Hex("#dbe8fb"), false, true);
                At(modeBg.rectTransform, Top, new Vector2(0, -top0), new Vector2(760, 56), Top);
                var mode = Txt(modeBg.transform, "chu", 24, Theme.BlueD);
                HomeSceneMenu.Fill(mode.rectTransform);
                mode.rectTransform.offsetMin = new Vector2(20, 4);
                mode.rectTransform.offsetMax = new Vector2(-20, -4);
                mode.text = Loc.T("Sân tập: không mất vé, không tính cúp, không thưởng");
                var strip = Strip(assets, page, Loc.T("Đấu tập"), BtnColor.Yellow);
                var picker = AssetDatabase.LoadAssetAtPath<GameObject>(PickerPath)?.GetComponent<TeamPickerDialog>();
                scene.SetupSign(signIcon, signName, lvFill, lvText, signPower);
                scene.SetupYard(mine, partner, swipe, elems, levels, rays, tag, tagText, knob);
                scene.SetupSafe(mode, strip.faces, strip.power, strip.team, strip.main, picker);
                PrefabUtility.SaveAsPrefabAsset(root, TrainScreenPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
            ArenaSceneMenu.MakeScene(TrainScenePath, TrainScreenPath, SceneIds.ArenaTraining);
            AssetDatabase.SaveAssets();
            Debug.Log("[Đảo Đấu Trường] Đã dựng " + TrainScreenPath + ", " + TrainScenePath);
        }

        // ---------- hộp danh sách ----------

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Hộp danh sách", priority = 82)]
        public static void BuildList()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var kit = assets.prefabs;
            const float SheetW = 1000, SheetH = 1500, RowH = 128;
            var root = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(SheetBase));
            try
            {
                root.name = "DauTruong";
                var view = root.GetComponent<ModalSheet>();
                view.Configure(SheetW, false, false);
                var sheet = view.Sheet;
                foreach (var f in sheet.GetComponents<ContentSizeFitter>()) Object.DestroyImmediate(f);
                foreach (var l in sheet.GetComponents<LayoutGroup>()) Object.DestroyImmediate(l);
                sheet.anchorMin = sheet.anchorMax = Mid;
                sheet.pivot = Mid;
                sheet.anchoredPosition = new Vector2(0, -20);
                sheet.sizeDelta = new Vector2(SheetW, SheetH);
                var page = HomeSceneMenu.Fill(N(sheet, "noi_dung"));
                page.SetAsLastSibling();
                var close = view.Close ? (RectTransform)view.Close.transform : null;
                if (close) close.SetAsLastSibling();

                // băng tiêu đề màu, chữ sáng viền mực (không dùng chữ đen đậm làm tiêu đề)
                var band = Img(page, "bang_tieu_de", Sketch.Pill, Theme.Hex("#7a4fd0"), false, true);
                At(band.rectTransform, Top, new Vector2(0, -26), new Vector2(620, 92), Top);
                var title = Txt(band.transform, "tieu_de", 50, Color.white);
                title.font = Theme.Title;
                var ol = Theme.Outlined(Theme.Title, 0.25f);
                if (ol) title.fontSharedMaterial = ol;
                HomeSceneMenu.Fill(title.rectTransform);
                title.rectTransform.offsetMin = new Vector2(30, 4);
                title.rectTransform.offsetMax = new Vector2(-30, -4);
                var sub = Txt(page, "dong_phu", 26, Theme.Ink2);
                At(sub.rectTransform, Top, new Vector2(0, -132), new Vector2(900, 44), Top);

                // danh sách cuộn
                var scrollRt = N(page, "cuon", typeof(ScrollRect));
                At(scrollRt, Top, new Vector2(0, -190), new Vector2(940, SheetH - 190 - 150), Top);
                var viewport = N(scrollRt, "khung", typeof(RectMask2D), typeof(Image));
                HomeSceneMenu.Fill(viewport);
                var vpImg = viewport.GetComponent<Image>();
                vpImg.color = new Color(1, 1, 1, 0);
                vpImg.raycastTarget = true;
                var list = N(viewport, "danh_sach", typeof(VerticalLayoutGroup), typeof(ContentSizeFitter));
                list.anchorMin = new Vector2(0, 1);
                list.anchorMax = new Vector2(1, 1);
                list.pivot = new Vector2(0.5f, 1);
                list.anchoredPosition = Vector2.zero;
                list.sizeDelta = new Vector2(0, 0);
                var vl = list.GetComponent<VerticalLayoutGroup>();
                vl.spacing = 10;
                vl.padding = new RectOffset(4, 4, 4, 4);
                vl.childControlWidth = vl.childControlHeight = true;
                vl.childForceExpandWidth = true;
                vl.childForceExpandHeight = false;
                list.GetComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
                var sr = scrollRt.GetComponent<ScrollRect>();
                sr.viewport = viewport;
                sr.content = list;
                sr.horizontal = false;
                sr.vertical = true;
                sr.movementType = ScrollRect.MovementType.Elastic;
                sr.scrollSensitivity = 30;

                // dòng mẫu (ẩn): nền, hạng, icon / mặt tướng, chữ chính, chữ phụ, chữ phải, nút
                var row = Img(list, "dong_mau", Sketch.PanelThin, Theme.Paper, false, true);
                row.gameObject.AddComponent<LayoutElement>().preferredHeight = RowH;
                var rank = Txt(row.transform, "hang", 34, Theme.Ink);
                rank.font = Theme.Title;
                At(rank.rectTransform, new Vector2(0, 0.5f), new Vector2(10, 0), new Vector2(70, 60), new Vector2(0, 0.5f));
                var icon = Img(row.transform, "icon", null, Color.white);
                icon.preserveAspect = true;
                At(icon.rectTransform, new Vector2(0, 0.5f), new Vector2(86, 0), new Vector2(100, 100), new Vector2(0, 0.5f));
                var faceFrame = Img(row.transform, "mat", Sketch.PanelThin, Theme.CardFill, false, true);
                At(faceFrame.rectTransform, new Vector2(0, 0.5f), new Vector2(86, 0), new Vector2(100, 100), new Vector2(0, 0.5f));
                var mask = N(faceFrame.transform, "khung", typeof(RectMask2D));
                HomeSceneMenu.Fill(mask);
                mask.offsetMin = new Vector2(8, 8);
                mask.offsetMax = new Vector2(-8, -8);
                var por = ((GameObject)PrefabUtility.InstantiatePrefab(kit.portrait.gameObject, mask)).GetComponent<HeroPortrait>();
                por.name = "chan_dung";
                por.Rect.anchorMin = por.Rect.anchorMax = por.Rect.pivot = Mid;
                foreach (var g in por.GetComponentsInChildren<Graphic>(true)) g.raycastTarget = false;
                var main = Txt(row.transform, "chinh", 32, Theme.Ink, TextAlignmentOptions.MidlineLeft);
                main.font = Theme.Bold;
                At(main.rectTransform, new Vector2(0, 0.5f), new Vector2(204, 22), new Vector2(440, 46), new Vector2(0, 0.5f));
                var subT = Txt(row.transform, "phu", 23, Theme.Ink2, TextAlignmentOptions.MidlineLeft);
                At(subT.rectTransform, new Vector2(0, 0.5f), new Vector2(204, -24), new Vector2(460, 40), new Vector2(0, 0.5f));
                var right = Txt(row.transform, "phai", 26, Theme.BlueD, TextAlignmentOptions.MidlineRight);
                right.font = Theme.Bold;
                At(right.rectTransform, new Vector2(1, 0.5f), new Vector2(-20, 0), new Vector2(290, 90), new Vector2(1, 0.5f));
                right.textWrappingMode = TextWrappingModes.Normal;
                var act = HomeSceneMenu.Button(assets, row.transform, "nut", Loc.T("Nhận"), BtnColor.Green, new Vector2(220, 92));
                At((RectTransform)act.transform, new Vector2(1, 0.5f), new Vector2(-14, 0), new Vector2(220, 92), new Vector2(1, 0.5f));
                var rowView = row.gameObject.AddComponent<ArenaRowView>();
                rowView.Setup(row, icon, faceFrame.rectTransform, por, rank, main, subT, right, act);
                row.gameObject.SetActive(false);

                var footer = HomeSceneMenu.Button(assets, page, "nut_cuoi", Loc.T("Đóng"), BtnColor.Paper, new Vector2(360, 110));
                At((RectTransform)footer.transform, Bottom, new Vector2(0, 30), new Vector2(360, 110), Bottom);
                footer.gameObject.SetActive(false);

                var dlgComp = root.AddComponent<ArenaListDialog>();
                dlgComp.Setup(title, sub, sr, list, rowView, footer);
                var dlg = PrefabUtility.SaveAsPrefabAsset(root, DialogPath).GetComponent<ArenaListDialog>();
                kit.dialogs.RemoveAll(x => !x || (x is ArenaListDialog && x != dlg));
                if (!kit.dialogs.Contains(dlg)) kit.dialogs.Add(dlg);
                EditorUtility.SetDirty(kit);
                AssetDatabase.SaveAssets();
                Debug.Log("[Đảo Đấu Trường] Đã dựng " + DialogPath);
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        // ---------- trận: đồng hồ lượt, đồng xu ----------

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Trận: đồng hồ, đồng xu", priority = 82)]
        public static void BuildBattleHud()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var kit = assets.prefabs;
            var root = new GameObject("TranDauTruong", typeof(RectTransform));
            try
            {
                var rt = HomeSceneMenu.Fill((RectTransform)root.transform);
                var ring = Sketch.Ring360 ? Sketch.Ring360 : Sketch.Ring;

                // đồng hồ lượt: giữa mép dưới sân (ngay trên bảng thẻ)
                var timer = N(rt, "dong_ho");
                At(timer, Bottom, new Vector2(0, BattleView.PanelH + 76), new Vector2(128, 128), Mid);
                var disk = Img(timer, "nen", Sketch.Round, new Color(0.13f, 0.1f, 0.14f, 0.86f));
                HomeSceneMenu.Fill(disk.rectTransform);
                var track = Img(timer, "vong_ranh", ring, new Color(1, 1, 1, 0.22f));
                HomeSceneMenu.Fill(track.rectTransform);
                var fill = Img(timer, "vong_day", ring, Theme.Hex("#4fae4a"));
                HomeSceneMenu.Fill(fill.rectTransform);
                fill.type = Image.Type.Filled;
                fill.fillMethod = Image.FillMethod.Radial360;
                fill.fillOrigin = (int)Image.Origin360.Top;
                fill.fillClockwise = false;
                var sec = Light(timer, "so", 54, Color.white, Theme.Title);
                HomeSceneMenu.Fill(sec.rectTransform);
                sec.text = "30";

                // tung đồng xu: nền tối, đồng xu hai mặt, dòng kết quả, dòng luật bù
                var coinRoot = HomeSceneMenu.Fill(N(rt, "dong_xu", typeof(CanvasGroup)));
                var cg = coinRoot.GetComponent<CanvasGroup>();
                var dim = Img(coinRoot, "toi", Sketch.White, new Color(0, 0, 0, 0.55f), true);
                HomeSceneMenu.Fill(dim.rectTransform);
                var coin = N(coinRoot, "xu");
                At(coin, Mid, new Vector2(0, 40), new Vector2(280, 280), Mid);
                var (xuBan, xuDoi) = CoinArt();
                var face = Img(coin, "mat", xuBan ? xuBan : Sketch.Round, xuBan ? Color.white : Theme.Hex("#3d7be0"));
                HomeSceneMenu.Fill(face.rectTransform);
                if (!xuBan)
                {
                    var rim = Img(coin, "vien", ring, Theme.Hex("#f2c230"));
                    HomeSceneMenu.Fill(rim.rectTransform);
                }
                var label = Light(coin, "chu", 46, Color.white, Theme.Title);
                HomeSceneMenu.Fill(label.rectTransform);
                if (xuBan) CoinLabel(label);
                label.text = Loc.T("BẠN");
                var title = Light(coinRoot, "tieu_de", 62, Color.white, Theme.Title);
                At(title.rectTransform, Mid, new Vector2(0, 300), new Vector2(940, 96), Mid);
                title.text = Loc.T("Tung đồng xu…");
                var sub = Txt(coinRoot, "phu", 32, Cream);
                At(sub.rectTransform, Mid, new Vector2(0, -170), new Vector2(940, 56), Mid);
                foreach (var g in root.GetComponentsInChildren<Graphic>(true))
                    if (g != dim) g.raycastTarget = false;

                var hud = root.AddComponent<ArenaBattleHud>();
                hud.Setup(timer, fill, disk, sec, cg, coin, face, label, title, sub);
                hud.SetCoinArt(xuBan, xuDoi);
                var saved = PrefabUtility.SaveAsPrefabAsset(root, HudPath).GetComponent<ArenaBattleHud>();
                kit.dialogs.RemoveAll(x => !x || (x is ArenaBattleHud && x != saved));
                if (!kit.dialogs.Contains(saved)) kit.dialogs.Add(saved);
                EditorUtility.SetDirty(kit);
                AssetDatabase.SaveAssets();
                Debug.Log("[Đảo Đấu Trường] Đã dựng " + HudPath);
            }
            finally
            {
                Object.DestroyImmediate(root);
            }
        }

        // ---------- đồng xu nét v2 ----------

        // mặt xu vẽ tay (người dùng 2026-12-06 "gen lại coin mới cho đẹp"; py -3 -I ArtGen/Hud/xu_exp/cat_xu_exp.py --game): vành vàng có
        // đinh, mặt xanh Bạn / đỏ Đối thủ, giữa trống cho chữ; chữ co trong lòng mặt xu ("ĐỐI THỦ" dài hơn "RIVAL")
        const string XuDir = "Assets/03 Art/Arena/xu/";

        static (Sprite ban, Sprite doi) CoinArt() =>
            (AssetDatabase.LoadAssetAtPath<Sprite>(XuDir + "xu_ban.png"), AssetDatabase.LoadAssetAtPath<Sprite>(XuDir + "xu_doi.png"));

        static void CoinLabel(TextMeshProUGUI label)
        {
            var rt = label.rectTransform;
            rt.offsetMin = new Vector2(46, 70); // lòng mặt xu ~72% đường kính, chừa hai ngôi sao trên / dưới
            rt.offsetMax = new Vector2(-46, -70);
            label.enableAutoSizing = true;
            label.fontSizeMin = 26;
            label.fontSizeMax = 56;
            label.textWrappingMode = TextWrappingModes.NoWrap;
        }

        // sửa đồng xu trong prefab TranDauTruong có sẵn (không dựng lại cả prefab như menu "Trận: đồng hồ, đồng xu")
        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Trận: đồng xu nét v2", priority = 82)]
        public static void PatchCoin()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var (ban, doi) = CoinArt();
            if (!ban || !doi)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + XuDir + "xu_ban.png / xu_doi.png (py -3 -I ArtGen/Hud/xu_exp/cat_xu_exp.py --game).");
                return;
            }
            var root = PrefabUtility.LoadPrefabContents(HudPath);
            try
            {
                var hud = root.GetComponent<ArenaBattleHud>();
                if (!hud)
                {
                    Debug.LogError("[Đảo Đấu Trường] " + HudPath + " không có ArenaBattleHud.");
                    return;
                }
                var so = new SerializedObject(hud);
                var face = so.FindProperty("coinFace").objectReferenceValue as Image;
                var label = so.FindProperty("coinLabel").objectReferenceValue as TextMeshProUGUI;
                if (face)
                {
                    Theme.SetSprite(face, ban);
                    face.color = Color.white;
                    face.preserveAspect = true;
                    var rim = face.transform.parent ? face.transform.parent.Find("vien") : null;
                    if (rim) Object.DestroyImmediate(rim.gameObject);
                }
                if (label) CoinLabel(label);
                hud.SetCoinArt(ban, doi);
                EditorUtility.SetDirty(hud);
                PrefabUtility.SaveAsPrefabAsset(root, HudPath);
                Debug.Log("[Đảo Đấu Trường] Đã gắn mặt xu vẽ tay vào " + HudPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // ---------- kệ sảnh: ô Đấu trường, thẻ Sổ thẻ ----------

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Sảnh: nút Đấu trường, Sổ thẻ", priority = 83)]
        public static void PatchDock()
        {
            var assets = Load<UiAssets>();
            if (!assets) return;
            Theme.Init(assets);
            var arena = Icon("arena");
            if (!arena)
            {
                Debug.LogError("[Đảo Đấu Trường] Thiếu " + IconDir + "arena.png (chạy ArtGen/Arena/xu_ly.py).");
                return;
            }
            var contents = PrefabUtility.LoadPrefabContents(LobbyDockMenu.AppPath);
            bool added = false;
            try
            {
                var dock = contents.GetComponentInChildren<LobbyDock>(true);
                if (!dock)
                {
                    Debug.LogError("[Đảo Đấu Trường] App.prefab chưa có LobbyDock.");
                    return;
                }
                // ô thứ 4 hàng đáy
                if (dock.Bottom.Length > 3 && dock.Bottom[3].button)
                {
                    var b = dock.Bottom[3].button;
                    var ic = b.GetComponentsInChildren<Image>(true).FirstOrDefault(i => i.name == "icon");
                    if (ic) Theme.SetSprite(ic, arena);
                    if (b.Label) b.Label.text = "Đấu trường";
                    var slot = b.transform.parent;
                    if (slot && slot.name == "o_Sổ thẻ") slot.name = "o_Đấu trường";
                    EditorUtility.SetDirty(b);
                }
                // thẻ Sổ thẻ cuối cột công trình (nhân từ thẻ cuối hiện có)
                var so = new SerializedObject(dock);
                var arr = so.FindProperty("buildings");
                bool has = false;
                for (int i = 0; i < arr.arraySize; i++)
                    if (arr.GetArrayElementAtIndex(i).objectReferenceValue is HubBuilding hb && hb.name == "the_Sổ thẻ") has = true;
                if (!has && arr.arraySize > 0 && arr.GetArrayElementAtIndex(arr.arraySize - 1).objectReferenceValue is HubBuilding last)
                {
                    var copy = Object.Instantiate(last.gameObject, last.transform.parent);
                    copy.name = "the_Sổ thẻ";
                    copy.transform.SetSiblingIndex(last.transform.GetSiblingIndex() + 1);
                    arr.arraySize++;
                    arr.GetArrayElementAtIndex(arr.arraySize - 1).objectReferenceValue = copy.GetComponent<HubBuilding>();
                    so.ApplyModifiedPropertiesWithoutUndo();
                    added = true;
                }
                PrefabUtility.SaveAsPrefabAsset(contents, LobbyDockMenu.AppPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
            // dựng lại cột phải kiểu ô vuông (hình Icons/san_so_the cho thẻ mới)
            if (!BakedArt.Current)
            {
                var guid = AssetDatabase.FindAssets("t:BakedArt").FirstOrDefault();
                if (guid != null) BakedArt.Current = AssetDatabase.LoadAssetAtPath<BakedArt>(AssetDatabase.GUIDToAssetPath(guid));
            }
            var side = typeof(HubTileMenu).GetMethod("Side", BindingFlags.NonPublic | BindingFlags.Static);
            if (side != null) side.Invoke(null, null);
            else Debug.LogWarning("[Đảo Đấu Trường] Không gọi được HubTileMenu.Side: chạy menu \"Nút sảnh: ô vuông hai cột\".");
            AssetDatabase.SaveAssets();
            Debug.Log("[Đảo Đấu Trường] Vá kệ sảnh: ô 4 = Đấu trường" + (added ? ", thêm thẻ Sổ thẻ ở cột phải" : ", thẻ Sổ thẻ đã có"));
        }
    }
}
