# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
c = sqlite3.connect(DB)
cols = [r[1] for r in c.execute("PRAGMA table_info(audit_log)")]
print("cols:", cols)
rows = c.execute("SELECT * FROM audit_log ORDER BY rowid DESC LIMIT 8").fetchall()
for r in rows:
    print(r)
print("total:", c.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
c.close()
