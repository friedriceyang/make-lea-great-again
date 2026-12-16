# -*- coding: utf-8 -*-
import sqlite3
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
print("== proj 全分布(在途) ==")
for r in cur.execute("SELECT proj, source, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' AND status='进行中' GROUP BY proj,source ORDER BY amt DESC"):
    print(dict(r))
print("\n== 特定编码单 ==")
for code in ['2026060101-4','202609110139-7','202609110139-6','202609110139-5']:
    r=cur.execute("SELECT order_code,source,order_date,amount,proj,status,status_code FROM v37_orders WHERE order_code=?",(code,)).fetchone()
    print(dict(r) if r else code+" NOT FOUND")
con.close()
