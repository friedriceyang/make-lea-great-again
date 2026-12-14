# -*- coding: utf-8 -*-
"""执行验证 SQL，输出到 txt 证据文件（只读查询，不写库）。"""
import sqlite3, os, sys, io, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
SQL = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_杨炒饭_数据中台入库\中台入库验证_20261202.sql"
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_杨炒饭_数据中台入库\中台入库验证_20261202.txt"

raw = open(SQL, encoding="utf-8").read()
# 去掉行内注释，按分号切句
stmts, cur = [], []
for line in raw.splitlines():
    s = line.strip()
    if s.startswith("--"):
        continue
    cur.append(line)
    if ";" in line:
        stmts.append("\n".join(cur)); cur = []
if cur:
    stmts.append("\n".join(cur))

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
buf = []
buf.append(f"验证时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
buf.append(f"数据库: {DB}")
buf.append("=" * 78)

for i, st in enumerate([s for s in stmts if s.strip()], 1):
    head = st.strip().splitlines()[0][:80]
    buf.append(f"\n[Q{i}] {head}")
    try:
        cur = conn.execute(st)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description]
        buf.append(" | ".join(cols))
        if not rows:
            buf.append("(无返回行)")
        for r in rows:
            buf.append(" | ".join("" if r[c] is None else str(r[c]) for c in cols))
    except Exception as e:
        buf.append("ERROR: " + repr(e))

text = "\n".join(buf)
open(OUT, "w", encoding="utf-8").write(text)
print(text)
print("\n证据文件:", OUT)
conn.close()
