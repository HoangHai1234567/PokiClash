// Màn Tướng: khung thẻ nét mực dày đều (người dùng 2026-12-06: "các thẻ này phần line ngoài hơi mỏng, khi zoom to lên thì chỗ dày chỗ
// mỏng, line này cần đều hơn và dày đều nhau"; chọn bản góc đều nét 10, chỉ thẻ lưới màn Tướng). Menu "PokiClash/Prefab/Hộp thoại và
// màn/Màn Tướng: khung thẻ nét đều" (chạy lại được) sửa Items/TheTuong:
// - HeroTile.frameArt = TheKhung (khung ngoài, Image.color = màu độ hiếm), paperArt = TheGiay (giấy lót, nét = đường mực quanh ảnh thẻ);
//   HeroTile.PaintRarity dùng hai sprite này thay sk_Panel / sk_CardFrame và lùi giấy theo nét mới (HeroTile.FrameEdge);
// - giấy lót "giay": đặt sẵn sprite mới, hệ số 9-slice 1 (sprite 2 px / đơn vị), lùi như thẻ Thường.
// Sprite vẽ bằng code: py -3 -I ArtGen/Heroes/the_tuong/ve_khung_the.py --game (Assets/03 Art/Baked/Sketch): ảnh màu thường, vật liệu Plain,
// mực sẫm Theme.Ink. Không dùng sprite mã hoá kênh sk_*: mực _PokiInk của bộ Kit hiện ra nâu xám nhạt (114,101,86), nét trông mỏng.
// Menu "Màn Tướng: độ hiếm, lọc và xếp" (HeroRarityMenu) dựng lại "giay" bằng sk_Panel x1,3: HeroTile vẫn đổi lại lúc chạy, nhưng chạy
// menu đó thì chạy lại menu này cho prefab khớp.
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.EditorTools
{
    public static class HeroTileFrameMenu
    {
        const string TilePath = "Assets/04 Prefabs/Items/TheTuong.prefab";
        const string FramePath = "Assets/03 Art/Baked/Sketch/TheKhung.png";
        const string PaperPath = "Assets/03 Art/Baked/Sketch/TheGiay.png";
        const float FrameEdge = 12; // = HeroTile.FrameEdge

        [MenuItem("PokiClash/Prefab/Hộp thoại và màn/Màn Tướng: khung thẻ nét đều", priority = 68)]
        static void Build()
        {
            var frame = AssetDatabase.LoadAssetAtPath<Sprite>(FramePath);
            var paperArt = AssetDatabase.LoadAssetAtPath<Sprite>(PaperPath);
            if (!frame || !paperArt)
            {
                Debug.LogError("[Tướng] Thiếu " + FramePath + " hoặc " + PaperPath + " (py -3 -I ArtGen/Heroes/the_tuong/ve_khung_the.py --game).");
                return;
            }
            var assets = Load<UiAssets>();
            if (assets) Theme.Init(assets); // vật liệu Plain / Kit cho Theme.SetSprite
            var root = PrefabUtility.LoadPrefabContents(TilePath);
            try
            {
                var tile = root.GetComponent<HeroTile>();
                if (!tile)
                {
                    Debug.LogError("[Tướng] " + TilePath + " không có HeroTile.");
                    return;
                }
                tile.SetFrameArt(frame, paperArt);
                var so = new SerializedObject(tile);
                var card = so.FindProperty("p.card").objectReferenceValue as Image;
                var paper = so.FindProperty("p.paper").objectReferenceValue as Image;
                if (card) Theme.SetSprite(card, frame);
                if (paper)
                {
                    Theme.SetSprite(paper, paperArt);
                    paper.pixelsPerUnitMultiplier = 1;
                    float w = Theme.RarityInset(Rarity.Common, 1, FrameEdge);
                    paper.rectTransform.offsetMin = new Vector2(w, w);
                    paper.rectTransform.offsetMax = new Vector2(-w, -w);
                }
                else Debug.LogWarning("[Tướng] TheTuong chưa có giấy lót (chạy menu \"Màn Tướng: độ hiếm, lọc và xếp\" trước).");
                EditorUtility.SetDirty(tile);
                PrefabUtility.SaveAsPrefabAsset(root, TilePath);
                Debug.Log("[Tướng] Đã gắn khung thẻ nét đều (TheKhung, TheGiay) vào " + TilePath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }

        static T Load<T>() where T : Object
        {
            var g = AssetDatabase.FindAssets("t:" + typeof(T).Name);
            return g.Length > 0 ? AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(g[0])) : null;
        }
    }
}
