# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
cols = [c[1] for c in cur.execute("PRAGMA table_info(action_pool)").fetchall()]
print("cols:", cols)
for cid in ["B3703-HLA462","B3797-YNA570","B4053-HNA467"]:
    print("\n##########", cid)
    for r in cur.execute("SELECT * FROM action_pool WHERE cust_id=? ORDER BY pool_id", (cid,)).fetchall():
        print(json.dumps(dict(r), ensure_ascii=False, default=str))
con.close()
