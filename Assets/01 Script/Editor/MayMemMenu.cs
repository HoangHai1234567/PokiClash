// Mây mềm (người dùng 2026-11-28: "phần mây đang bị quá nhiều và outline quá đậm, bạn hãy học hỏi mây kiểu này, làm nó to hơn, ít mây
// đi, bỏ outline đậm và làm nó mềm mại hơn"; ảnh mẫu ArtGen/UI/may_mem/ref_may_mem.png). Hình mây may_mem_1..4 (ArtGen/UI/may_mem/ve_may.py
// --xuat): ruột trắng, viền xám nhạt mảnh, vài nét cong ở khe; tông đậm nhạt từng đám ghi ở màu Image (lớp trước xám hơn, vẽ sau).
// Menu "PokiClash/Prefab/Sảnh và đảo/Mây mềm: vành sảnh, Nhà, Casino, chuyến tàu" vá tại chỗ, không dựng lại cả màn:
// - ChuyenTau.prefab: dải mây còn 32 đám hình mới (ShipVoyage dùng ~21 cho màn dọc, đám to 600–1000);
// - Hub.prefab: vành mây rời (may_vien_roi) và mây che từng đảo (suong_mu) dựng lại theo hub_map.json (ArtGen/Islands/sanh_moi/
//   may_mem_sanh.py --ghi: 506 → ~150 đám vành, mây che soát kín đảo);
// - Home.prefab: vành mây dựng lại bằng HomeSceneMenu.BuildClouds (một hàng đám to quanh mép);
// - Arena.prefab, Casino.prefab: vành mây dày phủ kín biển ngoài mép đảo (người dùng 2026-12-04: "làm mây che thêm phần ngoài rìa này
//   ở đảo đấu trường và cả đảo casino"; kéo dư trên 420 cho banner nên vành một hàng cũ lộ biển trống): đọc may_ria_dao.json do
//   ArtGen/Islands/may_ria_dao.py --ghi sinh; menu riêng "Mây rìa: đảo Đấu Trường, Casino" chỉ vá hai màn này.
// DayNight của từng màn: thay tham chiếu mây cũ bằng mây mới ở clouds / cloudsAbove. Chạy lại được.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    public static class MayMemMenu
    {
        const string VoyagePath = "Assets/04 Prefabs/Screens/ChuyenTau.prefab";
        const string HubPath = "Assets/04 Prefabs/Screens/Hub.prefab";
        const string HomePath = "Assets/04 Prefabs/Screens/Home.prefab";
        const string CasinoPath = "Assets/04 Prefabs/Screens/Casino.prefab";
        const string ArenaPath = "Assets/04 Prefabs/Screens/Arena.prefab";
        const string RimJson = "Assets/03 Art/Islands/may_ria_dao.json";
        const string MapJson = "Assets/03 Art/Islands/hub_map.json";
        static readonly string[] Props = { "clouds", "cloudsAbove" };

        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Mây mềm: vành sảnh, Nhà, Casino, chuyến tàu", priority = 66)]
        public static void Run()
        {
            for (int i = 1; i <= 4; i++) AssetDatabase.ImportAsset($"Assets/03 Art/Islands/may_mem_{i}.png", ImportAssetOptions.ForceUpdate);
            AssetDatabase.ImportAsset(MapJson, ImportAssetOptions.ForceUpdate);
            var assets = AssetDatabase.LoadAssetAtPath<UiAssets>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:UiAssets")[0]));
            Theme.Init(assets);
            var arts = ShipBuild.CloudArts();
            if (arts.Length < 4)
            {
                Debug.LogError("[Mây mềm] Thiếu Assets/03 Art/Islands/may_mem_1..4.png: chạy ArtGen/UI/may_mem/ve_may.py --xuat");
                return;
            }
            AtlasAndLibrary();
            Voyage(arts);
            Hub();
            Ring(HomePath, "Nhà", layer => HomeSceneMenu.CloudFrame(out var size, out var pierX) ? HomeSceneMenu.BuildClouds(layer, size, pierX) : null);
            Ring(CasinoPath, "Đảo Casino", CasinoSceneMenu.RebuildClouds);
            Ring(ArenaPath, "Đảo Đấu Trường", ArenaSceneMenu.RebuildClouds);
            AssetDatabase.SaveAssets();
            Debug.Log("[Mây mềm] Xong: chuyến tàu, sảnh, Nhà, đảo Casino, đảo Đấu Trường.");
        }

        // vá riêng vành mây hai đảo đi tàu (không dựng lại cả màn, giữ sóng bờ / phần động / đèn đêm đã gắn). Chạy lại được.
        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Mây rìa: đảo Đấu Trường, Casino", priority = 68)]
        public static void Isles()
        {
            for (int i = 1; i <= 4; i++) AssetDatabase.ImportAsset($"Assets/03 Art/Islands/may_mem_{i}.png");
            if (!File.Exists(RimJson)) Debug.LogWarning("[Mây rìa] Chưa có " + RimJson + " (ArtGen/Islands/may_ria_dao.py --ghi): dựng vành một hàng như cũ.");
            Ring(ArenaPath, "Đảo Đấu Trường", ArenaSceneMenu.RebuildClouds);
            Ring(CasinoPath, "Đảo Casino", CasinoSceneMenu.RebuildClouds);
            AssetDatabase.SaveAssets();
        }

        // vành mây dày của đảo đi tàu theo may_ria_dao.json (khoá "arena" / "casino"): mỗi đám [x, y, rộng, lật, hình 0..3, tông], px ảnh đảo
        // gốc trên trái, đã né khung công trình (như KeepClear) và chừa chỗ tàu đậu, thứ tự vẽ sẵn (đám trắng trước, đám xám sau).
        // Chưa có file / khoá / hình mây thì null (menu dựng màn dùng vành một hàng cũ).
        internal static Image[] IsleRim(RectTransform layer, string key)
        {
            if (!File.Exists(RimJson)) return null;
            var isle = J.Obj(J.Obj(MiniJson.Parse(File.ReadAllText(RimJson))), key);
            var arts = ShipBuild.CloudArts();
            if (isle == null || arts.Length < 4) return null;
            float w = (float)J.Num(isle, "w"), h = (float)J.Num(isle, "h");
            var list = new List<Image>();
            foreach (var o in J.Arr(isle, "clouds"))
            {
                var c = J.Arr(o);
                if (c.Count < 6) continue;
                float x = Convert.ToSingle(c[0]), y = Convert.ToSingle(c[1]), cw = Convert.ToSingle(c[2]), tone = Convert.ToSingle(c[5]);
                var sp = arts[Mathf.Clamp(Convert.ToInt32(c[4]), 0, arts.Length - 1)];
                var img = HomeSceneMenu.Img(layer, "may_" + list.Count, sp, new Color(tone, tone, tone, 1));
                img.material = null;
                var rt = img.rectTransform;
                rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
                rt.pivot = new Vector2(0.5f, 0.5f);
                rt.sizeDelta = new Vector2(cw, cw * sp.rect.height / sp.rect.width);
                rt.localScale = new Vector3(Convert.ToInt32(c[3]) != 0 ? -1 : 1, 1, 1);
                rt.anchoredPosition = new Vector2(x - w / 2, h / 2 - y);
                list.Add(img);
            }
            if (list.Count == 0) return null;
            Debug.Log($"[Mây rìa] {key}: {list.Count} đám theo {RimJson}");
            return list.ToArray();
        }

        // Atlas 4 hình mây (gộp lệnh vẽ khi các đám xen kẽ hình) + danh mục ảnh (đảo vùng đất gọi App.Art.Get("may_mem_<k>") cho vành mây,
        // mây trôi, mây phủ vùng: island_anim.json, zones.json do ArtGen/Islands/may_mem_dao.py ghi). Không đụng prefab.
        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Mây mềm: atlas + danh mục ảnh (đảo vùng đất)", priority = 67)]
        public static void AtlasAndLibrary()
        {
            for (int i = 1; i <= 4; i++) AssetDatabase.ImportAsset($"Assets/03 Art/Islands/may_mem_{i}.png", ImportAssetOptions.ForceUpdate);
            AtlasMenu.BuildMayMem();
            ArtImporter.BuildLibrary();
        }

        // ---------- chuyến tàu ----------

        static void Voyage(Sprite[] arts)
        {
            var root = PrefabUtility.LoadPrefabContents(VoyagePath);
            try
            {
                var v = root.GetComponentInChildren<ShipVoyage>(true);
                if (!v)
                {
                    Debug.LogError("[Mây mềm] Không thấy ShipVoyage trong " + VoyagePath);
                    return;
                }
                var so = new SerializedObject(v);
                var arr = so.FindProperty("clouds");
                var list = new List<Image>();
                for (int i = 0; i < arr.arraySize; i++)
                    if (arr.GetArrayElementAtIndex(i).objectReferenceValue is Image im && im)
                        list.Add(im);
                var keep = list.Take(ShipBuild.VoyageClouds).ToList();
                foreach (var x in list.Skip(ShipBuild.VoyageClouds)) Object.DestroyImmediate(x.gameObject);
                for (int i = 0; i < keep.Count; i++)
                {
                    keep[i].sprite = arts[i % arts.Length];
                    keep[i].color = Color.white;
                }
                arr.arraySize = keep.Count;
                for (int i = 0; i < keep.Count; i++) arr.GetArrayElementAtIndex(i).objectReferenceValue = keep[i];
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(root, VoyagePath);
                Debug.Log($"[Mây mềm] {VoyagePath}: dải mây {list.Count} → {keep.Count} đám, hình may_mem_1..4");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        // ---------- sảnh ----------

        internal static void Hub()
        {
            var json = AssetDatabase.LoadAssetAtPath<TextAsset>(MapJson);
            var map = J.Obj(MiniJson.Parse(json.text));
            if (J.Arr(map, "cloudArt").Count == 0)
            {
                Debug.LogError("[Mây mềm] hub_map.json chưa có mây mềm: chạy ArtGen/Islands/sanh_moi/may_mem_sanh.py --ghi");
                return;
            }
            var view = J.Arr(map, "view");
            float vw = Convert.ToSingle(view[0]), vh = Convert.ToSingle(view[1]);
            var arts = HubMapMenu.CloudArts(map);
            var contents = PrefabUtility.LoadPrefabContents(HubPath);
            try
            {
                var ringRt = contents.GetComponentsInChildren<RectTransform>(true).FirstOrDefault(t => t.name == "may_vien_roi");
                var ring = ringRt ? ringRt.GetComponent<CloudRing>() : null;
                var fog = contents.GetComponentInChildren<HubFog>(true);
                if (!ring || !fog)
                {
                    Debug.LogError("[Mây mềm] Hub thiếu may_vien_roi (CloudRing) hoặc suong_mu (HubFog): chạy menu Sảnh bản đồ thế giới trước");
                    return;
                }
                // mây cũ
                var oldRing = new HashSet<Object>(Clouds(ring));
                var fso = new SerializedObject(fog);
                var gp = fso.FindProperty("groups");
                var groups = new List<(Elem zone, RectTransform root)>();
                var oldFog = new HashSet<Object>();
                for (int i = 0; i < gp.arraySize; i++)
                {
                    var g = gp.GetArrayElementAtIndex(i);
                    var groot = g.FindPropertyRelative("root").objectReferenceValue as RectTransform;
                    groups.Add(((Elem)g.FindPropertyRelative("zone").intValue, groot));
                    var cl = g.FindPropertyRelative("clouds");
                    for (int k = 0; k < cl.arraySize; k++)
                        if (cl.GetArrayElementAtIndex(k).objectReferenceValue) oldFog.Add(cl.GetArrayElementAtIndex(k).objectReferenceValue);
                }
                var snap = Snapshot(contents, oldRing, oldFog);

                // vành mây rời
                var newRing = HubMapMenu.RingClouds(ringRt, map, arts, vw, vh);
                Kill(oldRing);
                ring.Setup(newRing, Hole(ring));
                EditorUtility.SetDirty(ring);

                // mây che từng đảo
                var realms = J.Arr(map, "realms").Select(J.Obj).ToDictionary(r => Keys.ToElem(J.Str(r, "zone")));
                var built = new List<HubFog.Group>();
                var newFog = new List<Image>();
                foreach (var (zone, groot) in groups)
                {
                    if (!groot || !realms.TryGetValue(zone, out var realm))
                    {
                        Debug.LogWarning("[Mây mềm] Bỏ nhóm mây che " + zone + ": thiếu gốc nhóm hoặc vùng trong hub_map.json");
                        continue;
                    }
                    var a = J.Arr(realm, "at");
                    var c0 = new Vector2(Convert.ToSingle(a[0]), Convert.ToSingle(a[1]));
                    var imgs = HubMapMenu.FogClouds(groot, realm, arts, vw, vh, c0, out var hits);
                    newFog.AddRange(imgs);
                    built.Add(new HubFog.Group { zone = zone, root = groot, clouds = imgs, hits = hits, yields = HubMapMenu.FogYields(realm, imgs.Length) });
                }
                Kill(oldFog);
                fog.Setup(built.ToArray());
                EditorUtility.SetDirty(fog);
                Restore(snap, newRing, newFog.ToArray());
                PrefabUtility.SaveAsPrefabAsset(contents, HubPath);
                Debug.Log($"[Mây mềm] {HubPath}: vành mây {oldRing.Count} → {newRing.Length} đám, mây che đảo {oldFog.Count} → {newFog.Count} đám");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        // ---------- Nhà, đảo Casino, đảo Đấu Trường: vành mây quanh mép ----------

        static void Ring(string path, string label, Func<RectTransform, Image[]> build)
        {
            var contents = PrefabUtility.LoadPrefabContents(path);
            try
            {
                var ring = contents.GetComponentInChildren<CloudRing>(true);
                if (!ring)
                {
                    Debug.LogWarning($"[Mây mềm] {label}: không thấy CloudRing trong {path}");
                    return;
                }
                var old = new HashSet<Object>(Clouds(ring));
                var snap = Snapshot(contents, old);
                var imgs = build(ring.Layer);
                if (imgs == null || imgs.Length == 0)
                {
                    Debug.LogError($"[Mây mềm] {label}: không dựng được vành mây mới, giữ bản cũ");
                    return;
                }
                Kill(old);
                ring.Setup(imgs, Hole(ring));
                EditorUtility.SetDirty(ring);
                Restore(snap, imgs);
                PrefabUtility.SaveAsPrefabAsset(contents, path);
                Debug.Log($"[Mây mềm] {path}: vành mây {old.Count} → {imgs.Length} đám");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
        }

        // ---------- dùng chung ----------

        static Image[] Clouds(CloudRing ring)
        {
            var arr = new SerializedObject(ring).FindProperty("clouds");
            var list = new List<Image>();
            for (int i = 0; i < arr.arraySize; i++)
                if (arr.GetArrayElementAtIndex(i).objectReferenceValue is Image im && im)
                    list.Add(im);
            return list.ToArray();
        }

        static float Hole(CloudRing ring)
        {
            var p = new SerializedObject(ring).FindProperty("holeRadius");
            return p != null && p.floatValue > 0 ? p.floatValue : 290;
        }

        static void Kill(IEnumerable<Object> objs)
        {
            foreach (var o in objs.ToList())
                if (o is Component c && c)
                    Object.DestroyImmediate(c.gameObject);
        }

        // DayNight nào đang nhuộm nhóm mây cũ nào, ở mảng nào (trước khi xoá mây cũ)
        sealed class Snap
        {
            public DayNight dn;
            public bool[,] had; // [mảng, nhóm]
        }

        static List<Snap> Snapshot(GameObject root, params HashSet<Object>[] olds)
        {
            var list = new List<Snap>();
            foreach (var dn in root.GetComponentsInChildren<DayNight>(true))
            {
                var so = new SerializedObject(dn);
                var s = new Snap { dn = dn, had = new bool[Props.Length, olds.Length] };
                for (int p = 0; p < Props.Length; p++)
                {
                    var arr = so.FindProperty(Props[p]);
                    for (int i = 0; arr != null && i < arr.arraySize; i++)
                    {
                        var o = arr.GetArrayElementAtIndex(i).objectReferenceValue;
                        if (!o) continue;
                        for (int k = 0; k < olds.Length; k++)
                            if (olds[k].Contains(o))
                                s.had[p, k] = true;
                    }
                }
                list.Add(s);
            }
            return list;
        }

        // bỏ tham chiếu đã mất (mây cũ vừa xoá), thêm mây mới vào đúng mảng từng có nhóm cũ tương ứng
        static void Restore(List<Snap> snaps, params Image[][] news)
        {
            foreach (var s in snaps)
            {
                if (!s.dn) continue;
                var so = new SerializedObject(s.dn);
                bool changed = false;
                for (int p = 0; p < Props.Length; p++)
                {
                    var arr = so.FindProperty(Props[p]);
                    if (arr == null) continue;
                    var keep = new List<Object>();
                    for (int i = 0; i < arr.arraySize; i++)
                    {
                        var o = arr.GetArrayElementAtIndex(i).objectReferenceValue;
                        if (o) keep.Add(o);
                    }
                    bool add = false;
                    for (int k = 0; k < news.Length && k < s.had.GetLength(1); k++)
                        if (s.had[p, k])
                        {
                            keep.AddRange(news[k]);
                            add = true;
                        }
                    if (!add && keep.Count == arr.arraySize) continue;
                    arr.arraySize = keep.Count;
                    for (int i = 0; i < keep.Count; i++) arr.GetArrayElementAtIndex(i).objectReferenceValue = keep[i];
                    changed = true;
                }
                if (changed) so.ApplyModifiedPropertiesWithoutUndo();
            }
        }
    }
}
