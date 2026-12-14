#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
看板验收闸（真闸门：失败即 exit 2，发布链路据此判定成败）

2026-12-14 改版：原版只 print 不判死，等于没有闸。现在四项硬断言：
  G1 注入完整性：模板占位符必须全部替换干净
  G2 隐私：页面不得出现手机号/联系人字段
  G3 新鲜度：数据源超 SLA 的模块，页面必须有对应 STALE 红条；未超期的不得误标
  G4 口径：净额 = 正向 + 红冲；三套口径 can_sum 必须为 false，且无未登记复合数字

退出码：0 全过；2 有 FAIL（明细打印在 stdout）
"""
import json, os, re, sys

_ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NC = os.path.join(_ROOT, 'nightcity')
DB = os.path.join(_ROOT, 'data', 'ops.db')
HTML = os.path.join(NC, 'dist', 'index.html')
D = json.load(open(os.path.join(NC, 'data', 'snapshot.json'), encoding='utf-8'))
FY = json.load(open(os.path.join(NC, 'data', 'fy.json'), encoding='utf-8'))
html = open(HTML, encoding='utf-8').read()

fails, checks = [], []


def ok(name, cond, detail=''):
    checks.append((name, 'PASS' if cond else 'FAIL', detail))
    if not cond:
        fails.append('%s %s' % (name, detail))


# G1 注入完整性
for ph in ('__D__', '__FY__', '__MAP__', '__STALEBAR__'):
    ok('G1 占位符 %s 已替换' % ph, ph not in html, '残留 %s' % ph)

# G2 隐私（只抓结构化字段，不误伤正文里的"不展示标讯联系人与电话"这类说明）
phones = re.findall(r'(?<!\d)1[3-9]\d{9}(?!\d)', html)
ok('G2 页面无独立手机号', not phones, '发现 %d 处：%s' % (len(phones), phones[:3]))
for fld in ('"contact"', '"phone"'):
    ok('G2 无字段 %s' % fld, fld not in html, '出现 ' + fld)
for pat in ('"联系人"\\s*[:：]', '"联系电话"\\s*[:：]', '"phone_mobile"', '"mobile"\\s*[:：]'):
    ok('G2 无键值 %s' % pat, not re.search(pat, html), '出现结构化值')
ok('G2 feed 无 contact/phone',
   all('contact' not in f and 'phone' not in f for f in D['feed']), 'feed 含隐私键')

# G3 新鲜度：stale 必红、未 stale 不得误标
fresh = D.get('freshness', {})
ok('G3 快照含 freshness', bool(fresh.get('modules')), '缺少 freshness.modules')
marker = re.search(r'id="stale-bar" data-stale="([^"]*)"', html)
marked = [m for m in (marker.group(1).split(',') if marker else []) if m]
for m in fresh.get('modules', []):
    mod, stale = m['module'], bool(m['stale'])
    if stale:
        ok('G3 %s 超期必标红' % m['label'], mod in marked,
           '%s 已 %s 天未更新，页面未标 STALE' % (m['label'], m['age_days']))
    else:
        ok('G3 %s 未超期不误标' % m['label'], mod not in marked,
           '%s 未超期却被标 STALE' % m['label'])

# G4 口径
ok('G4 净额=正向+红冲', abs(FY['net'] - (FY['positive'] + FY['negative'])) < 0.01,
   'net %s != %s+%s' % (FY['net'], FY['positive'], FY['negative']))
metrics = D.get('metrics', [])
ok('G4 口径注册表存在', len(metrics) >= 3, '仅 %d 条' % len(metrics))
for m in metrics:
    ok('G4 %s 禁相加' % m['id'], m.get('can_sum') is False,
       '%s 未标 can_sum=false，存在被合计风险' % m['id'])
policy = D.get('metrics_policy', {})
ok('G4 无授权合计项', not policy.get('allow_sum'), 'allow_sum 非空：%s' % policy.get('allow_sum'))
ok('G4 KPI 无复合数字', 'composite' not in D.get('kpi', {}), 'KPI 出现未登记 composite')

# 与库直算比对 + 口径分叉登记（v37 行金额与 FY 正向聚合不打通时，必须显式写明差额）
try:
    import sqlite3
    con = sqlite3.connect(DB, timeout=10)
    row_amt = con.execute('select row_amt from v_src_v37_rows').fetchone()[0]
    neg = con.execute('select negative from v_src_orders_neg').fetchone()[0]
    con.close()
    gap = abs(round(row_amt - FY['positive'], 2))
    if gap > 0.01:
        gap_m = [m for m in metrics if m['id'] == 'fy_net_gap']
        ok('G4 已知差额已登记', bool(gap_m),
           'v37 行金额与 FY 正向差 %s，metrics 未登记 fy_net_gap' % gap)
        if gap_m:
            ok('G4 差额标待核', gap_m[0].get('open') is True and gap_m[0].get('can_sum') is False,
               'fy_net_gap 未标 open/can_sum=false')
    else:
        ok('G4 差额已归零', not any(m['id'] == 'fy_net_gap' for m in metrics),
           '差额为 0 却仍登记 fy_net_gap')
    ok('G4 红冲来源可追溯', abs((neg or 0) - FY['negative']) < 0.01,
       '视图红冲 %s vs 页面 %s' % (neg, FY['negative']))
except Exception as e:
    ok('G4 与库比对', False, '查询失败 %s' % e)

# 汇总
for name, st, detail in checks:
    print('%-5s %s %s' % (st, name, ('— ' + detail) if (st == 'FAIL' and detail) else ''))
print('\nsize %d bytes | modules stale %d/%d | metrics %d | checks %d' % (
    len(html), fresh.get('stale_count', 0), len(fresh.get('modules', [])),
    len(metrics), len(checks)))

if fails:
    print('\n验收未通过（%d 项）:' % len(fails))
    for f in fails:
        print('  FAIL ' + f)
    sys.exit(2)
print('\n验收通过：%d 项全 PASS' % len(checks))
