// Khung UI nét thẳng để so sánh với bản vẽ tay (người dùng 2026-12-06: "các shader bao quanh UI này bạn làm 1 bản nữa nét thẳng đẹp bình thường
// để tôi so sánh xem bản nào đẹp hơn, cả viền trắng và đen (toggle trong setting)"; rồi "làm cách 2": toàn bộ khung UI).
// Menu "PokiClash/Prefab/Sảnh và đảo/Khung UI: nét thẳng (so sánh)":
// - nhập các ảnh <tên>_thang.png (ArtGen/UIKit/nan_thang.py cho Shop/v3 và Baked/Sketch; ArtGen/Hud/sanh_v4/ve_khung_thang.py cho Hud/v4) với
//   cùng cài đặt nhập như bản vẽ tay (border 9 phần, nén từng nền tảng);
// - dựng Assets/02 Data/FrameSkinMap.asset (cặp vẽ tay ↔ nét thẳng), gán App.frameSkins trong App.prefab; FrameSkin đổi lúc chạy, prefab
//   vẫn giữ bản vẽ tay;
// - thẻ giấy nghiêng ở hàng nút đáy sảnh (App.prefab hang_nut) và Nhà (Screens/Home.prefab hang_nut_nha) gắn StraightTilt (ghi góc nghiêng);
// - App.prefab, Dialogs/HoSo.prefab: ô sảnh khung_bo / nen_bo giữ FrameSkin riêng như bản đầu;
// - Screens/Notebook.prefab: dòng "Khung UI nét thẳng" (icon bánh răng) nhân bản dòng "Bỏ qua đi tàu" (NotebookShipMenu.CloneRow), gán
//   NotebookScene.p.frameT; đã có dòng (tên cũ "Viền ô nét thẳng") thì chỉ đổi chữ.
// Chạy lại được. Menu dựng lại hàng nút đáy / ô sảnh (HubDockMenu, HomeDockMenu, Sảnh bản 4) xoá rồi tạo mới thì mất StraightTilt / FrameSkin
// của chúng: chạy lại menu này sau. Chọn xong một bản thì bỏ FrameSkin, FrameSkinMap, StraightTilt, dòng Sổ tay và settings.frameStraight.
using System.Collections.Generic;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class FrameSkinMenu
    {
        const string AppPath = "Assets/04 Prefabs/App/App.prefab";
        const string HoSoPath = "Assets/04 Prefabs/Dialogs/HoSo.prefab";
        const string HomePath = "Assets/04 Prefabs/Screens/Home.prefab";
        const string NotebookPath = "Assets/04 Prefabs/Screens/Notebook.prefab";
        const string MapPath = "Assets/02 Data/FrameSkinMap.asset";
        const string Art = "Assets/03 Art/";
        const string IconPath = "Assets/03 Art/Icons/CaiDat/icon_cd_banh_rang.png";
        const string RowName = "hang_VienNetThang", Label = "Khung UI nét thẳng", OldLabel = "Viền ô nét thẳng";
        static readonly string[] Platforms = { "Standalone", "Android", "iPhone", "WebGL" };

        // khung vẽ tay có bản nét thẳng (đường dẫn trong 03 Art, bỏ .png); o_san_vien = khung_bo (cùng ảnh) nên bản thẳng chép từ khung_bo_thang
        static readonly string[] Frames =
        {
            "Hud/v4/khung_bo", "Hud/v4/nen_bo",
            "Shop/v3/vien", "Shop/v3/nut_gia", "Shop/v3/nut_gia_an", "Shop/v3/to_toi", "Shop/v3/o_nen", "Shop/v3/o_tron", "Shop/v3/o_tron_nut",
            "Shop/v3/o_mon", "Shop/v3/muc_bang", "Shop/v3/muc_chon", "Shop/v3/vien_o_chuoi", "Shop/v3/the_nen", "Shop/v3/o_san_nen",
            "Shop/v3/o_san_day", "Shop/v3/o_san_vien", "Shop/v3/vien_cot", "Shop/v3/nhan_gia_tri", "Shop/v3/the_phai",
            "Baked/Sketch/sk_PanelThin", "Baked/Sketch/sk_Pill", "Baked/Sketch/sk_Panel", "Baked/Sketch/sk_PanelFlat", "Baked/Sketch/sk_Button",
            "Baked/Sketch/sk_ButtonPressed", "Baked/Sketch/sk_CardFrame", "Baked/Sketch/sk_BarTrack", "Baked/Sketch/sk_BarFill",
            "Baked/Sketch/sk_BarFillTron", "Baked/Sketch/sk_Stick", "Baked/Sketch/sk_Round", "Baked/Sketch/sk_RoundPressed", "Baked/Sketch/sk_Dot",
            "Baked/Sketch/sk_InkDot",
        };

        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Khung UI: nét thẳng (so sánh)", priority = 73)]
        public static void Build()
        {
            var pairs = new List<FrameSkinMap.Pair>();
            var missing = new List<string>();
            foreach (var f in Frames)
            {
                string src = Art + f + ".png", dst = Art + f + "_thang.png";
                CopyImport(src, dst);
                var hand = AssetDatabase.LoadAssetAtPath<Sprite>(src);
                var straight = AssetDatabase.LoadAssetAtPath<Sprite>(dst);
                if (hand && straight) pairs.Add(new FrameSkinMap.Pair { hand = hand, straight = straight });
                else missing.Add(f);
            }
            if (missing.Count > 0)
                Debug.LogWarning("[Khung thẳng] Thiếu ảnh (chạy py -3 -I ArtGen/UIKit/nan_thang.py): " + string.Join(", ", missing));

            var map = AssetDatabase.LoadAssetAtPath<FrameSkinMap>(MapPath);
            if (!map)
            {
                map = ScriptableObject.CreateInstance<FrameSkinMap>();
                AssetDatabase.CreateAsset(map, MapPath);
            }
            map.pairs = pairs;
            EditorUtility.SetDirty(map);
            AssetDatabase.SaveAssets();

            var tiles = new[] { Pair(pairs, "Hud/v4/khung_bo"), Pair(pairs, "Hud/v4/nen_bo") };
            string app = EditApp(map, tiles), hoso = Attach(HoSoPath, tiles) + " ảnh", home = Tilt(HomePath, "hang_nut_nha") + " thẻ";
            string row = NotebookRow();
            Debug.Log($"[Khung thẳng] Bảng {pairs.Count} cặp ({MapPath}); App.prefab: {app}; HoSo.prefab: {hoso}; Home.prefab: {home}; Sổ tay: {row}");
        }

        static (Sprite hand, Sprite straight) Pair(List<FrameSkinMap.Pair> pairs, string f)
        {
            var hand = AssetDatabase.LoadAssetAtPath<Sprite>(Art + f + ".png");
            foreach (var p in pairs)
                if (p.hand == hand)
                    return (p.hand, p.straight);
            return (null, null);
        }

        // cài đặt nhập của bản thẳng = bản vẽ tay (kiểu sprite, border, lọc, nén chung và từng nền tảng)
        static void CopyImport(string src, string dst)
        {
            if (!(AssetImporter.GetAtPath(dst) is TextureImporter)) AssetDatabase.ImportAsset(dst, ImportAssetOptions.ForceSynchronousImport);
            var a = AssetImporter.GetAtPath(src) as TextureImporter;
            var b = AssetImporter.GetAtPath(dst) as TextureImporter;
            if (!a || !b) return;
            var ts = new TextureImporterSettings();
            a.ReadTextureSettings(ts);
            b.SetTextureSettings(ts);
            b.textureCompression = a.textureCompression;
            b.compressionQuality = a.compressionQuality;
            b.crunchedCompression = a.crunchedCompression;
            b.maxTextureSize = a.maxTextureSize;
            foreach (var p in Platforms)
            {
                var s = a.GetPlatformTextureSettings(p);
                if (s.overridden) b.SetPlatformTextureSettings(s);
                else b.ClearPlatformTextureSettings(p);
            }
            b.SaveAndReimport();
        }

        // App.prefab: gán bảng, ô sảnh giữ FrameSkin riêng, thẻ nghiêng hàng nút đáy gắn StraightTilt
        static string EditApp(FrameSkinMap map, (Sprite hand, Sprite straight)[] tiles)
        {
            var root = PrefabUtility.LoadPrefabContents(AppPath);
            try
            {
                var appComp = root.GetComponentInChildren<App>(true);
                if (!appComp) return "lỗi: không thấy App";
                var so = new SerializedObject(appComp);
                var prop = so.FindProperty("frameSkins");
                if (prop == null) return "lỗi: App chưa có frameSkins (chưa biên dịch?)";
                prop.objectReferenceValue = map;
                so.ApplyModifiedPropertiesWithoutUndo();
                int n = AttachIn(root, tiles), t = TiltIn(root, "hang_nut");
                PrefabUtility.SaveAsPrefabAsset(root, AppPath);
                return $"gán bảng, {n} ô sảnh, {t} thẻ nghiêng";
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        static int Attach(string path, (Sprite hand, Sprite straight)[] pairs)
        {
            var root = PrefabUtility.LoadPrefabContents(path);
            try
            {
                int n = AttachIn(root, pairs);
                if (n > 0) PrefabUtility.SaveAsPrefabAsset(root, path);
                return n;
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        static int AttachIn(GameObject root, (Sprite hand, Sprite straight)[] pairs)
        {
            int n = 0;
            foreach (var img in root.GetComponentsInChildren<Image>(true))
                foreach (var (hand, straight) in pairs)
                {
                    if (!hand || !straight || (img.sprite != hand && img.sprite != straight)) continue;
                    if (img.sprite != hand)
                    {
                        img.sprite = hand; // prefab giữ bản vẽ tay (mặc định)
                        PrefabUtility.RecordPrefabInstancePropertyModifications(img);
                    }
                    var fs = img.GetComponent<FrameSkin>();
                    if (!fs) fs = img.gameObject.AddComponent<FrameSkin>();
                    fs.Setup(hand, straight);
                    PrefabUtility.RecordPrefabInstancePropertyModifications(fs);
                    n++;
                    break;
                }
            return n;
        }

        static int Tilt(string path, string dock)
        {
            var root = PrefabUtility.LoadPrefabContents(path);
            try
            {
                int n = TiltIn(root, dock);
                if (n > 0) PrefabUtility.SaveAsPrefabAsset(root, path);
                return n;
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // thẻ giấy của hàng nút đáy: ô cha của mỗi SketchButton trong hàng, đang nghiêng (đã có StraightTilt thì giữ góc đã ghi)
        static int TiltIn(GameObject root, string dock)
        {
            Transform bar = null;
            foreach (var t in root.GetComponentsInChildren<Transform>(true))
                if (t.name == dock)
                {
                    bar = t;
                    break;
                }
            if (!bar) return 0;
            int n = 0;
            var seen = new HashSet<Transform>();
            foreach (var btn in bar.GetComponentsInChildren<SketchButton>(true))
            {
                var slot = btn.transform.parent;
                if (!slot || slot == bar || !seen.Add(slot)) continue;
                var st = slot.GetComponent<StraightTilt>();
                float z = Mathf.DeltaAngle(0, slot.localEulerAngles.z);
                if (!st)
                {
                    if (Mathf.Abs(z) < 0.01f) continue;
                    st = slot.gameObject.AddComponent<StraightTilt>();
                    st.Setup(z);
                    PrefabUtility.RecordPrefabInstancePropertyModifications(st);
                }
                n++;
            }
            return n;
        }

        static string NotebookRow()
        {
            var contents = PrefabUtility.LoadPrefabContents(NotebookPath);
            try
            {
                var scene = contents.GetComponentInChildren<NotebookScene>(true);
                var so = new SerializedObject(scene);
                var frame = so.FindProperty("p.frameT");
                if (frame == null) return "lỗi: NotebookScene chưa có p.frameT (chưa biên dịch?)";
                if (frame.objectReferenceValue is SakugaToggle have)
                {
                    int renamed = 0;
                    foreach (var t in have.transform.parent.GetComponentsInChildren<TextMeshProUGUI>(true))
                        if (t.text == OldLabel)
                        {
                            t.text = Label;
                            renamed++;
                        }
                    if (renamed == 0) return "đã có dòng";
                    PrefabUtility.SaveAsPrefabAsset(contents, NotebookPath);
                    return "đổi chữ dòng thành " + Label;
                }
                var ship = so.FindProperty("p.shipT").objectReferenceValue as SakugaToggle;
                if (!ship) return "lỗi: chưa có dòng Bỏ qua đi tàu để nhân bản (chạy menu Sổ tay: thêm dòng Bỏ qua đi tàu trước)";
                var row = ship.transform.parent;
                frame.objectReferenceValue = NotebookShipMenu.CloneRow(row, row, RowName, Label, IconPath);
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(contents, NotebookPath);
                return "thêm dòng dưới Bỏ qua đi tàu";
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }
    }
}
