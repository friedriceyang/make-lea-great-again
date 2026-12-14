# -*- coding: utf-8 -*-
import sqlite3, io, sys, collections, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(db); con.row_factory = sqlite3.Row
cur = con.cursor()

print("=== v37_inquiry 状态分布 ===")
for r in cur.execute("SELECT status, COUNT(*) n FROM v37_inquiry GROUP BY status"):
    print(dict(r))

print("\n=== days_left 分布 ===")
for r in cur.execute("SELECT MIN(days_left) mn, MAX(days_left) mx, AVG(days_left) av FROM v37_inquiry"):
    print(dict(r))

print("\n=== 截止日期范围 ===")
for r in cur.execute("SELECT MIN(deadline) mn, MAX(deadline) mx FROM v37_inquiry"):
    print(dict(r))

print("\n=== cat_key 分布 TOP ===")
for r in cur.execute("SELECT cat_key, COUNT(*) n FROM v37_inquiry GROUP BY cat_key ORDER BY n DESC LIMIT 15"):
    print(dict(r))

print("\n=== tenders 表现状 ===")
for r in cur.execute("SELECT tender_id,title,buyer,category_l1,deadline,verify_status FROM tenders"):
    print(dict(r))

print("\n=== customers 复购字段抽样 ===")
for r in cur.execute("SELECT name, amt_wan, orders, months, repurchase, tier, last_date FROM customers ORDER BY amt_wan DESC LIMIT 10"):
    print(dict(r))

con.close()
