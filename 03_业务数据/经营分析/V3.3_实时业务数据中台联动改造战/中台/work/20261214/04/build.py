# -*- coding: utf-8 -*-
import sqlite3, json, datetime, os, re
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
OUT_DIR = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/04'
AS_OF = datetime.date(2026, 12, 14)
AS_OF_S = '2026-12-14'

con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

# ---------- A. 12月在途清单 + 对账 ----------
rows = cur.execute("""
  SELECT order_code, source, cust_id, customer_name, order_date, period, amount, proj,
         channel_cat, sku, sku_num, paper_flag, paper_kind, status, status_code, batch_note
  FROM v37_orders
  WHERE period='2026-12' AND status NOT IN ('完成','已取消')
  ORDER BY amount DESC
""").fetchall()

backend = cur.execute("""
  SELECT intransit_cnt, intransit_amt, finished_cnt, finished_amt, canceled_cnt, canceled_amt, order_cnt, amt
  FROM backend_monthly WHERE period='2026-12' AND source='合计'
""").fetchone()

def cat_of(proj):
    p = proj or ''
    if '得力' in p: return '办公文教(友商·得力)'
    if '晨光' in p: return '办公文教(友商·晨光)'
    if '居家' in p: return '居家日用'
    if '户外' in p: return '户外用品'
    if '3C' in p: return '3C数码'
    if '工业品' in p: return '工业品'
    if 'TIP' in p: return '军网集采(待核)'
    if '投标' in p: return '投标专项'
    if '电信' in p: return '电信配套'
    return '其他/待核'

def code_date_mismatch(code, order_date):
    # 仅对形如 20YYMM 开头的订单编码做编码-日期比对；13/16位平台单号、100开头编码不参与
    m = re.match(r'^(20\d{2})(0[1-9]|1[0-2])', code or '')
    if not m: return False
    ym_code = m.group(1)+'-'+m.group(2)
    return ym_code != (order_date or '')[:7]

records = []
for r in rows:
    d = datetime.datetime.strptime(r['order_date'], '%Y-%m-%d').date()
    days = (AS_OF - d).days
    amt = round(r['amount'] or 0, 2)
    proj = r['proj'] or ''
    cat = cat_of(proj)
    rules = []; score = 0
    # R1 超期
    if days > 10:
        rules.append('R1超期(>10天)'); score += 3
    elif days >= 7:
        rules.append('R1临近超期(7-10天)'); score += 1
    # R2 大额
    if amt > 20000:
        rules.append('R2大额(>2万)'); score += 3
    elif amt >= 10000:
        rules.append('R2中额(1-2万)'); score += 1
    # R3 资质/授权（品牌友商或大额，且 sku_checks 全部待核验/未授权）
    brand = ('得力' in proj) or ('晨光' in proj)
    if brand or amt >= 10000:
        rules.append('R3资质/授权待核验'); score += 2
    # R4 状态/归属异常
    r4 = False
    if r['status_code'] not in ('', None):
        rules.append('R4状态码残留异常'); score += 3; r4 = True
    if r['batch_note'] and not r['batch_note'].startswith('杨帆全量批次'):
        rules.append('R4批次备注异常'); score += 3; r4 = True
    if code_date_mismatch(r['order_code'], r['order_date']):
        rules.append('R4编码日期不符待复核'); score += 3; r4 = True
    # R5 渠道风险
    if r['source'] == 'JW军网' and days >= 7:
        rules.append('R5军网渠道+在途偏长'); score += 1
    if r['source'] == 'JD京东' and amt > 20000:
        rules.append('R5京东链路大额'); score += 1

    if score >= 5: level = '高'
    elif score >= 2: level = '中'
    else: level = '低'

    # 责任岗与动作
    owners, actions = [], []
    if 'R1' in ''.join(rules):
        actions.append('催供应商并跟履约进度')
        owners.append('04杨炒蛋')
    if 'R2' in ''.join(rules):
        actions.append('大额单重点盯履约')
        owners.append('04杨炒蛋')
    if 'R3' in ''.join(rules):
        actions.append('补授权/资质核验后再承诺')
        owners.append('03杨炒饼')
    if 'R4' in ''.join(rules):
        actions.append('规格/归属复核')
        owners.append('05杨炒锅')
    if 'R5' in ''.join(rules):
        actions.append('联系客户确认交期与准入')
        owners.append('04杨炒蛋')
    if not actions:
        actions.append('常规跟单观察')
        owners.append('04杨炒蛋')
    owner = '/'.join(dict.fromkeys(owners))
    action = '；'.join(dict.fromkeys(actions))
    due = {'高':'2026-12-15','中':'2026-12-16','低':'2026-12-17'}[level]

    weight = round(amt * (1 + days/7), 2)
    records.append({
        'order_code': r['order_code'], 'customer': r['customer_name'],
        'cust_id': r['cust_id'], 'order_date': r['order_date'], 'amount': amt,
        'sku': r['sku'] or '', 'sku_num': r['sku_num'], 'source': r['source'],
        'channel_cat': r['channel_cat'] or '', 'proj': proj, 'category': cat,
        'status': r['status'], 'status_code': r['status_code'] or '', 'days': days,
        'hit_rules': rules, 'score': score, 'risk': level, 'action': action,
        'owner': owner, 'due': due, 'weight': weight,
    })

high = [x for x in records if x['risk']=='高']
mid  = [x for x in records if x['risk']=='中']
low  = [x for x in records if x['risk']=='低']
high.sort(key=lambda x: x['weight'], reverse=True)
mid.sort(key=lambda x: x['weight'], reverse=True)
top10 = sorted(records, key=lambda x: x['weight'], reverse=True)[:10]

in_cnt = len(records)
in_amt = round(sum(x['amount'] for x in records), 2)
be_cnt = backend['intransit_cnt']; be_amt = round(backend['intransit_amt'], 2)
diff_cnt = in_cnt - be_cnt
diff_amt = round(in_amt - be_amt, 2)
reconcile = {
    'backend_cnt': be_cnt, 'backend_amt': be_amt,
    'diff': {'cnt': diff_cnt, 'amt': diff_amt},
    'match': (diff_cnt == 0 and diff_amt == 0),
    'backend_finished': {'cnt': backend['finished_cnt'], 'amt': round(backend['finished_amt'],2)},
    'backend_canceled': {'cnt': backend['canceled_cnt'], 'amt': round(backend['canceled_amt'],2)},
}

# ---------- D. 授权/资质表 ----------
sku_rows = cur.execute("SELECT check_id, category, sku, admission, supply_source, stock, price, qualification, fulfill, auth_status, status, evidence FROM sku_checks").fetchall()
auth_sku = [{
    'check_id': s['check_id'], 'category': s['category'], 'sku': s['sku'],
    'admission': s['admission'], 'supply_source': s['supply_source'], 'stock': s['stock'],
    'price': s['price'], 'qualification': s['qualification'], 'fulfill': s['fulfill'],
    'auth_status': s['auth_status'], 'status': s['status'],
} for s in sku_rows]
apr_rows = cur.execute("SELECT apr_id, obj, action, status, approver, period, receipt, source FROM approvals").fetchall()
auth_apr = [{
    'apr_id': a['apr_id'], 'obj': a['obj'], 'action': a['action'], 'status': a['status'],
    'approver': a['approver'], 'period': a['period'],
} for a in apr_rows]

# ---------- E. 渠道 / 品类汇总 ----------
def agg(key):
    d = {}
    for x in records:
        k = x[key]
        d.setdefault(k, {'cnt':0,'amt':0.0})
        d[k]['cnt'] += 1
        d[k]['amt'] = round(d[k]['amt']+x['amount'],2)
    out = []
    for k,v in d.items():
        out.append({key:k, 'cnt':v['cnt'], 'amt':v['amt'],
                    'cnt_share': round(v['cnt']/in_cnt,4),
                    'amt_share': round(v['amt']/in_amt,4)})
    out.sort(key=lambda z: z['amt'], reverse=True)
    return out
by_channel = agg('source')
by_category = agg('category')

result = {
    'as_of': AS_OF_S,
    'in_transit': {'cnt': in_cnt, 'amt': in_amt},
    'reconcile_vs_backend': reconcile,
    'high': [{k:v for k,v in x.items() if k!='weight'} for x in high],
    'mid':  [{k:v for k,v in x.items() if k!='weight'} for x in mid],
    'low_count': len(low),
    'top10': [{k:v for k,v in x.items() if k!='weight'} for x in top10],
    'auth_table': {'note':'库内无独立品牌授权台账表；可查资质/授权记录仅 sku_checks 9 条（全部待核验、未授权报价/承诺）与 approvals 9 条（审批待办/待审核），无到期日字段。',
                   'sku_checks': auth_sku, 'approvals': auth_apr},
    'by_channel': by_channel,
    'by_category': by_category,
}

with open(os.path.join(OUT_DIR, 'staging_delivery.json'), 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
with open(os.path.join(OUT_DIR, '_records_all.json'), 'w', encoding='utf-8') as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

# ---------- 控制台校验 ----------
print("在途:", in_cnt, "单 /", in_amt, "元")
print("对账:", reconcile)
print("高/中/低:", len(high), len(mid), len(low))
print("\n== Top10 ==")
for x in top10:
    print(x['order_code'], x['customer'], x['amount'], 'days', x['days'], x['risk'], '/', ','.join(x['hit_rules']))
print("\n== 渠道 ==")
for z in by_channel: print(z)
print("\n== 品类 ==")
for z in by_category: print(z)

# 抽 3 单复算
print("\n== 抽样复算 ==")
for code in ['352527742245','3699255011015073','2026060101-4']:
    x = next(z for z in records if z['order_code']==code)
    raw = cur.execute("SELECT amount,status,status_code,order_date,source FROM v37_orders WHERE order_code=?",(code,)).fetchone()
    print(code, 'DB=', dict(raw), '| 脚本=', x['amount'], x['status'], x['status_code'], x['days'], x['source'])
con.close()
