// Lún khi đè, nảy khi nhả cho vật chạm được không phải SketchButton (ô banner người chơi ở thanh sảnh, ClickCatcher): UiMotion Press /
// Punch (người dùng 2026-12-02: nút nào chạm cũng phải có độ nhún). Gắn lúc chạy hoặc trong prefab.
using PokiClash.UI;
using UnityEngine;
using UnityEngine.EventSystems;

namespace PokiClash
{
    public sealed class UiPress : MonoBehaviour, IPointerDownHandler, IPointerUpHandler
    {
        public float punch = 0.5f;

        public void OnPointerDown(PointerEventData e) => UiMotion.Of(this).Press(true);

        public void OnPointerUp(PointerEventData e)
        {
            var m = UiMotion.Of(this);
            m.Press(false);
            if (!e.dragging) m.Punch(punch);
        }
    }
}
