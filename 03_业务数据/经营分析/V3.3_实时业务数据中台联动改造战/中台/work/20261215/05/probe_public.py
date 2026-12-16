# -*- coding: utf-8 -*-
import os, json, io
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
p = os.path.join(BASE, "data", "public_bid_ledger_20261215.json")
d = json.load(io.open(p, encoding="utf-8"))
for k in ("new_verified", "window_closed_or_expired", "leads_not_counted", "dedup_issues"):
    print("=== %s ===" % k)
    for x in d.get(k, []):
        if isinstance(x, dict):
            print(" ", {kk: x.get(kk) for kk in ("key", "inq_id", "title", "buyer", "deadline", "budget", "status", "note")})
        else:
            print(" ", x)
print("\ncounts:", json.dumps(d.get("counts", {}), ensure_ascii=False))
print("generated_at:", d.get("generated_at"))
