// Chụp xem trước KHÔNG Play các màn đổi sang tông tối như Chợ đen / cửa hàng / popup gói (người dùng 2026-12-04: "phối màu tối như
// trong chợ đen/shop hoặc trong các pop up iap/gói nhìn khá đẹp, bạn thử đổi concept cho các màn khác như vậy ví dụ như trong arena,
// tướng, racetrack, Inn..."). Dựng bản sao prefab dưới camera tạm trong scene xem trước riêng, vẽ ra RenderTexture 1080 x 2340
// (máy dài) và 1536 x 2048 (máy bè). Hộp thoại (không có Canvas gốc) được đặt vào một Canvas tạm 1080 x 1920 khớp bề ngang.
// Nội dung điền lúc chạy (danh sách tướng, việc quán trọ...) không có: ảnh chỉ để soi khung, nền, màu (lưới tướng, hộp chọn đội
// thả vài thẻ mẫu chưa gắn dữ liệu; truong_dua_kq bật bảng kết quả, tắt quầy cược).
// Cờ Temp/dark_preview.flag (Unity không Play, không biên dịch). Ảnh Temp/PokiShots/man_toi/<tên>_<w>x<h>.png; cờ
// Temp/dark_preview_truoc.flag chụp vào man_toi/truoc/ (để so trước khi vá).
using System;
using System.IO;
using System.Linq;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class DarkScreensPreview
    {
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "man_toi"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 2340), new Vector2Int(1536, 2048) };

        static readonly (string tag, string path, Action<GameObject> prep)[] Targets =
        {
            ("tuong", "Assets/04 Prefabs/Screens/Heroes.prefab", FillHeroes),
            ("truong_dua", "Assets/04 Prefabs/Screens/CasinoRace.prefab", null),
            ("truong_dua_kq", "Assets/04 Prefabs/Screens/CasinoRace.prefab", RaceResult),
            ("quan_tro", "Assets/04 Prefabs/Dialogs/QuanTro.prefab", null),
            ("chon_doi", "Assets/04 Prefabs/Dialogs/ChonDoi.prefab", FillPicker),
            ("san_dau", "Assets/04 Prefabs/Screens/ArenaFight.prefab", null),
            ("san_dau_tim", "Assets/04 Prefabs/Screens/ArenaFight.prefab", go => Show(go, "tim_tran", "loi_dan_tran")),
            ("san_dau_ghep", "Assets/04 Prefabs/Screens/ArenaFight.prefab", go => Show(go, "bang_ten_minh", "bang_ten_doi_thu", "vs", "cuoc")),
        };

        // bật các khối ẩn sẵn (bảng tìm trận, bảng tên lúc ghép trận...)
        static void Show(GameObject go, params string[] names)
        {
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
                if (Array.IndexOf(names, t.name) >= 0) t.gameObject.SetActive(true);
        }

        // lưới tướng: 9 thẻ mẫu chưa gắn dữ liệu (soi thẻ giấy trên nền tối)
        static void FillHeroes(GameObject go)
        {
            var scene = go.GetComponent<HeroesScene>();
            if (!scene) return;
            var so = new SerializedObject(scene);
            var grid = so.FindProperty("grid")?.objectReferenceValue as Transform;
            var tile = so.FindProperty("tilePrefab")?.objectReferenceValue as Component;
            if (!grid || !tile) return;
            for (int i = 0; i < 9; i++) Object.Instantiate(tile.gameObject, grid, false);
        }

        // ô tướng mẫu trong hộp chọn đội
        static void FillPicker(GameObject go)
        {
            var dlg = go.GetComponent<TeamPickerDialog>();
            if (!dlg) return;
            var so = new SerializedObject(dlg);
            Transform grid = null;
            Component cell = null;
            var it = so.GetIterator();
            while (it.NextVisible(true))
                if (it.propertyType == SerializedPropertyType.ObjectReference && it.objectReferenceValue)
                {
                    if (!grid && it.objectReferenceValue is RectTransform rt && rt.GetComponent<GridLayoutGroup>()) grid = rt;
                    if (!cell && it.objectReferenceValue is PrepRosterCell c) cell = c;
                }
            if (!grid || !cell) return;
            for (int i = 0; i < 8; i++) Object.Instantiate(cell.gameObject, grid, false);
        }

        // bảng kết quả trên lễ trao giải (ẩn quầy cược)
        static void RaceResult(GameObject go)
        {
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
            {
                if (t.name == "ket_qua") t.gameObject.SetActive(true);
                if (t.name == "sanh" || t.name == "co_vu" || t.name == "co_vu_chu") t.gameObject.SetActive(false);
            }
        }

        [MenuItem("PokiClash/Thử/Màn tông tối: chụp xem trước (không Play)", priority = 162)]
        public static void ShootAll() => ShootAll(null);

        // sub: thư mục con (cờ dark_preview_truoc.flag chụp vào man_toi/truoc để so trước / sau)
        static void ShootAll(string sub)
        {
            var dir = string.IsNullOrEmpty(sub) ? Dir : Path.Combine(Dir, sub);
            Directory.CreateDirectory(dir);
            foreach (var f in Directory.GetFiles(dir, "*.png")) File.Delete(f);
            foreach (var (tag, path, prep) in Targets)
                foreach (var s in Sizes)
                    Shoot(path, tag, s, prep, dir);
            Debug.Log("[Màn tối xem trước] " + dir);
        }

        static void Shoot(string path, string tag, Vector2Int size, Action<GameObject> prep, string dir)
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (!prefab)
            {
                Debug.LogWarning("[Màn tối xem trước] thiếu prefab " + path);
                return;
            }
            var rt = new RenderTexture(size.x, size.y, 24);
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_toi");
            SceneManager.MoveGameObjectToScene(holder, scene);
            try
            {
                var cam = new GameObject("cam").AddComponent<Camera>();
                cam.transform.SetParent(holder.transform, false);
                cam.scene = scene;
                cam.orthographic = true;
                cam.orthographicSize = 10;
                cam.nearClipPlane = 0.1f;
                cam.farClipPlane = 1000;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = new Color(0.12f, 0.12f, 0.17f);
                cam.targetTexture = rt;
                cam.cullingMask = ~0;
                bool wide = (float)size.x / size.y > PokiCanvas.RefW / PokiCanvas.RefH + 0.001f;
                var go = Object.Instantiate(prefab, holder.transform, false);
                prep?.Invoke(go);
                var canvas = go.GetComponentsInChildren<Canvas>(true).FirstOrDefault(c => c.isRootCanvas);
                if (!canvas)
                {
                    // hộp thoại: Canvas tạm như lớp hộp thoại lúc chạy (nền mờ tối phía sau)
                    var cgo = new GameObject("canvas_tam", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
                    cgo.transform.SetParent(holder.transform, false);
                    canvas = cgo.GetComponent<Canvas>();
                    var sc = cgo.GetComponent<CanvasScaler>();
                    sc.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
                    sc.referenceResolution = new Vector2(PokiCanvas.RefW, PokiCanvas.RefH);
                    var dim = new GameObject("nen_mo", typeof(RectTransform), typeof(Image)).GetComponent<Image>();
                    dim.transform.SetParent(cgo.transform, false);
                    dim.color = new Color(0.04f, 0.02f, 0.09f, 0.7f);
                    var drt = dim.rectTransform;
                    drt.anchorMin = Vector2.zero;
                    drt.anchorMax = Vector2.one;
                    drt.offsetMin = drt.offsetMax = Vector2.zero;
                    go.transform.SetParent(cgo.transform, false);
                    go.SetActive(true);
                }
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = cam;
                canvas.planeDistance = 100;
                var scaler = canvas.GetComponent<CanvasScaler>();
                if (scaler) scaler.matchWidthOrHeight = wide ? 1f : 0f;
                Canvas.ForceUpdateCanvases();
                foreach (var hl in go.GetComponentsInChildren<LayoutGroup>(true))
                    LayoutRebuilder.ForceRebuildLayoutImmediate((RectTransform)hl.transform);
                Canvas.ForceUpdateCanvases();
                foreach (var t in go.GetComponentsInChildren<TextMeshProUGUI>(true)) t.ForceMeshUpdate();
                cam.Render();
                var prev = RenderTexture.active;
                RenderTexture.active = rt;
                var tex = new Texture2D(size.x, size.y, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, size.x, size.y), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                File.WriteAllBytes(Path.Combine(dir, $"{tag}_{size.x}x{size.y}.png"), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
            }
            catch (Exception e)
            {
                Debug.LogError("[Màn tối xem trước] " + path + ": " + e);
            }
            finally
            {
                Object.DestroyImmediate(holder);
                EditorSceneManager.ClosePreviewScene(scene);
                rt.Release();
                Object.DestroyImmediate(rt);
            }
        }

        static double next;

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < next) return;
            next = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            var before = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/dark_preview_truoc.flag"));
            if (File.Exists(before))
            {
                File.Delete(before);
                ShootAll("truoc");
                return;
            }
            var flag = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/dark_preview.flag"));
            if (!File.Exists(flag)) return;
            File.Delete(flag);
            ShootAll();
        }
    }
}
