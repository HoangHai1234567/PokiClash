// Gộp lệnh vẽ (batches) bằng Sprite Atlas (người dùng 2026-11-18: "tris nhiều quá, batches cũng nhiều so với game 2D", "làm nốt tối
// ưu batches đi"). Đo trên màn đảo vùng đất: hình lẻ mỗi thứ một texture xen kẽ nhau làm vỡ lệnh vẽ (cờ ải 8 hình: ô đá, cán, 6 khung
// vải; hiệu ứng đảo anim_*; mây, chim, thuyền; easter egg, rương, bút chì).
// - "PokiClash/Build/Sprite Atlas đảo (dựng lại)": bật Sprite Atlas V2 cho project (EditorSettings), dựng
//   Assets/03 Art/Islands/dao_hinh_roi.spriteatlasv2 gồm thư mục Islands/Co, Islands/Anim, rương
//   Pachinko/pk_ruong_go, icon bảng tên bệ (khoá, dấu qua, vương miện, boss; cả 75 icon thì cần texture 4096, không gom); không xoay, không gói sát (Image vẽ cả khung chữ nhật của hình), lề 4, không mipmap, 2048, điện thoại ASTC 6x6;
//   mỗi đảo vùng đất một atlas riêng dao_hinh_roi_<đảo>.spriteatlasv2 cho mây, chim, thuyền cắt từ ảnh nền (land_<đảo>_may_*, chim_*,
//   thuyen; mỗi lúc chỉ mở một đảo, gom chung thì tràn 2048); gói ngay. Chỉ hình trong atlas đổi cách vẽ, các màn khác giữ nguyên.
//   Ảnh nền lớn, biển lặp (Tiled) không đưa vào. Hình nguồn trong atlas nhập không nén (ArtImporter hỏi InAtlas; nguồn nén sẵn thì
//   gói lại mờ, Unity báo lỗi), menu nhập lại các hình nguồn trước khi gói.
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.U2D;
using UnityEngine;
using UnityEngine.U2D;

namespace PokiClash.EditorTools
{
    public static class AtlasMenu
    {
        const string AtlasPath = "Assets/03 Art/Islands/dao_hinh_roi.spriteatlasv2";
        static readonly string[] Folders = { "Assets/03 Art/Islands/Co", "Assets/03 Art/Islands/Anim" };
        const string IslandDir = "Assets/03 Art/Islands";
        static readonly string[] Files =
        {
            "Assets/03 Art/Pachinko/pk_ruong_go.png",
            // icon trên bảng tên bệ ải (ZoneNode): khoá, dấu qua, vương miện mini boss, boss
            "Assets/03 Art/Fallback/Icons/lock.png", "Assets/03 Art/Fallback/Icons/check.png",
            "Assets/03 Art/Fallback/Icons/crownSm.png", "Assets/03 Art/Fallback/Icons/boss.png",
        };

        // Atlas ảnh hạt hiệu ứng (người dùng 2026-11-21: bớt dung lượng mà không đổi chất lượng hình). 1247 ảnh hạt có 36% diện tích là
        // viền trong suốt; gói vào atlas (gói chữ nhật, không gói sát) thì Unity cắt viền đó, Image tự bù phần cắt (DataUtility.GetPadding)
        // nên hạt vẫn đúng chỗ, đúng cỡ, cùng điểm ảnh, cùng mức nén ASTC 6x6 nén một lần. Lề 8 (hơn ô nén 6 điểm: không ô nào dính hai
        // hình), tô lấn màu mép ra lề (mép hạt không ám màu lề khi lọc song tuyến). Ảnh vẽ kiểu Filled (cắt nửa theo chiều dọc: vòng cung
        // arc_/arcs_, sblob_, kr_khoi_ ở HatLua, HatRobot) giữ nguyên khung (FullRect, không cắt viền): Filled tính nửa theo phần còn lại
        // sau khi cắt, cắt lệch thì đường cắt dời. van_chi là ô vân lặp đọc dạng Texture2D (HatMang), không thuộc atlas.
        public const string HatDir = "Assets/03 Art/Fx/Hat";
        const string HatAtlasPath = "Assets/03 Art/Fx/hat.spriteatlasv2";
        static readonly string[] HatFullRectPrefixes = { "hat_arc_", "hat_arcs_", "hat_sblob_", "hat_kr_khoi_" };

        public static bool InHatAtlas(string path)
        {
            path = path.Replace('\\', '/');
            return path.StartsWith(HatDir + "/") && path.EndsWith(".png") && path.IndexOf('/', HatDir.Length + 1) < 0
                   && Path.GetFileName(path).StartsWith("hat_");
        }

        public static bool HatFullRect(string path) => InHatAtlas(path) && HatFullRectPrefixes.Any(Path.GetFileName(path).StartsWith);

        // Atlas ảnh có mipmap (2026-11-27): hình cửa hàng, icon vẽ tay hiện thu nhỏ 4–7 lần nên phải có mipmap (ArtImporter), mà ảnh có
        // mipmap cạnh không phải lũy thừa 2 thì Unity để RGBA32 không nén dù ghi đè ASTC, không báo gì (APK 2026-11-27: 77 ảnh, 36 MB
        // trong APK). Gói vào atlas có mipmap (trang vuông 2048) thì nén ASTC 4x4 được (người dùng chọn 4x4 cho gần ảnh gốc). Nguồn giữ cả
        // khung (FullRect, không cắt viền trong suốt): 14 ảnh v3 vẽ kiểu 9-slice, vài ảnh Tiled / Filled. Lề 16 để mip thấp không lem ảnh
        // bên cạnh. Ảnh cạnh lũy thừa 2 (pop_nen_*, sao_trang, nen_gradient_tron, Fallback/Icons) đã nén được, để ngoài.
        public const string MipAtlasPath = "Assets/03 Art/Shop/anh_mip.spriteatlasv2";
        static readonly string[] MipFolders = { "Assets/03 Art/Shop/v2", "Assets/03 Art/Shop/v3", "Assets/03 Art/Icons" };
        static readonly string[] MipFiles =
        {
            "Assets/03 Art/Shop/but_mau_than.png", "Assets/03 Art/Shop/but_mau_vo.png", // bút màu trên đảo (ButMau, MoKhoaTuong)
            "Assets/03 Art/Shop/lap_lanh.png",
        };

        // rương, kẹo máy bi (pk_ruong_*, pk_keo_*: ArtImporter bật mipmap vì hiện ~60 px trong nấm, cốc, ô đáy), trừ pk_ruong_go đã ở
        // atlas đảo (một hình chỉ vào được một atlas)
        static bool MipPachinko(string path) =>
            (path.StartsWith("Assets/03 Art/Pachinko/pk_ruong_") || path.StartsWith("Assets/03 Art/Pachinko/pk_keo_"))
            && path.IndexOf('/', "Assets/03 Art/Pachinko/".Length) < 0 && !Files.Contains(path);

        public static bool InMipAtlas(string path)
        {
            path = path.Replace('\\', '/');
            return path.EndsWith(".png") && (MipFolders.Any(f => path.StartsWith(f + "/")) || MipFiles.Contains(path) || MipPachinko(path));
        }

        static IEnumerable<string> MipSourceFiles() => MipFiles.Concat(Directory.GetFiles("Assets/03 Art/Pachinko", "pk_*.png")
            .Select(f => f.Replace('\\', '/')).Where(MipPachinko));

        // Atlas mây mềm (người dùng 2026-11-28: ít mây, to, viền nhạt; ArtGen/UI/may_mem/ve_may.py): 4 hình may_mem_1..4 xen kẽ ở vành mây
        // sảnh, Nhà, Casino, dải mây chuyến tàu, vành mây và mây phủ vùng đảo vùng đất; để riêng 4 texture thì đám nào cũng vỡ lệnh vẽ.
        // Lề 8, tô lấn màu mép (mây phóng to, lọc song tuyến không ám màu lề).
        public const string MayMemAtlasPath = IslandDir + "/may_mem.spriteatlasv2";

        public static bool InMayMemAtlas(string path)
        {
            path = path.Replace('\\', '/');
            return path.StartsWith(IslandDir + "/may_mem_") && path.EndsWith(".png") && path.IndexOf('/', IslandDir.Length + 1) < 0;
        }

        static List<Object> MayMemSources()
        {
            var files = Directory.GetFiles(IslandDir, "may_mem_*.png").Select(f => f.Replace('\\', '/')).Where(InMayMemAtlas).ToList();
            // nguồn chưa nhập theo luật atlas (còn nén) thì nhập lại trước khi gói
            foreach (var f in files)
                if (AssetImporter.GetAtPath(f) is TextureImporter t && t.textureCompression != TextureImporterCompression.Uncompressed)
                    AssetDatabase.ImportAsset(f, ImportAssetOptions.ForceUpdate);
            return files.Select(f => (Object)AssetDatabase.LoadAssetAtPath<Texture2D>(f)).Where(o => o).ToList();
        }

        // dựng riêng atlas mây mềm (menu "Mây mềm" gọi), không đụng các atlas khác
        public static string BuildMayMem()
        {
            if (EditorSettings.spritePackerMode != SpritePackerMode.SpriteAtlasV2) EditorSettings.spritePackerMode = SpritePackerMode.SpriteAtlasV2;
            var objs = MayMemSources();
            if (objs.Count == 0) return null;
            var path = Pack(MayMemAtlasPath, objs, 8, true);
            var atlas = path != null ? AssetDatabase.LoadAssetAtPath<SpriteAtlas>(path) : null;
            if (atlas) SpriteAtlasUtility.PackAtlases(new[] { atlas }, EditorUserBuildSettings.activeBuildTarget);
            Debug.Log($"[Atlas] Đã dựng {MayMemAtlasPath}: {(atlas ? atlas.spriteCount : 0)} hình mây mềm");
            return path;
        }

        // hình thuộc atlas đảo: trong thư mục Co, Anim; danh sách Files; mây, chim, thuyền cắt từ ảnh nền đảo vùng đất; ảnh hạt hiệu ứng;
        // ảnh có mipmap (cửa hàng, icon); mây mềm
        public static bool InAtlas(string path)
        {
            path = path.Replace('\\', '/');
            if (InHatAtlas(path) || InMipAtlas(path) || InMayMemAtlas(path)) return true;
            if (Folders.Any(f => path.StartsWith(f + "/")) || Files.Contains(path)) return true;
            if (!path.StartsWith(IslandDir + "/land_") || !path.EndsWith(".png") || path.IndexOf('/', IslandDir.Length + 1) >= 0) return false;
            var n = Path.GetFileNameWithoutExtension(path);
            return n.Contains("_may_") || n.Contains("_chim_") || n.EndsWith("_thuyen");
        }

        [MenuItem("PokiClash/Build/Sprite Atlas đảo (dựng lại)", priority = 200)]
        static void Build()
        {
            if (EditorSettings.spritePackerMode != SpritePackerMode.SpriteAtlasV2)
            {
                EditorSettings.spritePackerMode = SpritePackerMode.SpriteAtlasV2;
                Debug.Log("[Atlas] Bật Sprite Atlas V2 cho project");
            }
            // hình nguồn nhập lại theo luật không nén (ArtImporter → InAtlas) trước khi gói
            var srcs = AssetDatabase.FindAssets("t:Texture2D", Folders).Select(AssetDatabase.GUIDToAssetPath)
                .Concat(Files).Concat(Directory.GetFiles(IslandDir, "land_*.png").Select(f => f.Replace('\\', '/')))
                .Where(InAtlas).Distinct()
                .Where(x => AssetImporter.GetAtPath(x) is TextureImporter t && t.textureCompression != TextureImporterCompression.Uncompressed)
                .ToList();
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (var x in srcs) AssetDatabase.ImportAsset(x, ImportAssetOptions.ForceUpdate);
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
            if (srcs.Count > 0) Debug.Log($"[Atlas] Nhập lại {srcs.Count} hình nguồn không nén");
            var objs = new List<Object>();
            foreach (var f in Folders)
            {
                var o = AssetDatabase.LoadAssetAtPath<DefaultAsset>(f);
                if (o) objs.Add(o);
                else Debug.LogWarning("[Atlas] Thiếu thư mục " + f);
            }
            foreach (var f in Files)
            {
                var o = AssetDatabase.LoadAssetAtPath<Texture2D>(f);
                if (o) objs.Add(o);
                else Debug.LogWarning("[Atlas] Thiếu " + f);
            }
            var made = new List<string> { Pack(AtlasPath, objs) };
            // hình rời cắt từ ảnh nền từng đảo vùng đất (land_<đảo>_may_*, chim_*, thuyen)
            var islands = Directory.GetFiles(IslandDir, "land_*_may_1.png").Select(f => Path.GetFileNameWithoutExtension(f))
                .Select(n => n.Substring(5, n.Length - 5 - "_may_1".Length));
            foreach (var isl in islands)
            {
                var list = new List<Object>();
                foreach (var f in Directory.GetFiles(IslandDir, $"land_{isl}_*.png"))
                {
                    var n = Path.GetFileNameWithoutExtension(f);
                    if (!(n.Contains("_may_") || n.Contains("_chim_") || n.EndsWith("_thuyen"))) continue;
                    var o = AssetDatabase.LoadAssetAtPath<Texture2D>(IslandDir + "/" + n + ".png");
                    if (o) list.Add(o);
                }
                if (list.Count > 0) made.Add(Pack($"{IslandDir}/dao_hinh_roi_{isl}.spriteatlasv2", list));
            }
            var mayMem = MayMemSources();
            if (mayMem.Count > 0) made.Add(Pack(MayMemAtlasPath, mayMem, 8, true));
            SpriteAtlasUtility.PackAllAtlases(EditorUserBuildSettings.activeBuildTarget);
            foreach (var path in made.Where(x => x != null))
            {
                var packed = AssetDatabase.LoadAssetAtPath<SpriteAtlas>(path);
                Debug.Log($"[Atlas] Đã dựng {path}: {(packed ? packed.spriteCount : 0)} hình");
            }
        }

        [MenuItem("PokiClash/Build/Sprite Atlas hạt hiệu ứng (dựng lại)", priority = 40)]
        public static void BuildHat()
        {
            if (EditorSettings.spritePackerMode != SpritePackerMode.SpriteAtlasV2)
            {
                EditorSettings.spritePackerMode = SpritePackerMode.SpriteAtlasV2;
                Debug.Log("[Atlas] Bật Sprite Atlas V2 cho project");
            }
            // nguồn chưa theo luật mới (còn nén, hoặc sai kiểu khung) thì nhập lại trước khi gói
            var srcs = AssetDatabase.FindAssets("t:Texture2D", new[] { HatDir }).Select(AssetDatabase.GUIDToAssetPath).Where(InHatAtlas)
                .Where(x =>
                {
                    if (!(AssetImporter.GetAtPath(x) is TextureImporter t)) return false;
                    var s = new TextureImporterSettings();
                    t.ReadTextureSettings(s);
                    var want = HatFullRect(x) ? SpriteMeshType.FullRect : SpriteMeshType.Tight;
                    return t.textureCompression != TextureImporterCompression.Uncompressed || s.spriteMeshType != want
                           || t.GetPlatformTextureSettings("Android").overridden;
                })
                .ToList();
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (var x in srcs) AssetDatabase.ImportAsset(x, ImportAssetOptions.ForceUpdate);
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
            if (srcs.Count > 0) Debug.Log($"[Atlas] Nhập lại {srcs.Count} ảnh hạt nguồn không nén");
            var folder = AssetDatabase.LoadAssetAtPath<DefaultAsset>(HatDir);
            if (!folder)
            {
                Debug.LogError("[Atlas] Thiếu thư mục " + HatDir);
                return;
            }
            // cả thư mục: ảnh hạt mới thêm sau tự vào atlas lúc build (van_chi nhỏ, nằm thừa một bản trong atlas cũng không sao)
            string path = Pack(HatAtlasPath, new List<Object> { folder }, 8, true);
            if (path == null) return;
            SpriteAtlasUtility.PackAtlases(new[] { AssetDatabase.LoadAssetAtPath<SpriteAtlas>(path) }, EditorUserBuildSettings.activeBuildTarget);
            var packed = AssetDatabase.LoadAssetAtPath<SpriteAtlas>(path);
            Debug.Log($"[Atlas] Đã dựng {path}: {(packed ? packed.spriteCount : 0)} hình. Soát: PokiClash/Build/Soát atlas hạt");
        }

        [MenuItem("PokiClash/Build/Sprite Atlas ảnh có mipmap: cửa hàng, icon (dựng lại)", priority = 41)]
        public static void BuildMip()
        {
            if (EditorSettings.spritePackerMode != SpritePackerMode.SpriteAtlasV2)
            {
                EditorSettings.spritePackerMode = SpritePackerMode.SpriteAtlasV2;
                Debug.Log("[Atlas] Bật Sprite Atlas V2 cho project");
            }
            // nguồn chưa theo luật atlas (còn nén / ghi đè Android, hoặc chưa FullRect) thì nhập lại trước khi gói
            var srcs = AssetDatabase.FindAssets("t:Texture2D", MipFolders).Select(AssetDatabase.GUIDToAssetPath).Concat(MipSourceFiles())
                .Where(InMipAtlas).Distinct()
                .Where(x =>
                {
                    if (!(AssetImporter.GetAtPath(x) is TextureImporter t)) return false;
                    var s = new TextureImporterSettings();
                    t.ReadTextureSettings(s);
                    return t.textureCompression != TextureImporterCompression.Uncompressed || s.spriteMeshType != SpriteMeshType.FullRect
                           || t.GetPlatformTextureSettings("Android").overridden;
                })
                .ToList();
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (var x in srcs) AssetDatabase.ImportAsset(x, ImportAssetOptions.ForceUpdate);
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
            if (srcs.Count > 0) Debug.Log($"[Atlas] Nhập lại {srcs.Count} ảnh nguồn không nén, cả khung");
            var objs = new List<Object>();
            foreach (var f in MipFolders)
            {
                var o = AssetDatabase.LoadAssetAtPath<DefaultAsset>(f);
                if (o) objs.Add(o);
                else Debug.LogWarning("[Atlas] Thiếu thư mục " + f);
            }
            foreach (var f in MipSourceFiles())
            {
                var o = AssetDatabase.LoadAssetAtPath<Texture2D>(f);
                if (o) objs.Add(o);
                else Debug.LogWarning("[Atlas] Thiếu " + f);
            }
            // cả thư mục: ảnh mới thêm vào Shop/v2, v3, Icons tự vào atlas lúc build; rương / kẹo máy bi mới thì chạy lại menu này
            // (ArtImporter cảnh báo ảnh có mipmap cạnh không lũy thừa 2 nằm ngoài atlas)
            string path = Pack(MipAtlasPath, objs, 16, true, true, true, TextureImporterFormat.ASTC_4x4);
            if (path == null) return;
            SpriteAtlasUtility.PackAtlases(new[] { AssetDatabase.LoadAssetAtPath<SpriteAtlas>(path) }, EditorUserBuildSettings.activeBuildTarget);
            var packed = AssetDatabase.LoadAssetAtPath<SpriteAtlas>(path);
            Debug.Log($"[Atlas] Đã dựng {path}: {(packed ? packed.spriteCount : 0)} hình (mipmap, ASTC 4x4)");
        }

        // dựng lại một atlas (xoá bản cũ), trả đường dẫn; gói sau
        // includeInBuild = false: atlas nằm trong gói tải sau (GD_Claude/27, ContentPackSetup.ApplyHat), Addressables giữ
        // mip: atlas có mipmap, lọc ba tuyến (độ lệch mip -0,5 như ảnh nguồn đặt lúc chạy ở ArtLibrary: atlas không có ô cài đặt này)
        internal static string Pack(string path, List<Object> objs, int padding = 4, bool dilate = false, bool includeInBuild = true,
            bool mip = false, TextureImporterFormat format = TextureImporterFormat.ASTC_6x6)
        {
            if (AssetDatabase.LoadMainAssetAtPath(path)) AssetDatabase.DeleteAsset(path);
            var atlas = new SpriteAtlasAsset();
            atlas.Add(objs.ToArray());
            SpriteAtlasAsset.Save(atlas, path);
            AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            var imp = AssetImporter.GetAtPath(path) as SpriteAtlasImporter;
            if (!imp)
            {
                Debug.LogError("[Atlas] Không đọc được importer của " + path);
                return null;
            }
            imp.includeInBuild = includeInBuild;
            imp.packingSettings = new SpriteAtlasPackingSettings
            {
                enableRotation = false, // UI không vẽ hình xoay trong atlas
                enableTightPacking = false, // Image vẽ cả khung chữ nhật: gói sát làm lẹm hình bên cạnh
                padding = padding,
                enableAlphaDilation = dilate,
            };
            imp.textureSettings = new SpriteAtlasTextureSettings
            {
                readable = false, generateMipMaps = mip, sRGB = true, filterMode = mip ? FilterMode.Trilinear : FilterMode.Bilinear,
            };
            var def = imp.GetPlatformSettings("DefaultTexturePlatform");
            def.maxTextureSize = 2048;
            def.textureCompression = TextureImporterCompression.Compressed;
            imp.SetPlatformSettings(def);
            foreach (var pf in new[] { "Android", "iPhone" })
            {
                var ps = imp.GetPlatformSettings(pf);
                ps.overridden = true;
                ps.maxTextureSize = 2048;
                ps.format = format;
                imp.SetPlatformSettings(ps);
            }
            imp.SaveAndReimport();
            return path;
        }
    }
}
