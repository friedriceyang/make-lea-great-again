# -*- coding: utf-8 -*-
import sqlite3, csv, json, os

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

codes = []
with open(CSV, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        codes.append(r["订单编号"])
print("CSV rows:", len(codes), "unique codes:", len(set(codes)))

# 抽查前 6 个单号在库内是否已有，看既有映射
for code in codes[:6]:
    rows = c.execute("SELECT order_code,source,cust_id,customer_name,order_date,period,amount,proj,channel_cat,sku,fetched_at FROM v37_orders WHERE order_code=?", (code,)).fetchall()
    print("\nCSV code:", code, "-> db rows:", len(rows))
    for x in rows:
        print("  ", dict(x))

# 统计库内已存在的 CSV 键命中
existing = {}
for row in c.execute("SELECT order_code,source,order_date FROM v37_orders"):
    existing[(row["source"], row["order_code"], row["order_date"])] = True

hit = 0; miss = 0
with open(CSV, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        k = (r["来源"], r["订单编号"], r["下单时间"][:10])
        if k in existing: hit += 1
        else: miss += 1
print("\n按(来源+单号+日期)命中:", hit, "未命中:", miss)

# 仅按单号命中
codeset = {x[0] for x in c.execute("SELECT order_code FROM v37_orders")}
hit2 = sum(1 for code in codes if code in codeset)
print("仅按单号命中:", hit2, "未命中:", len(codes)-hit2)

# 看一条既有 JD 行的完整字段
print("\n既有 JD 样例：")
for x in c.execute("SELECT * FROM v37_orders WHERE source='JD京东' LIMIT 3"):
    print(dict(x))

print("\n既有 JW 样例：")
for x in c.execute("SELECT * FROM v37_orders WHERE source='JW军网' LIMIT 3"):
    print(dict(x))
c.close()
