# -*- coding: utf-8 -*-
import sqlite3, json, sys, io, statistics
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db"
con = sqlite3.connect("file:"+DB+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

# check amount constancy per order_code in v37
bad = cur.execute("""SELECT order_code, COUNT(DISTINCT ROUND(amount,2)) k FROM v37_orders
  WHERE order_code IS NOT NULL GROUP BY order_code HAVING k>1 LIMIT 10""").fetchall()
print("orders with varying amount:", [dict(r) for r in bad])

targets = ["B0027-JLA001","B2130-BJA195","B2351-BJA227","B1089-JSB035","B4280-BJA628",
 "B2356-ZJL057","B2699-JSA327","B2917-LNF450","B0021-LNA001","B2048-AHC037"]

for cid in targets:
    print("="*72)
    print(cid)
    print(" -- orders.channel / l2 --")
    for r in cur.execute("SELECT channel, product_l1, product_l2, COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders WHERE cust_id=? GROUP BY channel,product_l1,product_l2 ORDER BY amt DESC", (cid,)):
        print("   ", dict(r))
    # v37 dedup order amount
    d = cur.execute("""SELECT COUNT(DISTINCT order_code) o_n, ROUND(SUM(a),2) o_amt,
        MIN(dmin) dmin, MAX(dmax) dmax FROM (SELECT order_code, MAX(amount) a, MIN(order_date) dmin, MAX(order_date) dmax
        FROM v37_orders WHERE cust_id=? GROUP BY order_code)""", (cid,)).fetchone()
    print(" -- v37 dedup --", dict(d))
con.close()
