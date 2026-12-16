# -*- coding: utf-8 -*-
import os, sqlite3, subprocess
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
c = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
rows = c.execute("select task_id,role,title,created_at from agent_tasks where task_id like 'TASK-%-20261215-%' order by task_id").fetchall()
print("今日(20261215)任务卡：", len(rows))
for r in rows:
    print(" ", r)
c.close()

# 8899 端口
try:
    out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, timeout=15).stdout
    hits = [l for l in out.splitlines() if ":8899" in l]
    print("8899 监听：", hits if hits else "无")
except Exception as e:
    print("netstat 失败:", e)
