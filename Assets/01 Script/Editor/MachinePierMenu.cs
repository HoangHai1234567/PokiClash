// Thử nhanh phần động / bí mật cảnh cầu tàu sau máy bi (MachinePier) khi đang Play ở màn Máy bi: gọi ngay hải âu đậu bảng số, cá
// nhảy, cá vàng, cá voi, chai thư, sao băng (sao băng chỉ có ban đêm: ép giờ bằng menu Thử/Đảo và sảnh/Giờ trong game: 22h đêm).
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class MachinePierMenu
    {
        const string Root = "PokiClash/Thử/Máy bi/Cầu tàu: ";

        static void Run(string kind)
        {
            if (!Application.isPlaying)
            {
                Debug.LogWarning("[Cầu tàu] Chỉ chạy khi đang Play ở màn Máy bi");
                return;
            }
            var pier = Object.FindFirstObjectByType<MachinePier>();
            if (!pier)
            {
                Debug.LogWarning("[Cầu tàu] Chưa mở màn Máy bi (không thấy MachinePier)");
                return;
            }
            pier.Test(kind);
            Debug.Log("[Cầu tàu] Thử: " + kind);
        }

        [MenuItem(Root + "hải âu đậu bảng số (đang Play)", priority = 140)] static void Gull() => Run("gull");
        [MenuItem(Root + "cá nhảy (đang Play)", priority = 140)] static void Fish() => Run("fish");
        [MenuItem(Root + "cá vàng (đang Play)", priority = 140)] static void Gold() => Run("gold");
        [MenuItem(Root + "cá voi (đang Play)", priority = 140)] static void Whale() => Run("whale");
        [MenuItem(Root + "chai thư (đang Play)", priority = 140)] static void Bottle() => Run("bottle");
        [MenuItem(Root + "sao băng, ban đêm (đang Play)", priority = 140)] static void Star() => Run("star");
    }
}
