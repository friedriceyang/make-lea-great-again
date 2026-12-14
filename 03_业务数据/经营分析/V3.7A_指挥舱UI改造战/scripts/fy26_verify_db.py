# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(db); con.row_factory = sqlite3.Row; cur=con.cursor()
print("=== analysis_reports ===")
for r in cur.execute("SELECT report_id,title,confidence,file_path FROM analysis_reports"):
    print(dict(r))
print("\n=== 新入池线索 ===")
for r in cur.execute("SELECT pool_id,opp_type,status,priority,owner_role,evidence FROM action_pool WHERE pool_id LIKE 'POOL-FY26-%' ORDER BY pool_id"):
    print(r["pool_id"], "|", r["status"], "|", r["priority"], "|", r["evidence"][:60])
con.close()
