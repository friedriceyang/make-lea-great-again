#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
c = sqlite3.connect(DB, timeout=10)
for r in c.execute("select task_id, role, title, status, created_at, updated_at from agent_tasks where date(updated_at)='2026-12-15' order by updated_at"):
    print(r)
print('--- count by role today ---')
for r in c.execute("select role, count(*) from agent_tasks where date(updated_at)='2026-12-15' group by role"):
    print(r)
c.close()
