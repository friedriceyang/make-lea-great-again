# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); cur = con.cursor()
print("orders 总行:", cur.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
print("正向金额:", cur.execute("SELECT ROUND(SUM(amt),2) FROM orders WHERE amt>=0").fetchone()[0])
print("正向单量:", cur.execute("SELECT COUNT(*) FROM orders WHERE amt>=0").fetchone()[0])
print("红冲笔数:", cur.execute("SELECT COUNT(*) FROM orders WHERE amt<0").fetchone()[0])
print("红冲金额:", cur.execute("SELECT ROUND(SUM(amt),2) FROM orders WHERE amt<0").fetchone()[0])
print("客户数:", cur.execute("SELECT COUNT(DISTINCT cust_id) FROM orders").fetchone()[0])
con.close()
