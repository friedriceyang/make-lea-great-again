# -*- coding: utf-8 -*-
import sqlite3, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

# 指纹
tot = c.execute("SELECT COUNT(*) n, SUM(CASE WHEN amt>=0 THEN 1 ELSE 0 END) pos, SUM(CASE WHEN amt>=0 THEN amt ELSE 0 END) pos_amt, SUM(CASE WHEN amt<0 THEN 1 ELSE 0 END) neg, SUM(CASE WHEN amt<0 THEN amt ELSE 0 END) neg_amt FROM orders").fetchone()
print(f"总 {tot['n']} 正向 {tot['pos']} {round(tot['pos_amt'],2)} 红冲 {tot['neg']} {round(tot['neg_amt'],2)}")

print("\n=== 月度（amt>=0）===")
for r in c.execute("SELECT period m, COUNT(*) n, ROUND(SUM(amt),2) a FROM orders WHERE amt>=0 GROUP BY period ORDER BY period"):
    print(r["m"], r["n"], r["a"])

print("\n=== TOP5 客户 ===")
for r in c.execute("SELECT cust_id, COUNT(*) n, ROUND(SUM(amt),2) a FROM orders WHERE amt>=0 GROUP BY cust_id ORDER BY a DESC LIMIT 5"):
    print(r["cust_id"], r["n"], r["a"])

print("\n=== 品类金额 ===")
for r in c.execute("SELECT product_l1 l1, product_l2 l2, COUNT(*) n, ROUND(SUM(amt),2) a, COUNT(DISTINCT cust_id) cu FROM orders WHERE amt>=0 GROUP BY product_l1,product_l2 ORDER BY a DESC"):
    print(f'{r["l1_cat"]}/{r["l2_cat"]}', r["n"], r["a"], r["cu"])
c.close()
