# Dò hàng bù "3 ô" của ải (IslandGen.Plan.extra[2]), sinh lại stages.json, tính lại golden phụ thuộc ải: ngoài Unity, csc + mono đi kèm
# Unity 6000.0.73f1. Không ghi gì vào Assets (mọi thứ ra thư mục out/ cạnh script).
#   py -3 -I chay.py tune <cấp ô 3> [số trận=150] [đảo]   -> bảng dò từng đảo (đội 3 tướng Khá khắc hệ), in hàng 3 ô đề xuất
#   py -3 -I chay.py regen <cấp ô 3>                     -> out/stages.json sinh từ IslandGen.cs hiện tại
#   py -3 -I chay.py gold                                -> out/gold/: islands, roster, zones, cardtext (toàn file), sim_cells.json
# --nhap <thư mục>: lấy Core/, Editor/IslandGen.cs, "02 Data/" từ bản nháp thay vì Assets.
import os, sys, glob, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get("POKI_PROJ") or os.path.abspath(os.path.join(HERE, "..", "..", ".."))
U = r"C:\Program Files\Unity\Hub\Editor\6000.0.73f1\Editor\Data"
DOTNET = os.path.join(U, "NetCoreRuntime", "dotnet.exe")
CSC = os.path.join(U, "DotNetSdkRoslyn", "csc.dll")
MONO = os.path.join(U, "MonoBleedingEdge", "bin", "mono.exe")
API = os.path.join(U, "MonoBleedingEdge", "lib", "mono", "4.7.1-api")
OUT = os.path.join(HERE, "out")
sys.stdout.reconfigure(encoding="utf-8")

args = sys.argv[1:]
nhap = None
if "--nhap" in args:
    i = args.index("--nhap"); nhap = os.path.abspath(args[i + 1]); del args[i:i + 2]
A = os.path.join(PROJ, "Assets")
CORE = os.path.join(nhap, "Core") if nhap else os.path.join(A, "01 Script", "Core")
GEN = os.path.join(nhap, "Editor", "IslandGen.cs") if nhap else os.path.join(A, "01 Script", "Editor", "IslandGen.cs")
DATA = os.path.join(nhap, "02 Data") if nhap else os.path.join(A, "02 Data")


def csc(out, files, refs, target):
    rsp = out + ".rsp"
    with open(rsp, "w", encoding="utf-8") as f:
        f.write("-nologo -nostdlib -langversion:9.0 -nowarn:1701,1702,0414,0649,0169,0219 -target:%s\n-out:\"%s\"\n" % (target, out))
        for r in [os.path.join(API, x) for x in ("mscorlib.dll", "System.dll", "System.Core.dll")] + refs:
            f.write('-r:"%s"\n' % r)
        for x in files:
            f.write('"%s"\n' % x)
    p = subprocess.run([DOTNET, CSC, "@" + rsp], capture_output=True, text=True, encoding="utf-8", errors="replace")
    errs = [l for l in (p.stdout + p.stderr).splitlines() if ": error" in l]
    if errs or p.returncode:
        print("\n".join(errs[:40]) or p.stdout + p.stderr)
        sys.exit(1)


def build(tool):
    os.makedirs(OUT, exist_ok=True)
    core = os.path.join(OUT, "Core.dll")
    csc(core, sorted(glob.glob(os.path.join(CORE, "**", "*.cs"), recursive=True)), [], "library")
    exe = os.path.join(OUT, tool.lower() + ".exe")
    csc(exe, [os.path.join(HERE, tool + ".cs"), GEN], [core], "exe")
    return exe


cmd = args[0] if args else "tune"
if cmd == "tune":
    exe = build("Tune")
    lv, n = args[1], args[2] if len(args) > 2 else "150"
    zones = [args[3]] if len(args) > 3 else ["thuy", "hoa", "kim", "moc", "tho"]
    ps = [(z, subprocess.Popen([MONO, exe, os.path.join(DATA, "Json"), lv, n, z], stdout=subprocess.PIPE, cwd=OUT)) for z in zones]
    for z, p in ps:
        print(p.communicate()[0].decode("utf-8", "replace").lstrip("\ufeff"))
elif cmd == "regen":
    exe = build("Regen")
    subprocess.run([MONO, exe, os.path.join(DATA, "Json"), os.path.join(OUT, "stages.json"), args[1]], check=True, cwd=OUT)
elif cmd == "gold":
    exe = build("Gold")
    g = os.path.join(OUT, "gold")
    os.makedirs(g, exist_ok=True)
    subprocess.run([MONO, exe, DATA, g], check=True, cwd=OUT)
else:
    print(__doc__ or "xem đầu file")
