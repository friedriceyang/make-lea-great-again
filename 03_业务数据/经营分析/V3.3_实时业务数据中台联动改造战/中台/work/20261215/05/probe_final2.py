# -*- coding: utf-8 -*-
import json, os, sqlite3, urllib.request

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")
SNAP = os.path.join(ROOT, "nightcity", "data", "snapshot.json")

con = sqlite3.connect(DB)
cur = con.cursor()
print("=== 今日 05 任务卡 ===")
for r in cur.execute("SELECT task_id,role,title,status,result,updated_at FROM agent_tasks WHERE role='05杨炒锅' AND date(updated_at)='2026-12-15' ORDER BY updated_at"):
    print(r)

print("\n=== 05 审计最新行 ===")
for r in cur.execute("SELECT record_id,change_type,role,task,after_summary FROM audit_log WHERE role='05杨炒锅' ORDER BY rowid DESC LIMIT 3"):
    print(r)

cur.execute("SELECT count(*), max(pub) FROM v37_inquiry")
print("\nDB count,max(pub):", cur.fetchone())
con.close()

snap = json.load(open(SNAP, encoding="utf-8"))
print("\n=== snapshot freshness ===")
for m in snap["freshness"]["modules"]:
    print(m)
print("stale_count:", snap["freshness"]["stale_count"])

# card in snapshot tasks?
tasks = snap.get("tasks", [])
hit = [t for t in tasks if t.get("role") == "05杨炒锅"]
print("\n05 in snapshot.tasks:", len(hit))
for t in hit:
    print(" ", t.get("task_id"), t.get("title"), t.get("status"))

for url in ("http://127.0.0.1:8899/", "http://127.0.0.1:8899/nightcity/data/snapshot.json"):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            print("GET", url, "->", r.status, "bytes", len(r.read()))
    except Exception as e:
        print("GET", url, "-> ERROR", repr(e))
