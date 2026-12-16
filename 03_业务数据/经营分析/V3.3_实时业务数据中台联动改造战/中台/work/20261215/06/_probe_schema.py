# -*- coding: utf-8 -*-
"""06杨炒勺 只读 schema 探查。禁止写库。"""
import sqlite3, pathlib, json, datetime

DB = pathlib.Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db")
uri = DB.as_uri() + "?mode=ro"
print("db:", DB)
print("uri:", uri)
print("mtime:", datetime.datetime.fromtimestamp(DB.stat().st_mtime).isoformat())
con = sqlite3.connect(uri, uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

tables = [r[0] for r in cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("TABLES:", tables)
for t in tables:
    cols = cur.execute(f"PRAGMA table_info({t})").fetchall()
    n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print("\n===", t, "rows=", n)
    for c in cols:
        print("   ", c["name"], c["type"])
con.close()
