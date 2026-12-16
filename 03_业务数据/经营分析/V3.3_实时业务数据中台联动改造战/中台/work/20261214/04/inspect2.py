# -*- coding: utf-8 -*-
import sqlite3, json
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== channel_cat 分布(12月全量) ==")
for r in cur.execute("SELECT channel_cat, source, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' GROUP BY channel_cat,source ORDER BY c DESC"):
    print(dict(r))

print("\n== paper_flag / paper_kind 分布(12月在途) ==")
for r in cur.execute("SELECT paper_flag, paper_kind, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' AND status='进行中' GROUP BY paper_flag,paper_kind ORDER BY c DESC"):
    print(dict(r))

print("\n== batch_note 非空(12月在途) ==")
for r in cur.execute("SELECT order_code, status, status_code, batch_note, channel_cat, amount FROM v37_orders WHERE period='2026-12' AND status='进行中' AND batch_note IS NOT NULL AND batch_note<>''"):
    print(dict(r))

print("\n== order_date 样例格式 ==")
for r in cur.execute("SELECT DISTINCT order_date FROM v37_orders WHERE period='2026-12' ORDER BY order_date LIMIT 10"):
    print(r[0])

print("\n== sku_checks 全量 ==")
for r in cur.execute("SELECT * FROM sku_checks"):
    print(dict(r))

print("\n== approvals 全量 ==")
for r in cur.execute("SELECT * FROM approvals"):
    print(dict(r))

print("\n== 12月在途 source 分布 ==")
for r in cur.execute("SELECT source, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' AND status='进行中' GROUP BY source"):
    print(dict(r))

con.close()
