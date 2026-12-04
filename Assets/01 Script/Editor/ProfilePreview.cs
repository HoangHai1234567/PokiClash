// Chụp xem trước KHÔNG Play màn hồ sơ người chơi (Dialogs/HoSo, bản tối người dùng 2026-12-04: "thiết kế lại profile background ít chi
// tiết đi, phối màu tối, làm nổi bật banner và các tướng cùng các chỉ số lên"). Dựng bản sao prefab trong scene xem trước riêng, điền số
// mẫu (tên, cấp, 5 chỉ số, 5 đảo, banner đầu tiên trong PlayerBanners), vẽ ra RenderTexture 1080 x 2340 (máy dài) và 1080 x 1920.
// Tướng trên bục dựng lúc chạy nên không có: ảnh chỉ để soi nền, vành, ô số.
// Menu "PokiClash/Thử/Hồ sơ: chụp xem trước (không Play)". Ảnh Temp/PokiShots/ho_so/<w>x<h>.png.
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
    public static class ProfilePreview
    {
        const string DialogPath = "Assets/04 Prefabs/Dialogs/HoSo.prefab";
        const string BannerDir = "Assets/03 Art/PlayerBanners/Resources/PlayerBanners";
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "ho_so"));
        static readonly Vector2Int[] Sizes = { new Vector2Int(1080, 2340), new Vector2Int(1080, 1920) };

        [MenuItem("PokiClash/Thử/Hồ sơ: chụp xem trước (không Play)", priority = 163)]
        public static void ShootAll()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(DialogPath);
            if (!prefab)
            {
                Debug.LogWarning("[Hồ sơ xem trước] thiếu prefab " + DialogPath);
                return;
            }
            Directory.CreateDirectory(Dir);
            foreach (var s in Sizes) Shoot(prefab, s);
            Debug.Log("[Hồ sơ xem trước] " + Dir);
        }

        static void Shoot(GameObject prefab, Vector2Int size)
        {
            var rt = new RenderTexture(size.x, size.y, 24);
            var scene = EditorSceneManager.NewPreviewScene();
            var holder = new GameObject("_xem_ho_so");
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
                var cgo = new GameObject("canvas_tam", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
                cgo.transform.SetParent(holder.transform, false);
                var canvas = cgo.GetComponent<Canvas>();
                var sc = cgo.GetComponent<CanvasScaler>();
                sc.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
                sc.referenceResolution = new Vector2(PokiCanvas.RefW, PokiCanvas.RefH);
                sc.matchWidthOrHeight = 0;
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = cam;
                canvas.planeDistance = 100;
                var go = Object.Instantiate(prefab, cgo.transform, false);
                go.SetActive(true);
                Fill(go);
                for (int k = 0; k < 2; k++)
                {
                    Canvas.ForceUpdateCanvases();
                    foreach (var f in go.GetComponentsInChildren<AspectRatioFitter>(true)) f.SendMessage("UpdateRect", SendMessageOptions.DontRequireReceiver);
                    foreach (var t in go.GetComponentsInChildren<TextMeshProUGUI>(true)) t.ForceMeshUpdate();
                }
                cam.Render();
                var prev = RenderTexture.active;
                RenderTexture.active = rt;
                var tex = new Texture2D(size.x, size.y, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, size.x, size.y), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                File.WriteAllBytes(Path.Combine(Dir, $"{size.x}x{size.y}.png"), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
            }
            catch (Exception e)
            {
                Debug.LogError("[Hồ sơ xem trước] " + e);
            }
            finally
            {
                Object.DestroyImmediate(holder);
                EditorSceneManager.ClosePreviewScene(scene);
                rt.Release();
                Object.DestroyImmediate(rt);
            }
        }

        // số mẫu như ảnh người dùng gửi (Profile Lv 163, đủ 5 đảo)
        static void Fill(GameObject go)
        {
            var dlg = go.GetComponent<ProfileDialog>();
            if (!dlg) return;
            var so = new SerializedObject(dlg);
            void T(string path, string text)
            {
                if (so.FindProperty(path)?.objectReferenceValue is TextMeshProUGUI t) t.text = text;
            }
            void Off(string path)
            {
                if (so.FindProperty(path)?.objectReferenceValue is GameObject g) g.SetActive(false);
            }
            T("p.name", "hi");
            T("p.level", "163");
            T("p.teamPower", "666k");
            string[] st = { "cups", "power", "heroes", "badges", "wins" }, val = { "97", "666k", "50/50", "1/50", "19" },
                lab = { "Trophies", "Team power", "Heroes", "Badges", "Wins" };
            for (int i = 0; i < st.Length; i++)
            {
                T($"p.{st[i]}.value", val[i]);
                T($"p.{st[i]}.label", lab[i]);
            }
            T("p.islesTitle", "Conquered 5/5 islands");
            var isles = so.FindProperty("p.isles");
            string[] hues = { "#4aa3ff", "#ff6a3d", "#c9c9d6", "#5fc23a", "#e0b25a" };
            for (int i = 0; isles != null && i < isles.arraySize; i++)
            {
                var e = isles.GetArrayElementAtIndex(i);
                if (e.FindPropertyRelative("text").objectReferenceValue is TextMeshProUGUI tx) tx.text = "70/70";
                if (e.FindPropertyRelative("check").objectReferenceValue is GameObject ck) ck.SetActive(true);
                if (e.FindPropertyRelative("disk").objectReferenceValue is Image disk && ColorUtility.TryParseHtmlString(hues[i % hues.Length], out var c))
                    disk.color = Color.Lerp(c, Color.white, 0.35f);
                if (e.FindPropertyRelative("fill").objectReferenceValue is RectTransform fill) fill.sizeDelta = new Vector2(140, fill.sizeDelta.y);
            }
            var file = Directory.Exists(BannerDir) ? Directory.GetFiles(BannerDir, "*.png").OrderBy(f => f).FirstOrDefault() : null;
            if (so.FindProperty("p.bannerArt")?.objectReferenceValue is Image art && file != null)
            {
                var sp = AssetDatabase.LoadAssetAtPath<Sprite>(file.Replace('\\', '/'));
                if (sp)
                {
                    art.sprite = sp;
                    art.color = Color.white;
                    var fit = art.GetComponent<AspectRatioFitter>();
                    if (fit) fit.aspectRatio = sp.rect.width / sp.rect.height;
                }
            }
            Off("p.bannerPanel");
            Off("p.renamePanel");
            var slots = so.FindProperty("p.slots");
            for (int i = 0; slots != null && i < slots.arraySize; i++)
                if (slots.GetArrayElementAtIndex(i).FindPropertyRelative("portrait").objectReferenceValue is Component pr) pr.gameObject.SetActive(false);
        }
    }
}
