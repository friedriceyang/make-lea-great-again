# -*- coding: utf-8 -*-
import sqlite3, os, csv, hashlib, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
c = sqlite3.connect(DB)

# 重复键检查
dup = c.execute("""SELECT source,order_code,order_date,COUNT(*) n FROM v37_orders
GROUP BY source,order_code,order_date HAVING n>1""").fetchall()
print("重复(来源+单号+日期)组数:", len(dup))
for r in dup[:10]: print(" ", r)

# 12 月复核
print("\n12月 v37_orders:")
for r in c.execute("SELECT source,COUNT(*) n,ROUND(SUM(amount),2) a FROM v37_orders WHERE period='2026-12' GROUP BY source"):
    print(" ", tuple(r))
print("12月合计:", c.execute("SELECT COUNT(*),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12'").fetchone())

# 11月批次行（仅本次新增 batch_note）
print("\n本次新增 v37 行按期间×来源:")
for r in c.execute("""SELECT period,source,COUNT(*) n,ROUND(SUM(amount),2) a FROM v37_orders
WHERE batch_note LIKE '杨帆单人补齐批次20261202%' GROUP BY period,source ORDER BY period,source"""):
    print(" ", tuple(r))

# 台账 CSV 只读校验：行数与金额
rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
print("\n台账 CSV 行数:", len(rows), "金额合计:", round(sum(float(r['订单金额']) for r in rows),2))
print("CSV mtime:", os.path.getmtime(CSV), "size:", os.path.getsize(CSV))
c.close()
