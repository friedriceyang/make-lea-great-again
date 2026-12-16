# -*- coding: utf-8 -*-
"""02杨炒粉 只读：核查三主体是否已存在于内部台账（客户/订单/标讯）。mode=ro。"""
import sqlite3, datetime

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
uri = "file:" + DB.replace("\\", "/") + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
con.execute("PRAGMA query_only=ON")
cur = con.cursor()

pats = ["%延安医院%", "%浙大一院%", "%附属第一医院%", "%第一医院%", "%贵州省委%"]

print("=== customers 名称命中 ===")
for p in pats:
    for r in cur.execute("SELECT cust_id,name,tier,amt_wan,orders,last_date,note FROM customers WHERE name LIKE ?", (p,)):
        print(p, r)

print("\n=== v37_orders customer_name 命中 ===")
for p in pats:
    for r in cur.execute("SELECT DISTINCT customer_name, COUNT(*), ROUND(SUM(amount),2), MAX(order_date) FROM v37_orders WHERE customer_name LIKE ? GROUP BY customer_name", (p,)):
        print(p, r)

print("\n=== orders 表（按 cust_id 无法直接带名；关联 customers） ===")
for p in pats:
    for r in cur.execute("""SELECT o.cust_id, c.name, COUNT(*), ROUND(SUM(o.amt),2), MAX(o.period)
                            FROM orders o LEFT JOIN customers c ON o.cust_id=c.cust_id
                            WHERE c.name LIKE ? GROUP BY o.cust_id, c.name""", (p,)):
        print(p, r)

print("\n=== v37_inquiry buyer 命中（本轮三主体标讯留痕） ===")
for p in pats:
    for r in cur.execute("SELECT inq_id,no,name,buyer,province,city,pub,deadline,budget,src,remark FROM v37_inquiry WHERE buyer LIKE ?", (p,)):
        print(p, r)

con.close()
print("\n查询时间:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
