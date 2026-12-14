# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()
print("== 台账 orders（业务日期/全渠道）分月 ==")
for r in c.execute("""SELECT period, COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders GROUP BY period ORDER BY period"""):
    print(f"  {r['period']}: {r['n']}笔 {r['amt']}元")
print("\n== 台账分月分渠道 ==")
for r in c.execute("""SELECT period, channel, COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders GROUP BY period, channel ORDER BY period, channel"""):
    print(f"  {r['period']} {r['channel']}: {r['n']} {r['amt']}")
con.close()
