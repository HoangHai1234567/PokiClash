// Menu "PokiClash/Prefab/Giao diện chung/Bộ UI mới: nút (viền 6, khối cong, tròn không vành giấy)" (2026-12-02). Người dùng duyệt bộ UI
// web Web/sakuga_kit rồi dặn "apply thẳng vào game". Chạy lại được.
// 1) Nhập sprite Assets/03 Art/Baked/Sketch2 (vẽ bằng ArtGen/UIKit/ve_nut_v2.py): cách nhập chép từ sk_Button (tuyến tính, không mipmap,
//    không nén), nút chữ nhật cắt 9 mảnh theo nut_v2.json.
// 2) Mọi SketchButton trong Assets/04 Prefabs đang dùng sprite nút cũ (sk_Button / sk_Round) hoặc đã là bản 2:
//    - đổi sang sprite của cỡ gần nhất (to 128, vừa 100, nhỏ 76, tí 60), pixelsPerUnitMultiplier = 1 nên viền mực 6 với mọi cỡ
//      (cũ: Nut_Vua 4,8, Nut_Nho / Nut_Ti 3,75 do cùng sprite 128 px mà hệ số khác);
//    - khối bám cạnh cong; đè thì sprite không khối và chữ tụt đúng độ cao khối (SketchButton.lip);
//    - nút tròn bỏ vành giấy: ẩn lõi "loi", mặt nút tô thẳng màu vai trò;
//    - chữ về giữa mặt nút: bỏ phần bù (-3, +5) của sprite cũ, nhấc lên nửa khối (chỉ lần đầu; nút đổi bằng bản đầu bị nhấc chồng
//      thì menu "căn chữ giữa nút" sửa, CanChu);
//    - nút chính (đang thở, hoặc chữ Xuất trận / Nhận / Nhận thưởng / Lên cấp / Tiến hóa / Đánh) có cú va chạm BAM!; thêm lớp "sakuga_sau"
//      (SakugaFx.sau) làm anh em liền trước để vẽ sao nổ sau nút như back layer của repo.
// Nút có sprite riêng (máy bi, nút vẽ tay riêng) và nút noMotion giữ nguyên hình.
using System.Collections.Generic;
using System.IO;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class NutV2Menu
    {
        const string Dir = "Assets/03 Art/Baked/Sketch2";
        const string SrcSprite = "Assets/03 Art/Baked/Sketch/sk_Button.png";
        const string LopPrefab = "Assets/04 Prefabs/Kit/SakugaLop.prefab";

        // cỡ: tên, cao, khối, hệ số hiệu ứng, viền 9 mảnh (trái, dưới, phải, trên) khớp nut_v2.json
        static readonly (string ten, float cao, float khoi, float fx, Vector4 vien)[] Co =
        {
            ("To", 128, 12, 1f, new Vector4(47, 59, 44, 44)),
            ("Vua", 100, 10, 0.85f, new Vector4(38, 48, 36, 36)),
            ("Nho", 76, 8, 0.7f, new Vector4(31, 39, 29, 29)),
            ("Ti", 60, 6, 0.6f, new Vector4(26, 32, 24, 24)),
        };

        static readonly HashSet<string> ChuNutChinh = new HashSet<string>
        {
            "XUẤT TRẬN", "NHẬN", "NHẬN THƯỞNG", "LÊN CẤP", "TIẾN HÓA", "TIẾN HOÁ", "ĐÁNH", "ĐÁNH!",
        };

        [MenuItem("PokiClash/Prefab/Giao diện chung/Bộ UI mới: nút (viền 6, khối cong, tròn không vành giấy)")]
        public static void Run()
        {
            AssetDatabase.Refresh();
            NhapSprite();
            var log = new System.Text.StringBuilder();
            int prefabs = 0, nut = 0, tron = 0, chinh = 0, boQua = 0;
            var lop = AssetDatabase.LoadAssetAtPath<GameObject>(LopPrefab);
            var lopFx = lop ? lop.GetComponent<SakugaFx>() : null;
            Texture2D pal = null;
            Material mat = null;
            if (lopFx)
            {
                pal = new SerializedObject(lopFx).FindProperty("palette").objectReferenceValue as Texture2D;
                mat = lopFx.material;
            }
            string guidNut = AssetDatabase.AssetPathToGUID("Assets/01 Script/UI/Kit/SketchButton.cs");
            foreach (var g in AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/04 Prefabs" }))
            {
                string path = AssetDatabase.GUIDToAssetPath(g);
                if (!File.ReadAllText(path).Contains(guidNut)) continue;
                var root = PrefabUtility.LoadPrefabContents(path);
                bool doi = false;
                foreach (var b in root.GetComponentsInChildren<SketchButton>(true))
                {
                    int kq = Sua(b, pal, mat, log, path);
                    if (kq == 0)
                    {
                        boQua++;
                        continue;
                    }
                    doi = true;
                    nut++;
                    if (b.IsRound) tron++;
                    if (b.Primary) chinh++;
                }
                if (doi)
                {
                    PrefabUtility.SaveAsPrefabAsset(root, path);
                    prefabs++;
                }
                PrefabUtility.UnloadPrefabContents(root);
            }
            AssetDatabase.SaveAssets();
            Debug.Log($"[NutV2] Đã đổi {nut} nút ({tron} nút tròn, {chinh} nút chính) trong {prefabs} prefab; giữ nguyên {boQua} nút có hình riêng.\n" + log);
        }

        static Sprite Sp(string ten) => AssetDatabase.LoadAssetAtPath<Sprite>($"{Dir}/{ten}.png");

        static void NhapSprite()
        {
            var src = (TextureImporter)AssetImporter.GetAtPath(SrcSprite);
            var set = new TextureImporterSettings();
            src.ReadTextureSettings(set);
            foreach (var c in Co)
            foreach (var kieu in new[] { "sk_Nut2_{0}", "sk_Nut2_{0}_Nhan", "sk_Tron2_{0}", "sk_Tron2_{0}_Nhan" })
            {
                string p = $"{Dir}/{string.Format(kieu, c.ten)}.png";
                if (!(AssetImporter.GetAtPath(p) is TextureImporter ti))
                {
                    Debug.LogWarning("[NutV2] thiếu " + p + " (chạy ArtGen/UIKit/ve_nut_v2.py)");
                    continue;
                }
                ti.SetTextureSettings(set);
                ti.textureType = TextureImporterType.Sprite;
                ti.spriteImportMode = SpriteImportMode.Single;
                ti.spriteBorder = kieu.StartsWith("sk_Nut2") ? c.vien : Vector4.zero;
                ti.textureCompression = src.textureCompression;
                foreach (var plat in new[] { "Standalone", "Android", "iPhone", "WebGL" })
                {
                    var ps = src.GetPlatformTextureSettings(plat);
                    ps.name = plat;
                    ti.SetPlatformTextureSettings(ps);
                }
                ti.SaveAndReimport();
            }
        }

        static bool LaSpriteNut(Sprite s)
        {
            if (!s || !s.texture) return false;
            string n = s.texture.name;
            return n == "sk_Button" || n == "sk_ButtonPressed" || n == "sk_Round" || n == "sk_RoundPressed" || n.StartsWith("sk_Nut2") ||
                   n.StartsWith("sk_Tron2");
        }

        // 0 = bỏ qua (hình riêng), 1 = đã đổi
        static int Sua(SketchButton b, Texture2D pal, Material mat, System.Text.StringBuilder log, string path)
        {
            var bg = b.Bg;
            if (!bg || !LaSpriteNut(bg.sprite)) return 0;
            var r = bg.rectTransform.rect;
            float h = b.IsRound ? Mathf.Min(r.width, r.height) : r.height;
            if (h <= 0) h = b.IsRound ? Mathf.Min(bg.rectTransform.sizeDelta.x, bg.rectTransform.sizeDelta.y) : bg.rectTransform.sizeDelta.y;
            var c = Co[0];
            float best = float.MaxValue;
            foreach (var x in Co)
            {
                float d = Mathf.Abs(x.cao - h);
                if (d < best)
                {
                    best = d;
                    c = x;
                }
            }
            Undo.RecordObject(bg, "NutV2");
            Sprite thuong, nhan;
            if (b.IsRound)
            {
                thuong = Sp($"sk_Tron2_{c.ten}");
                nhan = Sp($"sk_Tron2_{c.ten}_Nhan");
                bg.type = Image.Type.Simple;
                bg.preserveAspect = true;
                // bỏ vành giấy: màu riêng (Tuỳ chỉnh) đang nằm ở lõi thì chuyển ra nền trước khi ẩn lõi
                var core = b.Core;
                if (core)
                {
                    if (b.Role == BtnColor.Custom) bg.color = core.color;
                    core.gameObject.SetActive(false);
                    b.SetCore(null);
                }
            }
            else
            {
                thuong = Sp($"sk_Nut2_{c.ten}");
                nhan = Sp($"sk_Nut2_{c.ten}_Nhan");
                bg.type = Image.Type.Sliced;
                bg.fillCenter = true;
            }
            if (!thuong || !nhan) return 0;
            bg.pixelsPerUnitMultiplier = 1;
            // chữ nằm giữa mặt nút (trên khối): bỏ phần bù mép lệch của sprite cũ, nhấc lên nửa khối (lần đầu dựng); nút đã đổi trước
            // 2026-12-02 bị nhấc chồng thì CanChu sửa
            if (b.Label)
            {
                if (!b.KieuMoi) b.Label.rectTransform.anchoredPosition += new Vector2(-CuBu.x, c.khoi * 0.5f - CuBu.y);
                else CanChu(b.Label.rectTransform, c.khoi);
            }
            bool noMotion = b.NoMotion;
            var um = b.GetComponent<UiMotion>();
            string chu = b.Label ? b.Label.text.Trim().ToUpperInvariant() : "";
            bool chinh = !noMotion && !b.IsRound && ((um && um.breath) || ChuNutChinh.Contains(chu));
            SakugaFx sau = chinh ? LopSau(b, pal, mat) : null;
            b.SetupV2(thuong, nhan, c.khoi, chinh, sau, c.fx);
            EditorUtility.SetDirty(b);
            EditorUtility.SetDirty(bg);
            if (chinh) log.AppendLine($"  nút chính: {Path.GetFileNameWithoutExtension(path)} / {b.name} \"{chu}\" ({c.ten})");
            return 1;
        }

        // Chữ nút của sprite cũ sk_Button / sk_Round đặt lệch (-3, +5) để bù mép vẽ lệch (phải 11 / trái 5, dưới 13 / trên 5 px). Sprite bản 2
        // cân hai bên, mặt nút cao hơn tâm khung đúng nửa khối. Bản đầu menu này (2026-12-02 sáng) nhấc thêm nửa khối mà quên bỏ phần bù cũ:
        // chữ mọi nút cao hơn mặt nút 5 đơn vị, lệch trái 3 (người dùng: "rất nhiều nút chưa căn chỉnh chính giữa", chữ DONE, dấu X).
        static readonly Vector2 CuBu = new Vector2(-3, 5);

        // chữ còn ở chỗ nhấc chồng (y = 5 + nửa khối) thì về giữa mặt nút: y = nửa khối, x bỏ -3. Chữ đặt riêng (y khác) chỉ sửa x khi x
        // đúng -3. Chạy lại không đổi gì thêm. Trả true nếu có đổi.
        static bool CanChu(RectTransform rt, float khoi)
        {
            var p = rt.anchoredPosition;
            var q = p;
            if (Mathf.Abs(p.y - (CuBu.y + khoi * 0.5f)) < 0.05f)
            {
                q.y = khoi * 0.5f;
                q.x = p.x - CuBu.x;
            }
            else if (Mathf.Abs(p.x - CuBu.x) < 0.05f) q.x = 0;
            if (q == p) return false;
            Undo.RecordObject(rt, "NutV2 căn chữ");
            rt.anchoredPosition = q;
            EditorUtility.SetDirty(rt);
            return true;
        }

        // độ cao khối theo sprite nút đang dùng (sk_Nut2_<cỡ> / sk_Tron2_<cỡ>[_Nhan]); sprite cũ thì đoán theo chiều cao như lúc đổi
        static float KhoiCua(SketchButton b)
        {
            var tex = b.Bg.sprite ? b.Bg.sprite.texture : null;
            if (tex)
            {
                string n = tex.name.Replace("_Nhan", "");
                foreach (var x in Co)
                    if (n == "sk_Nut2_" + x.ten || n == "sk_Tron2_" + x.ten) return x.khoi;
            }
            var r = b.Bg.rectTransform.rect;
            float h = b.IsRound ? Mathf.Min(r.width, r.height) : r.height;
            if (h <= 0) h = b.IsRound ? Mathf.Min(b.Bg.rectTransform.sizeDelta.x, b.Bg.rectTransform.sizeDelta.y) : b.Bg.rectTransform.sizeDelta.y;
            var c = Co[0];
            float best = float.MaxValue;
            foreach (var x in Co)
                if (Mathf.Abs(x.cao - h) < best)
                {
                    best = Mathf.Abs(x.cao - h);
                    c = x;
                }
            return c.khoi;
        }

        // Chỉ căn chữ các nút đã đổi sang bộ mới (không nhập sprite, không đụng phần khác); lưu prefab nào có đổi.
        [MenuItem("PokiClash/Prefab/Giao diện chung/Bộ UI mới: căn chữ giữa nút (sửa chữ cao, lệch trái)")]
        public static void CanChuMoiNut()
        {
            var log = new System.Text.StringBuilder();
            int prefabs = 0, nut = 0, rieng = 0;
            string guidNut = AssetDatabase.AssetPathToGUID("Assets/01 Script/UI/Kit/SketchButton.cs");
            foreach (var g in AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/04 Prefabs" }))
            {
                string path = AssetDatabase.GUIDToAssetPath(g);
                if (!File.ReadAllText(path).Contains(guidNut)) continue;
                var root = PrefabUtility.LoadPrefabContents(path);
                bool doi = false;
                foreach (var b in root.GetComponentsInChildren<SketchButton>(true))
                {
                    if (!b.KieuMoi || !b.Label || !b.Bg || !LaSpriteNut(b.Bg.sprite)) continue;
                    float k = KhoiCua(b);
                    if (CanChu(b.Label.rectTransform, k))
                    {
                        doi = true;
                        nut++;
                    }
                    else if (Mathf.Abs(b.Label.rectTransform.anchoredPosition.y - k * 0.5f) > 0.05f)
                    {
                        rieng++;
                        var lr = b.Label.rectTransform;
                        log.AppendLine($"  chữ đặt riêng (giữ): {Path.GetFileNameWithoutExtension(path)} / {b.name} \"{b.Label.text}\" sprite {b.Bg.sprite.texture.name} " +
                                       $"khoi {k} pos {lr.anchoredPosition} neo {lr.anchorMin}-{lr.anchorMax} co {lr.sizeDelta} nut {b.Rect.rect.size}");
                    }
                }
                if (doi)
                {
                    PrefabUtility.SaveAsPrefabAsset(root, path);
                    prefabs++;
                }
                PrefabUtility.UnloadPrefabContents(root);
            }
            AssetDatabase.SaveAssets();
            Debug.Log($"[NutV2] Căn chữ {nut} nút trong {prefabs} prefab; {rieng} nút chữ đặt riêng giữ nguyên.\n" + log);
        }

        // lớp vẽ sao nổ sau nút chính: anh em liền trước nút, khung 0, không chiếm chỗ trong layout, không bắt chạm
        static SakugaFx LopSau(SketchButton b, Texture2D pal, Material mat)
        {
            if (b.Back) return b.Back;
            var parent = b.transform.parent;
            if (!parent) return null; // nút là gốc prefab (Kit/Nut_*): bản sao trong prefab khác tự có lớp của nó
            var go = new GameObject("sakuga_sau", typeof(RectTransform), typeof(CanvasRenderer), typeof(SakugaFx), typeof(LayoutElement));
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            rt.SetSiblingIndex(b.transform.GetSiblingIndex());
            var brt = (RectTransform)b.transform;
            rt.anchorMin = brt.anchorMin;
            rt.anchorMax = brt.anchorMax;
            rt.pivot = brt.pivot;
            rt.anchoredPosition = brt.anchoredPosition;
            rt.sizeDelta = Vector2.zero;
            go.GetComponent<LayoutElement>().ignoreLayout = true;
            var fx = go.GetComponent<SakugaFx>();
            fx.Setup(pal, null, null);
            fx.sau = true;
            fx.raycastTarget = false;
            if (mat) fx.material = mat;
            return fx;
        }
    }
}
