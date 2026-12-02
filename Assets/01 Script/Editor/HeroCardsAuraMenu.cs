// Hộp chi tiết tướng (Dialogs/ChiTietTuong), lớp thẻ bài: viền lửa độ hiếm sau 3 thẻ như thẻ trong trận (người dùng 2026-12-02: "độ
// hiếm cũng nên có shader giống thẻ trong combat"). Menu "PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: viền độ hiếm thẻ bài"
// (chạy lại được): lớp "vien_hiem" là con ĐẦU của hàng thẻ (p.cardRow, sau mọi cột thẻ: viền thẻ này không đè thẻ bên cạnh), phủ kín
// hàng; nối HeroDetailDialog.SetupAura với khung Items/VienHiemThe và material the_aura_Rare / _Epic / _Legend (menu "PokiClash/Prefab/
// Trận/Bộ bài tráo: lớp + viền độ hiếm" dựng sẵn). Xếp tam giác ngược, cỡ thẻ, thanh bản sao: HeroDetailDialog.LayoutCards lúc chạy.
using PokiClash.Core;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class HeroCardsAuraMenu
    {
        const string DetailPath = "Assets/04 Prefabs/Dialogs/ChiTietTuong.prefab";
        const string AuraItemPath = "Assets/04 Prefabs/Items/VienHiemThe.prefab";
        static string MatPath(Rarity r) => $"Assets/03 Art/Shaders/the_aura_{r}.mat";

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Hộp chi tiết tướng: viền độ hiếm thẻ bài", priority = 236)]
        public static void Build()
        {
            var item = AssetDatabase.LoadAssetAtPath<GameObject>(AuraItemPath);
            var prefab = item ? item.GetComponent<Image>() : null;
            var mats = new[]
            {
                AssetDatabase.LoadAssetAtPath<Material>(MatPath(Rarity.Rare)),
                AssetDatabase.LoadAssetAtPath<Material>(MatPath(Rarity.Epic)),
                AssetDatabase.LoadAssetAtPath<Material>(MatPath(Rarity.Legend)),
            };
            if (!prefab || !mats[0] || !mats[1] || !mats[2])
            {
                Debug.LogError("[Chi tiết tướng] Thiếu Items/VienHiemThe hoặc material the_aura_*: chạy menu \"PokiClash/Prefab/Trận/Bộ bài tráo: lớp + viền độ hiếm\" trước.");
                return;
            }
            var root = PrefabUtility.LoadPrefabContents(DetailPath);
            try
            {
                var dlg = root.GetComponentInChildren<HeroDetailDialog>(true);
                if (!dlg)
                {
                    Debug.LogError($"[Chi tiết tướng] {DetailPath}: không có HeroDetailDialog.");
                    return;
                }
                var so = new SerializedObject(dlg);
                var row = so.FindProperty("p.cardRow").objectReferenceValue as Component;
                if (!row)
                {
                    Debug.LogError($"[Chi tiết tướng] {DetailPath}: thiếu p.cardRow (hàng thẻ).");
                    return;
                }
                var fan = (RectTransform)row.transform;
                var layer = fan.Find("vien_hiem") as RectTransform;
                if (!layer)
                {
                    var go = new GameObject("vien_hiem", typeof(RectTransform));
                    go.layer = fan.gameObject.layer;
                    layer = (RectTransform)go.transform;
                    layer.SetParent(fan, false);
                }
                // dọn viền sinh lúc chạy lỡ lưu vào prefab
                for (int i = layer.childCount - 1; i >= 0; i--) Object.DestroyImmediate(layer.GetChild(i).gameObject);
                layer.anchorMin = Vector2.zero;
                layer.anchorMax = Vector2.one;
                layer.offsetMin = layer.offsetMax = Vector2.zero;
                layer.pivot = new Vector2(0.5f, 0.5f);
                layer.localScale = Vector3.one;
                layer.localRotation = Quaternion.identity;
                layer.SetAsFirstSibling();
                var le = layer.gameObject.GetComponent<LayoutElement>() ?? layer.gameObject.AddComponent<LayoutElement>();
                le.ignoreLayout = true;
                dlg.SetupAura(layer, prefab, mats);
                EditorUtility.SetDirty(dlg);
                PrefabUtility.SaveAsPrefabAsset(root, DetailPath);
                Debug.Log($"[Chi tiết tướng] {DetailPath}: lớp vien_hiem đầu hàng thẻ, viền độ hiếm Hiếm / Sử thi / Huyền thoại.");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }
    }
}
