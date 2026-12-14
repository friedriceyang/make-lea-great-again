# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()
cols = [r[1] for r in c.execute("PRAGMA table_info(v37_orders)")]
print("列:", cols)
for r in c.execute("SELECT * FROM v37_orders WHERE period='2026-11' ORDER BY order_date DESC LIMIT 4"):
    d = dict(r)
    print({k: d[k] for k in cols if d[k] not in (None, "", 0)})
# 现有 11 月订单号是否与 raw tail 重叠（防重复）
con.close()
