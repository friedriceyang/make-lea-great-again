# -*- coding: utf-8 -*-
import sqlite3, io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db = os.path.join(base, "data", "ops.db")
c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
c.row_factory = sqlite3.Row

print("== v37_orders 月度分布 ==")
for r in c.execute("SELECT period, COUNT(*) cnt, ROUND(SUM(amount),2) amt, COUNT(DISTINCT cust_id) custs FROM v37_orders GROUP BY period ORDER BY period"):
    print(dict(r))

print("== v37_orders 样例 ==")
for r in c.execute("SELECT order_code,source,cust_id,customer_name,period,amount,channel_cat FROM v37_orders LIMIT 5"):
    print(dict(r))

print("== orders 月度分布 ==")
for r in c.execute("SELECT period, COUNT(*) cnt, ROUND(SUM(amt),2) amt, COUNT(DISTINCT cust_id) custs FROM orders GROUP BY period ORDER BY period"):
    print(dict(r))

print("== customers 字段样例 ==")
for r in c.execute("SELECT cust_id,name,amt_wan,orders,repurchase,main_products,risk_tags FROM customers LIMIT 5"):
    print(dict(r))
