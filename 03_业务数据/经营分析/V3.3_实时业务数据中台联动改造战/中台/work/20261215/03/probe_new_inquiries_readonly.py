#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读探针：核对 5 条新标讯在库内的真实 inq_id / 截止 / 状态（不写库）。"""
import os, sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DB = os.path.join(ROOT, 'data', 'ops.db')
con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row

cols = [r[1] for r in con.execute("PRAGMA table_info(v37_inquiry)")]

for iid in ['WEB-20261214-001', 'WEB-20261214-002', 'WEB-20261214-003', 'WEB-20261214-004', 'WEB-20261214-005', 'WEB-20261215-001', 'WEB-20261215-002']:
    rows = con.execute("select * from v37_inquiry where inq_id=?", (iid,)).fetchall()
    for r in rows:
        d = dict(r)
        print(iid, '|', d.get('buyer'), '|', d.get('name'), '|', d.get('deadline'), '|', d.get('status'))
if not rows:
    print(iid, '| 无此行')
con.close()
