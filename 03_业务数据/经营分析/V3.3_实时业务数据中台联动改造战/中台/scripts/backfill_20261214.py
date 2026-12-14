#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-14 岗位深跑回填（05杨炒锅口径）

把 01/02/03/04 的 staging 成果回填中台库，解决「有产出、库里没有、看板看不到」：
  01 staging_tenders.json   → v37_inquiry（真标讯入库，含原文 URL 溯源）
  02 staging_customers.json → customers.research_status / demand_hypothesis / evidence_level（+ customer_profile.hypothesis_note）
  03 staging_cards.json     → action_cards entry / product_direction / questions / next_action …
  04 staging_delivery.json  → data/delivery_risk_20261214.json + alerts（高风险 Top5）
每条回填都写 audit_log（带 role），便于新鲜度与追责。

幂等：inquiry 用 INSERT OR REPLACE；customers/cards 为 UPDATE；alerts 按 alert_id 去重。
用法：python backfill_20261214.py [--dry-run]
"""
import argparse
import datetime as dt
import json
import os
import sqlite3
import sys

ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'ops.db')
WORK = os.path.join(ROOT, 'work', '20261214')
TS = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
TODAY = dt.date.today()


def load(path):
    if not os.path.isfile(path):
        return None
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def days_left(deadline):
    if not deadline:
        return None
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try:
            return (dt.datetime.strptime(str(deadline)[:19], fmt) - dt.datetime.now()).days
        except ValueError:
            continue
    return None


def j(v):
    """列表/字典压成一行文本"""
    if v is None:
        return ''
    if isinstance(v, str):
        return v
    if isinstance(v, (list, tuple)):
        out = []
        for x in v:
            if isinstance(x, dict):
                out.append(x.get('text') or x.get('name') or json.dumps(x, ensure_ascii=False))
            else:
                out.append(str(x))
        return '；'.join(out)
    if isinstance(v, dict):
        return v.get('text') or json.dumps(v, ensure_ascii=False)
    return str(v)


def log(con, rid, role, task, before, after):
    con.execute(
        'insert or replace into audit_log(record_id, table_name, change_type, before_summary,'
        ' after_summary, role, task, changed_at, basis) values(?,?,?,?,?,?,?,?,?)',
        (rid, 'multi', 'BACKFILL', before[:300], after[:300], role, task, TS,
         '05杨炒锅回填 staging（backfill_20261214.py）'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    con = sqlite3.connect(DB, timeout=30)
    con.row_factory = sqlite3.Row
    report = {}

    # ---------- 01 标讯入库 ----------
    td = load(os.path.join(WORK, '01', 'staging_tenders.json'))
    n_inq_ins = n_inq_skip = 0
    if td:
        before = con.execute('select count(*), max(pub) from v37_inquiry').fetchone()
        for it in td:
            if it.get('expired'):
                continue            # 过期公告不入有效台账
            if str(it.get('verify_state', '')).startswith('无法核验'):
                continue            # 没核到原文的不入库
            note = str(it.get('note') or '')
            if '淘汰：' in note or '淘汰候选' in note:
                n_inq_skip += 1
                continue            # 01 判定淘汰/边缘的，尊重判研结果，不入有效台账
            inq_id = it.get('inq_id') or ''
            if not inq_id:
                n_inq_skip += 1
                continue
            pub = str(it.get('pub') or '')[:19]
            remark = '｜'.join(x for x in [
                str(it.get('verify_state') or ''),
                str(it.get('evidence_snippet') or '')[:120],
                ('原文 ' + str(it.get('source_url'))) if it.get('source_url') else '',
            ] if x)
            con.execute(
                'insert or replace into v37_inquiry(inq_id,no,name,buyer,province,city,pub,deadline,'
                'days_left,src,budget,address,contact,phone,remark,paper_flag,paper_kind,cat_key,status)'
                ' values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (inq_id, '', it.get('name') or '', it.get('buyer') or '',
                 it.get('province') or '', it.get('city') or '', pub,
                 str(it.get('deadline') or ''), days_left(it.get('deadline')),
                 'web核验', float(it.get('budget') or 0), '',
                 '', '',                       # 隐私：联系人与电话一律不入库
                 remark, 1 if it.get('paper_flag') else 0,
                 it.get('paper_kind') or '', it.get('cat_key') or '其他',
                 '进行中'))
            n_inq_ins += 1
        after = con.execute('select count(*), max(pub) from v37_inquiry').fetchone()
        report['01_inquiry'] = {'inserted': n_inq_ins, 'skipped': n_inq_skip,
                                'before': [before[0], before[1]], 'after': [after[0], after[1]]}
        log(con, 'BF-01-20261214', '01杨炒面', '标讯台账回填 v37_inquiry',
            '库内 %d 行，max(pub)=%s' % (before[0], before[1]),
            '入库 %d 条有效标讯，max(pub)=%s' % (n_inq_ins, after[1]))

    # ---------- 02 客户画像回填 ----------
    cd = load(os.path.join(WORK, '02', 'staging_customers.json'))
    n_cust = 0
    if cd:
        for it in cd:
            cid = it.get('cust_id')
            if not cid:
                continue
            row = con.execute('select research_status from customers where cust_id=?', (cid,)).fetchone()
            if not row:
                continue
            hyp = j(it.get('demand_hypotheses'))
            con.execute(
                'update customers set research_status=?, demand_hypothesis=?, evidence_level=?,'
                ' updated_at=?, note=? where cust_id=?',
                (it.get('research_conclusion') or row['research_status'], hyp[:600],
                 it.get('evidence_level') or '', TS,
                 ('20261214 02杨炒粉画像｜%s｜%s' % (it.get('research_conclusion') or '',
                                                (it.get('research_reason') or '')[:160])),
                 cid))
            con.execute(
                'update customer_profile set hypothesis_note=?, research_date=?, evidence_level=?,'
                ' verify_status=? where cust_id=?',
                (hyp[:600], TS[:10], it.get('evidence_level') or '', '已研究-内部数据', cid))
            n_cust += 1
        report['02_customers'] = n_cust
        log(con, 'BF-02-20261214', '02杨炒粉', '客户画像回填 customers.research_status',
            '未研究/待建档 67 户', '回填 %d 户画像结论与需求假设' % n_cust)

    # ---------- 03 行动卡策略回填 ----------
    kd = load(os.path.join(WORK, '03', 'staging_cards.json'))
    n_card = 0
    if kd:
        for it in kd:
            cid = it.get('card_id')
            if not cid:
                continue
            con.execute(
                'update action_cards set entry=?, product_direction=?, questions=?, next_action=?,'
                ' expect_result=?, exit_condition=?, risk=?, updated_at=? where card_id=?',
                (j(it.get('entry'))[:800], j(it.get('product_direction'))[:600],
                 j(it.get('questions'))[:600],
                 ('%s（截止 %s）' % (j(it.get('next_action')), it.get('due_date') or ''))[:600],
                 j(it.get('expect_result'))[:400], j(it.get('exit_condition'))[:400],
                 j(it.get('risk'))[:400], TS, cid))
            n_card += 1
        report['03_cards'] = n_card
        log(con, 'BF-03-20261214', '03杨炒饼', '行动卡切入点回填 action_cards.entry',
            '10 张卡 entry 全空', '回填 %d 张卡的切入点/产品方向/首触动作' % n_card)

    # ---------- 04 交付风险 ----------
    dd = load(os.path.join(WORK, '04', 'staging_delivery.json'))
    n_alert = 0
    if dd:
        out = os.path.join(ROOT, 'data', 'delivery_risk_20261214.json')
        if not a.dry_run:
            with open(out, 'w', encoding='utf-8') as f:
                json.dump(dd, f, ensure_ascii=False, indent=1)
        for i, h in enumerate((dd.get('top10') or [])[:5], 1):
            aid = 'A-14-D%d' % i
            con.execute(
                'insert or replace into alerts(alert_id,type,description,source,scope,method,owner,'
                'status,ruling,created_at) values(?,?,?,?,?,?,?,?,?,?)',
                (aid, '交付风险·12月在途',
                 '订单 %s（%s）%s 元，在途 %s 天，命中 %s' % (
                     h.get('order_code'), h.get('customer'), h.get('amount'),
                     h.get('days'), h.get('hit_rules')),
                 'v37_orders period=2026-12 在途', h.get('proj') or h.get('sku') or '',
                 '按 R1-R5 规则打分，Top10 金额×逾期加权', '04杨炒蛋',
                 '待跟进', '核验通过前不对外承诺交期', TS))
            n_alert += 1
        report['04_delivery'] = {'alerts': n_alert,
                                 'in_transit': dd.get('in_transit'),
                                 'json': out}
        log(con, 'BF-04-20261214', '04杨炒蛋', '交付风险入中台',
            '无交付风险告警', '写入 delivery_risk_20261214.json；告警 %d 条' % n_alert)

    if a.dry_run:
        con.rollback()
        print('[dry-run] 未提交')
    else:
        con.commit()
    con.close()
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())