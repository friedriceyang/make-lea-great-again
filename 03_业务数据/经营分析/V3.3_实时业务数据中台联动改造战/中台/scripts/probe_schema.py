# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
for t in ["analysis_reports","audit_log"]:
    print("==",t,"列 ==")
    print([c[1] for c in cur.execute(f"PRAGMA table_info({t})")])
print("\n== 既有 scan 报告样例 ==")
r=cur.execute("SELECT * FROM analysis_reports WHERE report_id='RPT-SCAN-20261202-01'").fetchone()
print(json.dumps(dict(r),ensure_ascii=False,indent=1,default=str))
con.close()
