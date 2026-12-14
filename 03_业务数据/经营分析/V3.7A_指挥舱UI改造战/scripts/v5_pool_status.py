# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
print("pool status 分布:")
for r in cur.execute("SELECT status,COUNT(*) n FROM action_pool GROUP BY status").fetchall():
    print(dict(r))
print("\npool priority 分布:")
for r in cur.execute("SELECT priority,COUNT(*) n FROM action_pool GROUP BY priority").fetchall():
    print(dict(r))
print("\n全部 pool_id / cust / source / priority:")
for r in cur.execute("SELECT pool_id,cust_id,opp_source,priority,status FROM action_pool ORDER BY pool_id").fetchall():
    print(dict(r))
con.close()
