# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
c = sqlite3.connect(DB)
batch_codes = {r[0] for r in c.execute("SELECT order_code FROM v37_orders WHERE batch_note LIKE '杨帆单人补齐批次20261202%'")}
inner = c.execute("""SELECT source,order_code,order_date,COUNT(*) n FROM v37_orders
WHERE batch_note LIKE '杨帆单人补齐批次20261202%' GROUP BY source,order_code,order_date HAVING n>1""").fetchall()
print("批次内重复键:", inner)
allkeys = c.execute("SELECT source,order_code,order_date,COUNT(*) n FROM v37_orders GROUP BY 1,2,3 HAVING n>1").fetchall()
involved = [r for r in allkeys if r[1] in batch_codes]
print("批次单号卷入的(历史)重复组:", len(involved))
for r in involved: print(" ", tuple(r))
c.close()
