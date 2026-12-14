#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20261214 客户匹配台账截止日对齐补丁（05 杨炒锅口径校验发现的问题单第 1 项）。

问题：cust_inq_match 沿用 20261203 台账的截止日，税务系统复印纸入围项目仍写
2026-12-21 09:00；而 12-07 更正公告已顺延至 2026-12-23 09:00，商机台账已更正。
处理：以当日 inquiry_collect 的 web_collected 为准，按项目名对齐 matchdoc 中
同名条目的 deadline，并写入 deadline_fix 备注；只改 JSON 台账，不写 ops.db。
"""
import json, os, re

DATA = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data'
DATE_STR = '20261214'

collect = json.load(open(os.path.join(DATA, 'inquiry_collect_' + DATE_STR + '.json'), encoding='utf-8'))
truth_by_id = {}
truth_by_name = {}
for q in collect['web_collected']:
    truth_by_id[q['inq_id']] = q['deadline']
    truth_by_name[q['name']] = q['deadline']

mpath = os.path.join(DATA, 'cust_inq_match_' + DATE_STR + '.json')
mdoc = json.load(open(mpath, encoding='utf-8'))

fixed = []
for cust, grp in mdoc.get('matches', {}).items():
    for it in grp.get('items', []):
        iid = it.get('inq_id') or ''
        name = it.get('title') or it.get('name') or ''
        new_dl = truth_by_id.get(iid) or truth_by_name.get(name)
        if not new_dl:
            continue
        old_dl = it.get('deadline')
        if old_dl != new_dl:
            it['deadline_prev'] = old_dl
            it['deadline'] = new_dl
            it['deadline_fix'] = ('【12-14 对齐】以当日商机台账为准更新截止日 %s → %s'
                                  % (old_dl, new_dl))
            fixed.append((cust, name[:36], old_dl, new_dl))

mdoc.setdefault('meta', {})['deadline_aligned_at'] = '2026-12-14'
mdoc['meta']['deadline_fixed_count'] = len(fixed)
json.dump(mdoc, open(mpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

for f in fixed:
    print('修正:', f)
print('共修正', len(fixed), '条 →', os.path.basename(mpath))
