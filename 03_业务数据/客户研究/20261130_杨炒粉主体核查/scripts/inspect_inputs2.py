# -*- coding: utf-8 -*-
"""02 详查：xlsx 原始行定位表头；db 四表计数、样例、空值统计。"""
import sqlite3, sys, io
import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

XLSX = r"C:\Users\LEA\Desktop\杨帆客户_FY26交易数据_剔平台链融_按2.0表_20261126.xlsx"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"

raw = pd.read_excel(XLSX, sheet_name="交易汇总", header=None)
print("=== 交易汇总 原始 shape:", raw.shape)
for i in range(min(8, len(raw))):
    print(i, list(raw.iloc[i].values))

rawd = pd.read_excel(XLSX, sheet_name="交易明细", header=None)
print("\n=== 交易明细 原始 shape:", rawd.shape)
for i in range(min(8, len(rawd))):
    print(i, list(rawd.iloc[i].values))

con = sqlite3.connect(DB)
for t in ["customers", "customer_profile", "orders", "v37_orders"]:
    cnt = pd.read_sql(f"SELECT COUNT(*) c FROM {t}", con).iloc[0, 0]
    print(f"\n=== {t} count={cnt}")
    df = pd.read_sql(f"SELECT * FROM {t} LIMIT 3", con)
    print("cols:", list(df.columns))
    print(df.to_string())
con.close()
