import sqlite3
from pathlib import Path

zt = Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台")
db = zt / "data" / "ops.db"
con = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)
try:
    print("inquiry_total", con.execute("select count(*) from v37_inquiry").fetchone()[0])
    print("web_total", con.execute("select count(*) from v37_inquiry where inq_id like 'WEB-%'").fetchone()[0])
    print("cqit", con.execute("select inq_id,deadline,days_left,length(remark) from v37_inquiry where buyer=?", ("重庆理工大学",)).fetchall())
    print("max_order", con.execute("select max(order_date) from v37_orders").fetchone()[0])
    print("today_audit", con.execute("select role, task_id, substr(coalesce(detail,''),1,120) from audit_log where cast(created_at as text) like '2026-12-15%' order by rowid desc limit 5").fetchall())
finally:
    con.close()
