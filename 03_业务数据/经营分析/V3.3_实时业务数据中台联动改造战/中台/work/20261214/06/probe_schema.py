# -*- coding: utf-8 -*-
# 06 复盘只读探针：只读打开 ops.db，不做任何写操作
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
cur = con.cursor()

print('=== TABLES ===')
for (name,) in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    cnt = cur.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
    print(f'{name:30s} rows={cnt}')

print()
for t in ['agent_tasks','audit_log','v37_inquiry','tenders','tender_matches','action_cards','customers']:
    try:
        print(f'=== SCHEMA {t} ===')
        for row in cur.execute(f'PRAGMA table_info("{t}")'):
            print('  ', row[1], row[2])
        print()
    except sqlite3.Error as e:
        print(t, 'ERR', e)
con.close()
