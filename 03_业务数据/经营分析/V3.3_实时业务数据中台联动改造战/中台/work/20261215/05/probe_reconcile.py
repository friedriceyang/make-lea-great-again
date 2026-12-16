# -*- coding: utf-8 -*-
import os, sys, json, sqlite3
sys.path.insert(0, r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\scripts")
import reconcile_tasks as RT

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")

items = RT.reconcile("20261215")
for i in items:
    print("="*100)
    print(i["task_id"], i["role"], "|", i["title"])
    print("  declared:", i["declared"], i["unit"])
    print("  artifacts:", i["artifacts"])
    print("  verdict:", i["verdict"], "|", i["detail"])

con = sqlite3.connect(DB)
cur = con.cursor()
print("\n=== 今日 agent_tasks（role, title, status, task_id） ===")
for r in cur.execute("SELECT task_id,role,title,status,updated_at FROM agent_tasks WHERE date(updated_at)='2026-12-15' ORDER BY role,updated_at"):
    print(r)
con.close()
