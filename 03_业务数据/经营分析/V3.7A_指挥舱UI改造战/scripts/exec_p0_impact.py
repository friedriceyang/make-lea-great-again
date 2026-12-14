# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

print("=== 各红冲客户：正向金额 vs 红冲金额 vs 净额 ===")
rows = c.execute("""
SELECT cust_id,
  ROUND(SUM(CASE WHEN amt>=0 THEN amt ELSE 0 END),2) pos,
  ROUND(SUM(CASE WHEN amt<0 THEN amt ELSE 0 END),2) neg,
  COUNT(CASE WHEN amt>=0 THEN 1 END) pos_n,
  COUNT(CASE WHEN amt<0 THEN 1 END) neg_n
FROM orders GROUP BY cust_id
HAVING neg<0 ORDER BY neg
""").fetchall()
for r in rows:
    net = round(r["pos"]+r["neg"],2)
    ratio = round(-r["neg"]/r["pos"]*100,1) if r["pos"] else None
    print(f'{r["cust_id"]} | 正向 {r["pos"]} ({r["pos_n"]}单) | 红冲 {r["neg"]} ({r["neg_n"]}笔) | 净额 {net} | 红冲占正向 {ratio}%')

print("\n=== 同号 3 组：合计金额与占比 ===")
oids = ["XCZP20260518000085","XCZP20260604000525","XCZP20260609000568"]
for o in oids:
    r = c.execute("SELECT COUNT(*) n, ROUND(SUM(amt),2) s, GROUP_CONCAT(cust_id) cs FROM orders WHERE order_id=?", (o,)).fetchone()
    print(f'{o} | {r["n"]}行 | 合计 {r["s"]} | {r["cs"]}')

print("\n=== 红冲订单品类分布 ===")
for r in c.execute("SELECT product_l1,product_l2,COUNT(*) n,ROUND(SUM(amt),2) a FROM orders WHERE amt<0 GROUP BY product_l1,product_l2 ORDER BY a"):
    print(dict(r))
c.close()
