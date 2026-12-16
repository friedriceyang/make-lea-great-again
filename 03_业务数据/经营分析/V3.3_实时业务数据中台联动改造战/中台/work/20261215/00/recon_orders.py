import json, sqlite3
from pathlib import Path

ZT = Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台")
con = sqlite3.connect((ZT / "data/ops.db").resolve().as_uri() + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
print("== v37_orders schema")
for r in con.execute("PRAGMA table_info(v37_orders)"):
    print(" ", r["cid"], r["name"], r["type"], "notnull" if r["notnull"] else "", r["dflt_value"] or "")
print("== sample 12-11 rows")
for r in con.execute("select * from v37_orders where order_date='2026-12-11' limit 3"):
    print(dict(r))
print("== counts by date")
for r in con.execute("select order_date, count(*) c, round(sum(amount),2) s from v37_orders where order_date>='2026-12-08' group by order_date order by order_date"):
    print(" ", r["order_date"], r["c"], r["s"])
print("== total", con.execute("select count(*), round(sum(amount),2), max(order_date) from v37_orders").fetchone()[:])
pull = json.load(open(ZT / "work/20261215/04/g3_orders_pull_20261215.json", encoding="utf-8"))
codes = [o["orderCode"] for o in pull["jw_orders"]] + [o["jdOrderId"] for o in pull["jd_orders"]]
q = "select order_code, order_date, amount, source from v37_orders where order_code in (%s)" % ",".join("?" * len(codes))
print("== pull codes already in db:", con.execute(q, codes).fetchall())
print("== sum pull", round(sum(float(o["price"]) for o in pull["jw_orders"]) + sum(float(o["price"]) for o in pull["jd_orders"]), 2))
print("== distinct sources", con.execute("select source, count(*) from v37_orders group by source").fetchall())
print("== distinct status", con.execute("select status, count(*) from v37_orders group by status").fetchall())
con.close()