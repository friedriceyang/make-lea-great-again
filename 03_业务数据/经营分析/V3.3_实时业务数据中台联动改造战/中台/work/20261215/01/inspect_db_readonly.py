# -*- coding: utf-8 -*-
# 只读探针：查询 ops.db 中重庆工商/重庆理工相关台账行，不做任何写操作。
import sqlite3, json, sys, os

sys.stdout.reconfigure(encoding="utf-8")
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("TABLES:", json.dumps(tables, ensure_ascii=False))

for t in tables:
    cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})")]
    print("\n=== TABLE", t, "COLS:", json.dumps(cols, ensure_ascii=False))

# 找含采购单位/项目名的表
targets = ["重庆工商大学", "重庆理工大学"]
for t in tables:
    cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})")]
    text_cols = [c for c in cols if c.lower() in (
        "buyer", "customer", "unit", "dept", "project_name", "title", "summary",
        "inq_id", "url", "source", "deadline", "pub", "published_at", "notes", "remark")]
    if not text_cols:
        continue
    # 全表扫，匹配单位列
    for col in cols:
        if col.lower() in ("buyer", "customer", "unit", "dept", "title", "project_name", "summary"):
            try:
                rows = cur.execute(f"SELECT * FROM {t} WHERE {col} LIKE '%重庆%'").fetchall()
            except Exception:
                continue
            for row in rows:
                d = dict(row)
                blob = json.dumps(d, ensure_ascii=False, default=str)
                if any(k in blob for k in targets):
                    print("\n-- MATCH", t, "::", col)
                    print(json.dumps(d, ensure_ascii=False, indent=2, default=str))

con.close()
