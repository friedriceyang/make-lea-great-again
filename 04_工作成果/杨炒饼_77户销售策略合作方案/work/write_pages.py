# -*- coding: utf-8 -*-
"""按页序逐页写入幻灯片；任一页失败即停止，保证页序不串。"""
import subprocess, json, sys, os

PID = "U2qLse3Q5l1GqedQVpocSJYInJf"
CWD = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work"
files = sys.argv[1:]

for f in files:
    rel = f"./xml/{f}"
    p = subprocess.run(["lark-cli", "slides", "+add-slide", "--no-lint",
                        "--presentation", PID, "--slide", "@" + rel],
                       cwd=CWD, capture_output=True, text=True, encoding="utf-8")
    out = (p.stdout or "") + (p.stderr or "")
    ok = '"ok": true' in out
    sid = ""
    try:
        start = out.find("{")
        data = json.loads(out[start:])
        sid = data.get("data", {}).get("slide_id", "")
        ok = bool(data.get("ok"))
    except Exception:
        pass
    print(("OK   " if ok else "FAIL ") + f + "  " + sid)
    if not ok:
        print(out[:1200])
        sys.exit(1)
print("done", len(files))
