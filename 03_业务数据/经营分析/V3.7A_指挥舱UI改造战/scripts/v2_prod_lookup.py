# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
for t in ["opportunity_products","category_dict"]:
    cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})").fetchall()]
    print(f"== {t} cols ==", cols)
    for r in cur.execute(f"SELECT * FROM {t} LIMIT 20").fetchall():
        print(json.dumps(dict(r), ensure_ascii=False, default=str))
    print()
con.close()
