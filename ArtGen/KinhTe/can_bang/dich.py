# Biên dịch công cụ nháp CanBang.cs với Core.dll của máy giả lập (dùng hàm csc của build.py), rồi chạy.
#   py -3 -I dich.py [tham số cho can_bang.exe ...]
import os, sys, subprocess
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
GL = os.path.normpath(os.path.join(HERE, "..", "gia_lap"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, GL)
import build
core = os.path.join(build.OUT, "Core.dll")
exe = os.path.join(OUT, "can_bang.exe")
build.csc(exe, [os.path.join(HERE, f) for f in os.listdir(HERE) if f.endswith(".cs")], [core], target="exe")
import shutil
shutil.copy2(core, os.path.join(OUT, "Core.dll"))
args = [os.path.abspath(x) if os.path.exists(x) else x for x in sys.argv[1:]]  # đường dẫn tương đối theo chỗ gọi (exe chạy trong out/)
if args:
    sys.exit(subprocess.run([build.MONO, exe] + args, cwd=OUT).returncode)
