# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()
for t in ["action_cards","action_pool","agent_tasks","alerts","approvals","opportunities","customers","sku_checks","tenders","tender_matches","v37_inquiry","v37_match"]:
    print("="*20, t)
    for r in c.execute(f'PRAGMA table_info("{t}")'):
        print(" ", r[1], r[2])
con.close()
