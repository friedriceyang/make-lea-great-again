# -*- coding: utf-8 -*-
import sqlite3, io, sys, json, os, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(db); con.row_factory = sqlite3.Row
cur = con.cursor()
print("=== action_pool 样例 ===")
for r in cur.execute("SELECT * FROM action_pool LIMIT 2"):
    print(dict(r))
print("\n=== opportunities 样例 ===")
for r in cur.execute("SELECT * FROM opportunities LIMIT 2"):
    print(dict(r))
con.close()
