// Một bậc trên thang Bục vinh quang bản 2 (ArenaPodiumDialog, Editor/ArenaPopupMenu.cs): huy hiệu bậc nằm trên trục dọc (đoạn trên / dưới
// tô vàng khi đã tới), dấu tích lá khi đã qua bậc, tấm tối hop_dong bên phải: tên bậc màu bậc, [cúp] mốc cúp, hàng ô thưởng quà mùa
// (Items/OThuong thu nhỏ, không chữ). Bậc đang đứng: tấm sáng hơn, viền vàng, nhãn BẠN. Cũng dùng cho quà top cuối mùa (cúp tô vàng / bạc /
// đồng, không trục).
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ArenaTierRow : MonoBehaviour
    {
        [SerializeField] RectTransform inner;
        [SerializeField] CanvasGroup group;
        [SerializeField] Image plate, glow, emblem, check, trackUp, trackDown, trophy;
        [SerializeField] TextMeshProUGUI title, sub;
        [SerializeField] GameObject meTag;
        [SerializeField] RectTransform tiles;

        readonly List<RewardTile> spawned = new List<RewardTile>();

        static readonly Color Plate = Theme.Hex("#342f5e"), PlateMe = Theme.Hex("#4a3f86"), TrackOn = Theme.Hex("#ffd24a"), TrackOff = Theme.Hex("#2a2550");

        public RectTransform Rt => (RectTransform)transform;
        public RectTransform Inner => inner;
        public CanvasGroup Group => group;
        public RectTransform Emblem => emblem.rectTransform;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform innerRt, CanvasGroup g, Image plateImg, Image glowImg, Image emblemImg, Image checkImg, Image up, Image down,
            Image trophyImg, TextMeshProUGUI titleText, TextMeshProUGUI subText, GameObject tag, RectTransform tileRow)
        {
            inner = innerRt; group = g; plate = plateImg; glow = glowImg; emblem = emblemImg; check = checkImg; trackUp = up; trackDown = down;
            trophy = trophyImg; title = titleText; sub = subText; meTag = tag; tiles = tileRow;
        }

        // track: 0 không trục; 1 có trục (up / down: có đoạn trên / dưới; upOn / downOn: đoạn đó tô vàng)
        public void Set(Sprite icon, Color iconTint, string name, Color nameColor, string subText, bool cup, IEnumerable<CasinoItem> items,
            RewardTile prefab, bool current, bool reached, bool up, bool upOn, bool down, bool downOn)
        {
            emblem.sprite = icon;
            emblem.color = iconTint;
            title.text = name;
            title.color = nameColor;
            sub.text = subText ?? "";
            trophy.gameObject.SetActive(cup);
            plate.color = current ? PlateMe : Plate;
            glow.gameObject.SetActive(current);
            if (meTag)
            {
                meTag.SetActive(current);
                if (current) ArenaUi.Label(meTag, Loc.T("BẠN"));
            }
            check.gameObject.SetActive(reached && !current);
            trackUp.gameObject.SetActive(up);
            trackUp.color = upOn ? TrackOn : TrackOff;
            trackDown.gameObject.SetActive(down);
            trackDown.color = downOn ? TrackOn : TrackOff;
            ArenaUi.Tiles(prefab, tiles, items, spawned);
        }
    }
}
