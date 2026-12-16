# -*- coding: utf-8 -*-
import sqlite3, json, os
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== TABLES ==")
for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(r['name'])

for t in ['v37_orders','backend_monthly','orders','sku_checks','approvals']:
    print(f"\n== SCHEMA {t} ==")
    try:
        for r in cur.execute(f"PRAGMA table_info({t})"):
            print(r['cid'], r['name'], r['type'])
        n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print("rows:", n)
    except Exception as e:
        print("ERR", e)

print("\n== backend_monthly 2026-12 ==")
for r in cur.execute("SELECT * FROM backend_monthly WHERE period='2026-12'"):
    print(dict(r))

print("\n== v37_orders status / status_code 分布 ==")
for r in cur.execute("SELECT status, status_code, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' GROUP BY status,status_code ORDER BY c DESC"):
    print(dict(r))

print("\n== v37_orders period 分布 ==")
for r in cur.execute("SELECT period, COUNT(*) c FROM v37_orders GROUP BY period ORDER BY period"):
    print(dict(r))

con.close()
