#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""客户匹配台账过期清洗（2026-12-16 口径修复）。

规则：投标/报价截止时间已经过去（已开标）的标讯，不再匹配客户，从客户分组里删除；
只保留截止时间晚于当前时刻的在期标讯。仅改 JSON 台账，不写 ops.db。

用法：python prune_expired_match.py [YYYYMMDD]
不带日期时取当天日期，以上一版 cust_inq_match 为底稿。
"""
import glob
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')


def parse_dt(s):
    s = str(s or '').strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


def latest_match(exclude_date=None):
    cand = []
    for fn in os.listdir(DATA):
        m = re.match(r'cust_inq_match_(\d{8})\.json$', fn)
        if not m or 'draft' in fn or 'section' in fn:
            continue
        if exclude_date and m.group(1) == exclude_date:
            continue
        cand.append((m.group(1), fn))
    cand.sort()
    return os.path.join(DATA, cand[-1][1]) if cand else None


def prune(src_path, date_str, now=None):
    now = now or datetime.now()
    mdoc = json.load(open(src_path, encoding='utf-8'))
    removed = []
    kept = []
    for cname, rec in mdoc.get('matches', {}).items():
        old_items = rec.get('items') or []
        if not old_items:
            continue
        new_items = []
        for it in old_items:
            dt = parse_dt(it.get('deadline'))
            if dt and dt > now:
                new_items.append(it)
                kept.append((cname, it.get('inq_id'), it.get('deadline')))
            else:
                removed.append((cname, it.get('inq_id'), it.get('title'), it.get('deadline')))
        if len(new_items) != len(old_items):
            rec['items'] = new_items
            if not new_items:
                if rec.get('match_state') in ('已匹配', '强匹配', '弱匹配'):
                    rec['match_state'] = '无匹配证据'
                rec['empty_note'] = ('原匹配标讯已开标/截止（%s 口径：只匹配未开标项目），'
                                     '已从客户分组移除；待有在期标讯再行匹配。'
                                     % now.strftime('%Y-%m-%d'))
            else:
                rec['note_prune'] = '已剔除截止时间早于 %s 的标讯 %d 条' % (
                    now.strftime('%Y-%m-%d %H:%M'), len(old_items) - len(new_items))

    # 重算漏斗/口径
    grp_with_items = [r for r in mdoc.get('matches', {}).values() if r.get('items')]
    items_m1 = items_m2 = 0
    matched_m1 = weak_m2 = 0
    for r in grp_with_items:
        lvls = [it.get('level') for it in r['items']]
        m1n = sum(1 for x in lvls if x == 'M1')
        m2n = sum(1 for x in lvls if x == 'M2')
        items_m1 += m1n
        items_m2 += m2n
        if m1n:
            matched_m1 += 1
        if m2n:
            weak_m2 += 1
    fun = mdoc.setdefault('funnel', {})
    fun['matched_m1'] = matched_m1
    fun['weak_m2'] = weak_m2
    fun['no_evidence'] = len(mdoc.get('matches', {})) - len(grp_with_items)
    fun['items_m1'] = items_m1
    fun['items_m2'] = items_m2
    fun['web_items'] = items_m1 + items_m2
    cal = mdoc.setdefault('caliber', {})
    cal['match_pruned_expired'] = len(removed)
    cal['matched_items'] = items_m1 + items_m2
    cal['matched_customers'] = len(grp_with_items)
    cal['match_rule'] = '只匹配未开标项目（deadline > 当前时刻），已截止项目不再匹配客户'
    meta = mdoc.setdefault('meta', {})
    meta['pruned_at'] = now.strftime('%Y-%m-%d %H:%M:%S')
    meta['prune_note'] = ('2026-12-16 口径修复：删除已截止（已开标）匹配 %d 条，保留在期匹配 %d 条 / %d 户'
                          % (len(removed), len(kept), len(grp_with_items)))
    meta['prune_removed'] = [
        {'cust': c, 'inq_id': i, 'title': t, 'deadline': d} for c, i, t, d in removed
    ]
    out = os.path.join(DATA, 'cust_inq_match_%s.json' % date_str)
    json.dump(mdoc, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out, removed, kept


def main():
    date_str = sys.argv[1] if len(sys.argv) > 1 and len(sys.argv[1]) == 8 else datetime.now().strftime('%Y%m%d')
    src = latest_match(exclude_date=date_str)
    if not src:
        print('未找到上一版 cust_inq_match 台账'); sys.exit(1)
    out, removed, kept = prune(src, date_str)
    print('底稿:', os.path.basename(src), '→', os.path.basename(out))
    for c, i, t, d in removed:
        print('  删除已截止匹配:', c, i, d, (t or '')[:30])
    print('保留在期匹配 %d 条' % len(kept), '| 删除 %d 条' % len(removed))


if __name__ == '__main__':
    main()