# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
for r in cur.execute("SELECT apr_id,obj,status,approver,period,receipt,source FROM approvals ORDER BY apr_id").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
print("\n== V2 tasks ==")
for r in cur.execute("SELECT task_id,role,title,status,result FROM agent_tasks WHERE task_id LIKE 'TASK-V2-%' ORDER BY task_id").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
con.close()
