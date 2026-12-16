# -*- coding: utf-8 -*-
# 05杨炒锅：从库内只读抽取 20261215 增量批次 12 单，落地对账 JSON（证据快照，不改库）
import sqlite3, os, json, datetime

ZT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
DB = os.path.join(ZT, 'data', 'ops.db')
OUT = os.path.join(ZT, 'work', '20261215', '05', 'batch12_orders_20261215.json')

con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
rows = con.execute("""
    SELECT order_code, order_date, ROUND(amount,2) AS amount, source, status
    FROM v37_orders
    WHERE batch_note LIKE '%20261215%'
    ORDER BY order_date, order_code""").fetchall()
data = [dict(r) for r in rows]
summary = con.execute("""
    SELECT COUNT(*) AS n, ROUND(SUM(amount),2) AS amt
    FROM v37_orders WHERE batch_note LIKE '%20261215%'""").fetchone()
con.close()

payload = {
    'meta': {
        'exported_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'role': '05杨炒锅',
        'source_db': 'ops.db v37_orders',
        'batch_note_like': '%20261215%',
        'declared_n': summary['n'],
        'declared_amt': summary['amt'],
        'note': '只读抽取的增量批次证据快照；金额为行金额口径；status_code 全空（状态码字典未映射，遗留项）。'
    },
    'rows': data,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print('written:', OUT)
print('rows:', len(data), 'amt:', summary['amt'])
