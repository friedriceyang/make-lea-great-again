# -*- coding: utf-8 -*-
import json
import sqlite3

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
print("counts:", [dict(r) for r in con.execute(
    "SELECT role, COUNT(*) n FROM agent_tasks WHERE created_at LIKE '2026-12-17%' GROUP BY role ORDER BY role")])
for r in con.execute("SELECT * FROM agent_tasks WHERE created_at LIKE '2026-12-17%' ORDER BY role, rowid"):
    d = dict(r)
    print(d.get("role"), "|", d.get("task_id"), "|", d.get("title"), "|", d.get("created_at"), "|",
          str(d.get("result"))[:220].replace("\n", " "))
print("\naudit today:")
for r in con.execute("SELECT * FROM audit_log WHERE changed_at LIKE '2026-12-17%' ORDER BY rowid DESC LIMIT 8"):
    d = dict(r)
    print(d.get("changed_at"), "|", d.get("record_id"), "|", d.get("role"), "|", str(d.get("task"))[:80])