// Bảo mật số (Lớp 3 mở rộng, 2026-11-30): HeroDb, CardDb, ZoneDb của bản build mang số dưới dạng blob mã hoá thay cho danh sách thô,
// để AssetStudio / UnityPy không đọc được chỉ số tướng, thẻ, ải (đục thử APK 30/11 đọc trơn: GD_Claude/39).
// - Editor: blob rỗng, danh sách thô như cũ (nhập dữ liệu, công cụ, test không đổi gì).
// - Lúc build (SecureBuild.StripDbs): chụp asset thành JSON (PreciseJson: luật serialize của Unity) → PokiCrypt nhãn "gamedb" (ràng
//   theo tên lớp, không tráo blob giữa các asset) → xoá danh sách, chỉ để blob; build xong trả nguyên tệp asset. Bước build tự giải lại
//   bằng chính hàm Open dưới đây và so từng trường với asset thô (số thực so tuyệt đối), lệch thì không strip.
// - Lúc chạy (GameDb.Build gọi Open): giải blob, JsonUtility đè vào chính asset trong bộ nhớ, rồi vá số thực, blob được nhả.
// Vá số thực: trình đọc của JsonUtility chỉ đúng tới ~15 chữ số (0.44999999999999996 của stages.json đọc ra 0.45000000000000001).
// Số ghi gọn ≤15 chữ số mà vẫn đúng thì nằm thẳng trong JSON; số còn lại kèm bảng vá "đường dẫn<TAB>bit hex" sau ký tự NUL, Open đè
// đúng bit theo đường dẫn trường (chỉ đè khi giá trị JsonUtility đọc ra lệch ≤1e-12, phòng đường dẫn trỏ nhầm).
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Reflection;
using System.Text;
using PokiClash.Security;
using UnityEngine;

namespace PokiClash.Game
{
    // asset dữ liệu có thể mang blob mã hoá (HeroDb, CardDb, ZoneDb)
    public interface ISealedDb
    {
        byte[] Sealed { get; set; }
    }

    public static class SecureDb
    {
        public const string Label = "gamedb";
        public const char FixMark = '\0'; // ngăn JSON và bảng vá số thực trong blob

        public static byte[] Context(ScriptableObject db) => Encoding.UTF8.GetBytes(db.GetType().Name);

        // Giải blob (nếu có) vào chính asset. Không có blob: không làm gì. Blob hỏng: báo lỗi, giữ nguyên (danh sách rỗng).
        public static void Open<T>(T db) where T : ScriptableObject, ISealedDb
        {
            if (db == null) return;
            var blob = db.Sealed;
            if (blob == null || blob.Length == 0) return;
            string plain = PokiCrypt.DecryptString(blob, Label, Context(db));
            if (plain == null)
            {
                Debug.LogError($"[Bảo mật] Giải mã {typeof(T).Name} thất bại.");
                return;
            }
#if UNITY_EDITOR
            if (UnityEditor.AssetDatabase.Contains(db) && !UnityEditor.BuildPipeline.isBuildingPlayer) // bản thử của bước build không phải asset
                Debug.LogWarning($"[Bảo mật] {typeof(T).Name} trong Editor còn blob mã hoá (build trước dừng ngang?): chạy 'PokiClash/Nhập dữ liệu'.");
#endif
            int cut = plain.IndexOf(FixMark);
            JsonUtility.FromJsonOverwrite(cut < 0 ? plain : plain.Substring(0, cut), db); // JSON không có trường blob: blob nhả ở dưới
            if (cut >= 0)
            {
                int bad = 0;
                foreach (var line in plain.Substring(cut + 1).Split('\n'))
                {
                    int tab = line.IndexOf('\t');
                    if (tab <= 0) continue;
                    double v = BitConverter.Int64BitsToDouble(long.Parse(line.Substring(tab + 1), NumberStyles.HexNumber, CultureInfo.InvariantCulture));
                    if (!Fix(db, line.Substring(0, tab), v)) bad++;
                }
                if (bad > 0) Debug.LogError($"[Bảo mật] {typeof(T).Name}: {bad} số thực không vá được (lệch ở chữ số cuối).");
            }
            db.Sealed = null;
        }

        const BindingFlags Fields = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;

        // Đè đúng một số thực theo đường dẫn trường "a.b[3].c" tính từ asset. false: đường dẫn sai hoặc giá trị đang có lệch quá xa.
        public static bool Fix(object root, string path, double value)
        {
            try
            {
                var segs = new List<(string name, int index)>();
                foreach (var part in path.Split('.'))
                {
                    int br = part.IndexOf('[');
                    segs.Add(br < 0 ? (part, -1) : (part.Substring(0, br), int.Parse(part.Substring(br + 1, part.Length - br - 2), CultureInfo.InvariantCulture)));
                }
                bool ok = true;
                Set(root, segs, 0, value, ref ok);
                return ok;
            }
            catch (Exception)
            {
                return false;
            }
        }

        // trả lại obj (đã sửa) để nơi gọi ghi ngược khi obj là struct đóng hộp
        static object Set(object obj, List<(string name, int index)> segs, int i, double value, ref bool ok)
        {
            var (name, index) = segs[i];
            var f = obj.GetType().GetField(name, Fields);
            if (f == null) { ok = false; return obj; }
            bool last = i == segs.Count - 1;
            object child = f.GetValue(obj);
            if (index >= 0)
            {
                var list = (IList)child;
                object elem = list[index];
                list[index] = last ? Replace(elem, value, ref ok) : Set(elem, segs, i + 1, value, ref ok);
                return obj;
            }
            f.SetValue(obj, last ? Replace(child, value, ref ok) : Set(child, segs, i + 1, value, ref ok));
            return obj;
        }

        static object Replace(object current, double value, ref bool ok)
        {
            if (!(current is double d) || Math.Abs(d - value) > 1e-12 * Math.Max(1, Math.Abs(value))) { ok = false; return current; }
            return value;
        }
    }
}
