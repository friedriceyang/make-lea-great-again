# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
print("== approvals ==")
for r in cur.execute("SELECT * FROM approvals").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
print("\n== audit_log last 5 ==")
for r in cur.execute("SELECT * FROM audit_log ORDER BY log_id DESC LIMIT 5").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
print("\nmax task_id:", cur.execute("SELECT MAX(task_id) FROM agent_tasks").fetchone()[0])
con.close()
