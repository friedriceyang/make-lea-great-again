# -*- coding: utf-8 -*-
import json, sqlite3, decimal, os
D = decimal.Decimal
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
d = json.load(open(os.path.join(ZT, "work", "20261218", "17", "g3_orders_pull_20261218.json"), encoding="utf-8"))
con = sqlite3.connect("file:" + os.path.join(ZT, "data", "ops.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
db = {r["order_code"]: dict(r) for r in con.execute("select order_code,source,order_date,amount from v37_orders where period='2026-12'")}
# map pull rows per code (don't collapse yet)
pull = {}
for o in d["jw_orders"]:
    pull.setdefault(o["orderCode"], []).append(("JW", o["orderTime"][:10], float(D(str(o["price"] or 0))), o.get("project")))
for o in d["jd_orders"]:
    pull.setdefault(o["jdOrderId"], []).append(("JD", (o.get("orderTimeBJTDate") or "")[:10], float(D(str(o["price"] or 0))), o.get("project")))
print("DIFF existing code vs pull:")
for code, rows in sorted(pull.items()):
    if code in db:
        amounts = sorted(set(round(x[2], 2) for x in rows))
        if len(amounts) > 1 or abs(amounts[0] - round(db[code]["amount"], 2)) > 0.005:
            print(code, "DB", db[code]["source"], db[code]["order_date"], db[code]["amount"], "PULL", rows)
print("\nDUPLICATE PULL rows:")
for code, rows in sorted(pull.items()):
    if len(rows) > 1:
        print(code, "DB", db.get(code, {}).get("amount"), "PULL", rows)
print("\nDB only:")
for code in sorted(set(db) - set(pull)):
    print(code, db[code])
print("\nNEW:")
for code in sorted(set(pull) - set(db)):
    print(code, pull[code])
# sums
pull_unique_last = sum(rows[-1][2] for rows in pull.values())
pull_unique_first = sum(rows[0][2] for rows in pull.values())
pull_unique_min = sum(min(x[2] for x in rows) for rows in pull.values())
pull_unique_max = sum(max(x[2] for x in rows) for rows in pull.values())
print("\nPULL unique last", round(pull_unique_last,2), "first", round(pull_unique_first,2), "min", round(pull_unique_min,2), "max", round(pull_unique_max,2))
print("DB", round(sum(v['amount'] for v in db.values()),2))
new_sum = sum(rows[0][2] for code, rows in pull.items() if code not in db)
print("NEW sum", round(new_sum,2), "DB+NEW", round(sum(v['amount'] for v in db.values())+new_sum,2))
con.close()