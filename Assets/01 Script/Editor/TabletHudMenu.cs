// Máy tính bảng (người dùng 2026-12-04, ảnh sảnh trên tablet 3:4: "sao lộ 2 viền sọc trắng", "căn chỉnh cũng lỗi").
// Canvas khớp chiều cao khi màn rộng hơn 9:16 (PokiCanvas): 3:4 thành 1440 x 1920, mọi khung nội dung rộng 1080 ở giữa.
// - Bản đồ (sảnh, Casino, Đấu Trường, Nông trại, Nhà, đảo): khung nhìn khung_anh 1080 cắt hai bên, lộ nền phẳng nen_hai_ben. Sửa lúc chạy
//   ở App/NotchBleed (vùng cắt nới tới mép canvas), không phải menu này.
// - Giao diện sảnh chung (App.prefab, Canvas thanh tren): hàng nút, cột công trình, thanh trên nằm trong khung 1080, còn cột ưu đãi trái
//   bám vùng an toàn: cột trái sát mép màn, cột phải lùi vào 180, kệ gỗ đáy hụt hai bên. Menu "PokiClash/Prefab/Sảnh và đảo/Máy tính bảng:
//   giao diện sảnh chung bám mép màn" (cờ Temp/may_tinh_bang_build.flag): khung nội dung của canvas này phủ cả vùng an toàn; thanh Hud,
//   Quay lai kéo giãn ngang (lề 20 mỗi bên) thay cho rộng cố định 1040 giữa khung. Điện thoại (canvas rộng 1080) y như cũ. Chạy lại được.
// - Nông trại (người dùng 2026-12-04 "sửa luôn màn Nông trại trên tablet"): ảnh nền 2:3 phủ khung 1080 thành 1280 x 1920, không lặp; nới
//   vùng cắt thì hai bên còn 80 nền cỏ phẳng, kéo tới mép còn lộ ~190. Menu "PokiClash/Prefab/Sảnh và đảo/Máy tính bảng: Nông trại phủ kín
//   bề ngang" (cờ Temp/may_tinh_bang_farm.flag; FarmSceneMenu dựng lại cũng gọi): khung_anh phủ cả bề ngang màn nên ảnh nền phủ theo
//   (3:4: 1440 x 2160), HubPan.content = ảnh nền: kéo ngang không quá mép ảnh. Điện thoại y như cũ (bớt 10 kéo ngang lộ nền cỏ).
// - Menu "PokiClash/Thử/Máy tính bảng: chụp sảnh xem trước (không Play)" (cờ Temp/may_tinh_bang_preview.flag, nội dung cờ = nhãn ảnh,
//   thêm "|Farm" để chụp màn khác): màn + giao diện chung ở 1080x1920, 1080x2400, 1536x2048, tắt mây che đảo cho thấy bản đồ, vùng cắt hai
//   bên như NotchBleed; màn không phải Hub thì hiện thanh Quay lai thay cho giao diện sảnh; ảnh Temp/PokiShots/may_tinh_bang/<nhãn>_<w>x<h>.png.
//   Không chạy Awake (chữ, banner theo bản lưu không điền), chỉ soi bố cục.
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
    public static class TabletHudMenu
    {
        const string AppPath = "Assets/04 Prefabs/App/App.prefab";
        const string HubPath = "Assets/04 Prefabs/Screens/Hub.prefab";
        const string FarmPath = "Assets/04 Prefabs/Screens/Farm.prefab";
        const float BarSide = 20; // lề thanh trên mỗi bên (cũ: 1040 giữa khung 1080)
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "may_tinh_bang"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 1920), new Vector2Int(1080, 2400), new Vector2Int(1536, 2048) };

        static Transform Find(Transform root, string name) =>
            root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == name);

        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Máy tính bảng: giao diện sảnh chung bám mép màn", priority = 69)]
        public static void Build()
        {
            var contents = PrefabUtility.LoadPrefabContents(AppPath);
            try
            {
                var pc = contents.GetComponentsInChildren<PokiCanvas>(true).FirstOrDefault(c => c.name == "Canvas thanh tren");
                var bars = contents.GetComponentInChildren<TopBars>(true);
                if (!pc || !pc.Frame || !bars)
                {
                    Debug.LogError("[Máy tính bảng] App.prefab thiếu Canvas thanh tren (PokiCanvas, Khung) hoặc TopBars");
                    return;
                }
                var frame = pc.Frame;
                frame.anchorMin = Vector2.zero;
                frame.anchorMax = Vector2.one;
                frame.pivot = new Vector2(0.5f, 0.5f);
                frame.sizeDelta = Vector2.zero;
                frame.anchoredPosition = Vector2.zero;
                var so = new SerializedObject(bars);
                int n = 0;
                foreach (var prop in new[] { "hud", "back" })
                {
                    var rt = so.FindProperty(prop).objectReferenceValue as RectTransform;
                    if (!rt) continue;
                    float h = rt.sizeDelta.y, y = rt.anchoredPosition.y;
                    rt.anchorMin = new Vector2(0, 1);
                    rt.anchorMax = new Vector2(1, 1);
                    rt.pivot = new Vector2(0.5f, 1);
                    rt.sizeDelta = new Vector2(-2 * BarSide, h);
                    rt.anchoredPosition = new Vector2(0, y);
                    n++;
                }
                PrefabUtility.SaveAsPrefabAsset(contents, AppPath);
                Debug.Log($"[Máy tính bảng] App.prefab: khung giao diện sảnh chung phủ vùng an toàn, {n} thanh trên kéo giãn ngang (lề {BarSide}).");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
            AssetDatabase.SaveAssets();
        }

        // Nông trại: khung nhìn phủ cả bề ngang màn, kéo ngang trong mép ảnh nền (gọi cả từ FarmSceneMenu khi dựng lại màn)
        public static void FarmWide(RectTransform khung, HubPan pan, RectTransform bg)
        {
            khung.anchorMin = Vector2.zero;
            khung.anchorMax = Vector2.one;
            khung.pivot = new Vector2(0.5f, 0.5f);
            khung.sizeDelta = Vector2.zero;
            khung.anchoredPosition = Vector2.zero;
            if (pan) pan.SetContent(bg);
        }

        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Máy tính bảng: Nông trại phủ kín bề ngang", priority = 70)]
        public static void BuildFarm()
        {
            var contents = PrefabUtility.LoadPrefabContents(FarmPath);
            try
            {
                var khung = Find(contents.transform, "khung_anh") as RectTransform;
                var bg = Find(contents.transform, "anh_nen_farm_bg") as RectTransform;
                var pan = khung ? khung.GetComponent<HubPan>() : null;
                if (!khung || !bg || !pan)
                {
                    Debug.LogError("[Máy tính bảng] Farm.prefab thiếu khung_anh (HubPan) / anh_nen_farm_bg: chạy menu dựng Nông trại trước");
                    return;
                }
                FarmWide(khung, pan, bg);
                EditorUtility.SetDirty(pan);
                PrefabUtility.SaveAsPrefabAsset(contents, FarmPath);
                Debug.Log("[Máy tính bảng] Farm.prefab: khung nhìn phủ cả bề ngang màn, kéo ngang trong mép ảnh nền.");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
            AssetDatabase.SaveAssets();
        }

        [MenuItem("PokiClash/Thử/Máy tính bảng: chụp sảnh xem trước (không Play)", priority = 161)]
        public static void ShootMenu() => Shoot("xem");

        // tag: nhãn ảnh; "nhãn|Farm" chụp Screens/Farm (mặc định Hub)
        public static void Shoot(string tag)
        {
            Directory.CreateDirectory(Dir);
            string screen = "Hub";
            int bar = tag.IndexOf('|');
            if (bar >= 0)
            {
                screen = tag.Substring(bar + 1).Trim();
                tag = tag.Substring(0, bar).Trim();
            }
            var app = AssetDatabase.LoadAssetAtPath<GameObject>(AppPath);
            var hub = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/04 Prefabs/Screens/{screen}.prefab");
            if (!app || !hub)
            {
                Debug.LogError("[Máy tính bảng] thiếu App.prefab / Screens/" + screen + ".prefab");
                return;
            }
            foreach (var s in Sizes) ShootOne(app, hub, s, tag, screen == "Hub");
            Debug.Log("[Máy tính bảng] Đã chụp " + tag + " (" + screen + "): " + Dir);
        }

        static void ShootOne(GameObject app, GameObject hub, Vector2Int size, string tag, bool lobby)
        {
            var rt = new RenderTexture(size.x, size.y, 24);
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_may_tinh_bang");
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
                cam.backgroundColor = Color.magenta; // lộ hở thì thấy ngay
                cam.targetTexture = rt;
                cam.cullingMask = ~0;
                var h = Object.Instantiate(hub, holder.transform, false);
                var a = Object.Instantiate(app, holder.transform, false);
                // App: chỉ giữ canvas thanh trên (giao diện sảnh chung), tắt camera / canvas khác
                foreach (Transform c in a.transform) c.gameObject.SetActive(c.name == "Canvas thanh tren");
                // giao diện sảnh chung đang ẩn (CanvasGroup alpha 0 tới khi màn Hud gọi Show): hiện
                foreach (var g in a.GetComponentsInChildren<CanvasGroup>(true)) g.alpha = 1;
                if (!lobby)
                {
                    // màn bên trong: thanh Quay lai, không giao diện sảnh chung / cột ưu đãi
                    var bars = a.GetComponentInChildren<TopBars>(true);
                    if (bars)
                    {
                        var bso = new SerializedObject(bars);
                        (bso.FindProperty("hud").objectReferenceValue as RectTransform)?.gameObject.SetActive(false);
                        (bso.FindProperty("back").objectReferenceValue as RectTransform)?.gameObject.SetActive(true);
                    }
                    var dock = a.GetComponentInChildren<LobbyDock>(true);
                    if (dock) dock.gameObject.SetActive(false);
                    var shop = Find(a.transform, "cua_hang_san");
                    if (shop) shop.gameObject.SetActive(false);
                }
                foreach (var canvas in holder.GetComponentsInChildren<Canvas>(true).Where(c => c.isRootCanvas))
                {
                    canvas.renderMode = RenderMode.ScreenSpaceCamera;
                    canvas.worldCamera = cam;
                    canvas.planeDistance = 100;
                    var scaler = canvas.GetComponent<CanvasScaler>();
                    if (scaler) scaler.matchWidthOrHeight = (float)size.x / size.y > PokiCanvas.RefW / PokiCanvas.RefH + 0.001f ? 1f : 0f;
                }
                // mây che đảo tắt (soi bản đồ), mây vành giữ
                var fog = h.GetComponentInChildren<HubFog>(true);
                if (fog) fog.gameObject.SetActive(false);
                Canvas.ForceUpdateCanvases();
                foreach (var f in holder.GetComponentsInChildren<AspectRatioFitter>(true))
                {
                    f.SetLayoutHorizontal();
                    f.SetLayoutVertical();
                }
                foreach (var canvas in holder.GetComponentsInChildren<Canvas>(true).Where(c => c.isRootCanvas))
                    LayoutRebuilder.ForceRebuildLayoutImmediate((RectTransform)canvas.transform);
                Canvas.ForceUpdateCanvases();
                // vùng cắt hai bên của khung bản đồ như NotchBleed lúc chạy
                var khung = Find(h.transform, "khung_anh");
                var mask = khung ? khung.GetComponent<RectMask2D>() : null;
                if (mask && !tag.StartsWith("truoc")) // nhãn truoc*: như bản cũ (chưa nới) để so
                {
                    NotchBleed.Sides((RectTransform)khung, out float l, out float r);
                    var p = mask.padding;
                    p.x = -l;
                    p.z = -r;
                    mask.padding = p;
                }
                Canvas.ForceUpdateCanvases();
                foreach (var t in holder.GetComponentsInChildren<TextMeshProUGUI>(true)) t.ForceMeshUpdate();
                cam.Render();
                var prev = RenderTexture.active;
                RenderTexture.active = rt;
                var tex = new Texture2D(size.x, size.y, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, size.x, size.y), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                File.WriteAllBytes(Path.Combine(Dir, $"{tag}_{size.x}x{size.y}.png"), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
            }
            catch (Exception e)
            {
                Debug.LogError("[Máy tính bảng] chụp " + size + ": " + e);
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
            var build = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/may_tinh_bang_build.flag"));
            if (File.Exists(build))
            {
                File.Delete(build);
                Build();
                return;
            }
            var farm = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/may_tinh_bang_farm.flag"));
            if (File.Exists(farm))
            {
                File.Delete(farm);
                BuildFarm();
                return;
            }
            var shot = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/may_tinh_bang_preview.flag"));
            if (!File.Exists(shot)) return;
            string tag = File.ReadAllText(shot).Trim();
            File.Delete(shot);
            Shoot(string.IsNullOrEmpty(tag) ? "xem" : tag);
        }
    }
}
