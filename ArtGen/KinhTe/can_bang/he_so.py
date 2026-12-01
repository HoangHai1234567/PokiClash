# Dựng bản lõi nháp với hệ số khắc hệ khác (Strong / Weak) rồi chạy đường cong. Không đụng Assets: chép Core của máy giả lập (stage/) ra nháp.
#   py -3 -I he_so.py <strong> <weak> [n]
import os, sys, shutil, subprocess, re
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GL = os.path.normpath(os.path.join(HERE, "..", "gia_lap"))
JSON = os.path.normpath(os.path.join(HERE, "..", "..", "..", "Assets", "02 Data", "Json"))
sys.path.insert(0, GL)
import build
st, wk = sys.argv[1], sys.argv[2]
n = sys.argv[3] if len(sys.argv) > 3 else "60"
tag = f"he_{st}_{wk}".replace(".", "")
dst = os.path.join(HERE, "out", tag)
if not os.path.isdir(os.path.join(dst, "Core")):
    shutil.copytree(os.path.join(GL, "stage", "Core"), os.path.join(dst, "Core"))
f = os.path.join(dst, "Core", "Elements.cs")
t = open(f, encoding="utf-8").read()
t = re.sub(r"public const double Strong = [\d.]+;", f"public const double Strong = {st};", t)
t = re.sub(r"public const double Weak = [\d.]+;", f"public const double Weak = {wk};", t)
open(f, "w", encoding="utf-8").write(t)
core = os.path.join(dst, "Core.dll")
build.csc(core, build.cs_files(os.path.join(dst, "Core")), [])
exe = os.path.join(dst, "can_bang.exe")
build.csc(exe, [os.path.join(HERE, x) for x in ("CanBang.cs", "Synth.cs")], [core], target="exe")
sys.exit(subprocess.run([build.MONO, exe, JSON, "synth", "curve", n], cwd=dst).returncode)
