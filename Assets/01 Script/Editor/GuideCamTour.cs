// Thử dời cam tới chỗ khoanh (GuideOverlay, người dùng 2026-12-01), đang Play: xoá cờ hướng dẫn Đảo Đấu Trường, ra đảo; gà MC dẫn (chào →
// khoanh Đấu trường → khoanh Sân tập → ép vào Đấu trường). Mỗi bước: ghi độ dời lớp bản đồ (HubPan) và chỗ khoanh có nằm trọn trong màn
// không, lúc vừa mở (đang lướt) và 1,3 giây sau (tới nơi); chụp Temp/PokiShots/5xx_cam_<mã>_{luot,toi}.png. Bước ép cuối không chạm (khỏi
// vào sân). Xong trả lại bản lưu như trước khi thử, về sảnh. Nhật ký: Temp/PokiShots/cam_nhat_ky.txt.
using System.Collections;
using System.IO;
using System.Reflection;
using PokiClash.Core;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class GuideCamTour
    {
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        static int shot;
        static readonly System.Text.StringBuilder log = new System.Text.StringBuilder();

        [MenuItem("PokiClash/Thử/Đảo Đấu Trường/Hướng dẫn: dời cam tới chỗ khoanh (đang Play)", priority = 162)]
        static void Run()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[Thử dời cam] Bấm Play trước");
                return;
            }
            App.I.StartCoroutine(Tour());
        }

        static void L(string m)
        {
            log.AppendLine(m);
            Debug.Log("[Thử dời cam] " + m);
        }

        static IEnumerator Tour()
        {
            shot = 500;
            log.Clear();
            var path = App.Save.FilePath;
            string backup = File.Exists(path) ? File.ReadAllText(path) : null;
            try
            {
                var s = App.Save.Data;
                ArenaGuide.Restart(s);
                Tutorial.Mark(s, "h_arena");
                s.settings.hints = true;
                Tutorial.Off = false;
                App.Save.Save();
                App.Router.Go(SceneIds.Arena);
                float t0 = Time.realtimeSinceStartup;
                while ((App.Router.Busy || App.Router.Current != SceneIds.Arena) && Time.realtimeSinceStartup - t0 < 30) yield return null;
                var scene = Object.FindAnyObjectByType<ArenaScene>();
                var pan = scene ? scene.GetComponentInChildren<HubPan>(true) : null;
                var layer = pan ? typeof(HubPan).GetField("target", Any)?.GetValue(pan) as RectTransform : null;
                L($"Vào đảo: {(scene ? "có" : "KHÔNG có")} màn, bản đồ {(layer ? layer.anchoredPosition.ToString() : "-")}");
                string last = null;
                t0 = Time.realtimeSinceStartup;
                while (Time.realtimeSinceStartup - t0 < 60)
                {
                    var ov = GuideOverlay.I;
                    string id = ov ? ov.ShownId : null;
                    if (id == null || id == last)
                    {
                        yield return null;
                        continue;
                    }
                    last = id;
                    string key = KeyOf(ov);
                    var t = Guide.Target(key);
                    L($"Bước {id} (khoá {key ?? "-"}): lúc mở bản đồ {Pos(layer)}, chỗ khoanh {InView(t)}");
                    yield return Shot(id + "_luot");
                    yield return new WaitForSecondsRealtime(1.3f);
                    if (ov.ShownId != id)
                    {
                        L($"  bước {id} đã tắt trước khi chụp lần hai ({ov.DebugState})");
                        continue;
                    }
                    L($"  tới nơi: bản đồ {Pos(layer)}, chỗ khoanh {InView(t)}");
                    yield return Shot(id + "_toi");
                    if (id == ArenaGuide.EnterGo) break;
                    ov.DebugTap();
                }
                L(last == ArenaGuide.EnterGo ? "Tới bước ép vào Đấu trường: dừng." : $"Hết giờ, bước cuối thấy: {last ?? "-"}");
                Guide.Cancel(ArenaGuide.EnterGo);
            }
            finally
            {
                if (backup != null)
                {
                    File.WriteAllText(path, backup);
                    App.Save.Load();
                    App.Bars.Refresh();
                    L("Đã trả lại bản lưu như trước khi thử.");
                }
                Directory.CreateDirectory(PlayTour.ShotDir);
                File.WriteAllText(Path.Combine(PlayTour.ShotDir, "cam_nhat_ky.txt"), log.ToString());
            }
            App.Router.Go(SceneIds.Hub);
            Debug.Log("[Thử dời cam] Xong, nhật ký Temp/PokiShots/cam_nhat_ky.txt");
        }

        static string KeyOf(GuideOverlay ov)
        {
            var cur = typeof(GuideOverlay).GetField("cur", Any)?.GetValue(ov) as GuideOverlay.Req;
            return cur?.key;
        }

        static string Pos(RectTransform layer) => layer ? layer.anchoredPosition.ToString("0") : "-";

        // chỗ khoanh trên màn: toạ độ màn hình của khung, có nằm trọn trong màn không
        static string InView(RectTransform t)
        {
            if (!t) return "không có";
            var c = t.GetComponentInParent<Canvas>();
            if (c) c = c.rootCanvas;
            Camera cam = !c || c.renderMode == RenderMode.ScreenSpaceOverlay ? null : c.worldCamera ? c.worldCamera : PokiCanvas.UiCamera;
            var w = new Vector3[4];
            t.GetWorldCorners(w);
            Vector2 lo = new Vector2(float.MaxValue, float.MaxValue), hi = new Vector2(float.MinValue, float.MinValue);
            foreach (var p in w)
            {
                var sp = RectTransformUtility.WorldToScreenPoint(cam, p);
                lo = Vector2.Min(lo, sp);
                hi = Vector2.Max(hi, sp);
            }
            bool inside = lo.x >= 0 && lo.y >= 0 && hi.x <= Screen.width && hi.y <= Screen.height;
            var mid = (lo + hi) * 0.5f;
            return $"giữa ({mid.x:0}, {mid.y:0}) / màn {Screen.width}x{Screen.height}: {(inside ? "trong màn" : "NGOÀI màn")}";
        }

        static IEnumerator Shot(string name)
        {
            yield return new WaitForEndOfFrame();
            Directory.CreateDirectory(PlayTour.ShotDir);
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(PlayTour.ShotDir, $"{shot++}_cam_{name}.png"), tex.EncodeToPNG());
            Object.Destroy(tex);
        }
    }
}
