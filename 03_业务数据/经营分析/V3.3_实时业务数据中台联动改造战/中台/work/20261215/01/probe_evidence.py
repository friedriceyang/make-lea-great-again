#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读探针：核对 12-15 新标讯是否在底册客户上有可复用证据（geo+品类+历史），不写库。"""
import json
import sqlite3

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
DB = ROOT + r'\data\ops.db'

c = sqlite3.connect(DB, timeout=10)

# 底册客户（roster）
roster = json.load(open(ROOT + r'\data\customer_roster_20261203.json', encoding='utf-8'))['customers']

# 12-15 台账 web 条目
collect = json.load(open(ROOT + r'\data\inquiry_collect_20261215.json', encoding='utf-8'))
web = collect['web_collected']

# v37 画像（有品类/纸品记录的客户）
prof = {}
for r in c.execute('select cust_id, name, cats_json, paper_rows, copy_rows, region, fy_order_cnt from v37_cust_profile'):
    prof[r[0]] = {'name': r[1], 'cats': r[2], 'paper': r[3], 'copy': r[4], 'region': r[5], 'cnt': r[6]}

print('=== 按新标讯属地回找底册客户及其品类证据 ===')
for w in web:
    prov = w.get('province', '')
    city = w.get('city', '')
    cand = [x for x in roster if (x.get('province') or '') == prov]
    print('\n[%s] %s | %s/%s' % (w['inq_id'], w['name'][:34], prov, city))
    if not cand:
        print('  底册无 %s 属地客户 → 无匹配证据' % prov)
        continue
    for x in cand:
        p = prof.get(x['cust_id'], {})
        print('  - %s | %s | 单%s 复购%s | v37品类: %s | 纸品行:%s 复印行:%s' % (
            x['name'], x.get('city', ''), x['orders'], x['repurchase'],
            (p.get('cats') or '无v37画像'), p.get('paper'), p.get('copy')))

# v37_match / tender_matches 现有匹配等级分布
for t in ('v37_match', 'tender_matches'):
    rows = list(c.execute('select match_level, count(*) from ' + t + ' group by match_level'))
    print(t, rows)
c.close()
