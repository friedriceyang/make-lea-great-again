# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()

print("== 红冲负金额明细 ==")
rows = cur.execute("""SELECT order_id,cust_id,period,channel,product_l1,product_l2,amt,source,ro
 FROM orders WHERE amt<0 ORDER BY cust_id,order_id""").fetchall()
for r in rows:
    print(json.dumps(dict(r), ensure_ascii=False, default=str))

print("\n== 同号3组 ==")
for oid in ["XCZP20260518000085","XCZP20260604000525","XCZP20260609000568"]:
    print("--", oid)
    for r in cur.execute("SELECT order_id,cust_id,period,channel,product_l1,product_l2,amt FROM orders WHERE order_id=?",(oid,)).fetchall():
        print("   ", json.dumps(dict(r), ensure_ascii=False, default=str))

print("\n== 红冲7户正向/红冲汇总 ==")
for r in cur.execute("""SELECT cust_id, COUNT(*) pos_n, ROUND(SUM(CASE WHEN amt>=0 THEN amt ELSE 0 END),2) pos_amt,
 SUM(CASE WHEN amt<0 THEN 1 ELSE 0 END) neg_n, ROUND(SUM(CASE WHEN amt<0 THEN amt ELSE 0 END),2) neg_amt
 FROM orders WHERE cust_id IN (SELECT cust_id FROM orders WHERE amt<0)
 GROUP BY cust_id ORDER BY neg_amt""").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
con.close()
