# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
con = sqlite3.connect('file:'+DB+'?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
for r in cur.execute("SELECT log_id,record_id,table_name,change_type,role,task,changed_at FROM audit_log ORDER BY rowid DESC LIMIT 4"):
    print(dict(r))
print('--- TASK-V2-006 ---')
r = cur.execute("SELECT task_id,status,updated_at,substr(result,1,120) res FROM agent_tasks WHERE task_id='TASK-V2-006'").fetchone()
print(dict(r))
con.close()
