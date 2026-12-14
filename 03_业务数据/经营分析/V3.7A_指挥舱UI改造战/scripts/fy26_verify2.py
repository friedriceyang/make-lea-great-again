# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con=sqlite3.connect(db); con.row_factory=sqlite3.Row; cur=con.cursor()
print("=== S 线索状态 ===")
for r in cur.execute("SELECT pool_id,status,priority FROM action_pool WHERE pool_id LIKE 'POOL-FY26-00%' ORDER BY pool_id"):
    print(r["pool_id"],"|",r["status"])
print("\n=== L 链路观察线索 ===")
for r in cur.execute("SELECT pool_id,status,priority,opp_type FROM action_pool WHERE pool_id LIKE 'POOL-FY26-L%' ORDER BY pool_id"):
    print(r["pool_id"],"|",r["status"],"|",r["priority"],"|",r["opp_type"])
con.close()
