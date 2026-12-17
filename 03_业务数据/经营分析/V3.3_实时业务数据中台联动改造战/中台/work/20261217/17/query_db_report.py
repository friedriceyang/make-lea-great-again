# -*- coding: utf-8 -*-
import json
import sqlite3

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
print("v37 cols:", [r[1] for r in con.execute("PRAGMA table_info(v37_orders)")])
print("\n12-17 订单：")
for r in con.execute("SELECT * FROM v37_orders WHERE order_date='2026-12-17' ORDER BY amount DESC"):
    print(json.dumps(dict(r), ensure_ascii=False))
print("\n12 月分日分源：")
for r in con.execute("SELECT order_date, source, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE order_date LIKE '2026-12%' GROUP BY order_date, source ORDER BY order_date, source"):
    print(json.dumps(dict(r), ensure_ascii=False))
print("\n12 月状态：")
for r in con.execute("SELECT status, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE order_date LIKE '2026-12%' GROUP BY status"):
    print(json.dumps(dict(r), ensure_ascii=False))
print("\nbackend_monthly 列：", [r[1] for r in con.execute("PRAGMA table_info(backend_monthly)")])
for r in con.execute("SELECT * FROM backend_monthly ORDER BY id"):
    d = dict(r)
    if "2026-12" in json.dumps(d, ensure_ascii=False):
        print(json.dumps(d, ensure_ascii=False))
print("\n今日任务卡数：")
for r in con.execute("SELECT role, COUNT(*) n FROM agent_tasks WHERE date='2026-12-17' GROUP BY role ORDER BY role"):
    print(json.dumps(dict(r), ensure_ascii=False))