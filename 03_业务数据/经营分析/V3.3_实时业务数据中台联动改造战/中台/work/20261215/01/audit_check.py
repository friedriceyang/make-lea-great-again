#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3, os, datetime
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
c = sqlite3.connect(DB, timeout=10)
print('agent_tasks today:', c.execute("select count(*) from agent_tasks where date(updated_at)='2026-12-15'").fetchone()[0])
print('audit_log total:', c.execute('select count(*) from audit_log').fetchone()[0])
for r in c.execute("select record_id, role, task, changed_at from audit_log where role='01杨炒面' order by changed_at desc limit 5"):
    print(r)
# 残留 1029 检查
leftover = c.execute("select count(*) from agent_tasks where task_id like '%1029%'").fetchone()[0]
print('leftover 1029 tasks:', leftover)
c.close()

md = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\01\模块重采与匹配重算_20261215.md'
mj = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\cust_inq_match_20261215.json'
for p in (md, mj):
    print(os.path.basename(p), 'size=', os.path.getsize(p), 'mtime=', datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M:%S'))
