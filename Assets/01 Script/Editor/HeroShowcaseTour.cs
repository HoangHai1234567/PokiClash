// Quay mọi dạng của mọi tướng cho trang xem tướng (người dùng 2026-11-28: "up tất cả tướng lên artifact, có các nút play animation kèm
// vfx chuẩn và sound của từng con"). Dựa trên UltVideoTour (tách khỏi trận lên nền tối, giờ sân cố định), khác ở chỗ:
// - Vào trận MỘT lần (ải 3, con bị đánh là Cua Kìm), rồi đổi tướng bên ta bằng StageView.SetActor(entering) cho từng dạng: clip ra sân
//   của dạng đó có luôn, không phải nạp lại trận.
// - Mỗi dạng quay liền 6 đoạn, giữa các đoạn chạy 1,2 s không chụp cho hạt, rung tắt hẳn:
//   ra_san (ra sân) → dung (đứng 3 s) → danh (đánh thường) → chieu (chiêu mana) → tuyet (tuyệt kỹ) → trung (bị đánh).
//   Đánh / chiêu / tuyệt kỹ diễn đúng như BattlePlayer (EvType.Attack, Innate "skill", Ult): tiếng "whoosh" / "card" / "ult", clip + hiệu
//   ứng của StageView (PreFx, AtkFx, Beam, UltFx, tiếng chiêu SkillSfx), tới lúc trúng (chờ hiệu ứng bay tới như st.Wait(travel)) thì con
//   bị đánh trúng đòn: Hurt + Burst + tiếng trúng (AudioService.Hit). Không số sát thương, không chữ, không khung cắt tuyệt kỹ (UltCutIn).
// - Tiếng: game chạy chậm theo giờ thật lúc quay nên tắt loa (AudioListener 0), đọc AudioService.DebugLog mỗi khung để biết tiếng nào phát
//   ở khung nào, độ to bao nhiêu; ghi vào meta.json. tieng.json: tên tiếng → file gốc. ArtGen/XemTuong/ghep_xem_tuong.py trộn tiếng vào
//   video theo đúng khung.
// - Khung chụp cả màn 1920 × 1080 ra JPG (ghep_xem_tuong.py tự cắt vùng có hình), ArtGen/XemTuong/khung/<tướng>_<dạng>/f_0000.jpg.
// Chạy: cờ Temp/quay_xem_tuong.flag (Unity không Play thì tự vào Play từ Boot, xong tự Stop; nội dung cờ là danh sách mã tướng hoặc
// <mã>_<dạng> cần quay lại, trống = tất cả) hoặc menu "PokiClash/Thử/Tướng/Quay trang xem tướng (mọi dạng, đủ đòn + tiếng)".
// Sao lưu bản lưu đầu tour, trả lại cuối tour. Log "[Xem tướng]", nhật ký ArtGen/XemTuong/nhat_ky.txt.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using System.Threading.Tasks;
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class HeroShowcaseTour
    {
        public const int Fps = 30, GvW = 1920, GvH = 1080, JpgQ = 90;
        static readonly Color Nen = UltVideoTour.Nen;
        const float ShiftDown = 450, EpicQuay = 0.6f, Settle = 1.2f, IdleLen = 3f, Lead = 0.2f, UltLead = 0.4f;
        const string Key = "HeroShowcaseTour", KeyOnly = "HeroShowcaseTourOnly";
        const BindingFlags Any = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance;

        static double nextPoll, tourStart;
        static bool stopAfter, running;
        static RenderTexture rt;
        static Texture2D tex;
        static Isolation curIso; // lớp che của trận đang quay

        static string Root => Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/XemTuong"));
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/quay_xem_tuong.flag"));

        [MenuItem("PokiClash/Thử/Tướng/Quay trang xem tướng (mọi dạng, đủ đòn + tiếng)", priority = 146)]
        static void Menu()
        {
            if (EditorApplication.isPlaying)
            {
                if (App.I != null && !running) App.I.StartCoroutine(Tour(null));
                return;
            }
            File.WriteAllText(Flag, "");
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
                string only = File.ReadAllText(Flag);
                File.Delete(Flag);
                SessionState.SetBool(Key, true);
                SessionState.SetString(KeyOnly, only);
                tourStart = EditorApplication.timeSinceStartup;
                NuocFxMenu.PlayTuBoot();
                return;
            }
            if (tourStart > 0 && EditorApplication.timeSinceStartup - tourStart > 150 * 60)
            {
                Debug.LogWarning("[Xem tướng] Tour quá 150 phút: dừng Play.");
                tourStart = 0;
                EditorApplication.isPlaying = false;
                return;
            }
            if (!EditorApplication.isPlaying || !SessionState.GetBool(Key, false)) return;
            Application.runInBackground = true;
            if (App.I == null || App.Router == null || App.Router.CurrentRoot == null || running) return;
            SessionState.SetBool(Key, false);
            stopAfter = true;
            App.I.StartCoroutine(Tour(SessionState.GetString(KeyOnly, "")));
        }

        struct FormJob
        {
            public HeroDef def;
            public int form, star;
            public string Dir => def.id + "_" + form;
        }

        static IEnumerator Tour(string only)
        {
            running = true;
            var log = new StringBuilder();
            var filter = (only ?? "").Split(new[] { ',', ' ', '\n', '\r', '\t', ';' }, StringSplitOptions.RemoveEmptyEntries);
            var savePath = App.Save.FilePath;
            string backup = File.Exists(savePath) ? File.ReadAllText(savePath) : null;
            var gv = typeof(Editor).Assembly.GetType("UnityEditor.GameView");
            var win = gv != null ? EditorWindow.GetWindow(gv) : null;
            var idx = gv?.GetProperty("selectedSizeIndex", Any);
            object orig = win && idx != null ? idx.GetValue(win) : null;
            Directory.CreateDirectory(Path.Combine(Root, "khung"));
            Note(log, $"Bắt đầu {DateTime.Now:yyyy-MM-dd HH:mm:ss}, Game view cũ #{orig}");
            WriteSounds(log);
            var jobs = new List<FormJob>();
            foreach (var def in App.Data.Heroes)
            {
                if (def == null || def.forms == null || def.forms.Length == 0) continue;
                for (int i = 0; i < def.forms.Length; i++)
                {
                    int star = -1;
                    for (int s = 1; s <= App.Data.Cfg.maxStar && star < 0; s++)
                        if (def.FormIndex(App.Data.Cfg.formStars, s) == i) star = s;
                    if (star < 0) continue;
                    var j = new FormJob { def = def, form = i, star = star };
                    if (filter.Length > 0 && Array.IndexOf(filter, def.id) < 0 && Array.IndexOf(filter, j.Dir) < 0) continue;
                    jobs.Add(j);
                }
            }
            Note(log, $"{jobs.Count} dạng cần quay");
            yield return new WaitForSecondsRealtime(2f);
            try
            {
                if (!GameViewSizes.Select(GvW, GvH)) Note(log, "Không đổi được Game view, quay ở khung đang có");
                yield return new WaitForSecondsRealtime(1.5f);
                Note(log, $"Màn {Screen.width}x{Screen.height}");
                StageView st = null;
                for (int k = 0; k < jobs.Count; k++)
                {
                    // mỗi DẠNG vào trận mới: SetActor lần thứ hai trên cùng một trận làm hiện màn trắng / mặt địch phóng to suốt đoạn đứng
                    // (quay 2026-11-28: mọi dạng thứ hai, thứ ba hỏng, dạng đầu sau khi vào trận luôn sạch). Lớp che dựng MỘT lần mỗi trận:
                    // Restore xoá CanvasGroup đã thêm bằng Destroy (cuối khung mới xoá) nên dựng lại trong cùng khung sẽ dùng nhầm nhóm sắp
                    // bị xoá (thử đầu: dạng thứ hai hiện cả bảng thẻ, dạng thứ ba trắng xoá)
                    {
                        curIso?.Restore();
                        curIso = null;
                        st = null;
                        yield return EnterBattle(jobs[k].def, log, s => st = s);
                        if (st == null) break;
                        curIso = Isolation.Build(st, log, ShiftDown);
                        yield return null;
                    }
                    yield return RunForm(st, jobs[k], log, k + 1, jobs.Count);
                }
            }
            finally
            {
                curIso?.Restore();
                curIso = null;
                Time.captureFramerate = 0;
                StageView.FixedDt = 0;
                AudioListener.volume = 1;
                if (backup != null)
                {
                    File.WriteAllText(savePath, backup);
                    App.Save.Load();
                    Note(log, File.ReadAllText(savePath) == backup ? "Đã trả bản lưu" : "LỖI: bản lưu không khớp bản sao lưu");
                }
                if (orig != null && win)
                    gv.GetMethod("SizeSelectionCallback", Any)?.Invoke(win, new[] { orig, null });
                if (rt)
                {
                    rt.Release();
                    Object.Destroy(rt);
                }
                if (tex) Object.Destroy(tex);
                File.WriteAllText(Path.Combine(Root, "nhat_ky.txt"), log.ToString(), new UTF8Encoding(false));
                running = false;
            }
            App.Router.Go(SceneIds.Hub);
            Debug.Log("[Xem tướng] Xong: " + Root);
            if (stopAfter)
            {
                stopAfter = false;
                tourStart = 0;
                EditorApplication.isPlaying = false;
            }
        }

        static void Note(StringBuilder log, string s)
        {
            log.AppendLine(s);
            Debug.Log("[Xem tướng] " + s);
        }

        // tên tiếng → file gốc (đường dẫn tuyệt đối) của mọi tiếng đã nướng
        static void WriteSounds(StringBuilder log)
        {
            var sb = new StringBuilder("{\n");
            int n = 0;
            if (BakedArt.Current)
                foreach (var c in BakedArt.Current.sfx)
                {
                    if (!c.clip) continue;
                    var p = AssetDatabase.GetAssetPath(c.clip);
                    if (string.IsNullOrEmpty(p)) continue;
                    var abs = Path.GetFullPath(Path.Combine(Application.dataPath, "..", p)).Replace('\\', '/');
                    sb.Append(n++ > 0 ? ",\n" : "").Append("  ").Append(Js(c.name)).Append(": ").Append(Js(abs));
                }
            sb.Append("\n}\n");
            File.WriteAllText(Path.Combine(Root, "tieng.json"), sb.ToString(), new UTF8Encoding(false));
            Note(log, $"tieng.json: {n} tiếng");
        }

        static IEnumerator EnterBattle(HeroDef def, StringBuilder log, Action<StageView> done)
        {
            var s = App.Save.Data;
            var hp = s.Hero(def.id);
            hp.owned = true;
            if (hp.star < 1) hp.star = 1;
            s.team = new List<string> { def.id };
            if (s.level < 7) s.level = 7;
            if (App.Router.Current == SceneIds.Battle)
            {
                App.Router.Go(SceneIds.Hub);
                float h0 = Time.realtimeSinceStartup;
                while ((App.Router.Busy || App.Router.Current == SceneIds.Battle) && Time.realtimeSinceStartup - h0 < 30) yield return null;
                yield return new WaitForSecondsRealtime(0.5f);
            }
            App.Router.Go(SceneIds.Battle, new BattleArgs { stageId = 3 });
            float t0 = Time.realtimeSinceStartup;
            while ((App.Router.Busy || App.Router.Current != SceneIds.Battle) && Time.realtimeSinceStartup - t0 < 30) yield return null;
            yield return new WaitForSecondsRealtime(0.5f);
            var ctl = Object.FindAnyObjectByType<BattleController>();
            var st = Object.FindAnyObjectByType<StageView>();
            if (!ctl || !st)
            {
                Note(log, "Không thấy BattleController hoặc StageView: dừng");
                yield break;
            }
            st.speed = 1;
            t0 = Time.realtimeSinceStartup;
            while (!ctl.WaitingPlayer && Time.realtimeSinceStartup - t0 < 25) yield return null;
            yield return new WaitForSecondsRealtime(0.8f);
            done(st);
        }

        // một lần quay (một dạng): khung, tiếng, các đoạn
        sealed class Rec
        {
            public string dir;
            public int f;
            public Isolation iso;
            public readonly List<Task> tasks = new List<Task>();
            public readonly StringBuilder ev = new StringBuilder();   // tiếng: [khung, "tên", độ to]
            public readonly StringBuilder seg = new StringBuilder();  // đoạn
            int nEv, nSeg;

            // đọc tiếng phát từ khung trước tới giờ; grab = khung này có chụp (không chụp thì bỏ tiếng, đang chờ giữa hai đoạn)
            public void Sounds(bool grab)
            {
                var l = AudioService.DebugLog;
                if (grab)
                    foreach (var e in l)
                    {
                        if (e.Contains("(THIẾU)")) continue;
                        var p = e.Split(' ');
                        if (p.Length < 3) continue;
                        float.TryParse(p[2], NumberStyles.Float, CultureInfo.InvariantCulture, out var v);
                        ev.Append(nEv++ > 0 ? ",\n    " : "    ").Append($"[{f}, {Js(p[1])}, {v.ToString("0.00", CultureInfo.InvariantCulture)}]");
                    }
                l.Clear();
            }

            public IEnumerator Frame(bool grab = true)
            {
                Sounds(grab);
                iso.Apply();
                if (grab)
                {
                    Grab(Path.Combine(dir, $"f_{f:0000}.jpg"), tasks);
                    f++;
                }
                yield return null;
            }

            public void Seg(string k, int a, int b, string extra = "")
            {
                seg.Append(nSeg++ > 0 ? ",\n    " : "    ").Append($"{{\"k\": {Js(k)}, \"a\": {a}, \"b\": {b}{extra}}}");
            }
        }

        static IEnumerator RunForm(StageView st, FormJob j, StringBuilder log, int no, int total)
        {
            var def = j.def;
            var form = def.forms[j.form];
            string dir = Path.Combine(Root, "khung", j.Dir);
            if (Directory.Exists(dir)) Directory.Delete(dir, true);
            Directory.CreateDirectory(dir);
            st.Epic = EpicQuay;
            var r = new Rec { dir = dir, iso = curIso };
            r.iso.Apply();
            Canvas.ForceUpdateCanvases();
            var cam = PokiCanvas.UiCamera ? PokiCanvas.UiCamera : st.GetComponentInParent<Canvas>()?.rootCanvas.worldCamera;
            var area = (RectTransform)st.transform;
            var c = new Vector3[4];
            area.GetWorldCorners(c);
            Vector2 sa = RectTransformUtility.WorldToScreenPoint(cam, c[0]), sb = RectTransformUtility.WorldToScreenPoint(cam, c[2]);
            var info = new StringBuilder();
            Time.captureFramerate = Fps;
            StageView.KhoaGio(1f / Fps);
            AudioListener.volume = 0;
            AudioService.DebugLog.Clear();
            var audio = App.Audio;
            try
            {
                // ra sân: dạng mới thay tướng cũ, clip ra sân (không có clip thì rơi xuống)
                int a0 = r.f;
                st.SetActor(0, def, false, true, j.star);
                yield return r.Frame();
                int cap = Mathf.RoundToInt(5f * Fps);
                while (st.IsEntering(0) && r.f - a0 < cap) yield return r.Frame();
                for (int i = 0; i < Mathf.RoundToInt(0.4f * Fps); i++) yield return r.Frame();
                r.Seg("ra_san", a0, r.f);

                a0 = r.f;
                for (int i = 0; i < Mathf.RoundToInt(IdleLen * Fps); i++) yield return r.Frame();
                r.Seg("dung", a0, r.f);

                // đánh thường (EvType.Attack): whoosh, clip đánh, trúng ngay khung trúng
                yield return Wait(r, Settle);
                yield return Action(r, st, "danh", 6f, 0.7f, () =>
                {
                    audio?.Play("whoosh");
                    var h = st.Play(0, StageView.Attack, () => { });
                    return (h, () => 0f, false);
                });

                // chiêu mana (Innate "skill"): tiếng thẻ; có tia thì clip bắn + Beam (chờ tia bay tới), không thì clip CHIÊU
                yield return Wait(r, Settle);
                bool beam = st.CanBeam(0);
                yield return Action(r, st, "chieu", 9f, 0.9f, () =>
                {
                    audio?.Play("card");
                    float travel = 0;
                    var h = beam ? st.Play(0, StageView.Cast, () => travel = st.Beam(0)) : st.Play(0, StageView.Skill, () => { });
                    return (h, () => travel, false);
                });

                // tuyệt kỹ (EvType.Ult): tiếng ult, (khung cắt bỏ qua) clip CHIÊU + UltFx, chờ hiệu ứng chạm thân, trúng đòn lớn
                yield return Wait(r, Settle);
                yield return Action(r, st, "tuyet", 14f, 1.2f, () =>
                {
                    audio?.Play("ult");
                    float travel = 0;
                    var h = st.Play(0, StageView.Skill, () => travel = st.UltFx(0));
                    return (h, () => travel, true);
                }, UltLead);

                // bị đánh: đòn lớn của con kia trúng tướng ta
                yield return Wait(r, Settle);
                a0 = r.f;
                for (int i = 0; i < Mathf.RoundToInt(Lead * Fps); i++) yield return r.Frame();
                st.Hurt(0, true);
                st.Burst(0, true);
                audio?.Hit(true, st.Power(1));
                for (int i = 0; i < Mathf.RoundToInt(1.4f * Fps); i++) yield return r.Frame();
                r.Seg("trung", a0, r.f);
            }
            finally
            {
                Time.captureFramerate = 0;
                StageView.FixedDt = 0;
                AudioListener.volume = 1;
                try { Task.WaitAll(r.tasks.ToArray()); }
                catch (Exception e) { Note(log, $"{j.Dir}: lỗi ghi khung {e.GetBaseException().Message}"); }
            }
            var meta = new StringBuilder();
            meta.Append("{\n");
            meta.Append($"  \"id\": {Js(def.id)}, \"form\": {j.form}, \"star\": {j.star}, \"forms\": {def.forms.Length},\n");
            meta.Append($"  \"name\": {Js(def.name)}, \"formName\": {Js(form.name)}, \"rig\": {Js(form.aola)},\n");
            meta.Append($"  \"elem\": {Js(def.elem.ToString())}, \"rarity\": {Js(def.rarity.ToString())}, \"title\": {Js(def.title)}, \"line\": {Js(def.line)},\n");
            meta.Append($"  \"fps\": {Fps}, \"frames\": {r.f}, \"screen\": [{Screen.width}, {Screen.height}], \"beam\": {(st.CanBeam(0) ? "true" : "false")},\n");
            meta.Append($"  \"stage\": [{sa.x:0}, {Screen.height - sb.y:0}, {sb.x:0}, {Screen.height - sa.y:0}],\n");
            meta.Append("  \"segs\": [\n").Append(r.seg).Append("\n  ],\n");
            meta.Append("  \"sfx\": [\n").Append(r.ev).Append("\n  ]\n}\n");
            File.WriteAllText(Path.Combine(dir, "meta.json"), meta.ToString(), new UTF8Encoding(false));
            Note(log, $"[{no}/{total}] {j.Dir}: {def.name} dạng {j.form + 1} \"{form.name}\" ({form.aola}), sao {j.star}; {r.f} khung");
        }

        // chạy n khung không chụp (hạt, rung, clip của đoạn trước tắt hẳn)
        static IEnumerator Wait(Rec r, float s)
        {
            for (int i = 0; i < Mathf.RoundToInt(s * Fps); i++) yield return r.Frame(false);
        }

        // một đòn: lead khung đứng, start() phát clip (trả handle, giờ bay tới đích lúc trúng, đòn lớn), tới khung trúng thì chờ hiệu ứng
        // bay tới (st.Wait như BattlePlayer) rồi con bị đánh trúng đòn; xong clip + đuôi tail giây
        static IEnumerator Action(Rec r, StageView st, string key, float cap, float tail,
            Func<(ClipHandle h, Func<float> travel, bool big)> start, float lead = Lead)
        {
            int a0 = r.f;
            for (int i = 0; i < Mathf.RoundToInt(lead * Fps); i++) yield return r.Frame();
            var (h, travel, big) = start();
            int startF = r.f, hitF = -1, impactF = -1, doneF = -1;
            bool hitStarted = false, impacted = false;
            int capF = Mathf.RoundToInt(cap * Fps), tailF = Mathf.RoundToInt(tail * Fps);
            while (r.f - a0 < capF)
            {
                if (!hitStarted && h.hit)
                {
                    hitStarted = true;
                    hitF = r.f;
                    float tr = travel();
                    App.I.StartCoroutine(After(st, tr, () =>
                    {
                        impacted = true;
                        impactF = r.f;
                        float pw = st.Power(0);
                        st.Hurt(1, big);
                        st.Burst(1, big);
                        App.Audio?.Hit(big, pw);
                    }));
                }
                if (doneF < 0 && h.done) doneF = r.f;
                if (doneF >= 0 && impacted && r.f >= Mathf.Max(doneF, impactF) + tailF) break;
                yield return r.Frame();
            }
            r.Seg(key, a0, r.f, $", \"start\": {startF}, \"hit\": {hitF}, \"impact\": {impactF}, \"done\": {doneF}");
        }

        static IEnumerator After(StageView st, float travel, Action a)
        {
            if (travel > 0) yield return st.Wait(travel);
            a();
        }

        static string Js(string s)
        {
            if (s == null) return "null";
            var sb = new StringBuilder("\"");
            foreach (var ch in s)
                switch (ch)
                {
                    case '"': sb.Append("\\\""); break;
                    case '\\': sb.Append("\\\\"); break;
                    case '\n': sb.Append("\\n"); break;
                    case '\r': break;
                    case '\t': sb.Append("\\t"); break;
                    default:
                        if (ch < 0x20) sb.Append($"\\u{(int)ch:x4}");
                        else sb.Append(ch);
                        break;
                }
            return sb.Append('"').ToString();
        }

        // vẽ mọi camera vào RT cỡ màn (camera đầu xoá bằng màu Nen), đọc cả màn, mã hoá JPG ở luồng phụ (như UltVideoTour.Grab)
        static void Grab(string file, List<Task> tasks)
        {
            int w = Screen.width, h = Screen.height;
            if (!rt || rt.width != w || rt.height != h)
            {
                if (rt)
                {
                    rt.Release();
                    Object.Destroy(rt);
                }
                rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32);
            }
            if (!tex || tex.width != w || tex.height != h)
            {
                if (tex) Object.Destroy(tex);
                tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            }
            Canvas.ForceUpdateCanvases();
            var cams = Camera.allCameras;
            Array.Sort(cams, (p, q) => p.depth.CompareTo(q.depth));
            foreach (var c in cams)
                if (c.targetTexture) c.Render();
            var prev = RenderTexture.active;
            bool first = true;
            foreach (var c in cams)
            {
                if (c.targetTexture) continue;
                var flags = c.clearFlags;
                var col = c.backgroundColor;
                if (first)
                {
                    c.clearFlags = CameraClearFlags.SolidColor;
                    c.backgroundColor = Nen;
                }
                c.targetTexture = rt;
                c.Render();
                c.targetTexture = null;
                if (first)
                {
                    c.clearFlags = flags;
                    c.backgroundColor = col;
                    first = false;
                }
            }
            RenderTexture.active = rt;
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0, false);
            RenderTexture.active = prev;
            var bytes = tex.GetRawTextureData<byte>().ToArray();
            uint cw = (uint)w, ch = (uint)h;
            tasks.RemoveAll(t => t.IsCompleted && !t.IsFaulted);
            while (tasks.Count > 24)
            {
                tasks[0].Wait();
                tasks.RemoveAt(0);
            }
            tasks.Add(Task.Run(() => File.WriteAllBytes(file, ImageConversion.EncodeArrayToJPG(bytes, GraphicsFormat.R8G8B8_SRGB, cw, ch, 0, JpgQ))));
        }

        static T Field<T>(object o, string name) where T : class => o.GetType().GetField(name, Any)?.GetValue(o) as T;

        // Tách tướng + hiệu ứng khỏi trận trong lúc quay (chép UltVideoTour.Isolation): Apply gọi mỗi khung, Restore trả như cũ.
        sealed class Isolation
        {
            readonly List<(CanvasGroup cg, float alpha, bool added)> groups = new List<(CanvasGroup, float, bool)>();
            readonly List<Behaviour> offs = new List<Behaviour>();
            readonly List<Renderer> rends = new List<Renderer>();
            RectTransform flash, shift;
            Vector2 fMin, fMax, fSize, fPos, fPivot, shiftOrig, shiftBy;
            Vector3 fScale;

            public static Isolation Build(StageView st, StringBuilder log, float down)
            {
                var iso = new Isolation();
                var keep = new List<Transform>();
                foreach (var n in new[] { "actorLayer", "fxLayer", "hatFloor", "hatBack", "hatFront" })
                {
                    var t = Field<RectTransform>(st, n);
                    if (t) keep.Add(t);
                }
                var flashImg = Field<Image>(st, "flashImg");
                if (flashImg) keep.Add(flashImg.transform);
                var canvas = st.GetComponentInParent<Canvas>();
                var top = canvas ? canvas.rootCanvas.transform : st.transform.root;
                var keepSet = new HashSet<Transform>(keep);
                var path = new HashSet<Transform>();
                foreach (var k in keep)
                    for (var t = k.parent; t != null; t = t.parent)
                    {
                        path.Add(t);
                        if (t == top) break;
                    }
                foreach (var p in path)
                {
                    foreach (Transform c in p)
                        if (!path.Contains(c) && !keepSet.Contains(c)) iso.Hide(c);
                    if (!keepSet.Contains(p)) iso.OffSelf(p);
                }
                foreach (var n in new[] { "sky", "bg" })
                {
                    var g = Field<Image>(st, n);
                    if (g && !keepSet.Contains(g.transform)) iso.Off(g);
                }
                var plates = Field<RectTransform>(st, "plateLayer");
                if (plates && !path.Contains(plates) && !keepSet.Contains(plates)) iso.Hide(plates);
                foreach (var k in keep)
                {
                    foreach (var m in k.GetComponents<RectMask2D>()) iso.Off(m);
                    foreach (var m in k.GetComponents<Mask>()) iso.Off(m);
                }
                foreach (var c in Object.FindObjectsByType<Canvas>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
                    if (c.isRootCanvas && c.transform != top && c.enabled && c.renderMode != RenderMode.ScreenSpaceOverlay) iso.Off(c);
                if (flashImg)
                {
                    var r = flashImg.rectTransform;
                    iso.flash = r;
                    iso.fMin = r.anchorMin;
                    iso.fMax = r.anchorMax;
                    iso.fSize = r.sizeDelta;
                    iso.fPos = r.anchoredPosition;
                    iso.fPivot = r.pivot;
                    iso.fScale = r.localScale;
                }
                bool allIn = true;
                foreach (var k in keep)
                    if (!k.IsChildOf(st.transform)) allIn = false;
                Transform node = st.transform;
                if (!allIn)
                    for (var t = st.transform.parent; t != null; t = t.parent)
                    {
                        bool ok = true;
                        foreach (var k in keep)
                            if (!k.IsChildOf(t)) ok = false;
                        if (ok)
                        {
                            node = t;
                            break;
                        }
                    }
                if (node is RectTransform nrt && down > 0)
                {
                    iso.shift = nrt;
                    iso.shiftOrig = nrt.anchoredPosition;
                    iso.shiftBy = new Vector2(0, -down);
                }
                Note(log, $"  lớp che: giữ {keep.Count} lớp, ẩn {iso.groups.Count} nhánh, tắt {iso.offs.Count} thành phần, {iso.rends.Count} renderer; dời {(iso.shift ? iso.shift.name : "-")} xuống {down}");
                iso.Apply();
                return iso;
            }

            void Hide(Transform c)
            {
                var cg = c.GetComponent<CanvasGroup>();
                bool added = !cg;
                if (added) cg = c.gameObject.AddComponent<CanvasGroup>();
                groups.Add((cg, cg.alpha, added));
                foreach (var r in c.GetComponentsInChildren<Renderer>(true))
                    if (r.enabled) rends.Add(r);
            }

            void OffSelf(Transform p)
            {
                foreach (var g in p.GetComponents<Graphic>()) Off(g);
                foreach (var m in p.GetComponents<RectMask2D>()) Off(m);
                foreach (var m in p.GetComponents<Mask>()) Off(m);
            }

            void Off(Behaviour b)
            {
                if (b && b.enabled && !offs.Contains(b)) offs.Add(b);
            }

            public void Apply()
            {
                foreach (var (cg, _, _) in groups)
                    if (cg) cg.alpha = 0;
                foreach (var b in offs)
                    if (b) b.enabled = false;
                foreach (var r in rends)
                    if (r) r.enabled = false;
                if (flash)
                {
                    flash.anchorMin = flash.anchorMax = flash.pivot = new Vector2(0.5f, 0.5f);
                    flash.sizeDelta = new Vector2(20000, 20000);
                    flash.anchoredPosition = Vector2.zero;
                }
                if (shift) shift.anchoredPosition = shiftOrig + shiftBy;
            }

            public void Restore()
            {
                foreach (var (cg, alpha, added) in groups)
                {
                    if (!cg) continue;
                    if (added) Object.Destroy(cg);
                    else cg.alpha = alpha;
                }
                foreach (var b in offs)
                    if (b) b.enabled = true;
                foreach (var r in rends)
                    if (r) r.enabled = true;
                if (flash)
                {
                    flash.anchorMin = fMin;
                    flash.anchorMax = fMax;
                    flash.sizeDelta = fSize;
                    flash.anchoredPosition = fPos;
                    flash.pivot = fPivot;
                    flash.localScale = fScale;
                }
                if (shift) shift.anchoredPosition = shiftOrig;
            }
        }
    }
}
