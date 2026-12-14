# -*- coding: utf-8 -*-
import sqlite3, os
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
print("db mtime:", os.path.getmtime(DB))
con = sqlite3.connect(DB); cur = con.cursor()
# 指纹
o = cur.execute("SELECT COUNT(*), COALESCE(SUM(CASE WHEN amt>=0 THEN amt END),0), SUM(CASE WHEN amt<0 THEN 1 ELSE 0 END), COALESCE(SUM(CASE WHEN amt<0 THEN amt END),0), COUNT(DISTINCT cust_id) FROM orders").fetchone()
print("orders rows/正向金额/红冲笔/红冲金额/客户:", o)
# 各台账
for t in ["action_pool","approvals","agent_tasks","audit_log"]:
    print(t, cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
print("\n-- approvals --")
for r in cur.execute("SELECT apr_id,obj,status,approver,period FROM approvals ORDER BY apr_id").fetchall():
    print(r)
print("\n-- action_pool 状态分布 --")
for r in cur.execute("SELECT status,priority,COUNT(*) FROM action_pool GROUP BY status,priority").fetchall():
    print(r)
print("\n-- agent_tasks 未完成 --")
for r in cur.execute("SELECT task_id,role,title,status,related_cust FROM agent_tasks WHERE status NOT IN ('已完成','已关闭','已取消') ORDER BY task_id").fetchall():
    print(r)
con.close()
