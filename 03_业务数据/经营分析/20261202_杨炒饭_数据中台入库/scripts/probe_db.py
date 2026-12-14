# -*- coding: utf-8 -*-
"""只读探测：查看 ops.db 关键表结构、行数、期间分布、现有 11/12 月口径。不写库。"""
import sqlite3, os, sys

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

print("=== 全部表与行数 ===")
for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    t = r[0]
    try:
        n = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"{t:30s} {n}")
    except Exception as e:
        print(t, "ERR", e)

for t in ["v37_orders", "orders", "backend_monthly"]:
    print(f"\n=== schema {t} ===")
    for col in c.execute(f"PRAGMA table_info({t})"):
        print(" ", col["cid"], col["name"], col["type"])

print("\n=== v37_orders 期间分布 ===")
for r in c.execute("SELECT period, source, COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders GROUP BY period, source ORDER BY period, source"):
    print(dict(r))

print("\n=== v37_orders 日期区间 / 样例 ===")
print(c.execute("SELECT MIN(order_date), MAX(order_date) FROM v37_orders").fetchone())
for r in c.execute("SELECT order_code,source,customer_name,order_date,period,amount,proj,channel_cat,fetched_at FROM v37_orders ORDER BY order_date DESC LIMIT 5"):
    print(dict(r))

print("\n=== orders 期间/来源分布 ===")
for r in c.execute("SELECT period, source, channel, COUNT(*) cnt, ROUND(SUM(amt),2) amt FROM orders GROUP BY period, source, channel ORDER BY period"):
    print(dict(r))

print("\n=== backend_monthly 全量 ===")
for r in c.execute("SELECT * FROM backend_monthly ORDER BY period, source"):
    print(dict(r))

print("\n=== backend_monthly 建表 DDL ===")
for r in c.execute("SELECT sql FROM sqlite_master WHERE name='backend_monthly'"):
    print(r[0])

c.close()
