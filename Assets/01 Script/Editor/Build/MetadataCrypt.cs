// Lớp 2 (bảo mật build, 2026-11-30): mã hoá global-metadata.dat. Đục thử APK 30/11 (GD_Claude/39) đọc thẳng tệp này: Il2CppDumper
// ra nguyên tên lớp / hàm / trường và chuỗi (SaveCrypt, PokiCrypt, "balance"...), chỉ đường tới khoá của các lớp khác.
// Cách làm: Unity dùng bản il2cpp chỉ định qua biến môi trường UNITY_IL2CPP_PATH (bản cài trong Program Files không ghi được).
//  1. Chép il2cpp của Editor vào Library/PokiIl2cpp/<bản Unity>/il2cpp (một lần), thay libil2cpp/vm/MetadataLoader.cpp bằng bản biết
//     giải mã (tệp thô vẫn nạp như cũ). Chỉ thay khi tệp gốc đúng bản đã soát (băm SHA-256); Unity đổi tệp này thì bỏ qua, không mã hoá.
//     Có biến môi trường, Unity 6 coi thư mục là cây mã nguồn il2cpp ("development location", IL2CPPUtils.GetExePath /
//     GetLibrarySearchPaths / GetBCLExtensionsFolder): tìm <gốc>/<công cụ>/bin/*/*/<công cụ>.exe, <gốc>/<thư viện>/bin/**/<tfm>/<thư
//     viện>.dll, <gốc>/build/tests/BCLExtensions/net471. Prepare dựng các chỗ đó bằng hard link tới build/deploy (không tốn chỗ).
//  2. PokiBuild đặt biến môi trường trong lúc build (Begin/End), nên chỉ bộ build riêng dùng bản vá; nút Build của Unity vẫn bản gốc.
//  3. Sau khi Unity sinh project Gradle (Android) / Xcode (iOS): chỉ mã hoá khi chắc chắn runtime đã vá — libil2cpp.so (Android) hoặc
//     mã nguồn libil2cpp trong project Xcode mang dấu kPkmTag. Mã hoá xong giải lại so từng byte. Không chắc thì để thô (game vẫn chạy).
// Định dạng: "PKM1" | nonce 8 byte | độ dài gốc 4 byte (little-endian) | dữ liệu XOR dòng khoá splitmix64 (hạt = nonce trộn kPkmTag, Salt).
// Không phải mã mạnh (khoá nằm trong libil2cpp.so): mục tiêu là chặn công cụ kéo-thả (Il2CppDumper, AssetStudio); muốn moi phải mổ .so
// hoặc dump bộ nhớ trên máy root.
using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using UnityEditor;
using UnityEditor.Android;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class MetadataCrypt
    {
        const string EnvVar = "UNITY_IL2CPP_PATH";
        const string Tag = "Il2CppMetaLdr/2";          // trùng kPkmTag trong mã C++ dưới
        const ulong Salt = 0x6A09E667F3BCC909UL;         // trùng mã C++
        static readonly byte[] Magic = { 0x50, 0x4B, 0x4D, 0x31 }; // "PKM1"
        // MetadataLoader.cpp gốc của Unity 6000.0.73f1 (đã soát); khác băm này thì không vá
        const string OriginalSha256 = "851dc9ba32dbfad0dd7eb9c5a57aac4d30cfe3b948b5c7b42ffc149eebb95bec";
        const string RelLoader = "libil2cpp/vm/MetadataLoader.cpp";
        const string MetaRel = "Data/Managed/Metadata/global-metadata.dat";

        static string ProjectRoot => Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        static string LocalIl2cpp => Path.Combine(ProjectRoot, "Library", "PokiIl2cpp", Application.unityVersion, "il2cpp");

        public sealed class Session
        {
            public string oldEnv;
            public BuildTarget target;
            public string result; // điền bởi bước sau khi sinh project
        }

        static Session current;

        // Gọi ngay trước BuildPlayer (bản không debug). null = không mã hoá lần này (đã ghi lý do).
        public static Session Begin(BuildTarget target)
        {
            current = null;
            var group = BuildPipeline.GetBuildTargetGroup(target);
            if (PlayerSettings.GetScriptingBackend(UnityEditor.Build.NamedBuildTarget.FromBuildTargetGroup(group)) != ScriptingImplementation.IL2CPP)
            {
                Debug.LogWarning("[Bảo mật] Không phải IL2CPP: bỏ qua mã hoá global-metadata.");
                return null;
            }
            string dir;
            try { dir = Prepare(); }
            catch (Exception e)
            {
                Debug.LogWarning("[Bảo mật] Không dựng được il2cpp vá (" + e.Message + "): global-metadata để thô.");
                return null;
            }
            if (dir == null) return null;
            current = new Session { oldEnv = Environment.GetEnvironmentVariable(EnvVar), target = target };
            Environment.SetEnvironmentVariable(EnvVar, dir);
            return current;
        }

        public static void End(Session s)
        {
            if (s == null) return;
            Environment.SetEnvironmentVariable(EnvVar, s.oldEnv);
            if (current == s) current = null;
            if (s.result == null) Debug.LogWarning("[Bảo mật] global-metadata: bước mã hoá không chạy (build hỏng giữa chừng?).");
        }

        // công cụ / thư viện Unity 6 tìm trong cây il2cpp khi dùng UNITY_IL2CPP_PATH (đọc từ IL2CPPUtils của 6000.0.73f1)
        static readonly string[] Tools = { "il2cpp", "UnityLinker", "il2cpp-compile", "Analytics" }; // Analytics: bước thu số liệu build sau il2cpp
        static readonly (string name, string tfm, string root)[] Libs =
        {
            ("Unity.Options", "netstandard2.0", "repos/UnityOptions"),
            ("Unity.Linker.Api", "netstandard2.0", null),
            ("Unity.IL2CPP.Api", "netstandard2.0", null),
            ("Unity.Api.Attributes", "netstandard2.0", null),
            ("Unity.IL2CPP.Bee.IL2CPPExeCompileCppBuildProgram.Data", "netstandard2.0", null),
            ("Unity.IL2CPP.Bee.BuildLogic", "net6.0", null),
        };
        const string LayoutVersion = "dev-layout-2";

        // Chép il2cpp của Editor (một lần mỗi bản Unity), dựng cấu trúc "development location", đặt MetadataLoader.cpp đã vá.
        // Trả thư mục il2cpp, hoặc null nếu bỏ qua.
        static string Prepare()
        {
            string src = Path.Combine(EditorApplication.applicationContentsPath, "il2cpp");
            string srcLoader = Path.Combine(src, RelLoader);
            if (!File.Exists(srcLoader))
            {
                Debug.LogWarning("[Bảo mật] Không thấy " + srcLoader + ": global-metadata để thô.");
                return null;
            }
            if (Sha256(File.ReadAllBytes(srcLoader)) != OriginalSha256)
            {
                Debug.LogWarning("[Bảo mật] MetadataLoader.cpp của bản Unity này khác bản đã soát: chưa vá, global-metadata để thô. " +
                                 "Soát lại tệp mới rồi cập nhật bản vá + OriginalSha256 trong MetadataCrypt.cs.");
                return null;
            }
            string dst = LocalIl2cpp;
            string stamp = Path.Combine(dst, "poki_layout.txt");
            string want = Application.unityVersion + " " + LayoutVersion;
            if (!File.Exists(stamp) || File.ReadAllText(stamp).Trim() != want)
            {
                if (Directory.Exists(dst)) Directory.Delete(dst, true); // bản dở / bản cũ (chỉ có tệp thật và hard link, không có junction)
                var t0 = DateTime.Now;
                int links = 0;
                links += MirrorDir(src, dst, false);
                string deploy = Path.Combine(dst, "build", "deploy");
                foreach (var tool in Tools)
                    links += MirrorDir(deploy, Path.Combine(dst, tool, "bin", "poki", "deploy"), true);
                foreach (var (name, tfm, root) in Libs)
                    links += MirrorDir(deploy, Path.Combine(root == null ? dst : Path.Combine(dst, root), name, "bin", "poki", tfm), true);
                links += MirrorDir(Path.Combine(dst, "BCLExtensions"), Path.Combine(dst, "build", "tests", "BCLExtensions", "net471"), true);
                foreach (var tool in Tools)
                    if (!File.Exists(Path.Combine(dst, tool, "bin", "poki", "deploy", tool + ".exe")))
                        throw new FileNotFoundException("thiếu " + tool + ".exe trong build/deploy");
                File.WriteAllText(stamp, want);
                Debug.Log($"[Bảo mật] Đã dựng il2cpp riêng ở {dst} ({(DateTime.Now - t0).TotalSeconds:0} s, {links} hard link; một lần mỗi bản Unity).");
            }
            string loader = Path.Combine(dst, RelLoader);
            string patched = PatchedLoader.Replace("\r\n", "\n");
            if (!File.Exists(loader) || File.ReadAllText(loader) != patched)
            {
                File.Delete(loader); // phòng khi là hard link (ghi đè hard link là ghi vào tệp gốc)
                File.WriteAllText(loader, patched);
            }
            return dst;
        }

        // Chép cây thư mục (link = true: tạo hard link thay vì chép, lùi về chép nếu không được). Trả số hard link đã tạo.
        static int MirrorDir(string src, string dst, bool link)
        {
            int n = 0;
            Directory.CreateDirectory(dst);
            foreach (var d in Directory.GetDirectories(src, "*", SearchOption.AllDirectories))
                Directory.CreateDirectory(Path.Combine(dst, d.Substring(src.Length + 1)));
            foreach (var f in Directory.GetFiles(src, "*", SearchOption.AllDirectories))
            {
                string to = Path.Combine(dst, f.Substring(src.Length + 1));
                if (File.Exists(to)) File.Delete(to);
                if (link && Application.platform == RuntimePlatform.WindowsEditor && CreateHardLink(to, f, IntPtr.Zero)) { n++; continue; }
                File.Copy(f, to, true);
            }
            return n;
        }

        [System.Runtime.InteropServices.DllImport("kernel32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode, SetLastError = true)]
        static extern bool CreateHardLink(string newFileName, string existingFileName, IntPtr securityAttributes);

        static string Sha256(byte[] b)
        {
            using (var h = SHA256.Create())
                return string.Concat(h.ComputeHash(b).Select(x => x.ToString("x2")));
        }

        // ---------- bước sau khi sinh project ----------

        // Android: path = thư mục unityLibrary của project Gradle
        internal static void OnGradle(string path)
        {
            var s = current;
            if (s == null) return;
            string meta = Path.Combine(path, "src/main/assets/bin", MetaRel);
            var libs = Directory.Exists(Path.Combine(path, "src/main/jniLibs"))
                ? Directory.GetFiles(Path.Combine(path, "src/main/jniLibs"), "libil2cpp.so", SearchOption.AllDirectories)
                : new string[0];
            string why = libs.Length == 0 ? "không thấy libil2cpp.so trong project Gradle"
                : libs.Any(l => !Contains(File.ReadAllBytes(l), Encoding.ASCII.GetBytes(Tag)))
                    ? "libil2cpp.so chưa mang bản vá (Unity không dùng il2cpp trong Library/PokiIl2cpp?)" : null;
            s.result = SealFile(meta, why, $"{libs.Length} libil2cpp.so đã vá");
        }

        // iOS: path = project Xcode; libil2cpp biên dịch trên máy Mac từ mã nguồn chép vào project
        internal static void OnXcode(string path)
        {
            var s = current;
            if (s == null) return;
            string meta = Path.Combine(path, MetaRel);
            var srcs = Directory.Exists(path) ? Directory.GetFiles(path, "MetadataLoader.cpp", SearchOption.AllDirectories) : new string[0];
            string why = srcs.Length == 0 ? "không thấy mã nguồn libil2cpp trong project Xcode"
                : srcs.Any(f => !File.ReadAllText(f).Contains(Tag)) ? "MetadataLoader.cpp trong project Xcode chưa vá" : null;
            s.result = SealFile(meta, why, "mã nguồn libil2cpp đã vá");
        }

        static string SealFile(string meta, string why, string okNote)
        {
            if (why == null && !File.Exists(meta)) why = "không thấy " + meta;
            if (why != null)
            {
                Debug.LogError("[Bảo mật] global-metadata để THÔ: " + why + ".");
                return "thô: " + why;
            }
            byte[] plain = File.ReadAllBytes(meta);
            if (plain.Length >= 4 && plain.Take(4).SequenceEqual(Magic)) return "đã mã hoá sẵn";
            if (plain.Length < 8 || BitConverter.ToUInt32(plain, 0) != 0xFAB11BAF)
            {
                Debug.LogError("[Bảo mật] global-metadata lạ (không đúng magic 0xFAB11BAF): để nguyên.");
                return "thô: magic lạ";
            }
            byte[] nonce = new byte[8];
            using (var rng = RandomNumberGenerator.Create()) rng.GetBytes(nonce);
            byte[] sealedBytes = Seal(plain, BitConverter.ToUInt64(nonce, 0));
            byte[] back = Unseal(sealedBytes);
            if (back == null || !back.SequenceEqual(plain))
            {
                Debug.LogError("[Bảo mật] global-metadata: giải lại không khớp — để thô.");
                return "thô: giải lại lệch";
            }
            File.WriteAllBytes(meta, sealedBytes);
            Debug.Log($"[Bảo mật] Đã mã hoá global-metadata ({plain.Length / 1048576.0:0.0} MB, {okNote}).");
            return "mã hoá";
        }

        static bool Contains(byte[] hay, byte[] needle)
        {
            for (int i = 0; i + needle.Length <= hay.Length; i++)
            {
                if (hay[i] != needle[0]) continue;
                int k = 1;
                while (k < needle.Length && hay[i + k] == needle[k]) k++;
                if (k == needle.Length) return true;
            }
            return false;
        }

        // ---------- mã hoá / giải (đối xứng, khớp hàm Unseal C++) ----------

        static ulong NextKey(ref ulong s)
        {
            unchecked
            {
                ulong z = s += 0x9E3779B97F4A7C15UL;
                z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9UL;
                z = (z ^ (z >> 27)) * 0x94D049BB133111EBUL;
                return z ^ (z >> 31);
            }
        }

        static ulong Seed(ulong nonce)
        {
            unchecked
            {
                ulong seed = nonce;
                foreach (byte c in Encoding.ASCII.GetBytes(Tag)) seed = (seed ^ c) * 0x100000001B3UL;
                return seed ^ Salt;
            }
        }

        static void Xor(byte[] src, int srcOff, byte[] dst, int dstOff, int len, ulong seed)
        {
            ulong k = 0;
            for (int i = 0; i < len; i++)
            {
                if ((i & 7) == 0) k = NextKey(ref seed);
                dst[dstOff + i] = (byte)(src[srcOff + i] ^ (byte)(k >> (8 * (i & 7))));
            }
        }

        public static byte[] Seal(byte[] plain, ulong nonce)
        {
            var o = new byte[16 + plain.Length];
            Array.Copy(Magic, o, 4);
            for (int i = 0; i < 8; i++) o[4 + i] = (byte)(nonce >> (8 * i));
            for (int i = 0; i < 4; i++) o[12 + i] = (byte)((uint)plain.Length >> (8 * i));
            Xor(plain, 0, o, 16, plain.Length, Seed(nonce));
            return o;
        }

        public static byte[] Unseal(byte[] s)
        {
            if (s == null || s.Length < 16 || !s.Take(4).SequenceEqual(Magic)) return null;
            ulong nonce = 0;
            for (int i = 0; i < 8; i++) nonce |= (ulong)s[4 + i] << (8 * i);
            uint len = 0;
            for (int i = 0; i < 4; i++) len |= (uint)s[12 + i] << (8 * i);
            if (len > s.Length - 16) return null;
            var o = new byte[len];
            Xor(s, 16, o, 0, (int)len, Seed(nonce));
            return o;
        }

        // ---------- bản vá MetadataLoader.cpp (Unity 6000.0.73f1) ----------

        // Phần giải mã, tách riêng để test ngoài Unity (ArtGen/BaoMat/test_unseal: biên dịch C++ này, so với Seal của C#).
        public const string UnsealCpp = @"
// PokiClash (Assets/01 Script/Editor/Build/MetadataCrypt.cs): global-metadata.dat is sealed at build time and unsealed into
// memory here. A plain file (magic 0xFAB11BAF) still loads as before. ASCII only: this file is compiled by several toolchains.
namespace
{
    const volatile uint8_t kPkmTag[] = ""Il2CppMetaLdr/2"";
    void* s_PkmPlain = NULL;

    uint64_t PkmNextKey(uint64_t* s)
    {
        uint64_t z = (*s += 0x9E3779B97F4A7C15ULL);
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        return z ^ (z >> 31);
    }

    bool PkmIsSealed(const uint8_t* src)
    {
        return src[0] == 0x50 && src[1] == 0x4B && src[2] == 0x4D && src[3] == 0x31;
    }

    // [""PKM1""][nonce 8][length 4][data]; returns malloc'd memory (release with free), NULL if damaged
    void* PkmUnseal(const uint8_t* src, int64_t size)
    {
        if (size < 16 || !PkmIsSealed(src))
            return NULL;
        uint64_t seed = 0;
        for (int i = 0; i < 8; i++)
            seed |= (uint64_t)src[4 + i] << (8 * i);
        uint32_t len = 0;
        for (int i = 0; i < 4; i++)
            len |= (uint32_t)src[12 + i] << (8 * i);
        if ((int64_t)len > size - 16)
            return NULL;
        for (size_t i = 0; i + 1 < sizeof(kPkmTag); i++)
            seed = (seed ^ (uint64_t)kPkmTag[i]) * 0x100000001B3ULL;
        seed ^= 0x6A09E667F3BCC909ULL;
        uint8_t* dst = (uint8_t*)malloc(len ? len : 1);
        if (dst == NULL)
            return NULL;
        const uint8_t* body = src + 16;
        uint64_t k = 0;
        for (uint32_t i = 0; i < len; i++)
        {
            if ((i & 7) == 0)
                k = PkmNextKey(&seed);
            dst[i] = (uint8_t)(body[i] ^ (uint8_t)(k >> (8 * (i & 7))));
        }
        return dst;
    }
}
";

        static string PatchedLoader => @"#include ""il2cpp-config.h""
#include ""MetadataLoader.h""
#include ""os/File.h""
#include ""os/Mutex.h""
#include ""utils/MemoryMappedFile.h""
#include ""utils/PathUtils.h""
#include ""utils/Runtime.h""
#include ""utils/Logging.h""

#include <stdint.h>
#include <stdlib.h>
#include <string.h>
" + UnsealCpp + @"

void* il2cpp::vm::MetadataLoader::LoadMetadataFile(const char* fileName)
{
    std::string resourcesDirectory = utils::PathUtils::Combine(utils::Runtime::GetDataDir(), utils::StringView<char>(""Metadata""));

    std::string resourceFilePath = utils::PathUtils::Combine(resourcesDirectory, utils::StringView<char>(fileName, strlen(fileName)));

    int error = 0;
    os::FileHandle* handle = os::File::Open(resourceFilePath, kFileModeOpen, kFileAccessRead, kFileShareRead, kFileOptionsNone, &error);
    if (error != 0)
    {
        utils::Logging::Write(""ERROR: Could not open %s"", resourceFilePath.c_str());
        return NULL;
    }

    int sizeError = 0;
    int64_t fileSize = os::File::GetLength(handle, &sizeError);
    if (sizeError != 0)
        fileSize = -1;

    void* fileBuffer = utils::MemoryMappedFile::Map(handle);

    os::File::Close(handle, &error);
    if (error != 0)
    {
        utils::MemoryMappedFile::Unmap(fileBuffer);
        fileBuffer = NULL;
        return NULL;
    }

    if (fileBuffer != NULL && fileSize >= 4 && PkmIsSealed((const uint8_t*)fileBuffer))
    {
        void* plain = PkmUnseal((const uint8_t*)fileBuffer, fileSize);
        utils::MemoryMappedFile::Unmap(fileBuffer);
        if (plain == NULL)
        {
            utils::Logging::Write(""ERROR: Could not read %s"", resourceFilePath.c_str());
            return NULL;
        }
        s_PkmPlain = plain;
        return plain;
    }

    return fileBuffer;
}

void il2cpp::vm::MetadataLoader::UnloadMetadataFile(void* fileBuffer)
{
    if (fileBuffer != NULL && fileBuffer == s_PkmPlain)
    {
        free(fileBuffer);
        s_PkmPlain = NULL;
        return;
    }

    bool success = il2cpp::utils::MemoryMappedFile::Unmap(fileBuffer);
    NO_UNUSED_WARNING(success);
    IL2CPP_ASSERT(success);
}
";
    }

    // Móc của Unity: chạy sau khi sinh project Gradle (Android) / sau build (iOS). Không làm gì nếu PokiBuild không bật Begin.
    sealed class MetadataCryptHook : IPostGenerateGradleAndroidProject, IPostprocessBuildWithReport
    {
        public int callbackOrder => 1000; // sau các bước khác sửa project
        public void OnPostGenerateGradleAndroidProject(string path) => MetadataCrypt.OnGradle(path);

        public void OnPostprocessBuild(BuildReport report)
        {
            if (report.summary.platform == BuildTarget.iOS) MetadataCrypt.OnXcode(report.summary.outputPath);
        }
    }
}
