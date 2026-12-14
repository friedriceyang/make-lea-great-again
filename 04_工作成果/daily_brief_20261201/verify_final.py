# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()
for r in c.execute("SELECT report_id,title,period,created_at FROM analysis_reports ORDER BY created_at DESC LIMIT 3"):
    print(tuple(r))
print("audit_log 新行:")
for r in c.execute("SELECT record_id,table_name,change_type,role,changed_at FROM audit_log WHERE record_id='RPT-FULLMONTH-20261201-01'"):
    print(" ", tuple(r))
for t in ("orders", "v37_orders", "customers", "opportunities"):
    print(t, c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])
con.close()
