# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()

print("== action_pool cols ==")
print([c[1] for c in cur.execute("PRAGMA table_info(action_pool)").fetchall()])
rows = cur.execute("SELECT * FROM action_pool").fetchall()
print("action_pool rows:", len(rows))
for r in rows[:30]:
    d = dict(r)
    print(json.dumps(d, ensure_ascii=False, default=str))

print("\n== approvals ==")
print([c[1] for c in cur.execute("PRAGMA table_info(approvals)").fetchall()])
for r in cur.execute("SELECT * FROM approvals").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))

print("\n== sku_checks ==")
for r in cur.execute("SELECT * FROM sku_checks").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))

print("\n== product_stats ==")
for r in cur.execute("SELECT * FROM product_stats LIMIT 20").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
con.close()
