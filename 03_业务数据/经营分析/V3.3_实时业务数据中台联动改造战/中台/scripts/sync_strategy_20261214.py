#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-14 策略稿上屏：把 03 补好的切入点写进看板策略页真正读取的 customer_strategy 台账。

背景（06 复盘已定根因）：03 把策略写 action_cards 表，而看板「策略」页读的是
data/customer_strategy_*.json。两套数据源不打通，写了不显示。本脚本以 12-03 台账为底稿，
用 03 的 staging 覆盖这 10 户的 strategy.entry / next / basis，产出 20261214 新版台账，
build_nightcity.py 已改为自动取最新（排除 section/draft）。

用法：python sync_strategy_20261214.py
"""
import datetime as dt
import json
import os
import sys

ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, 'data', 'customer_strategy_20261203.json')
OUT = os.path.join(ROOT, 'data', 'customer_strategy_20261214.json')
CARDS = os.path.join(ROOT, 'work', '20261214', '03', 'staging_cards.json')
DB = os.path.join(ROOT, 'data', 'ops.db')


def j(v):
    if isinstance(v, (list, tuple)):
        return '；'.join(str(x.get('text') or x.get('name') or x) if isinstance(x, dict) else str(x) for x in v)
    return '' if v is None else str(v)


def main():
    import sqlite3
    if not (os.path.isfile(BASE) and os.path.isfile(CARDS)):
        print('缺少底稿或 03 staging，退出')
        return 2
    doc = json.load(open(BASE, encoding='utf-8'))
    cards = json.load(open(CARDS, encoding='utf-8'))
    con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
    name_of = {r[0]: r[1] for r in con.execute('select cust_id, name from customers')}
    con.close()

    hit = miss = 0
    for c in cards:
        nm = name_of.get(c.get('cust_id'))
        if not nm:
            miss += 1
            continue
        rec = doc['customers'].get(nm)
        if rec is None:
            # 底稿没有这户就按 03 给的信息新建一条，grade 沿用 action_cards 优先级
            rec = {'name': nm, 'cust_id': c.get('cust_id'), 'grade': c.get('priority') or 'P1',
                   'strategy': {}, 'review': {}}
            doc['customers'][nm] = rec
        s = rec.setdefault('strategy', {})
        s['track'] = s.get('track') or '复购激活'
        s['entry'] = j(c.get('entry'))[:900]
        s['next'] = ('%s（截止 %s）' % (j(c.get('next_action')), c.get('due_date') or ''))[:700]
        s['basis'] = ('03杨炒饼 2026-12-14 策略稿｜产品方向：%s｜预期：%s' % (
            j(c.get('product_direction'))[:220], j(c.get('expect_result'))[:120]))
        s['evidence'] = j(c.get('evidence'))[:400]
        rec['strategy_updated_at'] = '2026-12-14'
        hit += 1

    doc['meta'] = dict(doc.get('meta') or {})
    doc['meta'].update({
        'generated_at': '2026-12-14',
        'based_on': 'customer_strategy_20261203.json',
        'source': '03杨炒饼 10 张行动卡策略稿（work/20261214/03/staging_cards.json）',
        'note': '仅覆盖 10 张行动卡对应客户的 strategy.entry/next/basis；其余客户沿用 12-03 底稿，不重算、不造数。',
    })
    json.dump(doc, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'out': OUT, 'customers_total': len(doc['customers']),
                      'updated': hit, 'missing_name': miss,
                      'ts': dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())