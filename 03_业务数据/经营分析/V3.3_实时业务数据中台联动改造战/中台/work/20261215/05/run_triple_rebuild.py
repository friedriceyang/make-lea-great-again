# -*- coding: utf-8 -*-
"""05 · 三连重建：export_snapshot → build_nightcity → verify_nightcity，记录命令/退出码/输出/产物。"""
import datetime as dt
import json
import os
import subprocess
import sys

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
PY = r"C:\Program Files\Python312\python.exe"
WORK5 = os.path.join(BASE, "work", "20261215", "05")
STEPS = ["export_snapshot.py", "build_nightcity.py", "verify_nightcity.py"]
ARTIFACTS = [
    "data\\snapshot.json", "data\\data.js",
    "nightcity\\dist\\index.html", "nightcity\\data\\snapshot.json", "nightcity\\data\\fy.json",
]

env = dict(os.environ)
env["MLGA_ROOT"] = BASE

def art_snapshot():
    out = {}
    for rel in ARTIFACTS:
        p = os.path.join(BASE, rel)
        if os.path.isfile(p):
            st = os.stat(p)
            out[rel] = {"size": st.st_size,
                        "mtime": dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")}
        else:
            out[rel] = None
    return out

evidence = {"started_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "steps": []}
pre_art = art_snapshot()

for s in STEPS:
    p = os.path.join(BASE, "scripts", s)
    cmd = [PY, p]
    t0 = dt.datetime.now()
    r = subprocess.run(cmd, cwd=BASE, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="ignore", timeout=300)
    rec = {
        "step": s,
        "command": '"%s" "%s"' % (PY, p),
        "cwd": BASE,
        "returncode": r.returncode,
        "started_at": t0.strftime("%Y-%m-%d %H:%M:%S"),
        "ended_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stdout_tail": (r.stdout or "").strip().splitlines()[-15:],
        "stderr_tail": (r.stderr or "").strip().splitlines()[-10:],
    }
    evidence["steps"].append(rec)
    print("=== %s rc=%d ===" % (s, r.returncode))
    print((r.stdout or "").strip()[-2000:])
    if r.stderr:
        print("[stderr]", (r.stderr or "")[-800:])
    if r.returncode != 0:
        print("!! 重建失败于 %s，停止后续步骤记录" % s)
        break

evidence["ended_at"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
evidence["artifacts_before"] = pre_art
evidence["artifacts_after"] = art_snapshot()

with open(os.path.join(WORK5, "triple_rebuild_evidence.json"), "w", encoding="utf-8") as f:
    json.dump(evidence, f, ensure_ascii=False, indent=2)
print("\n[产物] ", json.dumps(evidence["artifacts_after"], ensure_ascii=False, indent=2))
sys.exit(0 if all(x["returncode"] == 0 for x in evidence["steps"]) else 2)
