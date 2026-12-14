# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
con = sqlite3.connect('file:'+DB+'?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
for t in ['audit_log','agent_tasks']:
    print('===',t,'===')
    for r in cur.execute(f"PRAGMA table_info({t})"):
        print(' ', r['name'], r['type'])
print('\n=== TASK-V2-006 现状 ===')
for r in cur.execute("SELECT * FROM agent_tasks WHERE task_id='TASK-V2-006'"):
    print(dict(r))
print('\n=== audit_log 列样例(最新1条) ===')
for r in cur.execute("SELECT * FROM audit_log ORDER BY rowid DESC LIMIT 1"):
    print(dict(r))
con.close()
