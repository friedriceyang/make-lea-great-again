#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
c = sqlite3.connect(DB, timeout=10)
print('agent_tasks:', c.execute('select count(*) from agent_tasks').fetchone()[0])
print('audit_log:', c.execute('select count(*) from audit_log').fetchone()[0])
for r in c.execute("select task_id, role, title, status, created_at from agent_tasks order by created_at desc limit 3"):
    print(r)
c.close()
