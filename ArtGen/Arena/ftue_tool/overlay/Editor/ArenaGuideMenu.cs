// Menu thử hướng dẫn Đảo Đấu Trường (ArenaGuide, GD_Claude/40 mục 8), dùng lúc đang Play trên bản lưu thật:
// - "chạy lại từ đầu": xoá cờ hướng dẫn đảo + cờ đã xem lời giới thiệu, lần ra đảo kế gà MC đón ở bến lại (trận đầu dễ thì không: cần bản
//   lưu chưa đánh trận đấu trường nào);
// - "bỏ qua hết": đánh dấu mọi bước đã xong.
using PokiClash.Core;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class ArenaGuideMenu
    {
        [MenuItem("PokiClash/Thử/Đảo Đấu Trường/Hướng dẫn đảo: chạy lại từ đầu (đang Play)", priority = 160)]
        static void Restart()
        {
            var s = Ready();
            if (s == null) return;
            ArenaGuide.Restart(s);
            Tutorial.Mark(s, "h_arena"); // khoảnh khắc mở đảo ở sảnh giữ nguyên
            App.Save.Save();
            Debug.Log("[Đấu trường] Đã xoá cờ hướng dẫn đảo: ra Đảo Đấu Trường để gà MC dẫn lại từ bến.");
        }

        [MenuItem("PokiClash/Thử/Đảo Đấu Trường/Hướng dẫn đảo: bỏ qua hết (đang Play)", priority = 161)]
        static void Skip()
        {
            var s = Ready();
            if (s == null) return;
            ArenaGuide.SkipAll(s);
            Arena.Of(s).intro = true;
            App.Save.Save();
            Debug.Log("[Đấu trường] Đã đánh dấu xong mọi bước hướng dẫn đảo.");
        }

        static SaveData Ready()
        {
            if (!Application.isPlaying || App.Save?.Data == null)
            {
                Debug.LogWarning("[Đấu trường] Bấm Play trước (menu sửa bản lưu đang chạy).");
                return null;
            }
            return App.Save.Data;
        }
    }
}
