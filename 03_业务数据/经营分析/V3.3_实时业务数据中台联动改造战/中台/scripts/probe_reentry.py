# -*- coding: utf-8 -*-
import sqlite3, json, os, datetime

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

# 表清单
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("== TABLES ==")
print(", ".join(tables))

# 各表计数
print("\n== COUNTS ==")
for t in tables:
    try:
        n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"{t}: {n}")
    except Exception as e:
        print(f"{t}: ERR {e}")

# 找带时间戳/更新时间的列，看最近记录
print("\n== RECENT ROWS (tables with created/updated ts) ==")
for t in tables:
    cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})")]
    ts_col = next((c for c in cols if c.lower() in ("created_at","updated_at","create_time","update_time","ts","created","updated","录入时间","更新时间")), None)
    if not ts_col:
        continue
    try:
        rows = cur.execute(f"SELECT * FROM {t} ORDER BY {ts_col} DESC LIMIT 5").fetchall()
        print(f"\n-- {t} (by {ts_col}) --")
        for r in rows:
            d = dict(r)
            # 只打印关键列
            print(json.dumps(d, ensure_ascii=False, default=str)[:300])
    except Exception as e:
        print(f"{t}: ERR {e}")

con.close()
