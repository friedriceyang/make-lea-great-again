# -*- coding: utf-8 -*-
import sqlite3, pathlib, datetime, json
DB = pathlib.Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db")
con = sqlite3.connect(DB.as_uri()+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
def q(sql, args=()): return [dict(r) for r in cur.execute(sql, args).fetchall()]

print("=== backend_monthly 全部 2026-11 ===")
for r in q("SELECT id,period,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt FROM backend_monthly WHERE period='2026-11' ORDER BY id"):
    print(r)

print("\n=== orders.ro 分布 ===")
for r in q("SELECT ro, COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders GROUP BY ro"):
    print(r)
print("\n=== orders 负/零金额 ===")
for r in q("SELECT COUNT(*) n, ROUND(SUM(amt),2) s FROM orders WHERE amt<0"):
    print(r)
for r in q("SELECT * FROM orders WHERE amt<0 LIMIT 20"):
    print(r)

print("\n=== v37_orders 负金额 ===")
for r in q("SELECT COUNT(*) n, ROUND(SUM(amount),2) s FROM v37_orders WHERE amount<0"):
    print(r)
print("\n=== v37_orders batch_note 含红冲/冲红 ===")
for r in q("SELECT status,batch_note,COUNT(*) n,ROUND(SUM(amount),2) amt FROM v37_orders WHERE batch_note LIKE '%红%' OR batch_note LIKE '%冲%' GROUP BY status,batch_note"):
    print(r)

print("\n=== customers note/risk_tags 含红冲 ===")
for r in q("SELECT cust_id,name,amt_wan,orders,risk_tags,note FROM customers WHERE note LIKE '%红%' OR risk_tags LIKE '%红%'"):
    print(r)

print("\n=== inquiry WEB 编号前缀 ===")
for r in q("SELECT CASE WHEN no LIKE 'WEB-%' THEN 'WEB' ELSE 'other' END k, COUNT(*) n FROM v37_inquiry GROUP BY k"):
    print(r)
print("\n=== 重点三单 ===")
for r in q("SELECT inq_id,no,name,buyer,province,deadline,days_left,src,budget,status FROM v37_inquiry WHERE inq_id IN ('I70193','I70484','I70441') OR no IN ('I70193','I70484','I70441')"):
    print(r)
print("\n=== 重庆理工 两行 ===")
for r in q("SELECT * FROM v37_inquiry WHERE no IN ('WEB-20261210-002','WEB-20261214-002') OR name LIKE '%重庆理工%'"):
    print(r)
con.close()
