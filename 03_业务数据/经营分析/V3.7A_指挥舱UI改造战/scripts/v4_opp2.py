# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); cur = con.cursor()
print("opp source 分布:")
for r in cur.execute("SELECT source,COUNT(*) n FROM opportunities GROUP BY source").fetchall():
    print(r)
print("max opp_id:", cur.execute("SELECT MAX(opp_id) FROM opportunities").fetchone()[0])
print("stage 分布:")
for r in cur.execute("SELECT stage,COUNT(*) n FROM opportunities GROUP BY stage").fetchall():
    print(r)
con.close()
