// Thử banner hồ sơ (người dùng 2026-12-02): mốc quà Máy Bi tặng banner tĩnh, bộ banner động bán ở cửa hàng, popup "Banner mới!".
// Đang Play. Đổi bản lưu thật (ghi ngay): "đặt lại" xoá banner đã nhận / đã mua để thử lại.
using System.Linq;
using PokiClash.Core;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class BannerShopMenu
    {
        const string Root = "PokiClash/Thử/Cửa hàng/Banner: ";

        static bool Ready()
        {
            if (Application.isPlaying && App.Save?.Data != null) return true;
            Debug.LogWarning("[Banner] Bấm Play, vào sảnh rồi chạy lại menu này.");
            return false;
        }

        [MenuItem(Root + "popup bộ banner động (đang Play)")]
        static void Set()
        {
            if (Ready()) ShopSheet.OpenBanners();
        }

        [MenuItem(Root + "popup Banner mới! (đang Play)")]
        static void Got()
        {
            if (!Ready()) return;
            var b = BannerArt.Animated().FirstOrDefault() ?? Profile.Banner("may_bi");
            ShopSheet.OpenBannerGot(b.id, "Thử popup (không trao banner).");
        }

        // tới sát mốc banner Máy Bi kế tiếp: thả 1 bi ở máy là nhận
        [MenuItem(Root + "máy bi: tới sát mốc banner kế (đang Play)")]
        static void NearMilestone()
        {
            if (!Ready()) return;
            var s = App.Save.Data;
            var b = Profile.MachineLeft(s).FirstOrDefault();
            if (b == null)
            {
                Debug.Log("[Banner] Đã có hết banner Máy Bi (chạy \"đặt lại\" để thử lại).");
                return;
            }
            s.legendDone = true;
            s.giftTier = Mathf.Max(s.giftTier, b.machine - 1);
            var g = Pachinko.GiftNow(s, App.Data.Cfg);
            s.gift = Mathf.Max(0, g.n - 1);
            s.balls = Mathf.Max(s.balls, 50);
            App.Save.Save();
            Debug.Log($"[Banner] Mốc quà thứ {s.giftTier + 1} là banner {b.id}: vào Máy Bi thả 1 bi.");
        }

        [MenuItem(Root + "đặt lại banner đã nhận / đã mua (đang Play)")]
        static void Reset()
        {
            if (!Ready()) return;
            var s = App.Save.Data;
            if (s.profile != null)
            {
                s.profile.got.Clear();
                if (!Profile.Owned(s, Profile.Banner(s.profile.banner))) s.profile.banner = null;
            }
            foreach (var b in Profile.Banners.Where(x => x.sold)) Shop.Of(s).bought.Remove(Profile.PackId(b));
            App.Save.Save();
            App.Bars?.Refresh();
            Debug.Log("[Banner] Đã xoá banner đã nhận / đã mua.");
        }
    }
}
