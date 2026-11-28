// Quay video chiêu cuối để làm video quảng cáo (người dùng 2026-11-28): mỗi tướng một video riêng, tách khỏi trận lên nền tối một
// màu, khung ngang 16:9 rộng hơn màn điện thoại.
// - Game view tạm đổi sang 3840 × 2160: canvas khớp chiều cao (PokiCanvas), khung trận 1080 nằm giữa, hai bên rộng ra nên hiệu ứng
//   bay ra ngoài mép sân vẫn thấy. Xong trả Game view về khung cũ.
// - Ẩn mọi thứ trừ lớp tướng và các lớp hiệu ứng của sân (nền sân, phần động sàn, bảng máu, HUD, canvas khác); bỏ cắt khung (RectMask2D)
//   trên đường từ canvas tới các lớp đó; lớp chớp màn kéo phủ cả khung quay; camera xoá bằng màu tối Nen.
// - Giờ cố định: Time.captureFramerate = 60 khoá deltaTime (rig, aura) nhưng KHÔNG khoá unscaledDeltaTime mà sân dùng (đo 2026-11-28:
//   0,011..0,09 s mỗi khung), nên sân chạy theo StageView.KhoaGio(1/60): mỗi khung quay đúng 1/60 giây sân, video mượt đều.
// - Sân dời xuống ShiftDown đơn vị lúc quay: sân nằm sát mép trên màn, chiêu nhảy vọt (Tí Tách, Voọc Tướng) bay quá mép bị cắt.
// - Nhịp: 0,5 s đứng (idle) → clip chiêu cuối + hiệu ứng (StageView.UltFx như BattlePlayer.PlayUlt) → tới lúc hiệu ứng chạm thân thì
//   con bị đánh trúng đòn lớn (Hurt + tia văng, không số, không chữ) → 1,2 s đuôi sau khi clip xong. Độ epic của sân đặt 0,85 (như ải
//   cuối) cho đòn có lực.
// - Mỗi khung chụp cả màn, ghi PNG vào ArtGen/QuangCao/ChieuCuoi/<mục>/khung/. Xong tour tự gọi ghep_video.py: đo vùng có tướng +
//   hiệu ứng qua mọi khung, cắt khung 16:9 vừa khít từng chiêu, ghép MP4 1920 × 1080, 60 hình/giây vào ArtGen/QuangCao/ChieuCuoi/video/.
// Chạy: cờ Temp/quay_ult_video.flag (Unity không Play thì tự vào Play từ Boot, xong tự Stop; nội dung cờ là danh sách mục / mã tướng
// cần quay lại, trống = tất cả) hoặc menu "PokiClash/Thử/Tướng/Quay video chiêu cuối (quảng cáo, nền tối 16:9)".
// Sao lưu bản lưu đầu tour, trả lại cuối tour. Log "[Quay ult]", nhật ký ArtGen/QuangCao/ChieuCuoi/nhat_ky.txt.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using System.Threading.Tasks;
using PokiClash.Core;
using UnityEditor;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class UltVideoTour
    {
        struct Job
        {
            public string id, folder;
            public int star; // 0 = sao cuối (dạng cuối)
        }

        static readonly Job[] Jobs =
        {
            new Job { id = "lan_hoa", star = 0, folder = "1_hoa_son_long" },   // boss cuối đảo Hỏa
            new Job { id = "tho_hoang", star = 0, folder = "2_vooc_tuong" },   // dạng 2 Voọc Tướng
            new Job { id = "tam_kiem", star = 0, folder = "3_vong_ky" },       // dạng 2 Vong Kỵ
            new Job { id = "ti_tach", star = 1, folder = "4_ti_tach" },        // dạng 1 Tí Tách
            new Job { id = "ti_tach", star = 0, folder = "5_song_than" },      // dạng 2 của dòng Tí Tách
            new Job { id = "thiet_phu", star = 0, folder = "6_than_co" },      // Thần Cơ (dạng 2, robot_co_2)
        };

        public const int Fps = 60, GvW = 3840, GvH = 2160;
        public static readonly Color Nen = new Color32(0x2b, 0x30, 0x3a, 0xff); // nền tối xám xanh: khói than vẫn tách được khỏi nền
        const float ShiftDown = 450, IdleLead = 0.5f, Tail = 1.2f, MaxLen = 12f, EpicQuay = 0.85f;
        const string Key = "UltVideoTour", KeyOnly = "UltVideoTourOnly";
        const BindingFlags Any = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance;

        static double nextPoll, tourStart;
        static bool stopAfter, running;
        static RenderTexture rt;
        static Texture2D tex;

        static string Root => Path.GetFullPath(Path.Combine(Application.dataPath, "../ArtGen/QuangCao/ChieuCuoi"));
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/quay_ult_video.flag"));

        [MenuItem("PokiClash/Thử/Tướng/Quay video chiêu cuối (quảng cáo, nền tối 16:9)", priority = 145)]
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
                NuocFxMenu.PlayTuBoot(); // Play từ cảnh Boot dù trình soạn đang mở cảnh khác
                return;
            }
            if (tourStart > 0 && EditorApplication.timeSinceStartup - tourStart > 40 * 60)
            {
                Debug.LogWarning("[Quay ult] Tour quá 40 phút: dừng Play.");
                tourStart = 0;
                EditorApplication.isPlaying = false;
                return;
            }
            if (!EditorApplication.isPlaying || !SessionState.GetBool(Key, false)) return;
            Application.runInBackground = true; // game tắt Run In Background: Unity nằm nền thì vòng game đứng
            if (App.I == null || App.Router == null || App.Router.CurrentRoot == null || running) return;
            SessionState.SetBool(Key, false);
            stopAfter = true;
            App.I.StartCoroutine(Tour(SessionState.GetString(KeyOnly, "")));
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
            Directory.CreateDirectory(Root);
            Note(log, $"Bắt đầu {DateTime.Now:yyyy-MM-dd HH:mm:ss}, Game view cũ #{orig}");
            yield return new WaitForSecondsRealtime(2f);
            try
            {
                if (!GameViewSizes.Select(GvW, GvH)) Note(log, "Không đổi được Game view, quay ở khung đang có");
                yield return new WaitForSecondsRealtime(1.5f);
                Note(log, $"Màn {Screen.width}x{Screen.height}");
                foreach (var j in Jobs)
                {
                    if (filter.Length > 0 && Array.IndexOf(filter, j.folder) < 0 && Array.IndexOf(filter, j.id) < 0) continue;
                    yield return RunJob(j, log);
                }
            }
            finally
            {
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
            Ghep(log);
            Debug.Log("[Quay ult] Xong: " + Root);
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
            Debug.Log("[Quay ult] " + s);
        }

        static IEnumerator RunJob(Job j, StringBuilder log)
        {
            var def = App.Data.Hero(j.id);
            if (def == null)
            {
                Note(log, $"{j.folder}: không có tướng {j.id}");
                yield break;
            }
            var s = App.Save.Data;
            var hp = s.Hero(j.id);
            hp.owned = true;
            hp.star = j.star > 0 ? j.star : App.Data.Cfg.maxStar;
            s.team = new List<string> { j.id };
            if (s.level < 7) s.level = 7;
            App.Router.Go(SceneIds.Battle, new BattleArgs { stageId = 3 });
            float t0 = Time.realtimeSinceStartup;
            while ((App.Router.Busy || App.Router.Current != SceneIds.Battle) && Time.realtimeSinceStartup - t0 < 30) yield return null;
            yield return new WaitForSecondsRealtime(0.5f);
            var ctl = Object.FindAnyObjectByType<BattleController>();
            var st = Object.FindAnyObjectByType<StageView>();
            if (!ctl || !st)
            {
                Note(log, $"{j.folder}: không thấy BattleController hoặc StageView");
                yield break;
            }
            st.speed = 1;
            t0 = Time.realtimeSinceStartup;
            while (!ctl.WaitingPlayer && Time.realtimeSinceStartup - t0 < 25) yield return null;
            yield return new WaitForSecondsRealtime(0.8f);
            st.Epic = EpicQuay;
            var form = App.Data.Cfg.FormOf(def, hp.star);
            var iso = Isolation.Build(st, log, ShiftDown);
            Canvas.ForceUpdateCanvases();
            var cam = PokiCanvas.UiCamera ? PokiCanvas.UiCamera : st.GetComponentInParent<Canvas>()?.rootCanvas.worldCamera;
            var crop = Crop(st, cam, log);
            string dir = Path.Combine(Root, j.folder, "khung");
            if (Directory.Exists(dir)) Directory.Delete(dir, true);
            Directory.CreateDirectory(dir);
            var tasks = new List<Task>();
            var dts = new List<float>();
            int lead = Mathf.RoundToInt(IdleLead * Fps), cap = Mathf.RoundToInt(MaxLen * Fps), tailF = Mathf.RoundToInt(Tail * Fps);
            int f = 0, hitF = -1, impactF = -1, doneF = -1;
            float travel = 0;
            ClipHandle h = null;
            Time.captureFramerate = Fps;
            StageView.KhoaGio(1f / Fps);
            AudioListener.volume = 0; // game chạy chậm theo giờ thật lúc quay: tắt tiếng cho đỡ rè
            try
            {
                while (f < cap)
                {
                    if (f == lead) h = st.Play(0, StageView.Skill, () => travel = st.UltFx(0));
                    if (h != null)
                    {
                        if (hitF < 0 && h.hit)
                        {
                            hitF = f;
                            impactF = f + Mathf.RoundToInt(Mathf.Max(0, travel) * Fps);
                        }
                        if (f == impactF) // như sự kiện sát thương sau tuyệt kỹ (BattlePlayer): trúng đòn lớn, không số, không chữ
                        {
                            st.Hurt(1, true);
                            st.Spark(1, new Color32(255, 210, 74, 255), 16, 1.3f);
                        }
                        if (doneF < 0 && h.done) doneF = f;
                        if (doneF >= 0 && f >= Mathf.Max(doneF, impactF) + tailF) break;
                    }
                    iso.Apply();
                    Grab(crop, Path.Combine(dir, $"f_{f:0000}.png"), tasks);
                    f++;
                    yield return null;
                    dts.Add(Time.deltaTime);
                }
            }
            finally
            {
                Time.captureFramerate = 0;
                StageView.FixedDt = 0;
                AudioListener.volume = 1;
                try { Task.WaitAll(tasks.ToArray()); }
                catch (Exception e) { Note(log, $"{j.folder}: lỗi ghi khung {e.GetBaseException().Message}"); }
                iso.Restore();
            }
            float mn = 9, mx = 0, sum = 0;
            foreach (var d in dts)
            {
                mn = Mathf.Min(mn, d);
                mx = Mathf.Max(mx, d);
                sum += d;
            }
            Note(log, $"{j.folder}: {def.name} dạng \"{form.name}\" ({form.aola}), sao {hp.star}; {f} khung ({f / (float)Fps:0.00} s), " +
                      $"khung trúng {hitF}, chạm thân {impactF} (bay {travel:0.00} s), clip xong {doneF}; " +
                      $"deltaTime {mn:0.0000}..{mx:0.0000} (tb {(dts.Count > 0 ? sum / dts.Count : 0):0.0000}, chuẩn {1f / Fps:0.0000}), giờ sân cố định {1f / Fps:0.0000}");
            yield return new WaitForSecondsRealtime(0.3f);
        }

        // chụp cả màn (ghep_video.py tự cắt khung theo vùng có hình); ghi chỗ sân trên màn sau khi dời để soát
        static RectInt Crop(StageView st, Camera cam, StringBuilder log)
        {
            var area = (RectTransform)st.transform;
            var c = new Vector3[4];
            area.GetWorldCorners(c);
            Vector2 a = RectTransformUtility.WorldToScreenPoint(cam, c[0]), b = RectTransformUtility.WorldToScreenPoint(cam, c[2]);
            Note(log, $"  sân {area.rect.size} → điểm ảnh x {a.x:0}..{b.x:0}, y {a.y:0}..{b.y:0} (gốc dưới trái) trên màn {Screen.width}x{Screen.height}");
            return new RectInt(0, 0, Screen.width, Screen.height);
        }

        // vẽ mọi camera vào RT cỡ màn (cỡ không đổi nên canvas không tính lại), camera đầu xoá bằng màu Nen; cắt vùng crop, mã hoá PNG
        // ở luồng phụ (EncodeArrayToPNG an toàn luồng)
        static void Grab(RectInt crop, string file, List<Task> tasks)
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
            if (!tex || tex.width != crop.width || tex.height != crop.height)
            {
                if (tex) Object.Destroy(tex);
                tex = new Texture2D(crop.width, crop.height, TextureFormat.RGB24, false);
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
            tex.ReadPixels(new Rect(crop.x, crop.y, crop.width, crop.height), 0, 0, false);
            RenderTexture.active = prev;
            var bytes = tex.GetRawTextureData<byte>().ToArray();
            uint cw = (uint)crop.width, ch = (uint)crop.height;
            // giữ tối đa 16 khung đang mã hoá (mỗi khung ~8 MB): chặn luồng chính, không nhường khung (giờ game đứng yên)
            tasks.RemoveAll(t => t.IsCompleted && !t.IsFaulted);
            while (tasks.Count > 16)
            {
                tasks[0].Wait();
                tasks.RemoveAt(0);
            }
            tasks.Add(Task.Run(() => File.WriteAllBytes(file, ImageConversion.EncodeArrayToPNG(bytes, GraphicsFormat.R8G8B8_SRGB, cw, ch))));
        }

        static T Field<T>(object o, string name) where T : class => o.GetType().GetField(name, Any)?.GetValue(o) as T;

        static void Ghep(StringBuilder log)
        {
            var py = Path.Combine(Root, "ghep_video.py");
            if (!File.Exists(py)) return;
            try
            {
                var psi = new System.Diagnostics.ProcessStartInfo("py", $"-3 -I \"{py}\"") { UseShellExecute = false, CreateNoWindow = true };
                System.Diagnostics.Process.Start(psi);
                Debug.Log("[Quay ult] Đang ghép MP4 (ghep_video.py) vào " + Path.Combine(Root, "video"));
            }
            catch (Exception e)
            {
                Debug.LogWarning("[Quay ult] Không chạy được ghep_video.py: " + e.Message);
            }
        }

        // Tách tướng + hiệu ứng khỏi trận trong lúc quay; Apply gọi mỗi khung (code game có thể bật lại), Restore trả như cũ.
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
                // một lớp giữ nằm trong lớp giữ khác thì lớp ngoài là đường đi, không ẩn anh em của lớp trong ngoài ý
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
                // dời cả sân xuống: nút chung của các lớp giữ, lấy StageView nếu mọi lớp nằm trong nó (gốc rung root bị StageView đặt lại
                // mỗi khung nên không dời root)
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
                var cams = new StringBuilder();
                foreach (var c in Camera.allCameras) cams.Append($"{c.name}(độ sâu {c.depth}, xoá {c.clearFlags}) ");
                Note(log, $"  giữ {keep.Count} lớp, ẩn {iso.groups.Count} nhánh, tắt {iso.offs.Count} thành phần, {iso.rends.Count} renderer; dời {(iso.shift ? iso.shift.name : "-")} xuống {down}; camera: {cams}");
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

            // thành phần vẽ / cắt khung nằm ngay trên nút của đường đi (nền giấy của màn, mặt nạ sân)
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
                if (flash) // chớp màn phủ cả khung quay, không thành ô chữ nhật bằng sân trên nền tối (FitBg đặt pivot ở mép dưới: đặt lại giữa)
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
