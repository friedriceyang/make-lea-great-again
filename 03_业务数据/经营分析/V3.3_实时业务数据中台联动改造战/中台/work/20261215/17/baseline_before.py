# -*- coding: utf-8 -*-
"""回填前基线：v37_orders 12月现状 vs 本次取数，算出增量。"""
import json, os, sqlite3, decimal

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
SRC = os.path.join(ZT, "work", "20261215", "17", "g3_orders_pull_20261215_1700.json")
D = decimal.Decimal

src = json.load(open(SRC, encoding="utf-8"))
want = {}
for o in src["jw_orders"]:
    want[o["orderCode"]] = ("JW军网", (o["orderTime"] or "")[:10], D(str(o["price"] or 0)))
for o in src["jd_orders"]:
    want[o["jdOrderId"]] = ("JD京东", o["orderTimeBJTDate"], D(str(o["price"] or 0)))

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()
print("v37_orders 总行", cur.execute("select count(*) from v37_orders").fetchone()[0])
print("12月现状", tuple(cur.execute(
    "select count(distinct order_code), round(sum(amount),2), max(order_date) from v37_orders where period='2026-12'").fetchone()))
print("12月分源", [tuple(x) for x in cur.execute(
    "select source,count(*),round(sum(amount),2) from v37_orders where period='2026-12' group by source")])
print("12月分日(>=12-12)", [tuple(x) for x in cur.execute(
    "select order_date,count(*),round(sum(amount),2) from v37_orders where period='2026-12' and order_date>='2026-12-12' group by order_date order by order_date")])

db12 = {r["order_code"]: (r["source"], r["order_date"], D(str(r["amount"]))) for r in
        cur.execute("select order_code,source,order_date,amount from v37_orders where period='2026-12'")}

new_codes = [c for c in want if c not in db12]
print("\n取数 %d 单；库内已有 %d；新增 %d" % (len(want), len([c for c in want if c in db12]), len(new_codes)))
new_sum = sum(want[c][2] for c in new_codes)
print("新增金额合计 %.2f" % new_sum)
print("新增分日:", sorted([(want[c][1], c) for c in new_codes]))

# 库里有但取数没有的（口径差异/陈旧）
missing = [c for c in db12 if c not in want]
print("\n库内有但本次取数未覆盖 %d 单: %s" % (len(missing), missing[:10]))
if missing:
    print("金额", round(sum(db12[c][2] for c in missing), 2), "日期", sorted(set(db12[c][1] for c in missing)))

# 金额不一致的
diff = [(c, db12[c][2], want[c][2]) for c in want if c in db12 and db12[c][2] != want[c][2]]
print("\n金额差异 %d 单: %s" % (len(diff), diff[:5]))
print("\nbackend_monthly 12月", [tuple(x) for x in cur.execute(
    "select id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,updated_at from backend_monthly where period='2026-12' order by id")])
con.close()