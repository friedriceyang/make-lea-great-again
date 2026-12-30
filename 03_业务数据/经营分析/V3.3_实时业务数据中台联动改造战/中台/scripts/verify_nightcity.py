#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
看板验收闸（真闸门：失败即 exit 2，发布链路据此判定成败）

2026-12-14 改版：原版只 print 不判死，等于没有闸。现在四项硬断言：
  G1 注入完整性：模板占位符必须全部替换干净
  G2 隐私：页面不得出现手机号/联系人字段
  G3 新鲜度：数据源超 SLA 的模块，页面必须有对应 STALE 红条；未超期的不得误标
  G4 口径：净额 = 正向 + 红冲；三套口径 can_sum 必须为 false，且无未登记复合数字
G5 上屏：agent_tasks 当日任务卡必须全进快照与页面（防写了不显示）

退出码：0 全过；2 有 FAIL（明细打印在 stdout）
"""
import argparse
import json, os, re, sys
from pathlib import Path

_ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NC = os.path.join(_ROOT, 'nightcity')
DB = os.path.join(_ROOT, 'data', 'ops.db')
HTML = os.path.join(NC, 'dist', 'index.html')
D = json.load(open(os.path.join(NC, 'data', 'snapshot.json'), encoding='utf-8'))
FY = json.load(open(os.path.join(NC, 'data', 'fy.json'), encoding='utf-8'))
html = open(HTML, encoding='utf-8').read()

parser = argparse.ArgumentParser()
parser.add_argument("--published-task", help="仅验收刚发布的任务，不能代替七岗日终验收")
task_id = parser.parse_args().published_task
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

# 与库直算比对 + 口径分叉登记（2026-12-14 已核清：全表行金额是重复计数，去重整单额才是业绩）
try:
    import sqlite3
    con = sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro', uri=True, timeout=10)
    row_amt = con.execute('select row_amt from v_src_v37_rows').fetchone()[0]
    neg = con.execute('select negative from v_src_orders_neg').fetchone()[0]
    dedup = con.execute('select round(sum(a),2) from (select amount a from v37_orders '
                        'group by order_code)').fetchone()[0]
    con.close()

    # G4-1 去重整单额必须与 FY 正向完全一致（差 >0.01 必须登记 fy_net_gap）
    gap = abs(round(dedup - FY['positive'], 2))
    gap_m = [m for m in metrics if m['id'] == 'fy_net_gap']
    if gap > 0.01:
        ok('G4 口径分叉已登记', bool(gap_m),
           '去重整单额与 FY 正向差 %s，metrics 未登记 fy_net_gap' % gap)
    else:
        ok('G4 去重整单额与 FY 正向一致', not gap_m,
           '差为 0 却仍登记 fy_net_gap')

    # G4-2 全表行金额必须标为重复计数，且必须与去重额并存展示（防止有人拿去做业绩）
    row_m = [m for m in metrics if m['id'] == 'v37_row_amt']
    dedup_m = [m for m in metrics if m['id'] == 'orders_dedup_amt']
    ok('G4 全表行金额标重复计数', bool(row_m) and row_m[0].get('redundant') is True,
       'v37_row_amt 未标 redundant=true')
    ok('G4 去重整单额已登记', bool(dedup_m) and abs(dedup_m[0]['value'] - dedup) < 0.01,
       'orders_dedup_amt 缺失或与库不符')
    # 分别对照数据库的两套口径。新增多行订单会改变差额，不能写死历史常量。
    gap_rows = round(row_amt - dedup, 2)
    dashboard_gap = round(row_m[0]['value'] - dedup_m[0]['value'], 2) if row_m and dedup_m else None
    ok('G4 重复差额可复算', bool(row_m) and abs(row_m[0]['value'] - row_amt) < 0.01
       and dashboard_gap == gap_rows, '页面差额 %s，库内差额 %s' % (dashboard_gap, gap_rows))

    ok('G4 红冲来源可追溯', abs((neg or 0) - FY['negative']) < 0.01,
       '视图红冲 %s vs 页面 %s' % (neg, FY['negative']))
except Exception as e:
    ok('G4 与库比对', False, '查询失败 %s' % e)

# G5 上屏完整性：agent_tasks 表里的任务卡必须真的进了快照与页面
# 2026-12-14 新增：此前 build 只读 audit_log，任务卡写进表却不进快照，看板看不到六岗动作
try:
    import sqlite3 as _sq
    _c = _sq.connect(Path(DB).resolve().as_uri()+'?mode=ro', uri=True)
    _c.row_factory = _sq.Row
    _today = (D['meta'].get('generated_at') or '')[:10]
    _rows = _c.execute("""select task_id, role, title, status, updated_at from agent_tasks
                          where date(updated_at)=? order by updated_at""", (_today,)).fetchall()
    _c.close()
    _tb = D.get('task_board') or {}
    _flat = {(x['id'], x['role'], x['title'], x['status']) for x in (D.get('tasks') or [])}
    _miss = []
    for _r in _rows:
        _role = (_r['role'] or '').split('/')[0]
        if (_r['task_id'], _role, _r['title'], _r['status']) not in _flat:
            _miss.append('%s/%s' % (_role, _r['title'][:14]))
    ok('G5 当日任务卡全部上屏', not _miss,
       '未进快照 %d 条：%s' % (len(_miss), _miss[:3]))

    _cnt = {}
    for _r in _rows:
        _role = (_r['role'] or '').split('/')[0]
        _cnt[_role] = _cnt.get(_role, 0) + 1
    _bad = [k for k, v in _cnt.items() if (_tb.get(k) or {}).get('today_n') != v]
    ok('G5 今日条数与库一致', not _bad,
       '不一致：%s' % [(k, _cnt[k], (_tb.get(k) or {}).get('today_n')) for k in _bad[:3]])

    ok('G5 页面含任务卡渲染', ('task_board' in html) and ('今日有动作' in html),
       '前端未渲染任务卡面板')
    ok('G5 快照含当日标记', D.get('tasks_today') == _today,
       'tasks_today=%r 与 generated_at 日期不符' % D.get('tasks_today'))
except Exception as e:
    ok('G5 上屏完整性', False, '查询失败 %s' % e)

# G6 数字对账：任务卡声明的数量必须与它指向的产物对得上（v2.5.0 加）
# 为什么单列一组：G5 只能证明「卡上屏了」，证明不了「卡上写的是真的」。
# 旧闸门查「有没有数字」，写「完成 999999 条」也过；G6 到产物里数一遍，对不上就红。
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import reconcile_tasks as RT  # noqa: E402
    _items = RT.reconcile(_today.replace('-', ''))
    _nf = [i for i in _items if i['verdict'] == 'FAIL']
    _nm = [i for i in _items if i['verdict'] == 'MISMATCH']
    _np = [i for i in _items if i['verdict'] == 'PASS']
    if task_id:
        selected = [i for i in _items if i["task_id"] == task_id]
        ok("G6 本岗任务卡已进入快照且通过对账检查",
           len(selected) == 1 and selected[0]["verdict"] in ("PASS", "WARN")
           and any(x.get("id") == task_id for x in D.get("tasks", [])),
           "指定任务未找到、未上屏或产物核验失败")
        if selected and selected[0]["verdict"] == "WARN":
            print("待人工核验", selected[0]["detail"])
    else:
        _codes = {i["role"][:2] for i in _items if i.get("role")}
        _pending = [i for i in _items if i["verdict"] == "WARN"]
        for i in _pending:
            print("待人工核验", i["role"], i["detail"])
        ok('G6 最新卡无产物缺失或解析失败', not _nf, '缺失或无效 %d 张' % len(_nf))
        ok('G6 可复算数量一致', not _nm, '数量不一致 %d 张' % len(_nm))
        ok('G6 对账覆盖七岗', set('%02d' % i for i in range(7)) <= _codes,
           '只对账到 %d 张（精确复算 %d）' % (len(_items), len(_np)))
        ok('G6 至少一张做过精确对账', bool(_np), '未找到数量复算通过的任务')
except Exception as e:
    ok('G6 数字对账', False, '对账失败 %s' % e)

# G7 每日推送：首页模块的数据与页面渲染必须同源
try:
    _dp = D.get('daily_push') or {}
    _items = _dp.get('items') or []
    ok('G7 每日推送有数据', len(_items) >= 1, 'daily_push.items 为空')
    if _items:
        _x = _items[0]
        _d = str(_x.get('date') or '')
        ok('G7 最新期日期可识别', bool(re.match(r'^\d{4}-\d{2}-\d{2}$', _d)), 'date=%r' % _d)
        ok('G7 标题/摘要/正文齐全',
           bool(_x.get('title')) and bool(_x.get('summary')) and len(_x.get('body_html') or '') > 100,
           'title/summary/body_html 缺失')
        ok('G7 检验题为 3 道', len(_x.get('questions') or []) == 3,
           '实际 %d 道' % len(_x.get('questions') or []))
        ok('G7 参考来源含可验证链接',
           any(str(r.get('url') or '').startswith('http') for r in (_x.get('references') or [])),
           'references 无 http 链接')
        ok('G7 首页含每日推送模块',
           ('每日推送' in html) and ('dp-open' in html) and (_x.get('title') or '') in html,
           '页面未渲染每日推送或最新标题未注入')
except Exception as e:
    ok('G7 每日推送', False, '检查失败 %s' % e)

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
if task_id:
    print("本岗技术检查通过。尚未执行七岗总验收。")
else:
    print("七岗技术检查通过，待人工核验 %d 张" % len(_pending))
