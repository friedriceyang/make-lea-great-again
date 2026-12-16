# -*- coding: utf-8 -*-
import sqlite3, pathlib, datetime, json
DB = pathlib.Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db")
con = sqlite3.connect(DB.as_uri()+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

def q(sql, args=()):
    return [dict(r) for r in cur.execute(sql, args).fetchall()]

print("=== v37_orders status 分布 ===")
for r in q("SELECT status, status_code, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders GROUP BY status,status_code ORDER BY n DESC"):
    print(r)

print("\n=== v37_orders period 取值 ===")
for r in q("SELECT period, COUNT(*) n, ROUND(SUM(amount),2) amt, MIN(order_date) mn, MAX(order_date) mx FROM v37_orders GROUP BY period ORDER BY period"):
    print(r)

print("\n=== v37_orders source 分布 ===")
for r in q("SELECT source, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders GROUP BY source"):
    print(r)

print("\n=== v37_orders order_date 尾部 15 天 ===")
for r in q("SELECT order_date, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE order_date>='2026-11-25' GROUP BY order_date ORDER BY order_date"):
    print(r)

print("\n=== backend_monthly 最近 12 期 ===")
for r in q("SELECT * FROM backend_monthly ORDER BY period DESC, updated_at DESC LIMIT 12"):
    print(r)

print("\n=== approvals 全量 ===")
for r in q("SELECT * FROM approvals"):
    print(r)

print("\n=== v37_inquiry src 分布 ===")
for r in q("SELECT src, COUNT(*) n FROM v37_inquiry GROUP BY src"):
    print(r)
print("\n=== v37_inquiry status 分布 ===")
for r in q("SELECT status, COUNT(*) n FROM v37_inquiry GROUP BY status"):
    print(r)
con.close()
