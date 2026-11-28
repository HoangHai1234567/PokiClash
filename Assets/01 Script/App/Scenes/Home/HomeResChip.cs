// Ô tài nguyên màn Nhà (người dùng 2026-11-28: "không thấy chỗ thể hiện tài nguyên đang có"; thay dải chữ "Gỗ …/… Quặng …"): icon vẽ tay
// tràn mép trái, số "có/trần" chữ sáng viền mực trên vạch tối, lớp lấp sau số chạy theo có / trần (học ô tài nguyên Clash of Critters),
// kho đầy thì lớp lấp cam. Chạm: Tapped (HomeScene báo nguồn ra, cách chứa thêm). Dựng ở Editor/HomeResChipMenu.
using System;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HomeResChip : MonoBehaviour, IPointerClickHandler
    {
        [SerializeField] Image icon;
        [SerializeField] RectTransform fill;
        [SerializeField] Image fillImg;
        [SerializeField] TextMeshProUGUI num;
        [SerializeField] Color fillColor = Color.white, fullColor = Color.white;

        public Action Tapped;
        public Sprite Icon => icon ? icon.sprite : null;
        int lastHave = int.MinValue, lastCap = int.MinValue;

        // Dùng khi dựng prefab (Editor).
        public void Setup(Image iconImg, RectTransform fillRt, Image fillImage, TextMeshProUGUI text, Color normal, Color full)
        {
            icon = iconImg;
            fill = fillRt;
            fillImg = fillImage;
            num = text;
            fillColor = normal;
            fullColor = full;
        }

        // cap <= 0: chỉ ghi số có, không lấp
        public void Set(int have, int cap)
        {
            if (have == lastHave && cap == lastCap) return; // gọi mỗi giây: chỉ đổi khi số đổi
            lastHave = have;
            lastCap = cap;
            if (num) num.text = cap > 0 ? $"{have}/{cap}" : have.ToString();
            if (!fill) return;
            float k = cap > 0 ? Mathf.Clamp01((float)have / cap) : 0;
            fill.gameObject.SetActive(k > 0);
            fill.anchorMin = Vector2.zero;
            fill.anchorMax = new Vector2(k, 1);
            fill.offsetMin = fill.offsetMax = Vector2.zero;
            if (fillImg) fillImg.color = k >= 1 ? fullColor : fillColor;
        }

        public void OnPointerClick(PointerEventData e)
        {
            if (e.dragging) return;
            Tapped?.Invoke();
        }
    }
}
