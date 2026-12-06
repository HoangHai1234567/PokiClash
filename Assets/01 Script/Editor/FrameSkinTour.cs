// Tour soi khung UI vẽ tay / nét thẳng (FrameSkin, 2026-12-06): khung 1080 x 1920, chụp từng chỗ hai bản (bật / tắt FrameSkin.Straight, không ghi
// bản lưu): sảnh (ô, hàng nút đáy), cửa hàng mục Miễn phí và Ưu đãi, màn Tướng, Nhà; rồi Sổ tay ở bản nét thẳng cuộn tới dòng "Khung UI nét thẳng".
// Xong trả về như bản lưu. Cờ Temp/frame_skin_tour.flag (Unity không Play: tự vào Play từ Boot, xong tự Stop) hoặc menu
// "PokiClash/Thử/Sảnh/viền ô vẽ tay - nét thẳng (chụp)". Ảnh: Temp/PokiShots/vien_thang/*.png; log "[Viền thẳng]".
using System.Collections;
using System.IO;
using System.Reflection;
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class FrameSkinTour
    {
        static double nextPoll, tourStart;
        static bool stopAfter;
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/frame_skin_tour.flag"));
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/PokiShots/vien_thang"));

        [MenuItem("PokiClash/Thử/Sảnh/viền ô vẽ tay - nét thẳng (chụp)")]
        static void Run()
        {
            if (EditorApplication.isPlaying)
            {
                if (App.I != null) App.I.StartCoroutine(Tour());
                return;
            }
            File.WriteAllText(Flag, "menu");
        }

        [InitializeOnLoadMethod]
        static void Hook() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            if (!EditorApplication.isPlayingOrWillChangePlaymode)
            {
                if (!File.Exists(Flag)) return;
                File.Delete(Flag);
                SessionState.SetBool("FrameSkinTour", true);
                tourStart = EditorApplication.timeSinceStartup;
                NuocFxMenu.PlayTuBoot();
                return;
            }
            if (tourStart > 0 && EditorApplication.timeSinceStartup - tourStart > 300)
            {
                Debug.LogWarning("[Viền thẳng] Tour quá 300 giây: dừng Play.");
                tourStart = 0;
                EditorApplication.isPlaying = false;
                return;
            }
            if (EditorApplication.isPlaying && SessionState.GetBool("FrameSkinTour", false) && App.I != null && App.Router != null && App.Router.CurrentRoot != null)
            {
                SessionState.SetBool("FrameSkinTour", false);
                Application.runInBackground = true;
                stopAfter = true;
                BootTitle.Dismiss();
                App.I.StartCoroutine(Tour());
            }
        }

        static IEnumerator Shot(string name)
        {
            yield return new WaitForEndOfFrame();
            Directory.CreateDirectory(Dir);
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(Dir, name + ".png"), tex.EncodeToPNG());
            Object.Destroy(tex);
            Debug.Log("[Viền thẳng] chụp " + name);
        }

        static IEnumerator Go(string id)
        {
            if (App.Router.Current != id) App.Router.Go(id);
            float t0 = Time.realtimeSinceStartup;
            while ((App.Router.Current != id || App.Router.Busy) && Time.realtimeSinceStartup - t0 < 25) yield return null;
            yield return new WaitForSecondsRealtime(2.5f);
            App.Modals.CloseAll();
            yield return new WaitForSecondsRealtime(0.5f);
        }

        static IEnumerator Both(string name)
        {
            FrameSkin.Straight = false;
            yield return new WaitForSecondsRealtime(0.4f);
            yield return Shot(name + "_ve_tay");
            FrameSkin.Straight = true;
            yield return new WaitForSecondsRealtime(0.4f);
            yield return Shot(name + "_net_thang");
        }

        static IEnumerator Shop(string section, string name)
        {
            FrameSkin.Straight = false;
            ShopPage.Open(section);
            yield return new WaitForSecondsRealtime(2.5f);
            yield return Both(name);
            App.Modals.CloseAll();
            yield return new WaitForSecondsRealtime(0.5f);
        }

        static IEnumerator Tour()
        {
            bool tut = Tutorial.Off;
            Tutorial.Off = true;
            bool saved = FrameSkin.Straight;
            var gv = typeof(Editor).Assembly.GetType("UnityEditor.GameView");
            var win = gv != null ? EditorWindow.GetWindow(gv) : null;
            var idx = gv?.GetProperty("selectedSizeIndex", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            object orig = win && idx != null ? idx.GetValue(win) : null;
            var f = GameViewSizes.Frames[0];
            GameViewSizes.Select(f.x, f.y);

            // mỗi chỗ chụp hai bản: vẽ tay (_ve_tay) rồi nét thẳng (_net_thang)
            yield return Go(SceneIds.Hub);
            yield return Both("sanh");
            yield return Shop("free", "cua_hang_mien_phi");
            yield return Shop("offers", "cua_hang_uu_dai");
            yield return Go(SceneIds.Heroes);
            yield return Both("tuong");
            yield return Go(SceneIds.Home);
            yield return Both("nha");
            FrameSkin.Straight = true;
            yield return Go(SceneIds.Notebook);
            var nb = App.Router.CurrentRoot as NotebookScene;
            if (nb)
            {
                var pf = typeof(NotebookScene).GetField("p", BindingFlags.NonPublic | BindingFlags.Instance);
                var parts = pf?.GetValue(nb);
                var frameT = parts?.GetType().GetField("frameT")?.GetValue(parts) as SakugaToggle;
                var scroll = parts?.GetType().GetField("scroll")?.GetValue(parts) as ScrollRect;
                if (frameT && scroll)
                {
                    Canvas.ForceUpdateCanvases();
                    var content = scroll.content;
                    var vp = scroll.viewport ? scroll.viewport : (RectTransform)scroll.transform;
                    float rowY = -content.InverseTransformPoint(frameT.transform.position).y;
                    float y = Mathf.Clamp(rowY - vp.rect.height * 0.4f, 0, Mathf.Max(0, content.rect.height - vp.rect.height));
                    scroll.StopMovement();
                    content.anchoredPosition = new Vector2(content.anchoredPosition.x, y);
                    yield return new WaitForSecondsRealtime(0.6f);
                }
                else Debug.LogWarning("[Viền thẳng] Sổ tay chưa có công tắc frameT");
            }
            yield return Shot("so_tay_net_thang");

            FrameSkin.Straight = saved;
            Tutorial.Off = tut;
            yield return Go(SceneIds.Hub);
            if (orig != null)
                gv.GetMethod("SizeSelectionCallback", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)?.Invoke(win, new[] { orig, null });
            Debug.Log("[Viền thẳng] Xong tour: " + Dir);
            if (stopAfter)
            {
                stopAfter = false;
                tourStart = 0;
                EditorApplication.isPlaying = false;
            }
        }
    }
}
