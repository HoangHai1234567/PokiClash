// Hộp danh sách dùng chung của Đảo Đấu Trường (GD_Claude/40, prefab Dialogs/DauTruong): băng tiêu đề, dòng phụ, danh sách cuộn nhân dòng từ mẫu ẩn, nút cuối.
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
    public sealed class ArenaListDialog : Dialog
    {
        [SerializeField] TextMeshProUGUI title, sub;
        [SerializeField] ScrollRect scroll;
        [SerializeField] RectTransform list;
        [SerializeField] ArenaRowView template;
        [SerializeField] SketchButton footer;

        readonly List<ArenaRowView> rows = new List<ArenaRowView>();

        // Dùng khi dựng prefab (Editor).
        public void Setup(TextMeshProUGUI titleText, TextMeshProUGUI subText, ScrollRect scrollRect, RectTransform listRt, ArenaRowView row, SketchButton foot)
        {
            title = titleText; sub = subText; scroll = scrollRect; list = listRt; template = row; footer = foot;
        }

        public void Header(string t, string s)
        {
            title.text = t;
            sub.text = s ?? "";
            sub.gameObject.SetActive(!string.IsNullOrEmpty(s));
        }

        public void Clear()
        {
            foreach (var r in rows)
                if (r) Destroy(r.gameObject);
            rows.Clear();
            template.gameObject.SetActive(false);
        }

        public ArenaRowView Row()
        {
            var r = Instantiate(template, list);
            r.gameObject.SetActive(true);
            rows.Add(r);
            return r;
        }

        public void Footer(string label, BtnColor color, Action onClick)
        {
            footer.gameObject.SetActive(label != null);
            if (label == null) return;
            footer.SetText(label);
            footer.SetRole(color);
            footer.SetOnClick(onClick);
        }

        // cuộn cho dòng i vào giữa khung
        public void Focus(int i)
        {
            if (i < 0 || i >= rows.Count) return;
            Canvas.ForceUpdateCanvases();
            float content = list.rect.height, view = ((RectTransform)scroll.transform).rect.height;
            if (content <= view) return;
            float y = -rows[i].Rt.anchoredPosition.y - view / 2f;
            scroll.verticalNormalizedPosition = 1 - Mathf.Clamp01(y / (content - view));
        }
    }
}
