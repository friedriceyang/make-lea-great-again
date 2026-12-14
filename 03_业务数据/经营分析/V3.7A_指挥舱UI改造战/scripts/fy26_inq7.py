# -*- coding: utf-8 -*-
import sqlite3, io, sys, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(db); con.row_factory = sqlite3.Row
cur = con.cursor()

print("=== days_left>7 标讯统计 ===")
r=cur.execute("SELECT COUNT(*) n FROM v37_inquiry WHERE days_left>7").fetchone()
print("条数:", r["n"])
print("\n=== 地区分布 TOP15 ===")
for r in cur.execute("SELECT city, COUNT(*) n FROM v37_inquiry WHERE days_left>7 GROUP BY city ORDER BY n DESC LIMIT 15"):
    print(dict(r))
print("\n=== cat_key 分布 ===")
for r in cur.execute("SELECT cat_key, COUNT(*) n FROM v37_inquiry WHERE days_left>7 GROUP BY cat_key ORDER BY n DESC"):
    print(dict(r))
print("\n=== 预算样例(非空) ===")
for r in cur.execute("SELECT no,name,buyer,city,deadline,days_left,budget,cat_key FROM v37_inquiry WHERE days_left>7 AND budget IS NOT NULL AND budget<>'' LIMIT 10"):
    print(dict(r))
print("\n=== 标题样例 20 条 ===")
for r in cur.execute("SELECT no,name,buyer,city,deadline,days_left FROM v37_inquiry WHERE days_left>7 LIMIT 20"):
    print(dict(r))
con.close()
