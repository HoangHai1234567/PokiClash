// Thử hộp "Lên cấp!" + chồng toast mọi tướng (LevelUpToasts) trong Play mà KHÔNG đổi cấp trong bản lưu: Dialogs.LevelUp chỉ hiện hộp
// từ cấp đang có lên cấp kế (người dùng 2026-12-04 "mở tôi xem thử"). Bấm AWESOME! đóng hộp là chồng toast chạy.
// Menu: đang Play thì bật hộp ngay; chưa Play thì vào Play từ Boot (giữ cảnh đang mở), đợi xong màn mở game / màn tải, sảnh sẵn sàng và
// không có hộp nào đang mở rồi bật. Cờ Temp/len_cap_toast.flag làm như menu (để phiên Claude gọi không qua tên menu).
using System.IO;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class LevelUpToastMenu
    {
        const string Flag = "Temp/len_cap_toast.flag", Co = "PokiClash.LenCapToast";
        static double next, readyAt;

        [MenuItem("PokiClash/Thử/Tướng/Lên cấp: hộp + toast mọi tướng (bản lưu không đổi)", priority = 150)]
        static void Thu()
        {
            if (EditorApplication.isPlaying && App.I != null && !App.Booting)
            {
                Show();
                return;
            }
            SessionState.SetBool(Co, true);
            if (!EditorApplication.isPlayingOrWillChangePlaymode) NuocFxMenu.PlayTuBoot();
        }

        static void Show()
        {
            var s = App.Save?.Data;
            if (s == null)
            {
                Debug.LogWarning("[Lên cấp thử] Chưa có bản lưu");
                return;
            }
            Dialogs.LevelUp(s.level, s.level + 1);
            Debug.Log($"[Lên cấp thử] Hộp Lên cấp {s.level} → {s.level + 1} (bản lưu không đổi). Bấm AWESOME! để xem chồng toast mọi tướng.");
        }

        [InitializeOnLoadMethod]
        static void Hook()
        {
            EditorApplication.update -= Poll;
            EditorApplication.update += Poll;
        }

        static void Poll()
        {
            double now = EditorApplication.timeSinceStartup;
            if (now < next) return;
            next = now + 0.5;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            if (!EditorApplication.isPlayingOrWillChangePlaymode)
            {
                if (!File.Exists(Flag)) return;
                File.Delete(Flag);
                SessionState.SetBool(Co, true);
                NuocFxMenu.PlayTuBoot();
                return;
            }
            if (!EditorApplication.isPlaying || !SessionState.GetBool(Co, false)) return;
            Application.runInBackground = true; // Unity nằm nền vẫn chạy tới lúc bật hộp (chỉ giá trị lúc chạy, thoát Play là về như cũ)
            bool ready = App.I != null && App.Router != null && App.Router.CurrentRoot != null && !App.Booting && !App.Covered &&
                         App.Modals != null && App.Modals.Count == 0;
            if (!ready)
            {
                readyAt = 0;
                return;
            }
            if (readyAt <= 0) readyAt = now + 2; // đợi UI sảnh lướt vào xong
            if (now < readyAt) return;
            readyAt = 0;
            SessionState.SetBool(Co, false);
            Show();
        }
    }
}
