// Bảng đối chiếu khung vẽ tay ↔ nét thẳng cho công tắc so sánh "Khung UI nét thẳng" (Sổ tay, người dùng 2026-12-06: làm cho toàn bộ khung UI,
// "cách 2"). Menu "PokiClash/Prefab/Sảnh và đảo/Khung UI: nét thẳng (so sánh)" dựng Assets/02 Data/FrameSkinMap.asset từ các ảnh *_thang.png
// (ArtGen/UIKit/nan_thang.py, ArtGen/Hud/sanh_v4/ve_khung_thang.py); App giữ tham chiếu, Awake đặt FrameSkin.Map.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace PokiClash.UI
{
    public sealed class FrameSkinMap : ScriptableObject
    {
        [Serializable]
        public struct Pair
        {
            public Sprite hand, straight;
        }

        public List<Pair> pairs = new List<Pair>();
    }
}
