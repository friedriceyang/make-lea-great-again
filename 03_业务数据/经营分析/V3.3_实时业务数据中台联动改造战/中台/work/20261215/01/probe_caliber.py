#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读探针：复算 20261215 匹配台账 caliber（v37_inquiry 口径），不写库。"""
import json
import sqlite3
from datetime import datetime, date

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
DB = ROOT + r'\data\ops.db'
TODAY = date(2026, 12, 15)

c = sqlite3.connect(DB, timeout=10)
total = c.execute('select count(*) from v37_inquiry').fetchone()[0]
src = {r[0]: r[1] for r in c.execute('select src, count(*) from v37_inquiry group by src')}

# 截止日解析（格式 YYYY-MM-DD HH:MM:SS）
rows = c.execute('select inq_id, src, deadline, paper_flag, name from v37_inquiry').fetchall()
expired = open_ = 0
web_ids = []
for inq_id, s, dl, pf, name in rows:
    d = None
    if dl:
        try:
            d = datetime.strptime(dl[:10], '%Y-%m-%d').date()
        except Exception:
            d = None
    if d and d < TODAY:
        expired += 1
    else:
        open_ += 1
    if s != 'crcc':
        web_ids.append(inq_id)

print('read_at:', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
print('v37_inquiry total:', total)
print('src breakdown:', json.dumps(src, ensure_ascii=False))
print('expired(deadline<today):', expired, '| open/unknown:', open_)
print('non-crcc rows:', len(web_ids))

# collect 台账核对
collect = json.load(open(ROOT + r'\data\inquiry_collect_20261215.json', encoding='utf-8'))
cc = collect['caliber']
print('collect caliber:', json.dumps(cc, ensure_ascii=False))
wc = collect['web_collected']
print('collect web_collected:', len(wc))
exp_ids = [x['inq_id'] for x in collect.get('web_expired', [])]
print('collect web_expired ids:', exp_ids)
print('collect existing_valid:', len(collect.get('existing_valid', [])),
      'existing_expired:', len(collect.get('existing_expired', [])))
print('collect leads:', len(collect.get('web_leads', [])))

# 客户底数
cust_n = c.execute('select count(*) from customers').fetchone()[0]
v37_cust = c.execute('select count(*) from v37_cust_profile').fetchone()[0]
print('customers rows:', cust_n, '| v37_cust_profile:', v37_cust)
c.close()
