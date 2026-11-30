# Test Lớp 2 (mã hoá global-metadata, Assets/01 Script/Editor/Build/MetadataCrypt.cs) ngoài Unity:
#  1. tách đoạn C++ PkmUnseal (bản vá MetadataLoader.cpp) ra, dựng DLL không CRT bằng MSVC (máy không có Windows SDK vẫn chạy),
#     mã hoá global-metadata thật bằng MetadataCrypt.Seal (C#, mono của Unity) rồi giải bằng C++ → so từng byte; thêm 40 ca độ dài lẻ
#     và tệp cụt (phải trả NULL);
#  2. soát bản vá MetadataLoader.cpp đầy đủ biên dịch được với header libil2cpp thật bằng clang của NDK (arm64, armv7).
# Chạy lại mỗi khi sửa bản vá hoặc đổi bản Unity:  py -3 -I test_metadata.py [global-metadata.dat]
import os, re, sys, glob, shutil, subprocess, ctypes, random

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
CS = os.path.join(PROJ, "Assets", "01 Script", "Editor", "Build", "MetadataCrypt.cs")
U = r"C:\Program Files\Unity\Hub\Editor\6000.0.73f1\Editor\Data"
MONO = os.path.join(U, "MonoBleedingEdge")
NDK_CLANG = os.path.join(U, r"PlaybackEngines\AndroidPlayer\NDK\toolchains\llvm\prebuilt\windows-x86_64\bin\clang++.exe")
IL2CPP = os.path.join(U, "il2cpp")
VCVARS = r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"


def verbatim_after(src, marker):
    i = src.index(marker) + len(marker)
    i = src.index('@"', i) + 2
    out = []
    while True:
        c = src[i]
        if c == '"':
            if src[i + 1] == '"':
                out.append('"'); i += 2; continue
            return "".join(out), i + 1
        out.append(c); i += 1


def cpp_parts(src):
    unseal = verbatim_after(src, "public const string UnsealCpp =")[0]
    head, j = verbatim_after(src, "static string PatchedLoader =>")
    tail = verbatim_after(src[j:], "+ UnsealCpp +")[0]
    return unseal, head + unseal + tail


def run(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    return p.returncode, p.stdout + p.stderr


def build_dll(unseal):
    src = '''#include <stdint.h>
#include <vcruntime.h>
#define NULL 0
static uint8_t g_buf[32 << 20];
static void* malloc(size_t n) { return n <= sizeof(g_buf) ? g_buf : 0; }
static void free(void*) {}
''' + unseal + '''
extern "C" __declspec(dllexport) int pkm_is_sealed(const uint8_t* src) { return PkmIsSealed(src) ? 1 : 0; }
extern "C" __declspec(dllexport) int64_t pkm_unseal(const uint8_t* src, int64_t size, uint8_t* out, int64_t cap)
{
    uint8_t* p = (uint8_t*)PkmUnseal(src, size);
    if (!p) return -1;
    uint32_t len = src[12] | (src[13] << 8) | (src[14] << 16) | ((uint32_t)src[15] << 24);
    if ((int64_t)len > cap) return -2;
    for (uint32_t i = 0; i < len; i++) out[i] = p[i];
    free(p);
    return len;
}
'''
    open(os.path.join(OUT, "unseal_dll.cpp"), "w", encoding="utf-8").write(src)
    bat = os.path.join(OUT, "build_dll.bat")
    open(bat, "w", encoding="ascii").write(
        "@echo off\r\ncd /d %~dp0\r\nset PATH=C:\\Program Files (x86)\\Microsoft Visual Studio\\Installer;%PATH%\r\n"
        f'call "{VCVARS}" >nul 2>nul\r\n'
        "cl /nologo /Od /GS- /W4 /LD unseal_dll.cpp /link /NODEFAULTLIB /NOENTRY /OUT:unseal.dll\r\n")
    code, log = run(["cmd.exe", "/c", bat])
    if code != 0 or not os.path.exists(os.path.join(OUT, "unseal.dll")):
        print(log); raise SystemExit("Dựng DLL C++ lỗi")


def seal_with_cs(meta, cases):
    # biên dịch riêng MetadataCrypt.cs (tham chiếu theo csproj Editor Unity sinh) + chương trình gọi Seal
    t = open(os.path.join(PROJ, "PokiClash.Editor.csproj"), encoding="utf-8").read()
    hints = [h for h in re.findall(r"<HintPath>(.*?)</HintPath>", t) if not os.path.basename(h).startswith("PokiClash.")]
    hints = [h if os.path.isabs(h) else os.path.join(PROJ, h) for h in hints]
    dotnet = os.path.join(U, "NetCoreRuntime", "dotnet.exe"); csc = os.path.join(U, "DotNetSdkRoslyn", "csc.dll")
    api = os.path.join(MONO, "lib", "mono", "4.7.1-api")
    lib = os.path.join(OUT, "MetadataCryptOnly.dll")
    rsp = os.path.join(OUT, "lib.rsp")
    with open(rsp, "w", encoding="utf-8") as f:
        f.write(f'-nologo -nostdlib -target:library -nowarn:1701,1702 -out:"{lib}"\n')
        for r in [os.path.join(api, "mscorlib.dll"), os.path.join(api, "System.dll"), os.path.join(api, "System.Core.dll"),
                  os.path.join(api, "Facades", "netstandard.dll")] + hints:
            f.write(f'-r:"{r}"\n')
        f.write(f'"{CS}"\n')
    code, log = run([dotnet, csc, "@" + rsp])
    if code != 0:
        print("\n".join(l for l in log.splitlines() if "error" in l)[:3000]); raise SystemExit("Biên dịch MetadataCrypt.cs lỗi")
    prog = os.path.join(OUT, "seal_test.cs")
    open(prog, "w", encoding="utf-8").write('''using System; using System.IO;
static class P { static int Main(string[] a) {
    for (int i = 0; i + 1 < a.Length; i += 2) {
        var p = File.ReadAllBytes(a[i]);
        File.WriteAllBytes(a[i + 1], PokiClash.EditorTools.MetadataCrypt.Seal(p, (ulong)(p.Length * 2654435761L + i)));
    }
    return 0; } }''')
    exe = os.path.join(OUT, "seal_test.exe")
    code, log = run([dotnet, csc, "-nologo", "-nostdlib", "-target:exe", f"-out:{exe}", f"-r:{os.path.join(api, 'mscorlib.dll')}",
                     f"-r:{lib}", prog])
    if code != 0:
        print(log); raise SystemExit("Biên dịch seal_test lỗi")
    args = []
    for src, dst in [(meta, meta + ".sealed")] + cases:
        args += [src, dst]
    code, log = run([os.path.join(MONO, "bin", "mono.exe"), exe] + args, cwd=OUT)
    if code != 0:
        print(log); raise SystemExit("Chạy Seal (C#) lỗi")


def syntax_check(full):
    d = os.path.join(OUT, "vm"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "MetadataLoader.cpp"), "w", encoding="utf-8", newline="\n").write(full)
    shutil.copy(os.path.join(IL2CPP, "libil2cpp", "vm", "MetadataLoader.h"), d)
    inc = [f"-I{os.path.join(IL2CPP, 'libil2cpp')}", f"-I{os.path.join(IL2CPP, 'external', 'baselib', 'Include')}",
           f"-I{os.path.join(IL2CPP, 'external', 'baselib', 'Platforms', 'Android', 'Include')}",
           f"-I{os.path.join(IL2CPP, 'external', 'bdwgc', 'include')}"]
    ok = True
    for tgt in ("aarch64-linux-android23", "armv7a-linux-androideabi23"):
        code, log = run([NDK_CLANG, f"--target={tgt}", "-std=c++17", "-fsyntax-only", "-Wall", "-Wextra", "-Wconversion"] + inc +
                        [os.path.join(d, "MetadataLoader.cpp")])
        own = [l for l in log.splitlines() if "MetadataLoader.cpp:" in l and ("error" in l or "warning" in l)
               and "In file included" not in l]
        errs = log.count("error:")
        print(f"  clang {tgt}: {errs} lỗi, {len(own)} cảnh báo từ bản vá")
        for l in own[:10]: print("    " + l)
        ok &= errs == 0 and not own
    return ok


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = sys.argv[1] if len(sys.argv) > 1 else next(iter(glob.glob(os.path.join(
        PROJ, "Library", "Bee", "Android", "Prj", "IL2CPP", "Gradle", "unityLibrary", "src", "main", "assets", "bin", "Data",
        "Managed", "Metadata", "global-metadata.dat"))), None)
    if not meta: raise SystemExit("Đưa đường dẫn global-metadata.dat (chưa có bản build Android nào trong Library/Bee)")
    plain_meta = os.path.join(OUT, "goc.dat")
    data = open(meta, "rb").read()
    if data[:4] == b"PKM1": raise SystemExit("Tệp đã mã hoá; đưa bản thô")
    open(plain_meta, "wb").write(data)
    unseal, full = cpp_parts(open(CS, encoding="utf-8").read())
    bad = [c for c in full if ord(c) >= 128]
    print("Bản vá chỉ ASCII:", not bad)
    build_dll(unseal)
    rnd = random.Random(7); cases = []
    for n in range(40):
        p = os.path.join(OUT, f"case{n}.bin"); open(p, "wb").write(bytes(rnd.getrandbits(8) for _ in range(n * 3 + n % 7)))
        cases.append((p, p + ".sealed"))
    seal_with_cs(plain_meta, cases)
    d = ctypes.CDLL(os.path.join(OUT, "unseal.dll"))
    d.pkm_unseal.restype = ctypes.c_int64
    d.pkm_unseal.argtypes = [ctypes.c_char_p, ctypes.c_int64, ctypes.c_char_p, ctypes.c_int64]

    def un(b, size=None):
        out = ctypes.create_string_buffer(len(b) + 16)
        n = d.pkm_unseal(b, len(b) if size is None else size, out, len(out))
        return None if n < 0 else out.raw[:n]
    s = open(plain_meta + ".sealed", "rb").read()
    r1 = un(s) == data
    r2 = sum(un(open(dst, "rb").read()) == open(src, "rb").read() for src, dst in cases)
    r3 = un(s, len(s) - 1) is None and un(s, 15) is None
    print(f"  C# mã hoá → C++ giải global-metadata thật ({len(data) / 1048576:.1f} MB): {'ĐẠT' if r1 else 'LỖI'}")
    print(f"  40 ca độ dài lẻ: {r2}/40;  tệp cụt trả NULL: {'ĐẠT' if r3 else 'LỖI'}")
    ok = syntax_check(full) and r1 and r2 == 40 and r3 and not bad
    print("=> ĐẠT" if ok else "=> LỖI")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
