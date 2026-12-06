// Khung UI vẽ tay / nét thẳng để so sánh (người dùng 2026-12-06: "các shader bao quanh UI này bạn làm 1 bản nữa nét thẳng đẹp bình thường để tôi
// so sánh xem bản nào đẹp hơn, cả viền trắng và đen (toggle trong setting)"; rồi "làm cách 2": toàn bộ khung UI).
// - Bảng chung FrameSkinMap (App.frameSkins, đặt vào Map lúc App.Awake): mỗi khung vẽ tay (Shop/v3, Baked/Sketch sk_*, Hud/v4) có một bản nét
//   thẳng cùng cỡ, cùng cài đặt nhập (border 9 phần) và cùng kiểu mã hoá (tên sk_*_thang vẫn là ảnh mã hoá kênh).
// - Straight (App.ApplySettings đặt từ settings.frameStraight, công tắc "Khung UI nét thẳng" ở Sổ tay): bật / tắt thì đổi mọi Image đang có
//   (kể cả đang ẩn) sang bản tương ứng; trong lúc bật, cứ 3 khung hình quét lại các Image đang hiện (hộp thoại mở sau, code gán lại sprite).
//   Không gắn gì vào prefab: chỉ tra bảng lúc chạy, nên prefab vẫn giữ bản vẽ tay.
// - Pick: chỗ code gán sprite khung (Theme.SetSprite, Sketch.*, SketchButton lúc đè / nhả) lấy luôn bản đang chọn, khỏi chớp bản kia.
// - Component (gắn trên ô sảnh từ bản đầu, menu cũ): giữ một cặp riêng, bật lên thì áp ngay; bảng chung cũng phủ các ô này.
// Chỉ có hiệu lực lúc Play (Editor nướng prefab bằng Sketch.* luôn nhận bản vẽ tay). Chọn xong một bản thì bỏ cả bộ này và công tắc.
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.UI
{
    [RequireComponent(typeof(Image))]
    public sealed class FrameSkin : MonoBehaviour
    {
        [SerializeField] Sprite hand, straight;

        static bool straightOn;
        static FrameSkinMap map;
        static readonly Dictionary<Sprite, Sprite> toStraight = new Dictionary<Sprite, Sprite>();
        static readonly Dictionary<Sprite, Sprite> toHand = new Dictionary<Sprite, Sprite>();
        static int tick;

        // bật / tắt nét thẳng (StraightTilt nghe để dựng thẳng thẻ nghiêng)
        public static event Action Changed;

        public static FrameSkinMap Map
        {
            get => map;
            set
            {
                map = value;
                Build();
                Sweep(true);
            }
        }

        public static bool Straight
        {
            get => straightOn;
            set
            {
                if (straightOn == value) return;
                straightOn = value;
                Canvas.preWillRenderCanvases -= Tick;
                if (straightOn) Canvas.preWillRenderCanvases += Tick;
                Sweep(true);
                Changed?.Invoke();
            }
        }

        // bản khung đang chọn của một sprite (sprite không có trong bảng: trả nguyên)
        public static Sprite Pick(Sprite s)
        {
            if (!s || toStraight.Count == 0 || !Application.isPlaying) return s;
            return (straightOn ? toStraight : toHand).TryGetValue(s, out var t) && t ? t : s;
        }

        static void Build()
        {
            toStraight.Clear();
            toHand.Clear();
            if (!map) return;
            foreach (var p in map.pairs)
            {
                if (!p.hand || !p.straight) continue;
                toStraight[p.hand] = p.straight;
                toHand[p.straight] = p.hand;
            }
        }

        static void Tick()
        {
            if (!Application.isPlaying)
            {
                Canvas.preWillRenderCanvases -= Tick;
                return;
            }
            if (++tick % 3 == 0) Sweep(false);
        }

        static void Sweep(bool all)
        {
            if (toStraight.Count == 0 || !Application.isPlaying) return;
            var imgs = FindObjectsByType<Image>(all ? FindObjectsInactive.Include : FindObjectsInactive.Exclude, FindObjectsSortMode.None);
            foreach (var img in imgs)
            {
                var s = img.sprite;
                if (!s) continue;
                var p = Pick(s);
                if (p != s) img.sprite = p;
            }
        }

        public void Setup(Sprite handSprite, Sprite straightSprite)
        {
            hand = handSprite;
            straight = straightSprite;
        }

        void OnEnable()
        {
            Changed += Apply;
            Apply();
        }

        void OnDisable() => Changed -= Apply;

        void Apply()
        {
            var img = GetComponent<Image>();
            var s = straightOn ? straight : hand;
            if (!s) s = Pick(img.sprite);
            if (s && img.sprite != s) img.sprite = s;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            straightOn = false;
            Changed = null;
            map = null;
            toStraight.Clear();
            toHand.Clear();
            Canvas.preWillRenderCanvases -= Tick;
        }
    }
}
