# -*- coding: utf-8 -*-
"""05 · 只读：audit_log/agent_tasks schema、ROLES、既有末条记录。"""
import os, sqlite3, io, json
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

for t in ("audit_log", "agent_tasks"):
    print(f"=== {t} schema ===")
    for r in con.execute(f"PRAGMA table_info({t})"):
        print(" ", r["cid"], r["name"], r["type"], "notnull=", r["notnull"], "pk=", r["pk"])
    print("  行数:", con.execute(f"SELECT COUNT(*) c FROM {t}").fetchone()["c"])

print("\n=== audit_log 最近 5 条 ===")
for r in con.execute("SELECT record_id, table_name, change_type, role, task, changed_at, basis FROM audit_log ORDER BY log_id DESC LIMIT 5"):
    print(dict(r))

print("\n=== agent_tasks 最近 5 条 ===")
for r in con.execute("SELECT task_id, role, title, status, result, created_at FROM agent_tasks ORDER BY rowid DESC LIMIT 5"):
    print(dict(r))

print("\n=== audit_log role 取值分布 ===")
for r in con.execute("SELECT role, COUNT(*) c FROM audit_log GROUP BY role"):
    print(dict(r))

# store.py ROLES
store = io.open(os.path.join(BASE, "lib", "store.py"), encoding="utf-8").read()
import re
m = re.search(r"ROLES\s*=\s*\{[^}]*\}", store)
print("\n=== store.py ROLES ===\n", m.group(0) if m else "未找到")
con.close()
