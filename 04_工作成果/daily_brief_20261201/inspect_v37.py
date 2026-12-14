# -*- coding: utf-8 -*-
import sqlite3, json, io, sys, os, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()
print("v37_orders 行数:", c.execute("SELECT COUNT(*) FROM v37_orders").fetchone()[0])
print("source 取值:", [tuple(r) for r in c.execute("SELECT source,COUNT(*) FROM v37_orders GROUP BY source")])
print("period 分布:", [tuple(r) for r in c.execute("SELECT period,COUNT(*),ROUND(SUM(amount),2) FROM v37_orders GROUP BY period ORDER BY period")])
print("max order_date:", c.execute("SELECT MAX(order_date) FROM v37_orders").fetchone()[0])
print("11月按日(27/28/29/30):")
for r in c.execute("SELECT substr(order_date,1,10) d,COUNT(*),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-11' AND substr(order_date,1,10)>='2026-11-27' GROUP BY d ORDER BY d"):
    print("  ", tuple(r))
# 现有订单号集合
db_codes = {r[0] for r in c.execute("SELECT order_code FROM v37_orders WHERE order_code IS NOT NULL AND order_code<>''")}
print("v37 去重订单号:", len(db_codes))

d = r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数"
jw = json.load(open(os.path.join(d, "jw_nov_raw.json"), encoding="utf-8"))
jd = json.load(open(os.path.join(d, "jd_nov_raw.json"), encoding="utf-8"))
print("\nraw JW:", len(jw), "JD:", len(jd))
print("JW 首条:", jw[0])
print("JD 首条:", jd[0])
def codes(rows, k):
    return [r.get(k) for r in rows if r.get(k)]
jw_codes = set(codes(jw, "code")); jd_codes = set(codes(jd, "code"))
print("raw 全量订单号:", len(jw_codes | jd_codes), "JW", len(jw_codes), "JD", len(jd_codes))
print("raw 与 v37 已有重叠:", len((jw_codes | jd_codes) & db_codes))
# raw 日期分布 tail
for rows, tag in [(jw, "JW"), (jd, "JD")]:
    dc = collections.Counter(str(r.get("time", ""))[:10] for r in rows)
    tail = {k: v for k, v in dc.items() if k >= "2026-11-29"}
    print(tag, "29/30:", dict(tail))
con.close()
