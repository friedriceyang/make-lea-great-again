# -*- coding: utf-8 -*-
import sqlite3, os
ZT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
con = sqlite3.connect('file:' + os.path.join(ZT, 'data', 'ops.db') + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
for r in con.execute("""SELECT task_id,role,title,status,substr(result,1,120) AS result,created_at
    FROM agent_tasks WHERE task_id LIKE 'TASK-05-20261215%' ORDER BY task_id"""):
    print(dict(r))
con.close()
