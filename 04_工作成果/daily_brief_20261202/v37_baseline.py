# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()
print("v37_orders by period/source")
for r in c.execute("""SELECT period, source, COUNT(*) n, ROUND(SUM(amount),2) amt
                      FROM v37_orders GROUP BY period, source ORDER BY period, source"""):
    print(" ", dict(r))
print("distinct order_code count:", c.execute("SELECT COUNT(DISTINCT order_code) FROM v37_orders").fetchone()[0])
print("date min/max:", c.execute("SELECT MIN(order_date), MAX(order_date) FROM v37_orders").fetchone())
con.close()
