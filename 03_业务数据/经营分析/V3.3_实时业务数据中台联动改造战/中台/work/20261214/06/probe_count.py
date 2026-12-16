# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
cur = con.cursor()
print('=== sqlite_master raw ===')
for row in cur.execute("SELECT type,name,sql FROM sqlite_master ORDER BY type,name"):
    print(row[0], row[1], '|', (row[2] or '')[:80])
print()
for t in ['agent_tasks','audit_log','v37_inquiry','tenders','tender_matches','action_cards','customers']:
    try:
        n = cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        print(f'{t:18s} count={n}')
    except Exception as e:
        print(f'{t:18s} ERR {e}')
con.close()
