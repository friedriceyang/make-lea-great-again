# -*- coding: utf-8 -*-
# 05杨炒锅 A段：只读复算（不写库）
import sqlite3, os, json, sys

ZT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
DB = os.path.join(ZT, 'data', 'ops.db')

con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

# 1. 表清单
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print('=== TABLES ===')
print(json.dumps(tables, ensure_ascii=False))

# 2. v37_orders schema
print('=== SCHEMA v37_orders ===')
for r in cur.execute("SELECT sql FROM sqlite_master WHERE name='v37_orders'"):
    print(r[0])

# 3. 总行数 / max date / 总金额
row = cur.execute("SELECT COUNT(*) AS n, MAX(order_date) AS md, ROUND(SUM(amount),2) AS sm FROM v37_orders").fetchone()
print('=== TOTAL ===')
print(json.dumps(dict(row), ensure_ascii=False))

# 4. 12月1-14日分日单数与金额
print('=== DAILY 2026-12-01..14 ===')
for r in cur.execute("""
    SELECT order_date, COUNT(*) AS n, ROUND(SUM(amount),2) AS sm
    FROM v37_orders
    WHERE order_date BETWEEN '2026-12-01' AND '2026-12-14'
    GROUP BY order_date ORDER BY order_date"""):
    print(json.dumps(dict(r), ensure_ascii=False))

# 5. 按 source 分组
print('=== BY SOURCE ===')
cols = [d[1] for d in cur.execute("PRAGMA table_info(v37_orders)")]
print('COLS:', cols)
src_col = 'source' if 'source' in cols else ('platform' if 'platform' in cols else None)
if src_col:
    for r in cur.execute(f"SELECT {src_col} AS src, COUNT(*) AS n, ROUND(SUM(amount),2) AS sm FROM v37_orders GROUP BY {src_col} ORDER BY {src_col}"):
        print(json.dumps(dict(r), ensure_ascii=False))

# 6. 新增批次 12 单明细
print('=== NEW BATCH 20261215 ===')
batch = cur.execute("""
    SELECT order_code, order_date, ROUND(amount,2) AS amount, source, status, batch_note
    FROM v37_orders
    WHERE batch_note LIKE '%20261215%'
    ORDER BY order_date, order_code""").fetchall()
for r in batch:
    print(json.dumps(dict(r), ensure_ascii=False))
print('BATCH_COUNT:', len(batch))
bsm = cur.execute("SELECT COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE batch_note LIKE '%20261215%'").fetchone()
print('BATCH_SUM:', dict(zip(['n','sm'], bsm)))

# 7. 12-15 是否有单
print('=== 2026-12-15 ===')
r15 = cur.execute("SELECT COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE order_date='2026-12-15'").fetchone()
print(json.dumps(dict(zip(['n','sm'], r15)), ensure_ascii=False))

# 8. KPI 预聚合表是否存在
print('=== KPI TABLES CHECK ===')
for t in ['product_stats', 'category_month']:
    exists = cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?", (t,)).fetchone()[0]
    print(t, 'EXISTS' if exists else 'MISSING')
    if exists:
        cnt = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f'  rows={cnt}')

con.close()
