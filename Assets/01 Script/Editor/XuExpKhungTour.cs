// Tour soi ba món nét v2 (2026-12-06): thanh EXP sảnh (như bản lưu + cấp tối đa, cấp 37 / 5 giả lập, không ghi bản lưu), lưới thẻ màn Tướng (khung nét đều),
// đồng xu tung lượt Đấu Trường (đặt lớp TranDauTruong lên màn đang đứng, tung hai lần: Bạn, Đối thủ; chụp giữa lúc lật và lúc rơi). Khung
// 1080 x 1920. Cờ Temp/xu_exp_tour.flag (Unity không Play: tự vào Play từ Boot, xong tự Stop) hoặc menu "PokiClash/Thử/Giao diện/Đồng xu,
// thanh EXP, khung thẻ tướng (chụp)". Ảnh: Temp/PokiShots/xu_exp_khung/*.png; log "[Xu EXP khung]".
using System.Collections;
using System.IO;
using System.Reflection;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class XuExpKhungTour
    {
        static double nextPoll, tourStart;
        static bool stopAfter;
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/xu_exp_tour.flag"));
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/PokiShots/xu_exp_khung"));
        const BindingFlags Any = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance;

        [MenuItem("PokiClash/Thử/Giao diện/Đồng xu, thanh EXP, khung thẻ tướng (chụp)")]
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
                SessionState.SetBool("XuExpKhungTour", true);
                tourStart = EditorApplication.timeSinceStartup;
                NuocFxMenu.PlayTuBoot();
                return;
            }
            if (tourStart > 0 && EditorApplication.timeSinceStartup - tourStart > 180)
            {
                Debug.LogWarning("[Xu EXP khung] Tour quá 180 giây: dừng Play.");
                tourStart = 0;
                EditorApplication.isPlaying = false;
                return;
            }
            if (EditorApplication.isPlaying && SessionState.GetBool("XuExpKhungTour", false) && App.I != null && App.Router != null && App.Router.CurrentRoot != null)
            {
                SessionState.SetBool("XuExpKhungTour", false);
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
            Debug.Log("[Xu EXP khung] chụp " + name);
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

        static IEnumerator Wait(float s)
        {
            for (float t = 0; t < s; t += Time.unscaledDeltaTime) yield return null;
        }

        static IEnumerator Tour()
        {
            bool tut = Tutorial.Off;
            Tutorial.Off = true;
            var gv = typeof(Editor).Assembly.GetType("UnityEditor.GameView");
            var win = gv != null ? EditorWindow.GetWindow(gv) : null;
            var idx = gv?.GetProperty("selectedSizeIndex", Any);
            object orig = win && idx != null ? idx.GetValue(win) : null;
            var f = GameViewSizes.Frames[0];
            GameViewSizes.Select(f.x, f.y);

            // sảnh: thanh EXP như bản lưu, rồi giả lập cấp tối đa (bản sao SaveData, không ghi)
            yield return Go(SceneIds.Hub);
            yield return Shot("sanh_exp");
            var bars = Object.FindFirstObjectByType<TopBars>();
            var expBar = typeof(TopBars).GetMethod("ExpBar", Any);
            if (bars && expBar != null && App.Data != null)
            {
                var cfg = App.Data.Cfg;
                var num = typeof(TopBars).GetField("levelStarText", Any)?.GetValue(bars) as TextMeshProUGUI;
                var fake = new SaveData { level = cfg.maxLevel, exp = 0 };
                expBar.Invoke(bars, new object[] { fake, cfg, 1f });
                if (num) num.text = cfg.maxLevel.ToString();
                yield return new WaitForSecondsRealtime(0.3f);
                yield return Shot("sanh_exp_toi_da");
                foreach (var (lv, p) in new[] { (37, 0.42f), (5, 0.04f) })
                {
                    fake = new SaveData { level = lv, exp = Mathf.RoundToInt(p * PokiClash.Core.Progress.ExpToNext(lv, cfg)) };
                    expBar.Invoke(bars, new object[] { fake, cfg, p });
                    if (num) num.text = lv.ToString();
                    yield return new WaitForSecondsRealtime(0.3f);
                    yield return Shot("sanh_exp_cap_" + lv);
                }
            }
            else Debug.LogWarning("[Xu EXP khung] Không thấy TopBars / ExpBar");

            // màn Tướng: lưới thẻ
            yield return Go(SceneIds.Heroes);
            yield return Shot("tuong_luoi");

            // đồng xu: lớp TranDauTruong trên màn đang đứng
            // lớp phủ: Canvas gốc vẽ trên cùng (màn đang đứng có thể không nằm dưới RectTransform)
            RectTransform host = null;
            int best = int.MinValue;
            foreach (var cv in Object.FindObjectsByType<Canvas>(FindObjectsSortMode.None))
                if (cv.isRootCanvas && cv.isActiveAndEnabled && cv.renderMode != RenderMode.WorldSpace && cv.sortingOrder > best)
                {
                    best = cv.sortingOrder;
                    host = (RectTransform)cv.transform;
                }
            var hud = host ? ArenaBattleHud.Spawn(host) : null;
            if (hud)
            {
                for (int first = 0; first < 2; first++)
                {
                    hud.StartCoroutine(hud.Coin(first, 1));
                    yield return Wait(0.2f + 0.75f);
                    yield return Shot("xu_lat_" + first);
                    yield return Wait(1.15f);
                    yield return Shot("xu_roi_" + first);
                    yield return Wait(2f);
                }
                Object.Destroy(hud.gameObject);
            }
            else Debug.LogWarning("[Xu EXP khung] Không đặt được lớp TranDauTruong (host " + (host ? host.name : "null") + ")");

            // máy bi: vòng toả khi bi chạm u lồi đỉnh máy và lọt cốc quà (người dùng 2026-12-06), gọi thẳng hiệu ứng rồi chụp ba nhịp
            yield return Go(SceneIds.Machine);
            var mb = Object.FindFirstObjectByType<MachineBoard>();
            if (mb && mb.Board != null)
            {
                var bd = mb.Board;
                yield return Shot("may_bi_truoc");
                foreach (var (ten, cho) in new[] { ("dau", 0.06f), ("giua", 0.18f), ("cuoi", 0.32f) })
                {
                    if (bd.topPeg >= 0) mb.Flash(bd.topPeg);
                    if (bd.cups.Count > 0) mb.CupFx(bd.cups[0].x, bd.cups[0].y);
                    yield return Wait(cho);
                    yield return Shot("may_bi_vong_" + ten);
                    yield return Wait(0.8f);
                }
            }
            else Debug.LogWarning("[Xu EXP khung] Không thấy MachineBoard");

            Tutorial.Off = tut;
            yield return Go(SceneIds.Hub);
            if (orig != null)
                gv.GetMethod("SizeSelectionCallback", Any)?.Invoke(win, new[] { orig, null });
            Debug.Log("[Xu EXP khung] Xong tour: " + Dir);
            if (stopAfter)
            {
                stopAfter = false;
                tourStart = 0;
                EditorApplication.isPlaying = false;
            }
        }
    }
}
