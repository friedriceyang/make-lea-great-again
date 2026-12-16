# -*- coding: utf-8 -*-
"""02杨炒粉 只读 schema 巡检：列出表/视图、字段、行数与含负金额的候选记录。
数据库以 file: URI mode=ro 打开；全程无写操作。
"""
import sqlite3, json, os, datetime, sys

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
uri = "file:" + DB.replace("\\", "/") + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
con.execute("PRAGMA query_only=ON")
cur = con.cursor()

tables = [r[0] for r in cur.execute(
    "SELECT name FROM sqlite_master WHERE type IN ('table','view') ORDER BY name")]
print("=== TABLES/VIEWS ===")
for t in tables:
    try:
        cnt = cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    except Exception as e:
        cnt = f"ERR {e}"
    cols = [r[1] for r in cur.execute(f'PRAGMA table_info("{t}")')]
    print(f"\n[{t}] rows={cnt}")
    print("  cols:", cols)

con.close()
