// Bớt lệnh vẽ trong prefab (đo batch 2026-12-06, Editor/BatchAudit): (1) Image để material mặc định (Default UI Material) chuyển sang
// UIPlain. UIPlain là shader UIInkBoil chế độ ảnh thường (_Encoded = 0): màu = ảnh × màu Image, trộn alpha như UI/Default, nên điểm ảnh
// không đổi; nhưng hai material khác nhau thì không gộp batch dù cùng texture (hai kiểu nằm xen nhau trên cùng trang atlas: mây mềm, đảo,
// cửa hàng, ảnh trắng). Bỏ qua: Image trong RectMask2D có làm mềm mép (UIInkBoil không có phần mềm mép), ảnh mã hoá sk_ (phải dùng UIKit),
// phần thuộc prefab lồng (prefab gốc tự sửa). (2) Ba cột cuộn máy quả Casino (CasinoSlot cot_0..2): Mask stencil chữ nhật → RectMask2D
// (mỗi Mask stencil thêm hai lệnh vẽ và chặn gộp; RectMask2D cắt bằng toạ độ, còn bỏ luôn ô hình ra ngoài khung). Mask màn VS (VsFace tự
// tắt Mask) và mặt nạ có hình (xiên, rồng, cổng) giữ nguyên.
// Menu "PokiClash/Prefab/Hiệu năng 12-06: material ảnh mặc định → UIPlain, Mask cuộn máy quả → RectMask2D"; chạy lại được (lần sau không
// còn gì để đổi). Báo cáo Temp/PokiShots/batch/prefab_doi.txt.
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class UiBatchPrefabMenu
    {
        const string PlainPath = "Assets/03 Art/Shaders/UIPlain.mat";
        const string SlotPrefab = "Assets/04 Prefabs/Screens/CasinoSlot.prefab";
        static readonly string[] SlotMasks = { "cot_0", "cot_1", "cot_2" };

        [MenuItem("PokiClash/Prefab/Hiệu năng 12-06: material ảnh mặc định → UIPlain, Mask cuộn máy quả → RectMask2D", priority = 320)]
        public static void Run()
        {
            var plain = AssetDatabase.LoadAssetAtPath<Material>(PlainPath);
            if (!plain)
            {
                Debug.LogError("[Batch prefab] Thiếu " + PlainPath);
                return;
            }
            var report = new List<string>();
            int totalImg = 0, totalMask = 0, prefabs = 0;
            var paths = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/04 Prefabs" }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p).ToList();
            try
            {
                for (int i = 0; i < paths.Count; i++)
                {
                    var path = paths[i];
                    if (EditorUtility.DisplayCancelableProgressBar("Batch prefab", path, (float)i / paths.Count)) break;
                    var root = PrefabUtility.LoadPrefabContents(path);
                    try
                    {
                        int nImg = 0, nMask = 0, skipSoft = 0, skipSk = 0;
                        foreach (var img in root.GetComponentsInChildren<Image>(true))
                        {
                            if (PrefabUtility.IsPartOfPrefabInstance(img)) continue;
                            var so = new SerializedObject(img);
                            var m = so.FindProperty("m_Material");
                            if (m == null || m.objectReferenceValue != null) continue;
                            if (Sketch.IsEncoded(img.sprite)) { skipSk++; continue; }
                            if (SoftMasked(img.transform)) { skipSoft++; continue; }
                            m.objectReferenceValue = plain;
                            so.ApplyModifiedPropertiesWithoutUndo();
                            nImg++;
                        }
                        if (path == SlotPrefab) nMask = SlotRectMasks(root, report);
                        if (nImg + nMask > 0)
                        {
                            PrefabUtility.SaveAsPrefabAsset(root, path);
                            prefabs++;
                            report.Add($"{path}: {nImg} Image → UIPlain{(nMask > 0 ? $", {nMask} Mask → RectMask2D" : "")}" +
                                       $"{(skipSoft > 0 ? $" (bỏ qua {skipSoft} trong RectMask2D mềm mép)" : "")}{(skipSk > 0 ? $" (bỏ qua {skipSk} ảnh sk_ để mặc định)" : "")}");
                        }
                        totalImg += nImg;
                        totalMask += nMask;
                    }
                    finally
                    {
                        PrefabUtility.UnloadPrefabContents(root);
                    }
                }
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
            report.Insert(0, $"Đổi {totalImg} Image sang UIPlain, {totalMask} Mask sang RectMask2D, lưu {prefabs} prefab.");
            var dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/PokiShots/batch"));
            Directory.CreateDirectory(dir);
            File.WriteAllLines(Path.Combine(dir, "prefab_doi.txt"), report);
            Debug.Log("[Batch prefab] " + report[0] + " Chi tiết: Temp/PokiShots/batch/prefab_doi.txt");
        }

        // Soát 5 atlas UI chung (AtlasMenu.BuildUi), không đổi gì: hình nào thiếu trong atlas, khung có bị cắt / lệch (Image vẽ cả khung),
        // trang (cỡ, định dạng trong Editor), và PSNR từng hình so với file gốc (atlas không nén phải trùng hẳn: 99 dB; atlas ASTC trong
        // Editor là bản nén của máy tính nên chỉ để xem không lệch chỗ). Báo cáo Temp/PokiShots/batch/soat_atlas.txt.
        [MenuItem("PokiClash/Build/Soát atlas UI chung (so ảnh gốc, không đổi gì)", priority = 43)]
        public static void CheckAtlases()
        {
            var sb = new System.Text.StringBuilder();
            var sets = new (string atlas, System.Func<string, bool> pick, string[] dirs, bool linear)[]
            {
                (AtlasMenu.NhaOLatPath, AtlasMenu.InNhaOLat, new[] { "Assets/03 Art/Home/tiles" }, false),
                (AtlasMenu.NhaOLatNoelPath, AtlasMenu.InNhaOLatNoel, new[] { "Assets/03 Art/Seasons/Resources/Seasons/noel/map" }, false),
                (AtlasMenu.UiKhungPath, AtlasMenu.InUiKhung, new[] { "Assets/03 Art/Hud", "Assets/03 Art/Hud/v4", "Assets/03 Art/Kit", "Assets/03 Art/Kit/OThuong" }, false),
                (AtlasMenu.NetVePath, AtlasMenu.InNetVe, new[] { "Assets/03 Art/Baked/Sketch", "Assets/03 Art/Baked/Sketch2" }, true),
                (AtlasMenu.NetVeThuongPath, AtlasMenu.InNetVeThuong, new[] { "Assets/03 Art/Baked/Sketch" }, false),
            };
            foreach (var set in sets)
            {
                var atlas = AssetDatabase.LoadAssetAtPath<UnityEngine.U2D.SpriteAtlas>(set.atlas);
                if (!atlas)
                {
                    sb.AppendLine($"{set.atlas}: CHƯA CÓ");
                    continue;
                }
                var files = set.dirs.Where(Directory.Exists).SelectMany(d => Directory.GetFiles(d, "*.png")).Select(f => f.Replace('\\', '/'))
                    .Where(set.pick).Where(f => AssetImporter.GetAtPath(f) is TextureImporter t && t.textureType == TextureImporterType.Sprite
                                                && t.spriteImportMode == SpriteImportMode.Single).Distinct().ToList();
                int missing = 0, cut = 0, padBad = 0;
                var pages = new HashSet<Texture2D>();
                var dbs = new List<(string n, double db, double old)>();
                bool astc = false;
                foreach (var f in files)
                {
                    var name = Path.GetFileNameWithoutExtension(f);
                    var pk = atlas.GetSprite(name);
                    if (!pk) { missing++; continue; }
                    pages.Add(pk.texture);
                    astc |= pk.texture.format.ToString().StartsWith("ASTC");
                    var tr = pk.textureRect;
                    var off = pk.textureRectOffset;
                    var st = new Texture2D(2, 2, TextureFormat.RGBA32, false, set.linear);
                    st.LoadImage(File.ReadAllBytes(f));
                    int W = st.width, H = st.height;
                    var src = st.GetPixels32();
                    bool trimmed = tr.width < W - 0.5f || tr.height < H - 0.5f;
                    if (trimmed) cut++;
                    // Image đặt phần giữ lại theo DataUtility.GetPadding: phải trùng chỗ cắt (textureRectOffset)
                    var pad = UnityEngine.Sprites.DataUtility.GetPadding(pk);
                    if (Mathf.Abs(pad.x - off.x) > 0.5f || Mathf.Abs(pad.y - off.y) > 0.5f
                        || Mathf.Abs(W - pad.x - pad.z - tr.width) > 0.5f || Mathf.Abs(H - pad.y - pad.w - tr.height) > 0.5f) padBad++;
                    // phần giữ lại trong trang atlas đặt về đúng chỗ trong khung gốc (ngoài phần đó trong suốt)
                    var reg = Region(pk.texture, tr, set.linear);
                    int px = Mathf.RoundToInt(off.x), py = Mathf.RoundToInt(off.y), rw = Mathf.RoundToInt(tr.width), rh = Mathf.RoundToInt(tr.height);
                    var nw = new Color32[W * H];
                    for (int y = 0; y < rh && py + y < H; y++)
                        for (int x = 0; x < rw && px + x < W; x++)
                            nw[(py + y) * W + px + x] = reg[y * rw + x];
                    // bản build trước: ảnh lẻ nén ASTC 6x6 (chỉ tính cho atlas ASTC; atlas không nén so thẳng với gốc)
                    double old = 99;
                    if (pk.texture.format.ToString().StartsWith("ASTC"))
                    {
                        var t = new Texture2D(W, H, TextureFormat.RGBA32, false, set.linear);
                        t.SetPixels32(src);
                        t.Apply(false);
                        EditorUtility.CompressTexture(t, TextureFormat.ASTC_6x6, TextureCompressionQuality.Normal);
                        t.Apply(false);
                        old = Psnr(src, Region(t, new Rect(0, 0, W, H), set.linear));
                        Object.DestroyImmediate(t);
                    }
                    dbs.Add((name, Psnr(src, nw), old));
                    Object.DestroyImmediate(st);
                    Object.DestroyImmediate(pk);
                }
                sb.AppendLine($"{set.atlas}: {files.Count} hình nguồn, thiếu {missing}, cắt viền trong suốt {cut}, chỗ đặt lệch chỗ cắt (phải 0) {padBad}; trang: " +
                              string.Join(", ", pages.Select(t => $"{t.width}x{t.height} {t.format}")));
                if (dbs.Count > 0)
                {
                    sb.AppendLine($"   PSNR atlas so file gốc: trung bình {dbs.Average(x => x.db):0.0} dB, thấp nhất {dbs.Min(x => x.db):0.0} ({dbs.OrderBy(x => x.db).First().n})");
                    if (astc)
                    {
                        var worse = dbs.Where(x => x.db < x.old - 1).ToList();
                        sb.AppendLine($"   ảnh lẻ ASTC 6x6 (bản cũ) so file gốc: trung bình {dbs.Average(x => x.old):0.0} dB, thấp nhất {dbs.Min(x => x.old):0.0}; " +
                                      $"atlas kém bản cũ hơn 1 dB: {worse.Count} {string.Join(", ", worse.Take(8).Select(x => $"{x.n} {x.old:0.0}→{x.db:0.0}"))}");
                    }
                }
            }
            var dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/PokiShots/batch"));
            Directory.CreateDirectory(dir);
            File.WriteAllText(Path.Combine(dir, "soat_atlas.txt"), sb.ToString());
            Debug.Log("[Soát atlas UI]\n" + sb);
        }

        static Color32[] Region(Texture tex, Rect tr, bool linear)
        {
            int w = Mathf.RoundToInt(tr.width), h = Mathf.RoundToInt(tr.height);
            var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, linear ? RenderTextureReadWrite.Linear : RenderTextureReadWrite.sRGB);
            var prev = RenderTexture.active;
            Graphics.Blit(tex, rt, new Vector2(tr.width / tex.width, tr.height / tex.height), new Vector2(tr.x / tex.width, tr.y / tex.height));
            RenderTexture.active = rt;
            var read = new Texture2D(w, h, TextureFormat.RGBA32, false, linear);
            read.ReadPixels(new Rect(0, 0, w, h), 0, 0, false);
            read.Apply(false);
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            var px = read.GetPixels32();
            Object.DestroyImmediate(read);
            return px;
        }

        // PSNR trên nền xám (phần trong suốt không tính màu), trùng hẳn = 99
        static double Psnr(Color32[] a, Color32[] b)
        {
            if (a.Length != b.Length) return 0;
            double se = 0;
            for (int i = 0; i < a.Length; i++)
            {
                for (int k = 0; k < 3; k++)
                {
                    double va = (a[i][k] * a[i].a + 150 * (255 - a[i].a)) / 255.0, vb = (b[i][k] * b[i].a + 150 * (255 - b[i].a)) / 255.0;
                    se += (va - vb) * (va - vb);
                }
                se += (a[i].a - b[i].a) * (double)(a[i].a - b[i].a);
            }
            double mse = se / (a.Length * 4.0);
            return mse < 1e-10 ? 99 : 10 * System.Math.Log10(255.0 * 255.0 / mse);
        }

        static bool SoftMasked(Transform t)
        {
            for (var x = t; x != null; x = x.parent)
            {
                var r = x.GetComponent<RectMask2D>();
                if (r && r.softness != Vector2Int.zero) return true;
            }
            return false;
        }

        static int SlotRectMasks(GameObject root, List<string> report)
        {
            int n = 0;
            foreach (var mask in root.GetComponentsInChildren<Mask>(true))
            {
                if (!SlotMasks.Contains(mask.name) || PrefabUtility.IsPartOfPrefabInstance(mask)) continue;
                // RectMask2D cắt theo khung thẳng trục: cột hay cha bị xoay thì giữ Mask
                bool rotated = false;
                for (var x = mask.transform; x != null; x = x.parent)
                    if (Quaternion.Angle(x.localRotation, Quaternion.identity) > 0.01f) rotated = true;
                if (rotated)
                {
                    report.Add($"   giữ Mask {mask.name}: có xoay");
                    continue;
                }
                var img = mask.GetComponent<Image>();
                bool show = mask.showMaskGraphic;
                var go = mask.gameObject;
                Object.DestroyImmediate(mask, true);
                if (!go.GetComponent<RectMask2D>()) go.AddComponent<RectMask2D>();
                // ảnh làm mặt nạ vốn không vẽ (showMaskGraphic tắt): không còn Mask thì tắt hẳn, hoặc giữ nhận chạm mà trong suốt
                if (img && !show)
                {
                    if (!img.raycastTarget) img.enabled = false;
                    else
                    {
                        var c = img.color;
                        c.a = 0;
                        img.color = c;
                        img.canvasRenderer.cullTransparentMesh = true;
                    }
                }
                n++;
            }
            return n;
        }
    }
}
