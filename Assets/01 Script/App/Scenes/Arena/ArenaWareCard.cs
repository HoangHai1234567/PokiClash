// Một thẻ món của Quầy đổi xu bản 2 (ArenaExchangeDialog, Editor/ArenaPopupMenu.cs): ô o_nen của cửa hàng bản 3 tô màu theo loại món
// (ShopHue), sao nổ o_tia sau món, tên sáng viền mực trên đầu, ô thưởng dùng chung (Items/OThuong) phóng to giữa thẻ, viên lượt còn trong
// tuần, nút giá xanh lá [icon xu][giá] trong dải tối đáy. Thiếu xu: nút xám, số giá đỏ. Hết lượt: thẻ xám, dấu HẾT HÀNG chéo, đáy ghi giờ hàng mới.
using System;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ArenaWareCard : MonoBehaviour
    {
        [SerializeField] RectTransform inner;
        [SerializeField] CanvasGroup group;
        [SerializeField] Image bg, rays;
        [SerializeField] TextMeshProUGUI title, limit, restock;
        [SerializeField] RectTransform tileBox;
        [SerializeField] SketchButton buy;
        [SerializeField] GameObject sold;

        RewardTile tile;

        static readonly Color Cream = Theme.Hex("#fff3d6"), Short = Theme.Hex("#ff6b6b"), Dull = Theme.Hex("#8f94ad");

        public RectTransform Rt => (RectTransform)transform;
        public RectTransform Inner => inner;
        public CanvasGroup Group => group;
        public SketchButton Buy => buy;
        public RewardTile Tile => tile;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform innerRt, CanvasGroup g, Image bgImg, Image raysImg, TextMeshProUGUI titleText, TextMeshProUGUI limitText,
            TextMeshProUGUI restockText, RectTransform box, SketchButton btn, GameObject soldRoot)
        {
            inner = innerRt; group = g; bg = bgImg; rays = raysImg; title = titleText; limit = limitText; restock = restockText; tileBox = box; buy = btn;
            sold = soldRoot;
        }

        public void Set(RewardTile prefab, CasinoItem it, HeroDef hero, int left, int cap, int price, bool afford, string restockText, Action onBuy)
        {
            bool gone = left <= 0;
            var hue = Hue(it, hero);
            if (gone) hue = hue.Dim();
            bg.color = hue.fill;
            rays.color = new Color(hue.rays.r, hue.rays.g, hue.rays.b, gone ? 0.35f : 0.9f);
            title.text = ArenaUi.ItemName(it, hero);
            limit.text = $"{left}/{cap}";
            if (tile) Destroy(tile.gameObject);
            tile = null;
            if (prefab)
            {
                tile = Ui.Spawn(prefab, tileBox);
                ArenaUi.Fill(tile, it, hero);
                tile.Caption(Color.white, false);
                var rt = tile.Rect;
                rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
                rt.pivot = new Vector2(0.5f, 0.5f);
                // khung ô (RewardTile.Frame) vào giữa hộp: phần dưới khung là dòng tên đã ẩn
                float k = tileBox.rect.width / RewardTile.Frame;
                rt.localScale = new Vector3(k, k, 1);
                rt.anchoredPosition = new Vector2(0, -(RewardTile.H - RewardTile.Frame) / 2f * k);
            }
            sold.SetActive(gone);
            if (gone) ArenaUi.Label(sold, Loc.T("Hết").ToUpperInvariant());
            restock.gameObject.SetActive(gone);
            restock.text = restockText ?? "";
            buy.gameObject.SetActive(!gone);
            if (!gone)
            {
                buy.SetText(NumFmt.Short(price));
                // thiếu xu: nút xám, giá đỏ, vẫn bấm được (báo thiếu bao nhiêu)
                buy.SetColor(afford ? ShopHue.Lime : Dull);
                buy.Label.color = afford ? Color.white : Short;
                buy.SetOnClick(onBuy);
            }
        }

        // màu thẻ theo món: mảnh theo độ hiếm tướng, đá tiến hóa hồng, đá tiềm năng lá, đá tinh trời
        static ShopHue Hue(CasinoItem it, HeroDef hero)
        {
            switch (it.k)
            {
                case "shards":
                    var r = hero?.rarity ?? Rarity.Epic;
                    return r >= Rarity.Legend ? ShopHue.Sunset : r >= Rarity.Epic ? ShopHue.Grape : ShopHue.Sky;
                case "evo": return ShopHue.Berry;
                case "stones": return ShopHue.Mint;
                case "crystal": return ShopHue.Sky;
                default: return ShopHue.Gold;
            }
        }
    }
}
