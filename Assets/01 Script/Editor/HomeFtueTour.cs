// Thử FTUE Nhà kỹ (đang Play, 2026-11-29; GD_Claude/25_FTUE.md chặng G). Dựng lại Nhà mới (bố cục đầu: Nhà chính, ruộng, vườn, xưởng gỗ,
// kho), rút hết tướng, cờ hướng dẫn: chuỗi bắt buộc và C22–C24, G3 xong. Rồi đi lần lượt:
//   G4a chạm Ruộng rau → G4b Giao tướng → G4c chọn tướng → G4r thanh tài nguyên;
//   G5 bong bóng → G5g gỗ → G5q quặng → G5b bánh → G5e / G5s / G5c đá, câu cá → G7a/b nâng Nhà chính (xong ngay bằng cheat) →
//   G6a/b/c đặt công trình mới của Nhà cấp 2 → G6p lời tác dụng → G9 chế độ xây → G9d tab Trang trí → G9l lát ô → G8 ô rừng →
//   G5r tướng nghỉ → G5k kho đầy; rồi thử các nút cheat Nhà của SRDebugger (gọi qua reflection).
// Mỗi bước chụp Temp/PokiShots/4xx_nha_<mã>.png; bước khác chen vào lúc chờ thì chụp rồi chạm qua. Xong trả lại bản lưu như trước khi thử.
using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Reflection;
using PokiClash.Core;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class HomeFtueTour
    {
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
        static int shot;
        static HomeScene home;
        static readonly System.Text.StringBuilder log = new System.Text.StringBuilder();

        [MenuItem("PokiClash/Thử/Nhà và side meta/Nhà: FTUE kỹ G4–G9 + cheat tài nguyên (đang Play)", priority = 126)]
        static void Run()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[Thử FTUE Nhà] Bấm Play trước");
                return;
            }
            App.I.StartCoroutine(Tour());
        }

        static void L(string m)
        {
            log.AppendLine(m);
            Debug.Log("[Thử FTUE Nhà] " + m);
        }

        static IEnumerator Tour()
        {
            shot = 400;
            log.Clear();
            var path = App.Save.FilePath;
            string backup = File.Exists(path) ? File.ReadAllText(path) : null;
            try
            {
                var s = App.Save.Data;
                var d = App.Data;
                double now = PokiClash.Game.SaveService.Now();
                foreach (var h in d.Heroes.Take(6)) s.Hero(h.id).owned = true;
                if (s.level < 12) s.level = 12;
                if (PokiClash.Core.Progress.TotalCleared(s) < Home.OpenStages) s.zones[0] = Math.Max(s.zones[0], Home.OpenStages);
                s.home = null;
                s.farm = null;
                Home.Of(s, d, now);
                var hs = s.home;
                foreach (var b in hs.buildings)
                foreach (var sl in b.slots)
                {
                    sl.hero = null;
                    sl.stock = 0;
                }
                hs.rest.Clear();
                hs.wood = hs.ore = 0;
                hs.bread = 0;
                Tutorial.Begin(s);
                Tutorial.MarkAll(s, Tutorial.Free, Tutorial.HomeNews, Tutorial.HomeGo, Tutorial.HomeMain, Tutorial.HomeFarm, Tutorial.HomeWood,
                    Tutorial.TreePlaced, Tutorial.TreeBuild, Tutorial.TreeTray, Tutorial.TreeSpot, Tutorial.TreeTap, Tutorial.TreeSeed);
                s.settings.hints = true;
                App.Save.Save();
                L($"Nhà mới: {string.Join(", ", hs.buildings.Select(b => b.def))}; cấp {s.level}");
                foreach (var df in d.Cfg.home.buildings.Where(x => x.kind != "deco"))
                    L($"  tác dụng {df.id}: {Tutorial.Purpose(d.Cfg, df)}");

                App.Router.Go(SceneIds.Home);
                float t0 = Time.realtimeSinceStartup;
                while ((App.Router.Busy || App.Router.Current != SceneIds.Home) && Time.realtimeSinceStartup - t0 < 30) yield return null;
                yield return new WaitForSecondsRealtime(4f);
                home = Object.FindAnyObjectByType<HomeScene>();
                if (!home)
                {
                    L("KHÔNG thấy màn Nhà");
                    yield break;
                }

                // ---- G4 (chuỗi bắt buộc) ----
                yield return WaitFor(Tutorial.HireTap);
                TapKey("home.hire");
                yield return WaitFor(Tutorial.HireRing);
                Tap(Tutorial.HireRing);
                yield return WaitFor(Tutorial.HirePick);
                Tap(Tutorial.HirePick);
                yield return new WaitForSecondsRealtime(0.6f);
                var worker = hs.buildings.FirstOrDefault(b => b.slots.Any(sl => sl.hero != null));
                L($"G4 giao tướng: {(worker != null ? worker.def + " ← " + worker.slots.First(sl => sl.hero != null).hero : "CHƯA AI LÀM")}, cờ g4 {Tutorial.Done(s, Tutorial.HomeHire)}");
                yield return WaitFor(Tutorial.HomeRes);
                Tap(Tutorial.HomeRes);
                L($"Đã đi hết Nhà của chuỗi: {Tutorial.HomeToured(s)}");

                // ---- G5 bong bóng ----
                if (worker != null)
                {
                    worker.slots.First(sl => sl.hero != null).stock = 3;
                    home.Refresh();
                }
                yield return WaitFor(Tutorial.Collect);
                int balls0 = s.balls;
                Tap(Tutorial.Collect);
                yield return new WaitForSecondsRealtime(0.6f);
                L($"G5 thu bong bóng: bi {balls0} → {s.balls}");

                // ---- G5g / G5q / G5b ----
                hs.wood = 30;
                yield return WaitFor(Tutorial.ResWood);
                Tap(Tutorial.ResWood);
                hs.ore = 10;
                yield return WaitFor(Tutorial.ResOre);
                Tap(Tutorial.ResOre);
                hs.bread = 3;
                yield return WaitFor(Tutorial.ResBread);
                Tap(Tutorial.ResBread);

                // ---- G5e / G5s / G5c ----
                foreach (var (field, id) in new[] { ("gotEvo", Tutorial.GotEvo), ("gotStones", Tutorial.GotStones), ("gotFish", Tutorial.GotFish) })
                {
                    typeof(HomeScene).GetField(field, Any).SetValue(home, true);
                    yield return WaitFor(id);
                    Tap(id);
                }

                // ---- G7 nâng Nhà chính ----
                hs.wood = 100;
                yield return WaitFor(Tutorial.MainTap);
                TapKey("home.main");
                yield return WaitFor(Tutorial.MainRing);
                Tap(Tutorial.MainRing);
                yield return new WaitForSecondsRealtime(0.5f);
                var main = Home.Main(hs);
                L($"G7 nâng Nhà chính: việc {main.job} (2 = đang nâng), cờ g7 {Tutorial.Done(s, Tutorial.MainUp)}");
                Cheat("PokiHomeFinish");
                yield return new WaitForSecondsRealtime(0.5f);
                L($"cheat xong ngay: Nhà chính cấp {main.level}, việc {main.job}");

                // ---- G6 công trình mới của Nhà cấp 2 ----
                hs.wood = 300;
                home.Refresh();
                yield return WaitFor(Tutorial.UnlockBuild);
                Tap(Tutorial.UnlockBuild);
                // chạm giả của lớp phủ trúng vỏ HomeRingButton (không có việc), nút thật là SketchButton bên trong: vào chế độ xây như người chơi bấm
                if (Convert.ToInt32(typeof(HomeScene).GetField("mode", Any).GetValue(home)) != 1)
                    typeof(HomeScene).GetMethod("SetMode", Any).Invoke(home, new[] { Enum.ToObject(typeof(HomeScene).GetNestedType("Mode", Any), 1) });
                yield return WaitFor(Tutorial.UnlockTray);
                Tap(Tutorial.UnlockTray);
                yield return WaitFor(Tutorial.UnlockSpot);
                string def = (string)typeof(HomeScene).GetField("ghostDef", Any).GetValue(home);
                typeof(HomeScene).GetMethod("PlaceGhost", Any).Invoke(home, null);
                yield return new WaitForSecondsRealtime(0.4f);
                L($"G6 đặt {def}: có {Home.CountOf(hs, def)}, cờ g6_2 {Tutorial.Done(s, Tutorial.UnlockDone(2))}");
                yield return WaitFor(Tutorial.Placed(def));
                Tap(Tutorial.Placed(def));

                // ---- G9 chế độ xây, tab Trang trí, lát ô ----
                yield return WaitFor(Tutorial.BuildMode);
                Tap(Tutorial.BuildMode);
                var tabs = (PokiClash.UI.SketchButton[])typeof(HomeScene).GetField("tabs", Any).GetValue(home);
                if (tabs != null && tabs.Length > 3 && tabs[3]) tabs[3].SimulateClick();
                yield return WaitFor(Tutorial.DecoTab);
                Tap(Tutorial.DecoTab);
                var modeType = typeof(HomeScene).GetNestedType("Mode", Any);
                var setMode = typeof(HomeScene).GetMethod("SetMode", Any);
                setMode.Invoke(home, new[] { Enum.ToObject(modeType, 2) }); // lát ô
                yield return WaitFor(Tutorial.PaintMode);
                Tap(Tutorial.PaintMode);
                int tx = 22, ty = 26; // ô lát trống trong khoảnh đầu (như HomeTests.LatO_DatCatNuoc_MepTheoHangXom)
                double w0 = hs.wood;
                var pe = Home.Paint(s, d, tx, ty, "stone");
                L($"lát đường đá ô ({tx},{ty}): {pe}, gỗ {w0} → {hs.wood}, quặng còn {hs.ore}");
                setMode.Invoke(home, new[] { Enum.ToObject(modeType, 0) });

                // ---- G8 ô rừng ----
                yield return WaitFor(Tutorial.Lot, 14);
                Tap(Tutorial.Lot);

                // ---- G5r tướng nghỉ ----
                var resting = d.Heroes.Select(x => x.id).FirstOrDefault(id => Home.Free(s, hs, id, PokiClash.Game.SaveService.Now()));
                if (resting != null)
                {
                    hs.rest[resting] = PokiClash.Game.SaveService.Now() + 30 * 60000.0;
                    home.Refresh();
                }
                yield return WaitFor(Tutorial.Rest);
                Tap(Tutorial.Rest);

                // ---- G5k kho đầy ----
                hs.wood = Home.WoodCap(hs, d.Cfg);
                home.Refresh();
                yield return WaitFor(Tutorial.StoreFull);
                Tap(Tutorial.StoreFull);

                // ---- cheat SRDebugger ----
                hs.wood = hs.ore = 0;
                hs.bread = 0;
                int evo0 = s.evoStones, st0 = s.potentialStones;
                foreach (var m in new[] { "PokiWood100", "PokiWood1000", "PokiOre100", "PokiOre1000", "PokiBreadFull", "PokiEvo10", "PokiEvo100", "PokiStones10", "PokiStones100" })
                    Cheat(m);
                L($"cheat: gỗ {hs.wood} (chờ 1100), quặng {hs.ore} (chờ 1100), bánh {hs.bread} (chờ {d.Cfg.home.breadCap}), đá tiến hóa +{s.evoStones - evo0} (chờ 110), đá tiềm năng +{s.potentialStones - st0} (chờ 110)");
                var w = hs.buildings.FirstOrDefault(b => b.slots.Any(sl => sl.hero != null));
                double stock0 = w != null ? w.slots.Sum(sl => sl.stock) : -1;
                Cheat("PokiHomeHour");
                double stock1 = w != null ? w.slots.Sum(sl => sl.stock) : -1;
                L($"cheat tua 1 giờ: đồ chờ thu ở {w?.def} {stock0:0.##} → {stock1:0.##}");
                yield return new WaitForSecondsRealtime(0.5f);
                yield return Shot("cheat");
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
                File.WriteAllText(Path.Combine(PlayTour.ShotDir, "nha_ftue_nhat_ky.txt"), log.ToString());
            }
            App.Router.Go(SceneIds.Hub);
            Debug.Log("[Thử FTUE Nhà] Xong, nhật ký Temp/PokiShots/nha_ftue_nhat_ky.txt");
        }

        // chờ bước id hiện (tối đa secs giây); bước khác chen vào thì chụp rồi chạm qua
        static IEnumerator WaitFor(string id, float secs = 10)
        {
            float t0 = Time.realtimeSinceStartup;
            string other = null;
            while (Time.realtimeSinceStartup - t0 < secs)
            {
                var ov = GuideOverlay.I;
                string cur = ov ? ov.ShownId : null;
                if (cur == id) break;
                if (cur != null && cur != other)
                {
                    other = cur;
                    yield return new WaitForSecondsRealtime(0.8f);
                    if (ov.ShownId == cur)
                    {
                        yield return Shot(cur);
                        L($"  (chen) bước {cur} hiện, chạm qua");
                        ov.DebugTap();
                    }
                }
                yield return null;
            }
            bool ok = GuideOverlay.I && GuideOverlay.I.ShownId == id;
            L($"Bước {id}: {(ok ? "hiện" : "KHÔNG hiện")} ({(GuideOverlay.I ? GuideOverlay.I.DebugState : "-")})");
            if (!ok) yield break;
            yield return new WaitForSecondsRealtime(0.9f); // nét khoanh vẽ xong, máy lướt tới
            yield return Shot(id);
        }

        static void Tap(string id)
        {
            if (GuideOverlay.I && GuideOverlay.I.ShownId == id) GuideOverlay.I.DebugTap();
        }

        // chạm giữa phần dưới vật đang khoanh qua OnTap của màn (như ngón tay chạm bản đồ), rồi bỏ bước đang hiện
        static void TapKey(string key)
        {
            var t = Guide.Target(key);
            if (!t || !home) return;
            var r = (Rect)typeof(HomeScene).GetMethod("ViewRect", Any).Invoke(null, new object[] { t });
            typeof(HomeScene).GetMethod("OnTap", Any).Invoke(home, new object[] { new Vector2(r.center.x, r.yMin + r.height * 0.7f) });
        }

        // nút cheat của SRDebugger (Assembly-CSharp): SROptions.Current.<tên>()
        static void Cheat(string method)
        {
            var type = AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType("SROptions")).FirstOrDefault(x => x != null);
            var cur = type?.GetProperty("Current", Any)?.GetValue(null);
            var m = type?.GetMethod(method, Any);
            if (cur == null || m == null)
            {
                L($"KHÔNG gọi được cheat {method}");
                return;
            }
            m.Invoke(cur, null);
        }

        static IEnumerator Shot(string name)
        {
            yield return new WaitForEndOfFrame();
            Directory.CreateDirectory(PlayTour.ShotDir);
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(PlayTour.ShotDir, $"{shot++}_nha_{name}.png"), tex.EncodeToPNG());
            Object.Destroy(tex);
        }
    }
}
