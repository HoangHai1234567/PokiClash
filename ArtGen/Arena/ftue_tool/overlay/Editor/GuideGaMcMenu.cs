// Gà trống MC (Gà Cồ, người dẫn trận Đảo Đấu Trường) ở góc màn trong lớp phủ hướng dẫn (ArenaGuide, GD_Claude/40 mục 8; 2026-11-30):
// "PokiClash/Prefab/Đảo Đấu Trường/Gà MC: góc màn trong lớp hướng dẫn" vá Kit/HuongDan (không đụng App.prefab: App giữ bản lồng của prefab
// này). Khung "ga_mc_goc" (gốc giữa mép dưới, cỡ GuideOverlay.GaW x GaH); lớp "truot" để trồi lên, nhún, lắc; ảnh "ga" (4 tư
// thế lop/arena_mc_0..3 như người dẫn trận trên sân: đứng, hô loa, chỉ, reo), chân chạm mép dưới. Đặt ngay trước ghi chú để ghi chú vẽ đè
// lên. Chạy lại được. GuideMenu.BuildOverlay (dựng lại cả lớp phủ) cũng gọi Add, nên dựng lại không mất gà MC.
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class GuideGaMcMenu
    {
        const string OverlayPath = "Assets/04 Prefabs/Kit/HuongDan.prefab";
        const string PoseDir = "Assets/03 Art/Arena/lop/";
        static readonly string[] Poses = { "arena_mc_0", "arena_mc_1", "arena_mc_2", "arena_mc_3" };

        [MenuItem("PokiClash/Prefab/Đảo Đấu Trường/Gà MC: góc màn trong lớp hướng dẫn", priority = 91)]
        public static void Patch()
        {
            var root = PrefabUtility.LoadPrefabContents(OverlayPath);
            try
            {
                var ov = root.GetComponent<GuideOverlay>();
                if (!ov)
                {
                    Debug.LogError("[Gà MC] Không thấy GuideOverlay trong " + OverlayPath);
                    return;
                }
                var so = new SerializedObject(ov);
                var area = so.FindProperty("area").objectReferenceValue as RectTransform;
                var note = so.FindProperty("note").objectReferenceValue as Component;
                if (!area)
                {
                    Debug.LogError("[Gà MC] GuideOverlay thiếu area trong " + OverlayPath);
                    return;
                }
                if (!Add(area, ov, note ? note.transform : null)) return;
                PrefabUtility.SaveAsPrefabAsset(root, OverlayPath);
                Debug.Log("[Gà MC] Đã thêm gà MC góc màn vào " + OverlayPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        public static bool Add(RectTransform area, GuideOverlay ov, Transform note)
        {
            var sprites = Poses.Select(n => AssetDatabase.LoadAssetAtPath<Sprite>(PoseDir + n + ".png")).ToArray();
            if (sprites.Any(s => !s))
            {
                Debug.LogWarning("[Gà MC] Thiếu ảnh tư thế ở " + PoseDir + " (arena_mc_0..3, kiểu Sprite): lớp hướng dẫn không có gà MC góc màn");
                return false;
            }
            var old = area.Find("ga_mc_goc");
            if (old) Object.DestroyImmediate(old.gameObject);

            var frame = New("ga_mc_goc", area); // không cắt: lúc trồi lên phần dưới nằm ngoài mép màn, reo nhảy không mất mào
            frame.anchorMin = frame.anchorMax = new Vector2(0.5f, 0.5f);
            frame.pivot = new Vector2(0.5f, 0);
            frame.sizeDelta = new Vector2(GuideOverlay.GaW, GuideOverlay.GaH);
            if (note && note.parent == area) frame.SetSiblingIndex(note.GetSiblingIndex());

            var slide = New("truot", frame);
            slide.anchorMin = slide.anchorMax = slide.pivot = new Vector2(0.5f, 0);
            slide.sizeDelta = frame.sizeDelta;
            slide.anchoredPosition = Vector2.zero;

            var art = New("ga", slide, typeof(CanvasRenderer), typeof(Image));
            art.anchorMin = art.anchorMax = art.pivot = new Vector2(0.5f, 0);
            var tex = sprites[0].rect.size;
            art.sizeDelta = new Vector2(GuideOverlay.GaH * tex.x / Mathf.Max(1, tex.y), GuideOverlay.GaH);
            art.anchoredPosition = Vector2.zero;
            var img = art.GetComponent<Image>();
            img.sprite = sprites[0];
            img.preserveAspect = true;
            img.raycastTarget = false;

            ov.SetupGa(frame, slide, img, sprites);
            frame.gameObject.SetActive(false);
            return true;
        }

        static RectTransform New(string name, Transform parent, params System.Type[] comps)
        {
            var types = new System.Type[comps.Length + 1];
            types[0] = typeof(RectTransform);
            comps.CopyTo(types, 1);
            var go = new GameObject(name, types) { layer = LayerMask.NameToLayer("UI") };
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            return rt;
        }
    }
}
