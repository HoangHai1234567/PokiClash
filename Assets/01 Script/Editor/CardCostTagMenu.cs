// Thẻ bài (Kit/The, Kit/TheMini): nhãn giá mana / nộ ("gia") rời khỏi ô tranh (người dùng 2026-12-02: "tag mana/rage để chỗ khác, che mất
// ảnh card rồi"). Mặt thẻ không còn chỗ trống (dải tên, ô tranh 92..262, mô tả 266..410, dòng độ hiếm sát đáy), nên nhãn đeo ở GIỮA MÉP
// DƯỚI thẻ: mép trên nhãn vào trong thẻ ~14 px (dưới dòng độ hiếm), phần còn lại thò ra ngoài; giữ góc nghiêng cũ.
// Mặt nạ RectMask2D của thẻ Huyền thoại (cắt vệt sáng chạy qua) từng nằm ở gốc thẻ nên cắt luôn mọi thứ thò ra ngoài thẻ (nhãn giá cũ
// thò mép phải bị cụt chữ): dời mặt nạ vào lớp con "mat_na_sang" phủ kín thẻ, chỉ bọc vệt sáng; nối lại UiCard.p.mask.
// Menu "PokiClash/Thẻ: nhãn giá đeo mép dưới" (chạy lại được). Hộp chi tiết tướng chừa chỗ dưới thẻ (HeroDetailDialog.LayoutCards).
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class CardCostTagMenu
    {
        const string ThePath = "Assets/04 Prefabs/Kit/The.prefab";
        const string MiniPath = "Assets/04 Prefabs/Kit/TheMini.prefab";
        // tâm nhãn dưới mép dưới thẻ (thẻ thường; mini nhân 0,625); nhãn cao 52 (UiCard.Bind) nên vào trong thẻ 52 / 2 - TagDrop = 14
        public const float TagDrop = 12;

        [MenuItem("PokiClash/Thẻ: nhãn giá đeo mép dưới", priority = 41)]
        public static void Run()
        {
            Patch(ThePath, 1f);
            Patch(MiniPath, 0.625f);
            AssetDatabase.SaveAssets();
        }

        static void Patch(string path, float k)
        {
            var root = PrefabUtility.LoadPrefabContents(path);
            try
            {
                var card = root.GetComponent<UiCard>();
                var gia = root.transform.Find("gia") as RectTransform;
                var shine = root.transform.Find("vet_sang") as RectTransform;
                var holder = root.transform.Find("mat_na_sang") as RectTransform;
                if (!shine && holder) shine = holder.Find("vet_sang") as RectTransform;
                if (!card || !gia || !shine)
                {
                    Debug.LogError($"[Thẻ] {path}: thiếu UiCard / gia / vet_sang, không sửa.");
                    return;
                }
                // nhãn giá: giữa mép dưới
                gia.anchorMin = gia.anchorMax = new Vector2(0.5f, 0);
                gia.pivot = new Vector2(0.5f, 0.5f);
                gia.anchoredPosition = new Vector2(0, -TagDrop * k);

                // mặt nạ chỉ bọc vệt sáng
                if (!holder)
                {
                    var go = new GameObject("mat_na_sang", typeof(RectTransform));
                    go.layer = root.layer;
                    holder = (RectTransform)go.transform;
                    holder.SetParent(root.transform, false);
                    holder.SetSiblingIndex(shine.GetSiblingIndex());
                }
                holder.anchorMin = Vector2.zero;
                holder.anchorMax = Vector2.one;
                holder.offsetMin = holder.offsetMax = Vector2.zero;
                holder.pivot = new Vector2(0.5f, 0.5f);
                holder.localScale = Vector3.one;
                holder.localRotation = Quaternion.identity;
                if (shine.parent != holder) shine.SetParent(holder, false); // cùng khung với gốc thẻ: neo, chỗ giữ nguyên
                var oldMask = root.GetComponent<RectMask2D>();
                var mask = holder.GetComponent<RectMask2D>() ?? holder.gameObject.AddComponent<RectMask2D>();
                if (oldMask)
                {
                    mask.enabled = oldMask.enabled;
                    mask.padding = oldMask.padding;
                    mask.softness = oldMask.softness;
                    Object.DestroyImmediate(oldMask);
                }
                var so = new SerializedObject(card);
                so.FindProperty("p.mask").objectReferenceValue = mask;
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(root, path);
                Debug.Log($"[Thẻ] {path}: nhãn giá đeo giữa mép dưới (tâm {-TagDrop * k:0.#} px dưới mép), mặt nạ vệt sáng ở mat_na_sang.");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }
    }
}
