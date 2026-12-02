// Bóng dưới chân tướng (người dùng 2026-11-30: "làm thêm shader bóng dưới chân các tướng"): Image không ảnh vẽ bằng shader
// PokiClash/UIFootShadow (UiAssets.footShadow, Assets/03 Art/Shaders/FootShadow.mat). Màu mực Theme.Ink, độ đậm Alpha; tướng rời đất
// (nhảy, lao lên) thì bóng co lại và nhạt dần theo độ cao (Shrink, Fade). Chưa có material (UiAssets cũ) thì không dựng gì: Image không
// ảnh với material mặc định là ô chữ nhật đặc.
// Nơi dùng: AolaSticker tự gắn bóng cho mọi tướng (tắt bằng HideShadow ở nơi có bóng riêng hoặc không muốn bóng); sân đấu (StageView) và
// đội hình (TeamLineup) đổi ô bóng có sẵn sang shader này (Apply).
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public static class FootShadow
    {
        // độ đậm của mực (project Linear: alpha trộn ở không gian tuyến tính nên trông nhạt hơn số này; lõi của shader đậm thêm 35 %)
        public const float Alpha = 0.5f;
        // cao / rộng của elip
        public const float Flat = 0.24f;

        public static Material Mat => Theme.Assets ? Theme.Assets.footShadow : null;

        // màu bóng với độ mờ thêm (alpha của tướng, nhạt theo độ cao); trên 1: đậm hơn mức thường (thân nén sát đất, AolaSticker.TrackBody)
        public static Color Tint(float alpha) => new Color(Theme.Ink.r, Theme.Ink.g, Theme.Ink.b, Alpha * Mathf.Clamp(alpha, 0, 2));

        // co lại và nhạt đi theo độ cao rời đất (lift: số lần chiều cao tướng)
        public static float Shrink(float lift) => 1f / (1f + 0.9f * Mathf.Max(0, lift));
        public static float Fade(float lift) => 1f / (1f + 1.6f * Mathf.Max(0, lift));

        // dựng ô bóng con của parent, neo ở anchor (chỗ chân trong khung cha), tâm elip ở chỗ neo. null: chưa có material
        public static Image Create(Transform parent, Vector2 anchor, string name = "bong_chan")
        {
            var m = Mat;
            if (!m) return null;
            var img = new GameObject(name, typeof(RectTransform)).AddComponent<Image>();
            var r = img.rectTransform;
            r.SetParent(parent, false);
            r.anchorMin = r.anchorMax = anchor;
            r.pivot = new Vector2(0.5f, 0.5f);
            img.material = m;
            img.raycastTarget = false;
            img.color = Tint(1);
            return img;
        }

        // đổi một Image bóng có sẵn (chấm vẽ tay) sang shader: bỏ ảnh, gán material, màu mực. false: chưa có material, giữ như cũ
        public static bool Apply(Image img)
        {
            var m = Mat;
            if (!img || !m) return false;
            img.sprite = null;
            img.type = Image.Type.Simple;
            img.material = m;
            img.raycastTarget = false;
            img.color = Tint(1);
            return true;
        }
    }
}
