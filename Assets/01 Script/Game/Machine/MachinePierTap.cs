// Chuyển cú chạm trên lớp "dong_truoc" của khối máy (hải âu đậu bảng số) về MachinePier ở lớp nền cầu tàu. Gắn sẵn trong prefab bằng
// menu PokiClash/Prefab/Máy bi/bố cục bản 2 (MachineV2Menu), không gắn lúc chạy.
using UnityEngine;
using UnityEngine.EventSystems;

namespace PokiClash
{
    public sealed class MachinePierTap : MonoBehaviour, IPointerDownHandler
    {
        public MachinePier owner;

        public void OnPointerDown(PointerEventData e)
        {
            if (owner) owner.OnPointerDown(e);
        }
    }
}
