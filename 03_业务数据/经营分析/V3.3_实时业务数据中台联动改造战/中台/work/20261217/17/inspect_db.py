# -*- coding: utf-8 -*-
import sqlite3, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect(os.path.join(ZT, "data", "ops.db"))
con.row_factory = sqlite3.Row
print("v37_orders cols", [r[1] for r in con.execute("pragma table_info(v37_orders)")])
print("backend_monthly cols", [r[1] for r in con.execute("pragma table_info(backend_monthly)")])
print("backend_monthly rows", [dict(r) for r in con.execute("select * from backend_monthly where id in (9,26,27)")])
print("audit today", [dict(r) for r in con.execute("select record_id,role,task,changed_at from audit_log where date(changed_at)='2026-12-17' order by changed_at")])
print("tasks today", [dict(r) for r in con.execute("select task_id,role,title,status,updated_at from agent_tasks where date(updated_at)='2026-12-17' order by updated_at")])
print("sample order", dict(con.execute("select * from v37_orders where period='2026-12' order by order_date desc limit 1").fetchone()))
con.close()