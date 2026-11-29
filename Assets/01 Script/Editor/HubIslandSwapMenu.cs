// Đảo sảnh rời ít chi tiết (người dùng 2026-11-29: "các đảo ở màn home ... quá nhiều chi tiết gây loạn mắt", "giữ layout như ảnh gốc nhưng
// gen tách từng đảo ra rồi đặt chúng sát nhau, thậm chí đè lên nhau không sao, set layer trên dưới cho logic"; ArtGen/Islands/sanh_moi/
// dao_rieng/dua_vao_sanh.py ghi sanh_dao_<hệ>.png, hub_map.json "islands" theo thứ tự vẽ, island_anim.json, hub_night.json).
// Menu "PokiClash/Prefab/Sảnh và đảo/Đảo sảnh rời: thay ảnh đảo" vá Screens/Hub tại chỗ, không dựng lại cả bản đồ như HubMapMenu
// (giữ bảng vùng, bến tàu, nền, các vá sau này):
// - từng gốc "dao_<hệ>" trong lớp "dao": khung theo rect, thứ tự anh em theo "islands" (đảo sau đè đảo trước, ngay trên biển lát),
//   ảnh "hinh", mặt nạ bấm của HubIslandArt dựng lại từ ảnh mới; HubScene.SetupIslands theo thứ tự mới;
// - phần động (IslandAnim, đọc island_anim.json lúc chạy) gán lại; đèn đêm HubNightMenu.Apply; mây vành + mây che MayMemMenu.Hub.
// Chạy lại được.
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class HubIslandSwapMenu
    {
        const string HubPath = "Assets/04 Prefabs/Screens/Hub.prefab";
        const string ArtDir = "Assets/03 Art/Islands/";
        const string MapJson = ArtDir + "hub_map.json";
        const string AnimJson = ArtDir + "island_anim.json";
        const string NightJson = ArtDir + "hub_night.json";
        const string ItemPath = "Assets/04 Prefabs/Items/HinhDong.prefab";

        [MenuItem("PokiClash/Prefab/Sảnh và đảo/Đảo sảnh rời: thay ảnh đảo", priority = 63)]
        static void Build()
        {
            var json = AssetDatabase.LoadAssetAtPath<TextAsset>(MapJson);
            if (!json)
            {
                Debug.LogError("[Đảo rời] Thiếu " + MapJson);
                return;
            }
            var root = J.Obj(MiniJson.Parse(json.text));
            var islands = J.Arr(root, "islands").Select(J.Obj).ToList();
            foreach (var it in islands)
                AssetDatabase.ImportAsset(ArtDir + J.Str(it, "sprite") + ".png", ImportAssetOptions.ForceUpdate);
            foreach (var p in new[] { MapJson, AnimJson, NightJson })
                AssetDatabase.ImportAsset(p, ImportAssetOptions.ForceUpdate);
            ArtImporter.BuildLibrary();
            var anim = AssetDatabase.LoadAssetAtPath<TextAsset>(AnimJson);
            var item = AssetDatabase.LoadAssetAtPath<GameObject>(ItemPath)?.GetComponent<Image>();
            var contents = PrefabUtility.LoadPrefabContents(HubPath);
            try
            {
                var dao = contents.GetComponentsInChildren<RectTransform>(true).FirstOrDefault(t => t.name == "dao");
                var scene = contents.GetComponentInChildren<HubScene>(true);
                if (!dao || !scene)
                {
                    Debug.LogError("[Đảo rời] Hub thiếu lớp dao / HubScene: chạy menu Sảnh bản đồ thế giới trước");
                    return;
                }
                // đảo nằm trên biển lát và lớp sóng bờ bien_bo (biển phủ kín, ShoreWaveMenu: chỗ đất phải có đảo che): đặt lần lượt
                // từng đảo ngay sau lớp đứng trước nó (bien_bo / bien_lat, rồi đảo trước)
                Transform after = dao.Find("bien_bo") ?? dao.Find("bien_lat");
                var arts = new List<HubIslandArt>();
                for (int i = 0; i < islands.Count; i++)
                {
                    var it = islands[i];
                    string zone = J.Str(it, "zone"), sprName = J.Str(it, "sprite");
                    var rc = J.Arr(it, "rect");
                    float u0 = System.Convert.ToSingle(rc[0]), v0 = System.Convert.ToSingle(rc[1]);
                    float u1 = System.Convert.ToSingle(rc[2]), v1 = System.Convert.ToSingle(rc[3]);
                    var box = dao.Find("dao_" + zone) as RectTransform;
                    if (!box)
                    {
                        box = new GameObject("dao_" + zone, typeof(RectTransform)).GetComponent<RectTransform>();
                        box.SetParent(dao, false);
                    }
                    box.anchorMin = new Vector2(u0, 1 - v1);
                    box.anchorMax = new Vector2(u1, 1 - v0);
                    box.pivot = new Vector2(0.5f, 0.18f);
                    box.offsetMin = box.offsetMax = Vector2.zero;
                    box.localScale = Vector3.one;
                    if (after)
                    {
                        int ai = after.GetSiblingIndex(), bi = box.GetSiblingIndex();
                        box.SetSiblingIndex(bi < ai ? ai : ai + 1); // gỡ khỏi chỗ cũ trước "after" thì "after" lùi một
                    }
                    else box.SetSiblingIndex(i);
                    after = box;
                    var hinh = box.Find("hinh") as RectTransform;
                    if (!hinh)
                    {
                        hinh = new GameObject("hinh", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image)).GetComponent<RectTransform>();
                        hinh.SetParent(box, false);
                        hinh.SetAsFirstSibling();
                    }
                    hinh.anchorMin = Vector2.zero;
                    hinh.anchorMax = Vector2.one;
                    hinh.offsetMin = hinh.offsetMax = Vector2.zero;
                    var img = hinh.GetComponent<Image>();
                    var spr = AssetDatabase.LoadAssetAtPath<Sprite>(ArtDir + sprName + ".png");
                    if (!spr) Debug.LogError("[Đảo rời] Thiếu ảnh đảo " + sprName);
                    img.sprite = spr;
                    img.raycastTarget = true; // bấm theo hình đảo (HubIslandArt lọc bằng mặt nạ)
                    var (mw, mh, bits) = Mask(sprName);
                    var art = hinh.GetComponent<HubIslandArt>() ?? hinh.gameObject.AddComponent<HubIslandArt>();
                    art.Setup(Keys.ToElem(zone), box, mw, mh, bits);
                    EditorUtility.SetDirty(art);
                    arts.Add(art);
                }
                scene.SetupIslands(arts.ToArray());
                EditorUtility.SetDirty(scene);
                var dong = dao.GetComponentInChildren<IslandAnim>(true);
                if (dong && anim && item) dong.Setup(anim, "world_map", item);
                HubNightMenu.Apply(contents);
                PrefabUtility.SaveAsPrefabAsset(contents, HubPath);
                Debug.Log($"[Đảo rời] Đã thay {arts.Count} đảo theo thứ tự lớp: " + string.Join(" < ", islands.Select(o => J.Str(o, "zone"))));
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
            AssetDatabase.SaveAssets();
            MayMemMenu.Hub(); // mây vành + mây che theo hub_map.json mới (may_mem_sanh.py --rieng --ghi)
        }

        // mặt nạ bấm thô 96 x n từ ảnh đảo (đọc file, không cần bật đọc texture) như HubMapMenu
        static (int w, int h, byte[] bits) Mask(string sprName)
        {
            const int MW = 96;
            int mw = MW, mh = MW;
            var bits = new byte[0];
            var path = System.IO.Path.Combine(Application.dataPath, "..", ArtDir + sprName + ".png");
            if (!System.IO.File.Exists(path)) return (mw, mh, bits);
            var tex = new Texture2D(2, 2);
            tex.LoadImage(System.IO.File.ReadAllBytes(path));
            mh = Mathf.Max(1, Mathf.RoundToInt(MW * (float)tex.height / tex.width));
            bits = new byte[mw * mh];
            for (int y = 0; y < mh; y++)
                for (int x = 0; x < mw; x++)
                {
                    var c = tex.GetPixelBilinear((x + 0.5f) / mw, 1 - (y + 0.5f) / mh);
                    bits[y * mw + x] = (byte)(c.a > 0.5f ? 1 : 0);
                }
            Object.DestroyImmediate(tex);
            return (mw, mh, bits);
        }
    }
}
