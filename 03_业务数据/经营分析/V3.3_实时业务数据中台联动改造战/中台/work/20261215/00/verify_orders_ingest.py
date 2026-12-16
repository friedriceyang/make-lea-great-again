import sqlite3
from pathlib import Path

ZT = Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台")
con = sqlite3.connect((ZT / "data/ops.db").resolve().as_uri() + "?mode=ro", uri=True)
print("rows", con.execute("select count(*) from v37_orders").fetchone()[0])
print("max_date", con.execute("select max(order_date) from v37_orders").fetchone()[0])
print("sum", round(con.execute("select sum(amount) from v37_orders").fetchone()[0], 2))
print("by_date", con.execute("select order_date,count(*),round(sum(amount),2) from v37_orders where order_date>='2026-12-11' group by order_date order by order_date").fetchall())
print("new_batch", con.execute("select count(*),round(sum(amount),2) from v37_orders where batch_note like '%20261215%'").fetchone())
print("audit", con.execute("select record_id,role,change_type,changed_at from audit_log where record_id='BF-04-20261215-01'").fetchall())
print("status_new", con.execute("select status,count(*) from v37_orders where batch_note like '%20261215%' group by status").fetchall())
print("tasks04", con.execute("select task_id,role,status,title from agent_tasks where role like '04%' and substr(coalesce(created_at,updated_at,''),1,10)='2026-12-15' order by task_id").fetchall())
con.close()