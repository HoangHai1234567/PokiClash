// Đo batch / draw call từng màn (tối ưu hiệu năng, 2026-12-06). Đi Sảnh, đảo, Tướng, Sổ thẻ, Máy bi, Sổ tay, Đền, Hang, Nhà, Casino và
// các lều, Đảo Đấu Trường, hộp chi tiết tướng, trận. Mỗi chỗ: chờ lắng rồi lấy mẫu UnityStats (batches, SetPass, draw call, tam giác) và
// thời gian dựng canvas (Recorder), rồi ước lượng batch theo từng canvas bằng mô phỏng gộp của uGUI (độ sâu theo chồng lấn, khoá =
// material + texture) để biết texture / material nào làm gãy batch. Không đổi giao diện; FrameSkin.Straight tắt trong lúc đo (bản thật).
// Cờ Temp/batch_audit.flag (nội dung = nhãn lần đo, ví dụ "truoc"; Unity không Play: tự vào Play, đo, Stop) hoặc menu khi đang Play.
// Kết quả Temp/PokiShots/batch/<nhãn>/: _tong.txt (bảng), <màn>.txt (chi tiết), <màn>.jpg. Sao lưu file bản lưu đầu tour, trả lại cuối tour.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.Profiling;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class BatchAudit
    {
        const string Key = "BatchAudit";
        static double nextPoll, tourStart;
        static bool fromFlag;
        static string label = "do";
        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/batch_audit.flag"));
        static string Root => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/PokiShots/batch"));
        static string Dir => Path.Combine(Root, label);

        static readonly string[] Markers =
        {
            "PostLateUpdate.PlayerUpdateCanvases", "Canvas.SendWillRenderCanvases", "Canvas.BuildBatch", "Canvas.RenderOverlays",
            "Layout.PerformLayout", "UGUI.Rendering.UpdateBatches",
        };

        [MenuItem("PokiClash/Thử/Hiệu năng/Đo batch mọi màn (cờ Temp/batch_audit.flag)", priority = 170)]
        static void Menu()
        {
            if (EditorApplication.isPlaying)
            {
                label = "menu_" + DateTime.Now.ToString("HHmm");
                if (App.I != null) App.I.StartCoroutine(Tour());
                return;
            }
            File.WriteAllText(Flag, "menu_" + DateTime.Now.ToString("HHmm"));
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
                var l = File.ReadAllText(Flag).Trim();
                File.Delete(Flag);
                SessionState.SetString(Key + ".label", string.IsNullOrEmpty(l) ? "do" : l);
                SessionState.SetBool(Key, true);
                tourStart = EditorApplication.timeSinceStartup;
                EditorApplication.isPlaying = true;
                return;
            }
            if (EditorApplication.isPlaying && SessionState.GetBool(Key, false)) Application.runInBackground = true; // Unity nằm nền thì vòng game đứng
            if (tourStart > 0 && EditorApplication.timeSinceStartup - tourStart > 600)
            {
                Debug.LogWarning("[Đo batch] Tour quá 600 giây: dừng Play.");
                tourStart = 0;
                EditorApplication.isPlaying = false;
                return;
            }
            if (EditorApplication.isPlaying && SessionState.GetBool(Key, false) && App.I != null && App.Router != null && App.Router.CurrentRoot != null)
            {
                SessionState.SetBool(Key, false);
                label = SessionState.GetString(Key + ".label", "do");
                fromFlag = true;
                App.I.StartCoroutine(Tour());
            }
        }

        // ---------- tour ----------

        sealed class Row
        {
            public string name, note = "";
            public int batches, batchesMax, setPass, draws, tris, verts, sim, graphics, textures, renderers;
            public float canvasMs;
        }

        static readonly List<Row> rows = new List<Row>();

        static IEnumerator Tour()
        {
            Directory.CreateDirectory(Dir);
            foreach (var f in Directory.GetFiles(Dir)) File.Delete(f);
            rows.Clear();
            var path = App.Save.FilePath;
            string backup = File.Exists(path) ? File.ReadAllText(path) : null;
            bool tutOff = Tutorial.Off, straight = FrameSkin.Straight;
            Tutorial.Off = true;
            App.Save.Data.settings.frameStraight = false; // App.ApplySettings đặt lại FrameSkin.Straight theo bản lưu khi đổi màn; bản lưu trả lại cuối tour
            FrameSkin.Straight = false;
            Debug.Log($"[Đo batch] BẮT ĐẦU ({label})");
            var recs = Markers.Select(Recorder.Get).ToArray();
            foreach (var r in recs) if (r.isValid) r.enabled = true;
            try
            {
                float t0 = Time.realtimeSinceStartup;
                while (App.Booting && Time.realtimeSinceStartup - t0 < 20)
                {
                    if (BootTitle.Current) BootTitle.Dismiss();
                    yield return null;
                }
                var s = App.Save.Data;
                var d = App.Data;
                string starter = s.starter ?? (d.Starters.Count > 0 ? d.Starters[0] : d.Heroes[0].id);

                var stops = new List<(string name, string scene, object args)>
                {
                    ("01_sanh", SceneIds.Hub, null),
                    ("02_dao_thuy", SceneIds.Zone, Elem.Thuy),
                    ("03_dao_hoa", SceneIds.Zone, Elem.Hoa),
                    ("04_tuong", SceneIds.Heroes, null),
                    ("05_so_the", SceneIds.Cards, null),
                    ("06_may_bi", SceneIds.Machine, null),
                    ("07_so_tay", SceneIds.Notebook, null),
                    ("08_den", SceneIds.Badges, null),
                    ("09_hang", SceneIds.Cave, null),
                    ("10_nha", SceneIds.Home, null),
                    ("11_casino", SceneIds.Casino, null),
                    ("12_casino_may_qua", SceneIds.CasinoSlot, null),
                    ("13_casino_vong_xoay", SceneIds.CasinoRoulette, null),
                    ("14_casino_bai", SceneIds.CasinoBlackjack, null),
                    ("15_casino_dua", SceneIds.CasinoRace, null),
                    ("16_casino_cau", SceneIds.CasinoFishing, null),
                    ("17_casino_cho", SceneIds.CasinoMarket, null),
                    ("18_casino_ham", SceneIds.CasinoUnderground, null),
                    ("19_dau_truong", SceneIds.Arena, null),
                };
                foreach (var st in stops)
                {
                    bool ok = false;
                    yield return Go(st.scene, st.args, v => ok = v);
                    if (!ok)
                    {
                        rows.Add(new Row { name = st.name, note = "không vào được" });
                        continue;
                    }
                    yield return Measure(st.name, 2f, recs);
                }

                // hộp chi tiết tướng trên sảnh
                bool hubOk = false;
                yield return Go(SceneIds.Hub, null, v => hubOk = v);
                if (hubOk)
                {
                    Exception err = null;
                    try { HeroDetail.Open(starter); } catch (Exception e) { err = e; }
                    if (err == null)
                    {
                        yield return new WaitForSecondsRealtime(1.5f);
                        yield return Measure("20_hop_chi_tiet_tuong", 2f, recs);
                    }
                    else rows.Add(new Row { name = "20_hop_chi_tiet_tuong", note = err.Message });
                    App.Modals.CloseAll();
                }

                // trận ải 1: đo lâu hơn vì hiệu ứng lên xuống
                bool bok = false;
                yield return Go(SceneIds.Battle, 1, v => bok = v);
                if (bok)
                {
                    yield return new WaitForSecondsRealtime(2f);
                    yield return Measure("21_tran_ai_1", 10f, recs);
                }
                else rows.Add(new Row { name = "21_tran_ai_1", note = "không vào được" });
            }
            finally
            {
                foreach (var r in recs) if (r.isValid) r.enabled = false;
                Tutorial.Off = tutOff;
                FrameSkin.Straight = straight;
                App.Modals.CloseAll();
                string restored = "";
                if (backup != null)
                {
                    File.WriteAllText(path, backup);
                    App.Save.Load();
                    restored = File.ReadAllText(path) == backup ? "đã trả bản lưu cũ (đọc lại khớp)" : "CẢNH BÁO: bản lưu đọc lại không khớp bản sao lưu";
                }
                WriteSummary(restored);
                Debug.Log($"[Đo batch] KẾT THÚC ({label}) → {Dir}. {restored}");
                if (fromFlag)
                {
                    fromFlag = false;
                    tourStart = 0;
                    EditorApplication.isPlaying = false;
                }
            }
        }

        static IEnumerator Go(string scene, object args, Action<bool> done)
        {
            App.Modals.CloseAll();
            Exception err = null;
            try { App.Router.Go(scene, args); } catch (Exception e) { err = e; }
            if (err != null)
            {
                Debug.LogWarning($"[Đo batch] {scene}: {err.Message}");
                done(false);
                yield break;
            }
            float t0 = Time.realtimeSinceStartup;
            yield return null;
            while ((App.Router.Busy || App.Router.Current != scene) && Time.realtimeSinceStartup - t0 < 20) yield return null;
            bool ok = App.Router.Current == scene && !App.Router.Busy;
            if (ok)
            {
                yield return new WaitForSecondsRealtime(1.5f);
                App.Modals.CloseAll(); // hộp tự bật khi vào màn (quà, ưu đãi) không thuộc màn
                yield return new WaitForSecondsRealtime(0.5f);
            }
            done(ok);
        }

        static IEnumerator Measure(string name, float seconds, Recorder[] recs)
        {
            var b = new List<int>();
            var row = new Row { name = name };
            double canvasNs = 0;
            int frames = 0;
            float t0 = Time.realtimeSinceStartup;
            while (Time.realtimeSinceStartup - t0 < seconds || frames < 10)
            {
                yield return new WaitForEndOfFrame();
                b.Add(UnityStats.batches);
                row.setPass = Mathf.Max(row.setPass, UnityStats.setPassCalls);
                row.draws = Mathf.Max(row.draws, UnityStats.drawCalls);
                row.tris = Mathf.Max(row.tris, UnityStats.triangles);
                row.verts = Mathf.Max(row.verts, UnityStats.vertices);
                // marker gốc của canvas: lấy PlayerUpdateCanvases nếu có, không thì cộng hai marker con
                if (recs[0].isValid) canvasNs += recs[0].elapsedNanoseconds;
                else canvasNs += (recs[1].isValid ? recs[1].elapsedNanoseconds : 0) + (recs[2].isValid ? recs[2].elapsedNanoseconds : 0);
                frames++;
            }
            b.Sort();
            row.batches = b[b.Count / 2];
            row.batchesMax = b[b.Count - 1];
            row.canvasMs = (float)(canvasNs / Math.Max(1, frames) / 1e6);

            yield return new WaitForEndOfFrame();
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            int w = tex.width / 3, h = tex.height / 3;
            var rt = RenderTexture.GetTemporary(w, h);
            Graphics.Blit(tex, rt);
            var small = new Texture2D(w, h, TextureFormat.RGB24, false);
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            small.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            small.Apply();
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            File.WriteAllBytes(Path.Combine(Dir, name + ".jpg"), small.EncodeToJPG(80));
            Object.Destroy(tex);
            Object.Destroy(small);

            var sb = new StringBuilder();
            sb.AppendLine($"{name}: batches trung vị {row.batches} (cao nhất {row.batchesMax}), SetPass {row.setPass}, draw call {row.draws}, tam giác {row.tris}, đỉnh {row.verts}, dựng canvas {row.canvasMs:0.00} ms/khung");
            sb.AppendLine("Marker (ms/khung, khung cuối):");
            foreach (var r in recs) if (r.isValid) sb.AppendLine($"   {r.elapsedNanoseconds / 1e6:0.000}  {MarkerName(r, recs)}");
            Analyze(row, sb);
            File.WriteAllText(Path.Combine(Dir, name + ".txt"), sb.ToString());
            rows.Add(row);
            Debug.Log($"[Đo batch] {name}: batches {row.batches} (max {row.batchesMax}), ước lượng UI {row.sim}");
        }

        static string MarkerName(Recorder r, Recorder[] recs) => Markers[Array.IndexOf(recs, r)];

        // ---------- mô phỏng gộp batch của uGUI ----------

        sealed class G
        {
            public Graphic g;
            public int key, depth;
            public Rect r;
            public string label;
        }

        static void Analyze(Row row, StringBuilder sb)
        {
            var canvases = Object.FindObjectsByType<Canvas>(FindObjectsSortMode.None).Where(c => c.isActiveAndEnabled).ToList();
            var all = new List<(Canvas c, int est, List<G> list, Dictionary<int, int> perKey, int masks)>();
            foreach (var c in canvases)
            {
                var list = new List<G>();
                int masks = 0;
                Collect(c.transform, c, list, ref masks);
                var (est, perKey) = Simulate(list);
                est += masks; // mỗi Mask stencil thêm một lượt gỡ mặt nạ
                all.Add((c, est, list, perKey, masks));
            }
            all.Sort((a, b) => b.est.CompareTo(a.est));
            row.sim = all.Sum(a => a.est);
            row.graphics = all.Sum(a => a.list.Count);
            row.textures = all.SelectMany(a => a.list).Select(x => x.g.mainTexture ? x.g.mainTexture.GetInstanceID() : 0).Distinct().Count();

            var rends = Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None)
                .Where(r => r.enabled && r.gameObject.activeInHierarchy && r.isVisible).ToList();
            row.renderers = rends.Count;

            sb.AppendLine($"Ước lượng batch UI (mô phỏng): {row.sim}  ·  Graphic đang vẽ: {row.graphics}  ·  texture khác nhau: {row.textures}  ·  renderer ngoài UI đang thấy: {row.renderers}");
            foreach (var a in all)
            {
                if (a.list.Count == 0) continue;
                var mats = a.list.Select(x => x.g.materialForRendering ? x.g.materialForRendering.name : "null").Distinct().Count();
                var texs = a.list.Select(x => x.g.mainTexture ? x.g.mainTexture.name : "null").Distinct().Count();
                sb.AppendLine();
                sb.AppendLine($"== canvas {PathOf(a.c.transform)} (sortingOrder {a.c.sortingOrder}, root {a.c.isRootCanvas}): ước lượng {a.est} batch, {a.list.Count} graphic, {mats} material, {texs} texture, {a.masks} Mask");
                var byKey = a.perKey.OrderByDescending(k => k.Value).Take(18);
                foreach (var k in byKey)
                {
                    var first = a.list.First(x => x.key == k.Key);
                    int n = a.list.Count(x => x.key == k.Key);
                    sb.AppendLine($"   {k.Value,3} batch  {n,4} graphic  {first.label}   (vd: {PathOf(first.g.transform, a.c.transform)})");
                }
            }
            if (rends.Count > 0)
            {
                sb.AppendLine();
                sb.AppendLine("== renderer ngoài UI (mỗi cái ≥ 1 draw call):");
                foreach (var grp in rends.GroupBy(r => r.GetType().Name + " · " + (r.sharedMaterial ? r.sharedMaterial.name : "null")).OrderByDescending(x => x.Count()).Take(15))
                    sb.AppendLine($"   {grp.Count(),4}  {grp.Key}");
            }
        }

        static void Collect(Transform t, Canvas owner, List<G> list, ref int masks)
        {
            if (!t.gameObject.activeInHierarchy) return;
            var c = t.GetComponent<Canvas>();
            if (c && c != owner && c.enabled) return; // canvas con tự gộp riêng
            var g = t.GetComponent<Graphic>();
            if (g && Drawn(g))
            {
                var mat = g.materialForRendering;
                var tex = g.mainTexture;
                int key = ((mat ? mat.GetInstanceID() : 0) * 397) ^ (tex ? tex.GetInstanceID() : 0);
                list.Add(new G { g = g, key = key, r = CanvasRect(g.rectTransform, owner), label = $"{(mat ? mat.name : "null")} | {(tex ? tex.name : "null")}" });
                var m = t.GetComponent<Mask>();
                if (m && m.isActiveAndEnabled) masks++;
            }
            for (int i = 0; i < t.childCount; i++) Collect(t.GetChild(i), owner, list, ref masks);
        }

        static bool Drawn(Graphic g)
        {
            if (!g.isActiveAndEnabled) return false;
            var cr = g.canvasRenderer;
            if (cr == null || cr.cull) return false;
            if (cr.cullTransparentMesh && cr.GetInheritedAlpha() * g.color.a <= 0.001f) return false;
            if (g is TMP_Text tt) return tt.textInfo != null && tt.textInfo.characterCount > 0;
            if (g is TMP_SubMeshUI sm) return sm.mesh != null && sm.mesh.vertexCount > 0;
            var r = g.rectTransform.rect;
            return r.width > 0.01f && r.height > 0.01f;
        }

        static readonly Vector3[] corners = new Vector3[4];

        static Rect CanvasRect(RectTransform rt, Canvas c)
        {
            rt.GetWorldCorners(corners);
            var ct = c.transform;
            float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
            for (int i = 0; i < 4; i++)
            {
                var p = ct.InverseTransformPoint(corners[i]);
                x0 = Mathf.Min(x0, p.x); y0 = Mathf.Min(y0, p.y); x1 = Mathf.Max(x1, p.x); y1 = Mathf.Max(y1, p.y);
            }
            return Rect.MinMaxRect(x0, y0, x1, y1);
        }

        // Độ sâu kiểu uGUI: phần tử chồng lên phần tử trước khác khoá thì sâu hơn một bậc, cùng khoá thì cùng bậc.
        // Số batch ≈ tổng số khoá khác nhau ở mỗi bậc, trừ chỗ nối bậc này sang bậc sau cùng khoá. perKey: khoá chiếm bao nhiêu batch.
        static (int, Dictionary<int, int>) Simulate(List<G> list)
        {
            for (int i = 0; i < list.Count; i++)
            {
                int dep = 0;
                var a = list[i];
                for (int j = 0; j < i; j++)
                {
                    var b = list[j];
                    if (!a.r.Overlaps(b.r)) continue;
                    int dd = b.depth + (a.key == b.key ? 0 : 1);
                    if (dd > dep) dep = dd;
                }
                a.depth = dep;
            }
            var perKey = new Dictionary<int, int>();
            int total = 0, lastKey = int.MinValue;
            foreach (var lvl in list.GroupBy(x => x.depth).OrderBy(x => x.Key))
            {
                var keys = lvl.Select(x => x.key).Distinct().ToList();
                int count = keys.Count;
                if (keys.Contains(lastKey))
                {
                    count--; // nối tiếp batch cuối của bậc trước
                    keys.Remove(lastKey);
                    keys.Insert(0, lastKey);
                }
                else if (keys.Count > 0) perKey[keys[0]] = perKey.TryGetValue(keys[0], out var v0) ? v0 + 1 : 1;
                for (int i = 1; i < keys.Count; i++) perKey[keys[i]] = perKey.TryGetValue(keys[i], out var v) ? v + 1 : 1;
                total += count;
                if (keys.Count > 0) lastKey = keys[keys.Count - 1];
            }
            return (total, perKey);
        }

        static string PathOf(Transform t, Transform stop = null)
        {
            var parts = new List<string>();
            for (var x = t; x != null && x != stop && parts.Count < 6; x = x.parent) parts.Add(x.name);
            parts.Reverse();
            return string.Join("/", parts);
        }

        static void WriteSummary(string restored)
        {
            var sb = new StringBuilder();
            sb.AppendLine($"Đo batch ({label}) lúc {DateTime.Now:yyyy-MM-dd HH:mm}. batches/SetPass/draw call lấy từ UnityStats (khung Game của Editor), dựng canvas = PostLateUpdate.PlayerUpdateCanvases trung bình.");
            sb.AppendLine("Ước lượng UI = mô phỏng gộp batch uGUI theo từng canvas (để biết vì sao gãy, không thay số thật).");
            sb.AppendLine();
            sb.AppendLine($"{"màn",-24}{"batch",7}{"max",6}{"SetPass",9}{"draw",6}{"tam giác",10}{"canvas ms",11}{"ước UI",8}{"graphic",9}{"texture",9}{"renderer",10}");
            foreach (var r in rows)
            {
                if (!string.IsNullOrEmpty(r.note) && r.batches == 0) { sb.AppendLine($"{r.name,-24}  ({r.note})"); continue; }
                sb.AppendLine($"{r.name,-24}{r.batches,7}{r.batchesMax,6}{r.setPass,9}{r.draws,6}{r.tris,10}{r.canvasMs,11:0.00}{r.sim,8}{r.graphics,9}{r.textures,9}{r.renderers,10}");
            }
            sb.AppendLine();
            sb.AppendLine(restored);
            File.WriteAllText(Path.Combine(Dir, "_tong.txt"), sb.ToString());
        }
    }
}
