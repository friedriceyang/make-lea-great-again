# -*- coding: utf-8 -*-
import sqlite3, json, os

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== audit_log columns ==")
cols = [c[1] for c in cur.execute("PRAGMA table_info(audit_log)")]
print(cols)

print("\n== last 25 audit_log ==")
rows = cur.execute("SELECT * FROM audit_log ORDER BY log_id DESC LIMIT 25").fetchall()
for r in rows:
    d = dict(r)
    print(json.dumps(d, ensure_ascii=False, default=str)[:260])

print("\n== backend_monthly all (period/source/cnt/amt) ==")
for r in cur.execute("SELECT id,period,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt FROM backend_monthly ORDER BY period,source"):
    print(dict(r))

print("\n== v37_orders date range & status ==")
try:
    print("min/max order date:", cur.execute("SELECT MIN(order_date), MAX(order_date) FROM v37_orders").fetchone())
    for r in cur.execute("SELECT state, COUNT(*) c, ROUND(SUM(amt),2) a FROM v37_orders GROUP BY state ORDER BY c DESC"):
        print(dict(r))
except Exception as e:
    print("v37 err", e)

print("\n== orders date range & status ==")
try:
    print("min/max:", cur.execute("SELECT MIN(order_date), MAX(order_date) FROM orders").fetchone())
    for r in cur.execute("SELECT state, COUNT(*) c, ROUND(SUM(amt),2) a FROM orders GROUP BY state ORDER BY c DESC"):
        print(dict(r))
except Exception as e:
    print("orders err", e)

con.close()
