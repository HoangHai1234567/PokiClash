# Chạy test EditMode chọn lọc trong Unity qua mcp-for-unity, in các ca hỏng (dòng có chữ liên quan Đấu trường in đủ).
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tool"))
import unity

sys.stdout.reconfigure(encoding="utf-8")
GROUPS = sys.argv[1:] or ["PokiClash.Tests.ArenaTests", "PokiClash.Tests.LocTests", "PokiClash.Tests.PrefabOnlyTests",
                          "PokiClash.Tests.SaveTests", "PokiClash.Tests.TutorialTests"]
sid = unity.session()
unity.call(sid, "manage_tools", {"action": "activate", "group": "testing"})
r = unity.call(sid, "run_tests", {"mode": "EditMode", "group_names": GROUPS, "include_failed_tests": True})
job = json.loads(r["result"]["content"][0]["text"]).get("data", {}).get("job_id")
for i in range(14):
    g = unity.call(sid, "get_test_job", {"job_id": job, "include_failed_tests": True, "wait_timeout": 50})
    d = json.loads(g["result"]["content"][0]["text"]).get("data", {})
    if d.get("status") in ("succeeded", "failed", "completed", "error"):
        fails = (d.get("progress") or {}).get("failures_so_far") or []
        print("xong:", d.get("status"), d.get("progress", {}).get("completed"), "ca,", len(fails), "hỏng")
        for f in fails:
            lines = f.get("message", "").splitlines()
            mine = [l for l in lines if "Arena" in l or "arena" in l or "Đấu" in l]
            print("-", f["full_name"], "|", lines[0].strip()[:120] if lines else "")
            for l in lines[:14]:
                print("    *", l.strip()[:200])
        break
    print("...", d.get("status"))
