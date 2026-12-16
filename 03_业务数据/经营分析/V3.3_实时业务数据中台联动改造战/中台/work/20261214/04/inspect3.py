# -*- coding: utf-8 -*-
import sqlite3
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== order_date 分布(12月在途) ==")
for r in cur.execute("SELECT order_date, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' AND status='进行中' GROUP BY order_date ORDER BY order_date"):
    print(dict(r))

print("\n== order_date 早于 2026-12-01 的在途单 ==")
for r in cur.execute("SELECT order_code, source, cust_id, customer_name, order_date, amount, sku, proj, status_code, batch_note FROM v37_orders WHERE period='2026-12' AND status='进行中' AND order_date < '2026-12-01'"):
    print(dict(r))

print("\n== sku / proj 样例(在途) ==")
for r in cur.execute("SELECT DISTINCT sku, proj FROM v37_orders WHERE period='2026-12' AND status='进行中' LIMIT 30"):
    print(dict(r))

print("\n== sku 为空计数 ==")
print(cur.execute("SELECT COUNT(*) FROM v37_orders WHERE period='2026-12' AND status='进行中' AND (sku IS NULL OR sku='')").fetchone()[0])

print("\n== 金额分布分位(在途) ==")
rows=[r[0] for r in cur.execute("SELECT amount FROM v37_orders WHERE period='2026-12' AND status='进行中' ORDER BY amount")]
import statistics
print("n=",len(rows),"min=",min(rows),"median=",statistics.median(rows),"max=",max(rows))
for q in [0.5,0.75,0.9,0.95]:
    i=int(q*(len(rows)-1)); print(f"p{int(q*100)}=",round(rows[i],2))
con.close()
