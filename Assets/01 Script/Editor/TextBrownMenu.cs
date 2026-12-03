// Chữ không đen (người dùng 2026-12-03: "text trong game, đặc biệt là phần mô tả chỉ số không được dùng màu đen, dùng các màu game như
// nâu"): đổi mọi chữ TMP màu mực Theme.Ink (#2b2118, trông như đen) trong Assets/04 Prefabs sang Theme.Text (nâu gỗ). Lần đầu đã đổi
// thẳng YAML (398 ô chữ, 83 prefab); menu này để chạy lại sau khi dựng lại prefab bằng menu dựng cũ (nhiều menu còn truyền Theme.Ink
// cho chữ). Chỉ đổi màu chữ (m_fontColor), không đụng màu viền chữ (outline), nét mực của sprite (_PokiInk) hay hình.
// Chữ thuộc prefab lồng bên trong thì để prefab gốc của nó lo (cũng nằm trong 04 Prefabs), không ghi đè ở prefab ngoài.
using System.Linq;
using PokiClash.UI;
using TMPro;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class TextBrownMenu
    {
        const string Root = "Assets/04 Prefabs";

        [MenuItem("PokiClash/Prefab/Chữ: đổi chữ màu mực sang nâu")]
        public static void Run()
        {
            int texts = 0, prefabs = 0;
            var paths = AssetDatabase.FindAssets("t:Prefab", new[] { Root }).Select(AssetDatabase.GUIDToAssetPath).ToList();
            try
            {
                for (int i = 0; i < paths.Count; i++)
                {
                    EditorUtility.DisplayProgressBar("Chữ màu nâu", paths[i], (float)i / paths.Count);
                    var root = PrefabUtility.LoadPrefabContents(paths[i]);
                    try
                    {
                        int n = 0;
                        foreach (var t in root.GetComponentsInChildren<TMP_Text>(true))
                        {
                            if (PrefabUtility.IsPartOfPrefabInstance(t)) continue;
                            if (!IsInk(t.color)) continue;
                            t.color = new Color(Theme.Text.r, Theme.Text.g, Theme.Text.b, t.color.a);
                            n++;
                        }
                        if (n > 0)
                        {
                            PrefabUtility.SaveAsPrefabAsset(root, paths[i]);
                            texts += n;
                            prefabs++;
                        }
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
            AssetDatabase.SaveAssets();
            Debug.Log($"[Chữ nâu] Đổi {texts} ô chữ màu mực sang nâu ở {prefabs} prefab.");
        }

        // màu mực Theme.Ink hay đen hẳn (lệch từng kênh dưới 0,02)
        static bool IsInk(Color c)
        {
            var k = Theme.Ink;
            bool ink = Mathf.Abs(c.r - k.r) < 0.02f && Mathf.Abs(c.g - k.g) < 0.02f && Mathf.Abs(c.b - k.b) < 0.02f;
            bool black = c.r < 0.02f && c.g < 0.02f && c.b < 0.02f;
            return ink || black;
        }
    }
}
