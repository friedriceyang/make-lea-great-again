# -*- coding: utf-8 -*-
import json, collections
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
src = json.load(open(ZT + r"\work\20261215\17\g3_orders_pull_20261215_1700.json", encoding="utf-8"))
for tag, key in (("jw", "orderCode"), ("jd", "jdOrderId")):
    rows = src[tag + "_orders"]
    c = collections.Counter(r[key] for r in rows)
    dups = {k: v for k, v in c.items() if v > 1}
    print(tag, "rows", len(rows), "unique", len(c), "dups", len(dups))
    for k in dups:
        print("  ", k, [(r["price"], r.get("orderTime") or r.get("orderTimeBJT"), r.get("project")) for r in rows if r[key] == k])
print("unique total", len({r["orderCode"] for r in src["jw_orders"]}) + len({r["jdOrderId"] for r in src["jd_orders"]}))