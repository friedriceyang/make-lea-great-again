# -*- coding: utf-8 -*-
import sqlite3, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db"
con = sqlite3.connect("file:"+DB+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

targets = [
 "B0027-JLA001","B2130-BJA195","B2351-BJA227","B1089-JSB035","B4280-BJA628",
 "B2356-ZJL057","B2699-JSA327","B2917-LNF450","B0021-LNA001","B2048-AHC037",
]

print("v37_orders date range:", cur.execute("SELECT MIN(order_date),MAX(order_date),COUNT(*),COUNT(DISTINCT order_code) FROM v37_orders").fetchone())
print("orders date range:", cur.execute("SELECT MIN(period),MAX(period),COUNT(*) FROM orders").fetchone())

for cid in targets:
    v = cur.execute("SELECT COUNT(*) rows_n, COUNT(DISTINCT order_code) orders_n, ROUND(SUM(amount),2) amt, MIN(order_date) dmin, MAX(order_date) dmax FROM v37_orders WHERE cust_id=?", (cid,)).fetchone()
    o = cur.execute("SELECT COUNT(*) rows_n, ROUND(SUM(amt),2) amt, MIN(period) pmin, MAX(period) pmax FROM orders WHERE cust_id=?", (cid,)).fetchone()
    print("-"*70)
    print(cid, "v37:", dict(v), "| orders:", dict(o))
    # orders product_l1
    for r in cur.execute("SELECT product_l1, COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders WHERE cust_id=? GROUP BY product_l1 ORDER BY amt DESC", (cid,)):
        print("   orders.l1:", dict(r))
    # v37 channel
    for r in cur.execute("SELECT channel_cat, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE cust_id=? GROUP BY channel_cat ORDER BY amt DESC", (cid,)):
        print("   v37.channel:", dict(r))
con.close()
