// Một dòng Bảng vàng bản 2 (ArenaHallDialog, Editor/ArenaPopupMenu.cs): tấm tối hop_dong, hạng (hạng 1–3 trong huy chương vàng / bạc /
// đồng), mặt tướng trong khung màu bậc, tên sáng, huy hiệu + tên bậc màu bậc, cúp vàng bên phải. Dòng của bạn: tấm lục thẫm, viền sáng vàng,
// tên vàng, nhãn "BẠN". Cùng component cho dòng ghim đáy hộp.
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ArenaHallRow : MonoBehaviour
    {
        [SerializeField] RectTransform inner;
        [SerializeField] CanvasGroup group;
        [SerializeField] Image plate, glow, medal, emblem, face, faceFrame;
        [SerializeField] HeroPortrait portrait;
        [SerializeField] RectTransform faceBox;
        [SerializeField] TextMeshProUGUI rank, title, tier, pts;
        [SerializeField] GameObject meTag;

        static readonly Color RowA = Theme.Hex("#3a3468"), RowB = Theme.Hex("#332e5c"), MeFill = Theme.Hex("#2f6a4e"),
            Cream = Theme.Hex("#fff3d6"), Gold = Theme.Hex("#ffd84a"), MedalInk = Theme.Hex("#3a2610");

        public RectTransform Rt => (RectTransform)transform;
        public RectTransform Inner => inner;
        public CanvasGroup Group => group;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform innerRt, CanvasGroup g, Image plateImg, Image glowImg, Image medalImg, Image emblemImg, Image faceImg, Image frameImg,
            HeroPortrait por, RectTransform box, TextMeshProUGUI rankText, TextMeshProUGUI titleText, TextMeshProUGUI tierText, TextMeshProUGUI ptsText,
            GameObject tag)
        {
            inner = innerRt; group = g; plate = plateImg; glow = glowImg; medal = medalImg; emblem = emblemImg; face = faceImg; faceFrame = frameImg;
            portrait = por; faceBox = box; rank = rankText; title = titleText; tier = tierText; pts = ptsText; meTag = tag;
        }

        public void Set(int place, ArenaRow r, HeroDef hero, int star, int tierIdx, string tierName, Sprite tierIcon)
        {
            bool me = r.me;
            plate.color = me ? MeFill : place % 2 == 0 ? RowA : RowB;
            glow.gameObject.SetActive(me);
            bool top = place >= 1 && place <= 3;
            medal.gameObject.SetActive(top);
            if (top) medal.color = ArenaUi.Place(place);
            rank.text = place.ToString();
            rank.color = top ? MedalInk : Cream;
            title.text = r.name ?? "";
            title.color = me ? Gold : Cream;
            emblem.sprite = tierIcon;
            emblem.enabled = tierIcon;
            tier.text = tierName;
            tier.color = ArenaUi.TierColor(tierIdx);
            pts.text = NumFmt.Short(r.pts);
            if (meTag)
            {
                meTag.SetActive(me);
                if (me) ArenaUi.Label(meTag, Loc.T("BẠN"));
            }
            faceFrame.color = Color.Lerp(ArenaUi.TierColor(tierIdx), Color.white, 0.15f);
            Face(hero, star);
        }

        // mặt vẽ tay (Resources/HeroFaces) phủ ô; không có thì ảnh thẻ tướng (Resources/HeroCards, cận mặt 4:5) phủ bề ngang, lấy phần trên;
        // không có nữa thì cắt đầu chân dung
        void Face(HeroDef hero, int star)
        {
            var sp = hero != null ? HeroArt.Face(hero, star) : null;
            bool card = false;
            if (!sp && hero != null)
            {
                sp = HeroArt.Card(hero, star);
                card = sp;
            }
            face.gameObject.SetActive(sp);
            portrait.gameObject.SetActive(!sp && hero != null);
            if (sp)
            {
                face.sprite = sp;
                var box = faceBox.rect.size;
                float a = sp.rect.width / Mathf.Max(1, sp.rect.height);
                var size = a >= 1 ? new Vector2(box.y * a, box.y) : new Vector2(box.x, box.x / a);
                face.rectTransform.sizeDelta = size;
                face.rectTransform.anchoredPosition = card ? new Vector2(0, -(size.y - box.y) * 0.4f) : Vector2.zero;
                return;
            }
            if (hero != null) HeroArt.FitHead(portrait, hero, star, faceBox.rect.size);
        }
    }
}
