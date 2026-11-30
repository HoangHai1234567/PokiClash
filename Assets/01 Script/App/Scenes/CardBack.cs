// Lưng thẻ chưa mở trong Sổ thẻ (người dùng 2026-11-30: "thẻ nào chưa mở để tối hẳn đi nhưng vẫn thể hiện được rarity"; chọn "Kệ theo
// độ hiếm": thẻ chưa mở úp mặt, lưng mang màu và dấu của độ hiếm). Prefab Items/LungThe (CardsDarkMenu), cỡ bằng thẻ kit The (320 × 464)
// để viền lửa độ hiếm bám đúng như thẻ ngửa: ảnh lưng lung_<bậc> (ArtGen/SoThe/ve_so_the.py) + viên tối "Mở ở cấp n" ở đáy.
// Chạm thì thẻ lắc "chưa được" (tiếng error) và CardsScene báo cấp mở bằng toast; không mở chi tiết (người dùng 2026-11-30: "sao khi tap
// vào vẫn hiện thông số thẻ bị lock" — thẻ úp không lộ tên, mô tả).
using System;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class CardBack : MonoBehaviour, IPointerClickHandler, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        [SerializeField] Image back;
        [SerializeField] TextMeshProUGUI lockText;
        Action onClick;
        bool pressed;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Image backImg, TextMeshProUGUI text)
        {
            back = backImg;
            lockText = text;
        }

        public void Bind(Sprite sprite, string locked, Action click)
        {
            if (sprite) back.sprite = sprite;
            lockText.text = locked;
            onClick = click;
            back.raycastTarget = click != null;
        }

        // màn mở thẻ mới (CardUnlockView) dùng lưng thẻ không có viên "Mở ở cấp n"
        public void HideLock()
        {
            if (lockText && lockText.transform.parent && lockText.transform.parent != transform) lockText.transform.parent.gameObject.SetActive(false);
        }

        public void OnPointerDown(PointerEventData e)
        {
            if (onClick == null) return;
            pressed = true;
            UiMotion.Of(this).Press(true);
        }

        public void OnPointerUp(PointerEventData e) => Release();
        public void OnPointerExit(PointerEventData e) => Release();

        void Release()
        {
            if (!pressed) return;
            pressed = false;
            if (TryGetComponent<UiMotion>(out var m)) m.Press(false);
        }

        public void OnPointerClick(PointerEventData e)
        {
            if (onClick == null || (e != null && e.dragging)) return;
            SketchButton.Sound?.Invoke("error");
            UiMotion.Of(this).Shake();
            onClick();
        }
    }
}
