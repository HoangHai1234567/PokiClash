// Nạp lại ảnh ô lát (Assets/03 Art/Home/tiles/*.png, ArtGen/Home/tiles/make_tiles.py) vào HomeScene của Screens/Home.prefab mà không dựng
// lại cả màn ("Nhà: dựng màn" dựng từ đầu, đè các bản vá chạy sau). Thêm ô cỏ "co", ô tuyết "tuyet" (người dùng 2026-11-30) cần bước này
// để prefab mang ảnh fill_/lip_/cor_ mới; xong thì dựng lại danh mục ảnh để có icon_home_tile_tuyet cho khay Lát ô.
// Chạy không cần bấm: tạo cờ Temp/home_tiles.flag, Unity tự chạy khi đã biên dịch xong và không Play (như các cờ casino_*).
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class HomeTilesMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/Home.prefab";

        [MenuItem("PokiClash/Prefab/Nhà và side meta/Nhà: nạp lại ảnh ô lát", priority = 66)]
        public static void Run()
        {
            var tiles = HomeSceneMenu.TileArt();
            if (tiles.Length == 0)
            {
                Debug.LogError("[Nhà] Không thấy ảnh ô lát ở Assets/03 Art/Home/tiles/");
                return;
            }
            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                var scene = root.GetComponentInChildren<HomeScene>(true);
                if (!scene)
                {
                    Debug.LogError("[Nhà] " + ScreenPath + " không có HomeScene");
                    return;
                }
                scene.SetupTiles(tiles);
                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
            ArtImporter.BuildLibrary();
            AssetDatabase.SaveAssets();
            string ids = string.Join(", ", tiles.Select(t => t.id).Where(n => n.StartsWith("fill_")));
            Debug.Log($"[Nhà] Nạp lại {tiles.Length} ảnh ô lát ({ids}) vào {ScreenPath}, dựng lại danh mục ảnh: xong");
        }

        static double nextPoll;
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/home_tiles.flag"));

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (!File.Exists(Flag)) return;
            File.Delete(Flag);
            Run();
        }
    }
}
