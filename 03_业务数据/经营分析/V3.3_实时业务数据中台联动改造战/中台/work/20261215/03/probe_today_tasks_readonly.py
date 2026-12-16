#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读：查看今日各岗 agent_tasks 与发布锁状态（不写库）。"""
import os, sqlite3, sys, datetime
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DB = os.path.join(ROOT, 'data', 'ops.db')
LOCK = os.path.join(ROOT, 'data', '.publish.lock')

con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
rows = con.execute("select task_id, role, title, status, created_at from agent_tasks where date(created_at)=date('now','localtime') order by role, created_at").fetchall()
print('今日任务卡 %d 张：' % len(rows))
for r in rows:
    print(' ', r['task_id'], r['role'], r['status'], r['title'])
con.close()

print('锁文件存在:', os.path.isfile(LOCK))
if os.path.isfile(LOCK):
    age = datetime.datetime.now().timestamp() - os.path.getmtime(LOCK)
    print('锁年龄(秒):', round(age, 1))
