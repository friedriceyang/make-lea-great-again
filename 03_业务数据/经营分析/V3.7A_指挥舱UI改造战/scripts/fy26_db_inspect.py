# -*- coding: utf-8 -*-
import sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(db); con.row_factory = sqlite3.Row
cur = con.cursor()
tabs = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("表清单:", tabs)
for t in tabs:
    try:
        n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})")]
        print(f"\n== {t} ({n} 行) ==")
        print("  列:", cols)
    except Exception as e:
        print(t, "err", e)
con.close()
