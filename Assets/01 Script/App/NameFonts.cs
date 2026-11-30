// Phông dự phòng cho tên nhiều nước trên bảng xếp hạng Đấu Trường (người dùng 2026-11-30: "đừng chỉ tiếng Việt, nhiều người chơi nhiều
// ngôn ngữ"). Baloo 2 không có chữ Kirin, Nhật, Hàn, Trung. Lúc mở game gắn vào danh sách dự phòng chung của TMP (TMP_Settings):
// - Pangolin (phông chữ thường của game, có Kirin, cùng nét vẽ tay);
// - phông CJK có sẵn trên máy (Noto Sans CJK trên Android, Hiragino / PingFang / Apple SD Gothic trên iOS, YaHei / Malgun / Yu Gothic
//   trên Windows): đọc thẳng file phông hệ thống, không đóng phông nào vào bản build (giữ dung lượng APK).
// Tên có chữ máy không vẽ được thì ArenaBots.Shows bỏ qua, bảng không hiện ô vuông. Editor: thoát Play thì gỡ khỏi TMP_Settings
// (danh sách nằm trong asset, đừng để lưu tham chiếu tới phông tạo lúc chạy).
using System;
using System.Collections.Generic;
using System.IO;
using PokiClash.Core;
using TMPro;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;

namespace PokiClash
{
    public static class NameFonts
    {
        // file phông hệ thống có chữ Hán / kana / Hangul, theo thứ tự ưu tiên (so khớp một phần tên file, viết thường)
        static readonly string[] CjkFiles =
        {
            "notosanscjk", "sourcehansans", "notosanssc", "notosansjp", "notosanskr", "notosanstc", "misans", "droidsansfallback", // Android
            "hiraginosans", "ヒラギノ角ゴ", "pingfang", "applesdgothicneo", // iOS, macOS
            "msyh", "yugoth", "meiryo", "malgun", "msgothic", // Windows (Editor)
        };

        // mỗi nhóm chữ một chữ mẫu: giữ phông nào thêm được nhóm chưa có
        const string Probe = "あ한龍";

        static readonly List<TMP_FontAsset> added = new List<TMP_FontAsset>(); // đã thêm vào TMP_Settings
        static readonly List<TMP_FontAsset> made = new List<TMP_FontAsset>(); // phông tạo lúc chạy (từ file hệ thống)
        static TMP_FontAsset[] faces = new TMP_FontAsset[0];

        // faces: phông chính của chữ hiện tên (Baloo 2 đậm, Pangolin); extra: phông của game thêm vào dự phòng (Pangolin)
        public static void Install(TMP_FontAsset[] mainFaces, TMP_FontAsset extra)
        {
            if (added.Count > 0) return;
            faces = mainFaces ?? new TMP_FontAsset[0];
            var list = TMP_Settings.fallbackFontAssets;
            if (list == null)
            {
                ArenaBots.Shows = Renders;
                return;
            }
            try
            {
                if (extra && !list.Contains(extra)) Add(list, extra);
                AddCjk(list);
            }
            catch (Exception e)
            {
                Debug.LogWarning("[Phông tên] Không gắn được phông dự phòng: " + e.Message);
            }
            Application.quitting -= Remove;
            Application.quitting += Remove;
            ArenaBots.Shows = Renders; // tên chữ chưa vẽ được thì bảng bỏ qua
        }

        static void Add(List<TMP_FontAsset> list, TMP_FontAsset f)
        {
            list.Add(f);
            added.Add(f);
        }

        static void AddCjk(List<TMP_FontAsset> list)
        {
            string[] paths;
            try
            {
                paths = Font.GetPathsToOSFonts();
            }
            catch (Exception)
            {
                return;
            }
            if (paths == null || paths.Length == 0) return;
            var picks = new List<(int score, string path)>();
            foreach (var p in paths)
            {
                if (string.IsNullOrEmpty(p)) continue;
                string n = Path.GetFileName(p).ToLowerInvariant();
                for (int k = 0; k < CjkFiles.Length; k++)
                    if (n.Contains(CjkFiles[k]))
                    {
                        picks.Add((k * 10 + Weight(n), p));
                        break;
                    }
            }
            picks.Sort((a, b) => a.score != b.score ? a.score.CompareTo(b.score) : string.CompareOrdinal(a.path, b.path));
            var covered = new bool[Probe.Length];
            int kept = 0;
            foreach (var (_, path) in picks)
            {
                if (kept >= 3 || Array.TrueForAll(covered, x => x)) break;
                TMP_FontAsset f = null;
                try
                {
                    // 60 pt, đệm 6: cùng tỉ lệ đệm / cỡ với phông của game (90 / 9) để viền chữ dày như nhau
                    f = TMP_FontAsset.CreateFontAsset(path, 0, 60, 6, GlyphRenderMode.SDFAA, 1024, 1024);
                }
                catch (Exception)
                {
                    f = null;
                }
                if (!f) continue;
                bool useful = false;
                for (int i = 0; i < Probe.Length; i++)
                    if (!covered[i] && f.HasCharacter(Probe[i], false, true))
                        covered[i] = useful = true;
                if (!useful)
                {
                    Drop(f);
                    continue;
                }
                f.name = "Tên dự phòng " + Path.GetFileNameWithoutExtension(path);
                Add(list, f);
                made.Add(f);
                kept++;
            }
        }

        // phông tạo lúc chạy: xoá cả atlas và material đi kèm
        static void Drop(TMP_FontAsset f)
        {
            if (!f) return;
            if (f.atlasTextures != null)
                foreach (var t in f.atlasTextures)
                    if (t) UnityEngine.Object.Destroy(t);
            if (f.material) UnityEngine.Object.Destroy(f.material);
            UnityEngine.Object.Destroy(f);
        }

        // ưu tiên nét thường / vừa (gần độ đậm của Baloo 2), tránh nét mảnh
        static int Weight(string file)
        {
            if (file.Contains("regular") || file.Contains("w3") || file.Contains("w4")) return 0;
            if (file.Contains("medium") || file.Contains("w5") || file.Contains("w6")) return 1;
            if (file.Contains("light") || file.Contains("thin") || file.Contains("ultra") || file.Contains("w0") || file.Contains("w1") || file.Contains("w2"))
                return 6;
            if (file.Contains("bold") || file.Contains("black") || file.Contains("heavy") || file.Contains("bd.")) return 4;
            return 2;
        }

        // mọi chữ ngoài ASCII của tên đều vẽ được bằng mọi phông chính (kể cả dự phòng)
        static bool Renders(string name)
        {
            if (string.IsNullOrEmpty(name)) return false;
            foreach (char c in name)
            {
                if (c < 0x80) continue;
                if (char.IsSurrogate(c)) return false;
                foreach (var f in faces)
                    if (f && !f.HasCharacter(c, true, true))
                        return false;
            }
            return true;
        }

        static void Remove()
        {
            var list = TMP_Settings.fallbackFontAssets;
            if (list != null)
                foreach (var f in added) list.Remove(f);
            added.Clear();
            foreach (var f in made) Drop(f);
            made.Clear();
            ArenaBots.Shows = null;
        }
    }
}
