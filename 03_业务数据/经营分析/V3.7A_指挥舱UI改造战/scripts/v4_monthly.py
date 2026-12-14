# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()

print("== orders 月度聚合 ==")
for r in cur.execute("""SELECT period, COUNT(*) n, ROUND(SUM(amt),2) amt,
  SUM(CASE WHEN amt<0 THEN 1 ELSE 0 END) neg
  FROM orders GROUP BY period ORDER BY period""").fetchall():
    print(dict(r))

print("\n== v37 客户月度抽样（有月度json的） ==")
rows = cur.execute("SELECT cust_id,name,fy_order_cnt,fy_order_amt,jd_cnt,jd_amt,paper_rows,copy_rows,monthly_json,region,strategy_tag FROM v37_cust_profile ORDER BY fy_order_amt DESC LIMIT 12").fetchall()
for r in rows:
    d = dict(r)
    mj = json.loads(d.pop("monthly_json") or "{}")
    print(json.dumps(d, ensure_ascii=False), "monthly=", mj)

print("\n== 客户最近成交分布（customers.last_date） ==")
for r in cur.execute("SELECT substr(last_date,1,7) m, COUNT(*) n FROM customers GROUP BY m ORDER BY m").fetchall():
    print(dict(r))
con.close()
