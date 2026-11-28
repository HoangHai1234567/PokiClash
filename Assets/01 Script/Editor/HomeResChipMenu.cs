// Ô tài nguyên màn Nhà (người dùng 2026-11-28: "sao tôi không thấy chỗ thể hiện tài nguyên đang có", "ok làm ô icon tài nguyên đi"): thay dải
// chữ "Gỗ …/… Quặng …/… Bánh … Nhà cấp … Tướng …/…" (tai_nguyen, dựng ở HomeCrittersMenu) bằng 3 ô icon + số dưới thanh trên, giữa hai cột
// của giao diện sảnh chung (cột ưu đãi trái từ y 216, cột công trình phải từ x 912; thanh Hud tới y 138):
// - mỗi ô: vạch tối bo tròn (Sketch.Pill, mực 0,82) nhận chạm, lớp lấp theo có / trần (gỗ nâu, quặng xám lam, bánh vàng; đầy thì đỏ), số
//   "có/trần" chữ kem viền mực (luật 2026-11-27: không chữ đen đậm), icon vẽ tay 80 px tràn mép trái;
// - icon icon_wood / icon_ore / icon_bread (Assets/03 Art/Icons, cắt bằng ArtGen/Icons/tai_nguyen_nha/cat_icon.py) gán thẳng vào prefab;
// - chạm ô: toast số có / trần, công trình làm ra, cách chứa thêm (HomeScene.ResTapped).
// Menu "PokiClash/Prefab/Nhà và side meta/Nhà: ô tài nguyên (gỗ, quặng, bánh)" hoặc cờ Temp/home_res.flag: dựng lại riêng tai_nguyen trong
// Screens/Home (giữ thứ tự lớp) và nối HomeScene.SetupRes. HomeCrittersMenu.BuildUi gọi Build nên dựng lại cả lớp nha_ui cũng ra kiểu này.
using System.Linq;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using M = PokiClash.EditorTools.HomeSceneMenu;

namespace PokiClash.EditorTools
{
    public static class HomeResChipMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/Home.prefab";
        const string IconDir = "Assets/03 Art/Icons/";
        const string RowName = "tai_nguyen";
        const float ChipW = 190, ChipH = 60, Gap = 40, IconSz = 80;
        static readonly string[] Ids = { "wood", "ore", "bread" };
        static readonly string[] Names = { "go", "quang", "banh" };
        static readonly Color[] FillC = { Hex("#c98a4b", 0.9f), Hex("#8fa8bf", 0.9f), Hex("#e2a93b", 0.9f) };

        static Color Hex(string h, float a)
        {
            ColorUtility.TryParseHtmlString(h, out var c);
            c.a = a;
            return c;
        }

        // Temp/home_res.flag: biên dịch xong và không Play thì dựng một lần rồi xoá cờ (Unity dùng chung nhiều phiên)
        static double nextPoll;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            var f = System.IO.Path.GetFullPath(System.IO.Path.Combine(Application.dataPath, "../Temp/home_res.flag"));
            if (!System.IO.File.Exists(f)) return;
            System.IO.File.Delete(f);
            Patch();
        }

        [MenuItem("PokiClash/Prefab/Nhà và side meta/Nhà: ô tài nguyên (gỗ, quặng, bánh)", priority = 67)]
        public static void Patch()
        {
            var assets = M.Load<UiAssets>();
            Theme.Init(assets);
            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                var scene = root.GetComponentInChildren<HomeScene>(true);
                var old = root.GetComponentsInChildren<RectTransform>(true).FirstOrDefault(t => t.name == RowName);
                if (!scene || !old || !(old.parent is RectTransform ui))
                {
                    Debug.LogError($"[Nhà] Không thấy HomeScene hoặc {RowName} trong {ScreenPath}");
                    return;
                }
                int idx = old.GetSiblingIndex();
                Object.DestroyImmediate(old.gameObject);
                var chips = Build(ui);
                if (chips == null) return;
                chips[0].transform.parent.SetSiblingIndex(idx);
                scene.SetupRes(chips[0], chips[1], chips[2]);
                EditorUtility.SetDirty(scene);
                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
                Debug.Log("[Nhà] Đã dựng ô tài nguyên: gỗ, quặng, bánh (icon + số có/trần, lớp lấp theo kho).");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // dựng hàng tai_nguyen dưới ui (lớp nha_ui, trong vùng an toàn); trả 3 ô theo thứ tự gỗ, quặng, bánh (null nếu thiếu icon)
        public static HomeResChip[] Build(RectTransform ui)
        {
            var icons = Ids.Select(id => AssetDatabase.LoadAssetAtPath<Sprite>(IconDir + "icon_" + id + ".png")).ToArray();
            if (icons.Any(s => !s))
            {
                Debug.LogError("[Nhà] Thiếu icon_wood / icon_ore / icon_bread trong " + IconDir + " (ArtGen/Icons/tai_nguyen_nha/cat_icon.py)");
                return null;
            }
            var row = M.Node(ui, RowName);
            float w = ChipW * 3 + Gap * 2;
            M.At(row, new Vector2(0.5f, 1), new Vector2(0, -SceneRoot.BarHeight - 4), new Vector2(w, ChipH), new Vector2(0.5f, 1));
            var ink = Theme.Ink;
            ink.a = 0.82f;
            var outline = Theme.Outlined(Theme.Bold, 0.25f);
            var chips = new HomeResChip[3];
            for (int i = 0; i < 3; i++)
            {
                var band = M.Img(row, "o_" + Names[i], Sketch.Pill, ink, true, true); // nhận chạm
                M.At(band.rectTransform, new Vector2(0, 0.5f), new Vector2(i * (ChipW + Gap), 0), new Vector2(ChipW, ChipH), new Vector2(0, 0.5f));
                var track = M.Fill(M.Node(band.transform, "ranh")); // bắt đầu sau icon: kho ít thì lớp lấp không bị icon che
                track.offsetMin = new Vector2(IconSz - 30, 5);
                track.offsetMax = new Vector2(-5, -5);
                var fill = M.Img(track, "lap", Sketch.Pill, FillC[i], false, true);
                M.Fill(fill.rectTransform);
                var num = M.Text(band.transform, "so", 30, Theme.Paper);
                M.Fill(num.rectTransform);
                num.rectTransform.offsetMin = new Vector2(IconSz - 26, 0);
                num.rectTransform.offsetMax = new Vector2(-8, 0);
                num.textWrappingMode = TextWrappingModes.NoWrap;
                num.enableAutoSizing = true;
                num.fontSizeMin = 18;
                num.fontSizeMax = 30;
                if (outline) num.fontSharedMaterial = outline;
                num.text = "0/0";
                var icon = M.Img(band.transform, "icon", icons[i], Color.white);
                icon.preserveAspect = true;
                M.At(icon.rectTransform, new Vector2(0, 0.5f), new Vector2(-14, 2), new Vector2(IconSz, IconSz), new Vector2(0, 0.5f));
                var chip = band.gameObject.AddComponent<HomeResChip>();
                var red = Theme.Red;
                red.a = 0.9f;
                chip.Setup(icon, fill.rectTransform, fill, num, FillC[i], red);
                chips[i] = chip;
            }
            return chips;
        }
    }
}
