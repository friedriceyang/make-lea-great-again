# -*- coding: utf-8 -*-
import sqlite3, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
c = sqlite3.connect(os.path.join(ZT, "data", "ops.db"))
for r in c.execute("select task_id,role,title,status,result,created_at from agent_tasks where task_id='TASK-04-20261215-1126'"):
    print("TASK:", r)
for r in c.execute("select record_id,role,change_type,task,changed_at from audit_log where record_id like 'ROLE-04-20261215-1126%'"):
    print("AUDIT:", r)
c.close()
