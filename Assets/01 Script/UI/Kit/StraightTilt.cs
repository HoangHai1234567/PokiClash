// Thẻ nghiêng của bản vẽ tay (thẻ giấy hàng nút đáy sảnh / Nhà, dựng nghiêng ±vài độ): bật "Khung UI nét thẳng" (FrameSkin.Straight) thì đứng
// thẳng, tắt thì nghiêng lại đúng góc lúc dựng. Menu "PokiClash/Prefab/Sảnh và đảo/Khung UI: nét thẳng (so sánh)" gắn và ghi góc. Bỏ cùng FrameSkin.
using UnityEngine;

namespace PokiClash.UI
{
    public sealed class StraightTilt : MonoBehaviour
    {
        [SerializeField] float tilt;

        public void Setup(float z) => tilt = z;

        void OnEnable()
        {
            FrameSkin.Changed += Apply;
            Apply();
        }

        void OnDisable() => FrameSkin.Changed -= Apply;

        void Apply()
        {
            var e = transform.localEulerAngles;
            transform.localEulerAngles = new Vector3(e.x, e.y, FrameSkin.Straight ? 0 : tilt);
        }
    }
}
