# -*- coding: utf-8 -*-
import json, sqlite3, os, collections
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SRC = os.path.join(ZT, "work", "20261217", "17", "g3_orders_pull_20261217.json")
d = json.load(open(SRC, encoding="utf-8"))
jw = [o["orderCode"] for o in d["jw_orders"]]
jd = [o["jdOrderId"] for o in d["jd_orders"]]
print("JW rows", len(jw), "unique", len(set(jw)), "dups", [k for k,v in collections.Counter(jw).items() if v>1])
print("JD rows", len(jd), "unique", len(set(jd)), "dups", [k for k,v in collections.Counter(jd).items() if v>1])
print("overlap", set(jw)&set(jd))
con = sqlite3.connect(os.path.join(ZT,"data","ops.db"))
allcodes = set(r[0] for r in con.execute("select order_code from v37_orders"))
new = [c for c in jw+jd if c not in allcodes]
print("new unique vs all DB", len(new), new)
# check date distribution for all records, especially 12-16 and 12-17
for tag, rows, datekey in [("JW", d["jw_orders"], "orderTime"), ("JD", d["jd_orders"], "orderTimeBJTDate")]:
    c = collections.Counter(((r.get(datekey) or (r.get("orderTimeBJT") or ""))[:10]) for r in rows)
    print(tag, "12-16", c.get("2026-12-16"), "12-17", c.get("2026-12-17"), "total Dec", sum(c.values()))
con.close()