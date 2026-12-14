# -*- coding: utf-8 -*-
"""01 实读输入：xlsx 三 sheet + ops.db 四表，打印结构与样例，供后续脚本对齐口径。"""
import sqlite3, sys, io
import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

XLSX = r"C:\Users\LEA\Desktop\杨帆客户_FY26交易数据_剔平台链融_按2.0表_20261126.xlsx"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"

xl = pd.ExcelFile(XLSX)
print("=== xlsx sheets ===")
print(xl.sheet_names)

for sh in xl.sheet_names:
    df = pd.read_excel(XLSX, sheet_name=sh, header=4)
    print(f"\n--- sheet={sh} shape={df.shape}")
    print("cols:", list(df.columns))
    print(df.head(3).to_string())

con = sqlite3.connect(DB)
cur = con.cursor()
print("\n=== db tables ===")
for (name,) in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    cnt = cur.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
    print(name, cnt)
    cols = [r[1] for r in cur.execute(f"PRAGMA table_info({name})")]
    print("  cols:", cols)
    rows = cur.execute(f"SELECT * FROM {name} LIMIT 2").fetchall()
    for r in rows:
    # noop
        print("  sample:", r)
con.close()
