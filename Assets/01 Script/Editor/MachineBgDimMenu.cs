// Nền tối mờ sau máy bi (người dùng 2026-12-06: "phần máy pachinko cảm giác vẫn chưa tách biệt hẳn so với phần background, tôi nghĩ nên để
// background mờ đi 1 chút"; chọn phủ lớp tối thay vì làm nhoè ảnh nền). Image trơn xanh đêm trong suốt "phu_toi", con cuối của khung nền
// Canvas/Nen/ban_go: đè lên trời / biển / cầu tàu (cả bản ngày / chiều / đêm của MachineDayBg) và lớp động (mây, trăng, sao, sóng, hải âu),
// nằm dưới thân máy, đèn lồng và thanh trên. Không nhận chạm để bí mật cầu tàu (MachinePier) vẫn bấm được.
// Màu hoà trong không gian Linear nên alpha phải cao hơn cảm giác: 0,45 tối đi chừng một phần tư (0,3 chỉ thấy tối nhẹ ~15%).
// Menu "PokiClash/Prefab/Máy bi/nền tối mờ sau máy" sửa prefab Screens/Machine; dựng lại bố cục bản 2 (MachineV2Menu) cũng gọi Apply.
// Menu "PokiClash/Thử/Máy bi/nền tối mờ: chụp so (đang Play)" chụp màn máy bi với vài độ đậm vào Temp/PokiShots/may_mo/ để chọn số.
using System.Collections;
using System.IO;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class MachineBgDimMenu
    {
        const string MachinePath = "Assets/04 Prefabs/Screens/Machine.prefab";
        const string BgPath = "Canvas/Nen/ban_go";
        const string Name = "phu_toi";
        static readonly Color Dim = new Color(0.04f, 0.06f, 0.15f, 0.45f); // xanh đêm; a là độ đậm

        internal static bool Apply(GameObject root)
        {
            var bg = root.transform.Find(BgPath) as RectTransform;
            if (!bg)
            {
                Debug.LogError("[Máy bi] Không thấy " + BgPath + ": chưa phủ nền tối");
                return false;
            }
            var t = bg.Find(Name) as RectTransform;
            if (!t)
            {
                var go = new GameObject(Name, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
                go.transform.SetParent(bg, false);
                t = (RectTransform)go.transform;
            }
            t.Stretch();
            t.localScale = Vector3.one;
            t.SetAsLastSibling();
            var img = t.GetComponent<Image>();
            img.sprite = null; // material để nguyên: menu gộp batch (UiBatchPrefabMenu) đổi sang UIPlain, chạy lại không đè
            img.type = Image.Type.Simple;
            img.color = Dim;
            img.raycastTarget = false;
            return true;
        }

        [MenuItem("PokiClash/Prefab/Máy bi/nền tối mờ sau máy", priority = 67)]
        static void Run()
        {
            var contents = PrefabUtility.LoadPrefabContents(MachinePath);
            try
            {
                if (!Apply(contents)) return;
                PrefabUtility.SaveAsPrefabAsset(contents, MachinePath);
                Debug.Log($"[Máy bi] Đã phủ nền tối mờ sau máy (alpha {Dim.a:0.00})");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        // ---------- chụp so độ đậm (đang Play) ----------

        static string ShotDir => Path.Combine(Application.dataPath, "..", "Temp", "PokiShots", "may_mo");

        [MenuItem("PokiClash/Thử/Máy bi/nền tối mờ: chụp so (đang Play)", priority = 113)]
        static void Tour()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[Máy bi] Bấm Play trước");
                return;
            }
            App.I.StartCoroutine(RunTour());
        }

        static IEnumerator RunTour()
        {
            Directory.CreateDirectory(ShotDir);
            foreach (var f in Directory.GetFiles(ShotDir, "*.png")) File.Delete(f);
            App.Modals.CloseAll();
            App.Router.Go("Machine", null);
            float t0 = Time.realtimeSinceStartup;
            yield return null;
            while ((App.Router.Busy || App.Router.Current != "Machine") && Time.realtimeSinceStartup - t0 < 30) yield return null;
            yield return new WaitForSecondsRealtime(1.5f);
            Image dim = null;
            foreach (var im in Object.FindObjectsByType<Image>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                if (im.name == Name && im.transform.parent && im.transform.parent.name == "ban_go") dim = im;
            if (!dim)
            {
                Debug.LogWarning("[Máy bi] Màn máy bi chưa có lớp " + Name + " (chạy menu \"nền tối mờ sau máy\" trước)");
                yield break;
            }
            var keep = dim.color;
            foreach (float a in new[] { 0f, 0.3f, 0.45f, 0.6f })
            {
                dim.color = new Color(keep.r, keep.g, keep.b, a);
                yield return new WaitForSecondsRealtime(0.2f);
                yield return new WaitForEndOfFrame();
                var tex = ScreenCapture.CaptureScreenshotAsTexture();
                File.WriteAllBytes(Path.Combine(ShotDir, $"may_mo_{a * 100:00}.png"), tex.EncodeToPNG());
                Object.Destroy(tex);
            }
            dim.color = keep;
            Debug.Log($"[Máy bi] Xong: ảnh {Path.GetFullPath(ShotDir)}");
        }
    }
}
