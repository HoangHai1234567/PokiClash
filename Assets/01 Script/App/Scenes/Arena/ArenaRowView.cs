// Một dòng của hộp danh sách Đảo Đấu Trường (ArenaListDialog, GD_Claude/40): nền, icon hoặc mặt tướng, hạng, chữ chính / phụ / phải, nút.
// Hộp của Đảo Đấu Trường (GD_Claude/40 mục 5): một prefab danh sách dùng chung Dialogs/DauTruong (ArenaListDialog, menu
// "PokiClash/Prefab/Đảo Đấu Trường/Hộp danh sách", Editor/ArenaFightMenu.cs): băng tiêu đề màu (chữ sáng viền mực), dòng phụ, danh sách
// cuộn (dòng nhân từ mẫu ẩn lúc chạy), nút cuối. Ba cách mở:
// - ArenaBoardDialog: bảng vàng mùa này (50 người, dòng của mình tô vàng, cuộn tới dòng mình);
// - ArenaSeasonDialog: bậc và quà mùa (bậc đang đứng tô vàng), quà top 3; quà mùa trước chờ nhận ở dòng đầu, nút Nhận;
// - ArenaShopDialog: Quầy đổi xu (giá, lượt còn trong tuần, nút đổi).
using System;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    // một dòng của hộp danh sách
    public sealed class ArenaRowView : MonoBehaviour
    {
        [SerializeField] Image bg, icon;
        [SerializeField] RectTransform face;
        [SerializeField] HeroPortrait portrait;
        [SerializeField] TextMeshProUGUI rank, main, sub, right;
        [SerializeField] SketchButton act;

        public SketchButton Act => act;
        public RectTransform Rt => (RectTransform)transform;

        // Dùng khi dựng prefab (Editor).
        public void Setup(Image bgImg, Image iconImg, RectTransform faceRt, HeroPortrait por, TextMeshProUGUI rankText, TextMeshProUGUI mainText,
            TextMeshProUGUI subText, TextMeshProUGUI rightText, SketchButton btn)
        {
            bg = bgImg; icon = iconImg; face = faceRt; portrait = por; rank = rankText; main = mainText; sub = subText; right = rightText; act = btn;
        }

        // hero: hiện mặt tướng thay icon; button null: không nút
        public ArenaRowView Set(string rankText, Sprite iconSprite, HeroDef hero, string mainText, string subText, string rightText, bool hilite,
            string button = null, BtnColor color = BtnColor.Green, bool locked = false, Action onClick = null)
        {
            bg.color = hilite ? Theme.Hex("#ffe9a8") : Theme.Paper;
            rank.gameObject.SetActive(!string.IsNullOrEmpty(rankText));
            rank.text = rankText ?? "";
            icon.gameObject.SetActive(hero == null && iconSprite);
            icon.sprite = iconSprite;
            face.gameObject.SetActive(hero != null);
            if (hero != null)
            {
                var c = PortraitBoxes.Of(HeroArt.FormOf(hero, 0).aola);
                const float aspect = HeroArt.W / (float)HeroArt.H;
                var box = face.rect.size;
                float h = Mathf.Min(box.y / Mathf.Max(0.05f, c.height), box.x / Mathf.Max(0.05f, c.width * aspect)) * 0.96f;
                portrait.Bind(hero, Mathf.Min(h, box.y * 2), false, 0);
                var rt = portrait.Rect;
                rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
                rt.pivot = c.center;
                rt.anchoredPosition = Vector2.zero;
            }
            main.text = mainText ?? "";
            sub.gameObject.SetActive(!string.IsNullOrEmpty(subText));
            sub.text = subText ?? "";
            right.gameObject.SetActive(!string.IsNullOrEmpty(rightText));
            right.text = rightText ?? "";
            act.gameObject.SetActive(button != null);
            if (button != null)
            {
                act.SetText(button);
                act.SetRole(color);
                act.Locked = locked;
                act.SetOnClick(onClick);
            }
            return this;
        }
    }
}
