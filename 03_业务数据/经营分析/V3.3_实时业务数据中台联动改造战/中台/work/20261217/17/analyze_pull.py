# -*- coding: utf-8 -*-
import json, sqlite3, os, decimal
D = decimal.Decimal
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
SRC = os.path.join(ZT, "work", "20261217", "17", "g3_orders_pull_20261217.json")
d = json.load(open(SRC, encoding="utf-8"))
print("pulled_at", d["pulled_at"], "range", d["range"])
print("jw rows", len(d["jw_orders"]), "jd rows", len(d["jd_orders"]))
for tag, rows, keytime in [("JW", d["jw_orders"], "orderTime"), ("JD", d["jd_orders"], "orderTimeBJT")]:
    bydate = {}
    for r in rows:
        dt = (r.get(keytime) or "")[:10]
        bydate.setdefault(dt, [0, 0.0])
        bydate[dt][0] += 1
        bydate[dt][1] += float(D(str(r.get("price") or 0)))
    print("\n", tag, "dates", min(bydate), "..", max(bydate))
    for k in sorted(bydate):
        print(" ", k, bydate[k][0], round(bydate[k][1], 2))

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
print("\nDB v37_orders count", con.execute("select count(*) from v37_orders").fetchone()[0])
print("DB max date", con.execute("select max(order_date) from v37_orders").fetchone()[0])
print("DB 2026-12", tuple(con.execute("select count(distinct order_code), round(sum(amount),2) from v37_orders where period='2026-12'").fetchone()))
print("backend_monthly", [dict(r) for r in con.execute("select id,source,order_cnt,amt,updated_at from backend_monthly where id in (9,26,27)")])
print("agent_tasks today", con.execute("select count(*) from agent_tasks where date(updated_at)='2026-12-17'").fetchone()[0])

# New codes not in DB
existing = set(r[0] for r in con.execute("select order_code from v37_orders where period='2026-12'"))
new = []
for o in d["jw_orders"]:
    if o["orderCode"] not in existing:
        new.append((o["orderTime"][:10], "JW军网", o["orderCode"], float(D(str(o["price"] or 0))), o.get("project"), o.get("sales")))
for o in d["jd_orders"]:
    if o["jdOrderId"] not in existing:
        new.append((o.get("orderTimeBJTDate") or (o.get("orderTimeBJT") or "")[:10], "JD京东", o["jdOrderId"], float(D(str(o["price"] or 0))), o.get("project"), o.get("sales")))
print("\nNEW", len(new), "sum", round(sum(x[3] for x in new), 2))
for r in sorted(new):
    print(r)
con.close()