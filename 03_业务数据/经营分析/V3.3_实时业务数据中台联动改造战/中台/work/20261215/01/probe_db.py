#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读探针：核对 20261215 匹配台账 caliber 所需库内口径（不写库）。"""
import json
import sqlite3
from datetime import datetime

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
DB = ROOT + r'\data\ops.db'

c = sqlite3.connect(DB, timeout=10)
tabs = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
print('tables:', tabs)
for t in tabs:
    try:
        n = c.execute('select count(*) from ' + t).fetchone()[0]
        cols = [r[1] for r in c.execute('PRAGMA table_info(' + t + ')')]
        print(t, 'rows', n, 'cols', cols[:14])
    except Exception as e:
        print(t, 'ERR', e)

# 尝试定位询标/商机表
for t in tabs:
    low = t.lower()
    if any(k in low for k in ('inq', 'inquiry', 'bid', 'lead', 'opportun', 'opp')):
        cols = [r[1] for r in c.execute('PRAGMA table_info(' + t + ')')]
        print('--- sample from', t)
        for row in c.execute('select * from ' + t + ' limit 2'):
            print(json.dumps(dict(zip(cols, row)), ensure_ascii=False)[:400])
c.close()
print('probe at:', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
