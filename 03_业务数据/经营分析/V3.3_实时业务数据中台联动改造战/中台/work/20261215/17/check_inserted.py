# -*- coding: utf-8 -*-
import json
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
d = json.load(open(ZT + r"\work\20261215\17\backfill_diff_20261215_1702.json", encoding="utf-8"))
ins = d["inserted"]
print("inserted", len(ins), "sum", round(sum(x[3] for x in ins), 2))
for x in ins:
    print(x)
src = json.load(open(ZT + r"\work\20261215\17\g3_orders_pull_20261215_1700.json", encoding="utf-8"))
codes = [x[0] for x in ins]
dup = [c for c in set(codes) if codes.count(c) > 1]
print("dup", dup)
jw = {o["orderCode"]: o["price"] for o in src["jw_orders"]}
jd = {o["jdOrderId"]: o["price"] for o in src["jd_orders"]}
for c in codes:
    print(c, "jw", jw.get(c), "jd", jd.get(c))