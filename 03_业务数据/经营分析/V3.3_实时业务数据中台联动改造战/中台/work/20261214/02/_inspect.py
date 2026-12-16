# -*- coding: utf-8 -*-
import sqlite3, json, os
DB = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db"
con = sqlite3.connect("file:"+DB+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
tabs = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("TABLES:", tabs)
for t in tabs:
    cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})")]
    n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print("="*70)
    print(t, "rows=", n)
    print("cols:", cols)
con.close()
