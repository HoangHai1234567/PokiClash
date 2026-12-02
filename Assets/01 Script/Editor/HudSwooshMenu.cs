// Thử giao diện sảnh lướt vào từ hai bên (App/HudSwoosh.cs; lúc mở game ShipVoyage.BootEnd tự gọi). Đang Play, đứng ở sảnh / Nhà / đảo Casino.
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class HudSwooshMenu
    {
        const string Root = "PokiClash/Thử/Giao diện/Sảnh: UI lướt vào từ hai bên";

        [MenuItem(Root + " (đang Play)")]
        static void Normal() => Run(1);

        [MenuItem(Root + ", chậm 0,25× (đang Play)")]
        static void Slow() => Run(0.25f);

        static void Run(float slow)
        {
            if (!Application.isPlaying)
            {
                Debug.LogWarning("[HudSwoosh] Bấm Play, vào sảnh rồi chạy lại menu này.");
                return;
            }
            HudSwoosh.Play(slow);
        }
    }
}
