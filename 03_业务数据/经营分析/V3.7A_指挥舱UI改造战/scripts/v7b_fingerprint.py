# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
con = sqlite3.connect('file:'+DB+'?mode=ro', uri=True)
cur = con.cursor()
print('总条数', cur.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
print('正向笔数/金额', cur.execute("SELECT COUNT(*),ROUND(SUM(amt),2) FROM orders WHERE amt>=0").fetchone())
print('红冲行数/金额', cur.execute("SELECT COUNT(*),ROUND(SUM(amt),2) FROM orders WHERE amt<0").fetchone())
print('客户数', cur.execute("SELECT COUNT(DISTINCT cust_id) FROM orders").fetchone()[0])
print('source 取值', cur.execute("SELECT source,COUNT(*) FROM orders GROUP BY source").fetchall())
print('ro 取值', cur.execute("SELECT ro,COUNT(*) FROM orders GROUP BY ro").fetchall())
con.close()
