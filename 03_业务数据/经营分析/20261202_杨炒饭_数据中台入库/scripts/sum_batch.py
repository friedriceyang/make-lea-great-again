# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
c = sqlite3.connect(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db")
print(c.execute("SELECT COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE batch_note LIKE '杨帆单人补齐批次20261202%'").fetchone())
for r in c.execute("SELECT period,source,COUNT(*),ROUND(SUM(amount),2) FROM v37_orders WHERE batch_note LIKE '杨帆单人补齐批次20261202%' GROUP BY period,source ORDER BY period,source"):
    print(tuple(r))
c.close()
