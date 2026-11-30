// Tour chụp Sổ thẻ bản kệ + màn mở thẻ mới (người dùng 2026-11-30 "play thử đi"):
// 1. vào Sổ thẻ, chụp đầu trang và vài chỗ cuộn (kệ Thường → Huyền thoại);
// 2. về sảnh, diễn màn mở thẻ mới 3 thẻ (một thẻ thường, một Hiếm, một Sử thi), chụp lúc bay vào, đang lật, xong; bấm Tiếp;
// 3. diễn 1 thẻ Huyền thoại (to giữa màn), chụp lúc rung trước khi lật và lúc xong; bấm Tiếp;
// 4. diễn 6 thẻ: tách đợt theo bậc (Thường + Khá, Hiếm, Sử thi, Huyền thoại), chụp lúc xong mỗi đợt rồi bấm Tiếp.
// Cờ Temp/mo_the_tour.flag (Unity không Play: tự vào Play, chạy, Stop) hoặc menu khi đang Play. Ảnh Temp/PokiShots/mo_the/, log "[Mở thẻ tour]".
// Sao lưu file bản lưu đầu tour, trả lại trong finally (vào Sổ thẻ có thể đánh dấu bước hướng dẫn).
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class CardUnlockTour
    {
        const string Key = "CardUnlockTour";
        static double nextPoll, tourStart;
        static bool fromFlag;
        static int shot;
        static readonly List<string> log = new List<string>();
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/mo_the_tour.flag"));
        static string Dir => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/PokiShots/mo_the"));

        [MenuItem("PokiClash/Thử/Màn mở thẻ mới + Sổ thẻ: chụp", priority = 150)]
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
                SessionState.SetBool(Key, true);
                tourStart = EditorApplication.timeSinceStartup;
                // vào Play từ cảnh Boot (cảnh đang mở có thể là cảnh con, không có App)
                var boot = AssetDatabase.LoadAssetAtPath<SceneAsset>("Assets/00 Scenes/Boot.unity");
                if (boot) UnityEditor.SceneManagement.EditorSceneManager.playModeStartScene = boot;
                EditorApplication.isPlaying = true;
                return;
            }
            if (EditorApplication.isPlaying && SessionState.GetBool(Key, false)) Application.runInBackground = true; // Unity nằm nền thì vòng game đứng
            if (tourStart > 0 && EditorApplication.timeSinceStartup - tourStart > 300)
            {
                Debug.LogWarning("[Mở thẻ tour] Tour quá 300 giây: dừng Play.");
                tourStart = 0;
                UnityEditor.SceneManagement.EditorSceneManager.playModeStartScene = null;
                EditorApplication.isPlaying = false;
                return;
            }
            if (EditorApplication.isPlaying && SessionState.GetBool(Key, false) && App.I != null && App.Router != null && App.Router.CurrentRoot != null && !App.Booting)
            {
                SessionState.SetBool(Key, false);
                fromFlag = true;
                if (BootTitle.Current) BootTitle.Dismiss();
                App.I.StartCoroutine(Tour());
            }
        }

        static void Note(string s)
        {
            log.Add(s);
            Debug.Log("[Mở thẻ tour] " + s);
        }

        static IEnumerator Until(System.Func<bool> ok, float seconds)
        {
            float t0 = Time.realtimeSinceStartup;
            while (!ok() && Time.realtimeSinceStartup - t0 < seconds) yield return null;
        }

        static IEnumerator Shot(string name, float wait)
        {
            yield return new WaitForSecondsRealtime(wait);
            yield return new WaitForEndOfFrame();
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(Dir, $"{shot++:00}_{name}.jpg"), tex.EncodeToJPG(85));
            Object.Destroy(tex);
        }

        // độ hiện tấm chớp trắng phủ thẻ (0 khi tắt)
        static float FlashA()
        {
            var v = Object.FindAnyObjectByType<CardUnlockView>();
            if (!v) return 0;
            var p = typeof(CardUnlockView).GetField("p", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)?.GetValue(v);
            var f = p?.GetType().GetField("cardFlash")?.GetValue(p) as Image;
            return f && f.gameObject.activeInHierarchy ? f.color.a : 0;
        }

        // một đợt: chờ nút Tiếp hiện, chụp, bấm Tiếp, chờ đợt sau bắt đầu
        static IEnumerator Wave(string name)
        {
            yield return Until(() => NextShown(), 15);
            yield return Shot(name, 0.25f);
            PressNext();
            yield return new WaitForSecondsRealtime(0.45f);
        }

        static bool NextShown()
        {
            var v = Object.FindAnyObjectByType<CardUnlockView>();
            if (!v) return false;
            var p = typeof(CardUnlockView).GetField("p", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)?.GetValue(v);
            var next = p?.GetType().GetField("next")?.GetValue(p) as SketchButton;
            return next && next.gameObject.activeInHierarchy;
        }

        static void PressNext()
        {
            var v = Object.FindAnyObjectByType<CardUnlockView>();
            if (!v) return;
            var p = typeof(CardUnlockView).GetField("p", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)?.GetValue(v);
            var next = p?.GetType().GetField("next")?.GetValue(p) as SketchButton;
            if (next) next.OnPointerClick(null);
        }

        static IEnumerator Tour()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir, "*.jpg")) File.Delete(f);
            shot = 0;
            log.Clear();
            var path = App.Save.FilePath;
            string backup = File.Exists(path) ? File.ReadAllText(path) : null;
            try
            {
                yield return Until(() => !BootTitle.Current && !StoryIntro.Current && App.Modals.Count == 0, 20);
                // 1. Sổ thẻ
                App.Router.Go(SceneIds.Cards);
                yield return Until(() => App.Router.CurrentRoot is CardsScene, 15);
                yield return new WaitForSecondsRealtime(1.5f);
                App.Modals.CloseAll();
                var scroll = App.Router.CurrentRoot.GetComponentInChildren<ScrollRect>(true);
                Note($"Sổ thẻ: {(scroll ? "có" : "KHÔNG có")} ScrollRect, cấp {App.Save.Data.level}");
                float[] at = { 1f, 0.8f, 0.55f, 0.3f, 0f };
                for (int i = 0; i < at.Length; i++)
                {
                    if (scroll)
                    {
                        scroll.StopMovement();
                        scroll.verticalNormalizedPosition = at[i];
                    }
                    yield return Shot($"so_the_{i}", 0.6f);
                }
                // chạm một thẻ úp: không mở chi tiết
                var back = Object.FindObjectsByType<CardBack>(FindObjectsSortMode.None).FirstOrDefault();
                if (back)
                {
                    back.OnPointerClick(null);
                    yield return new WaitForSecondsRealtime(0.4f);
                    Note($"chạm thẻ úp: {(App.Modals.Count == 0 ? "không mở chi tiết (đúng)" : "MỞ CHI TIẾT (sai)")}");
                    yield return Shot("so_the_cham_the_up", 0.1f);
                    App.Modals.CloseAll();
                }

                // 2. về sảnh, màn mở thẻ 3 thẻ
                App.Router.Go(SceneIds.Hub);
                yield return Until(() => App.Router.CurrentRoot is HubScene, 20);
                yield return new WaitForSecondsRealtime(2.5f);
                App.Modals.CloseAll();
                var pool = App.Data.Pool;
                var three = new[] { pool.First(c => c.rarity <= Rarity.Uncommon), pool.First(c => c.rarity == Rarity.Rare), pool.First(c => c.rarity == Rarity.Epic) };
                // 3 thẻ khác bậc: tách 3 đợt (Thường, Hiếm, Sử thi); mỗi đợt chụp lúc đang mở và lúc xong, bấm Tiếp
                CardUnlockView.Play(three);
                Note("3 thẻ: " + string.Join(", ", three.Select(c => $"{c.name} ({c.rarity})")));
                yield return Shot("mo_3_thuong_lac", 0.7f);
                yield return Wave("mo_3_thuong_xong");
                yield return Shot("mo_3_hiem_lac", 1.0f);
                yield return Wave("mo_3_hiem_xong");
                yield return Shot("mo_3_suthi_tu_sang", 0.9f);
                yield return Until(() => FlashA() > 0.6f, 8); // chờ tấm chớp trắng sáng lên (Unity nằm nền chạy chậm, không chụp theo giờ)
                yield return Shot("mo_3_suthi_chop", 0f);
                yield return Wave("mo_3_suthi_xong");
                yield return Until(() => !CardUnlockView.Playing, 5);

                // 3. một thẻ Huyền thoại
                var legend = pool.First(c => c.rarity == Rarity.Legend);
                CardUnlockView.Play(new[] { legend });
                yield return Shot("mo_1_xoay_dau", 0.65f);
                yield return Shot("mo_1_xoay_hut_sang", 0.6f);
                yield return Until(() => FlashA() > 0.6f, 8);
                yield return Shot("mo_1_chop", 0f);
                yield return Wave("mo_1_xong");
                Note($"1 thẻ: {legend.name}");
                yield return Until(() => !CardUnlockView.Playing, 5);

                // 4. sáu thẻ: các đợt nối nhau
                var six = pool.OrderBy(c => c.id.GetHashCode()).Take(6).ToList();
                CardUnlockView.Play(six);
                Note("6 thẻ: " + string.Join(", ", six.Select(c => c.rarity.ToString())));
                for (int w = 0; w < 4 && CardUnlockView.Playing; w++) yield return Wave($"mo_6_dot_{w}");
                yield return Until(() => !CardUnlockView.Playing, 5);
                Note("xong");
            }
            finally
            {
                if (backup != null)
                {
                    File.WriteAllText(path, backup);
                    App.Save.Load();
                    Note(File.ReadAllText(path) == backup ? "đã trả bản lưu cũ (đọc lại khớp)" : "CẢNH BÁO: bản lưu đọc lại không khớp bản sao lưu");
                }
                File.WriteAllLines(Path.Combine(Dir, "log.txt"), log);
                if (fromFlag)
                {
                    fromFlag = false;
                    tourStart = 0;
                    UnityEditor.SceneManagement.EditorSceneManager.playModeStartScene = null;
                    EditorApplication.isPlaying = false;
                }
            }
        }
    }
}
