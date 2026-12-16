#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读：确认快照采用 1215 策略，并核对本次任务行（不写库）。"""
import os, json, io, sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SN = os.path.join(ROOT, 'nightcity', 'data', 'snapshot.json')
DB = os.path.join(ROOT, 'data', 'ops.db')

sn = json.load(io.open(SN, encoding='utf-8'))
blob = json.dumps(sn, ensure_ascii=False)
print('snapshot generated_at=', sn['meta'].get('generated_at'))
print('1215 复核 phrase in snapshot=', '1215 复核' in blob)

con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
r = con.execute(
    "select task_id,role,title,status,result,created_at from agent_tasks where task_id=?",
    ('TASK-03-20261215-1038',)).fetchone()
print('TASK ROW:', dict(r) if r else None)
con.close()
