# -*- coding: utf-8 -*-
import sqlite3, os
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
c = sqlite3.connect("file:" + os.path.join(BASE, "data", "ops.db") + "?mode=ro", uri=True)
for r in c.execute("SELECT record_id, role, change_type, table_name FROM audit_log WHERE changed_at LIKE '2026-12-15%' ORDER BY log_id"):
    print(tuple(r))
c.close()
