// Một kệ trong Sổ thẻ (người dùng 2026-11-30 chọn "Kệ theo độ hiếm": cuộn dọc qua 5 kệ, mỗi độ hiếm một cảnh, càng xuống càng sang).
// Prefab Items/KeThe (menu "PokiClash/Prefab/Hộp thoại và màn/Sổ thẻ: nền tối, viền độ hiếm", Editor/CardsDarkMenu.cs), từ dưới lên:
//   nen (nền mục xám nen_ke tô màu độ hiếm trầm) → hieu_ung (cắt theo khung mục: quầng sáng mịn UIRadialGlow sau thẻ Huyền thoại, tự xoay
//   trong shader; lấp lánh của Sử thi
//   trở lên) → bang (băng tên mục tô màu độ hiếm: tên + trọng số rút, số thẻ đã mở / tổng) → vien_hiem (lớp viền lửa độ hiếm, CardsScene
//   sinh, sau mọi thẻ và tấm kệ) → hang (các hàng thẻ Items/HangKe: tấm kệ ke_<bậc> rồi ô thẻ o_the đứng trên mặt kệ).
// Cao của mục do CardsScene đặt theo số hàng (Height).
using PokiClash.Core;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class CardShelf : MonoBehaviour
    {
        public const float Header = 132; // từ mép trên mục tới đỉnh hàng thẻ đầu (băng tên + lề)
        public const float CardScale = 0.94f; // ô thẻ o_the thu nhỏ: 3 thẻ 320 + 2 khe 26 vừa bề ngang trang (noi_dung lề 40 mỗi bên)
        // một hàng: thẻ 464 × 0,94 = 436, đáy thẻ đứng giữa mặt trên tấm kệ (kệ cao 140, mặt trên ở 10..40 từ đỉnh ảnh) → 436 + 140 − 25
        public const float RowH = 552;
        public const float RowGap = 22, Pad = 30;
        static readonly Color Deep = Theme.Hex("#16142a");

        [SerializeField] Image bg, band, rays;
        [SerializeField] TextMeshProUGUI title, count;
        [SerializeField] Image[] sparkles = new Image[0];
        [SerializeField] RectTransform auraLayer, rows;
        [SerializeField] LayoutElement layout;

        public RectTransform AuraLayer => auraLayer;
        float[] phase;
        int sparkOn;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Image bgImg, Image bandImg, Image raysImg, TextMeshProUGUI titleText, TextMeshProUGUI countText, Image[] sparkleImgs,
            RectTransform auraRt, RectTransform rowsRt, LayoutElement le)
        {
            bg = bgImg;
            band = bandImg;
            rays = raysImg;
            title = titleText;
            count = countText;
            sparkles = sparkleImgs;
            auraLayer = auraRt;
            rows = rowsRt;
            layout = le;
        }

        public static float Height(int rowCount) => Header + rowCount * RowH + Mathf.Max(0, rowCount - 1) * RowGap + Pad;

        public void Bind(Rarity r, string name, int open, int total, int rowCount)
        {
            var rc = Theme.Of(r);
            bg.color = Color.Lerp(rc, Deep, r == Rarity.Common ? 0.7f : 0.66f);
            band.color = rc;
            title.text = name;
            count.text = open + "/" + total;
            if (layout) layout.preferredHeight = Height(rowCount);
            // càng hiếm cảnh càng sang: tia vàng xoay sau thẻ (Huyền thoại), lấp lánh (Sử thi 3 đốm, Huyền thoại cả bộ)
            if (rays) rays.gameObject.SetActive(r == Rarity.Legend);
            sparkOn = r == Rarity.Legend ? sparkles.Length : r == Rarity.Epic ? Mathf.Min(3, sparkles.Length) : 0;
            phase = new float[sparkles.Length];
            for (int i = 0; i < sparkles.Length; i++)
            {
                if (!sparkles[i]) continue;
                sparkles[i].gameObject.SetActive(i < sparkOn);
                sparkles[i].color = r == Rarity.Legend ? Theme.Hex("#ffe08a") : Theme.Hex("#e6d4ff");
                phase[i] = i * 1.37f;
            }
            for (int i = rows.childCount - 1; i >= 0; i--) Destroy(rows.GetChild(i).gameObject);
        }

        // thêm một hàng (tấm kệ + ô thẻ), trả ô thẻ để sinh thẻ vào
        public RectTransform AddRow(RectTransform rowPrefab, Sprite plank)
        {
            var row = Ui.Spawn(rowPrefab, rows);
            var ke = row.Find("ke") ? row.Find("ke").GetComponent<Image>() : null;
            if (ke && plank) ke.sprite = plank;
            return row.Find("o_the") as RectTransform ?? row;
        }

        void Update()
        {
            float t = Time.unscaledTime;
            // lấp lánh: bật nhanh, tắt dần, lệch nhịp; co giãn theo độ hiện
            for (int i = 0; i < sparkOn; i++)
            {
                var s = sparkles[i];
                if (!s) continue;
                float k = Mathf.Repeat(t * 0.55f + phase[i], 2.2f);
                float a = k < 0.15f ? k / 0.15f : k < 0.9f ? 1 - (k - 0.15f) / 0.75f : 0;
                var c = s.color;
                if (Mathf.Abs(c.a - a) > 0.01f)
                {
                    c.a = a;
                    s.color = c;
                    float sc = 0.6f + 0.4f * a;
                    s.rectTransform.localScale = new Vector3(sc, sc, 1);
                }
            }
        }
    }
}
