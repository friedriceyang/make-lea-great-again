#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20261211 商机台账刷新（01杨炒面采集 → 05杨炒锅回填口径）。

口径纪律：
- 只读 ops.db 与上一版台账，不回写业务表；联系人/电话不进看板字段。
- 存量询比 / 上一版 web 条目按基准日 2026-12-11 重算剩余天数与过期标记。
- web_new 仅含本轮回原文核验通过的条目；leads 为线索层，不计入商机数。
- 无有效新增写 0 条，不复制旧闻；公告未列资质记待核，不记符合。
"""
import json, os, re, sqlite3
from datetime import datetime

# 中台根：优先 MLGA_ROOT，否则从本文件位置推导（scripts/ 的上一级）
ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = ROOT + r'\data'
DB = DATA + r'\ops.db'
DATE_STR = '20261211'
TODAY = '2026-12-11'
NOW = datetime.now()


def parse_dt(s):
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


def latest(prefix):
    cand = []
    for fn in os.listdir(DATA):
        m = re.match(prefix + r'_(\d{8})\.json$', fn)
        if m and 'draft' not in fn:
            cand.append((m.group(1), fn))
    cand.sort()
    return os.path.join(DATA, cand[-1][1]) if cand else None


prev = json.load(open(latest('inquiry_collect'), encoding='utf-8'))
print('继承上一版:', os.path.basename(latest('inquiry_collect')))

con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
db_rows = {r['inq_id']: dict(r) for r in con.execute("SELECT * FROM v37_inquiry")}
con.close()

# ---------- 1. 存量询比：继承上一版口径，基准日重算 ----------
existing_valid, existing_expired = [], []
for q in prev.get('existing_filtered', []):
    src = db_rows.get(q['inq_id'], q)
    dl = src.get('deadline') or q.get('deadline')
    dt = parse_dt(dl)
    days_left = (dt - datetime.strptime(TODAY, '%Y-%m-%d')).days if dt else None
    expired = bool(dt and dt < NOW)
    row = dict(q)
    row.update({
        'province': src.get('province') or q.get('province') or '未知',
        'buyer': src.get('buyer') or q.get('buyer') or '未知采购单位',
        'pub': src.get('pub') or q.get('pub') or '',
        'deadline': dl or '',
        'days_left': days_left if days_left is not None else q.get('days_left'),
        'budget': src.get('budget') or q.get('budget') or 0,
        'cat_key': src.get('cat_key') or q.get('cat_key') or '其他',
        'status': src.get('status') or q.get('status') or '进行中',
        'expired': expired,
        'contact': '', 'phone': '',
    })
    (existing_expired if expired else existing_valid).append(row)

# ---------- 2. 上一版 web 条目：按今日基准分流 ----------
web_valid, web_expired = [], []
for q in prev.get('web_collected', []) + prev.get('web_expired', []):
    dt = parse_dt(q.get('deadline'))
    row = dict(q)
    row['expired'] = bool(dt and dt < NOW)
    (web_expired if row['expired'] else web_valid).append(row)

# ---------- 3. 本轮回原文核验新增（全国盘，公开来源） ----------
web_new = [
    {
        'inq_id': 'WEB-' + DATE_STR + '-001',
        'name': '重庆工商大学复印纸采购项目（框架协议二次竞价，A4/B4/A3 三包）',
        'buyer': '重庆工商大学',
        'province': '重庆', 'city': '重庆',
        'pub': '2026-12-10', 'deadline': '2026-12-16 11:00',
        'deadline_type': '报价截止',
        'budget': 480000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（重庆分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261210_27854817.htm',
        'collected_at': TODAY + ' 08:40',
        'verify_state': '已核验',
        'remark': '项目号CQS26A07035、竞价号4154277032624129；二次竞价（单轮一次性报价）；包1 A4 80g 7200包、单价限价25元、包限180,000元；包2 B4 80g 8000包、单价限价36元、包限288,000元；包3 A3 80g 200包、单价限价50元、包限10,000元；获取文件2026-12-16；报价2026-12-16 09:00~11:00；交货2026-12-31前；资格：须为重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限；不接受联合体未在公告列明，不臆断；LEA是否入围框架协议、是否具备代理权限待核，不记可投。',
        'deadline_unknown': False, 'expired': False,
    },
]
web_valid.extend(web_new)

# ---------- 4. 线索层：继承 + 本轮新增（不计商机数） ----------
leads = list(prev.get('web_leads', []))
leads += [
    {
        'inq_id': 'LEAD-' + DATE_STR + '-001',
        'name': '江西省公共资源交易集团2026年日化清洁用品及厨房物资供应商库补充征集',
        'buyer': '江西省公共资源交易集团',
        'province': '江西', 'city': '南昌',
        'pub': '2026-12-02', 'deadline': '2026-12-14 17:00',
        'deadline_type': '入库申请截止',
        'budget': 0.0,
        'cat_key': '居家日用/劳保',
        'source_platform': '江西省公共资源交易集团官网',
        'source_url': 'https://www.jxggzyjy.cn/tzgg/005001/20261202/89af4bc0-57f3-41d8-a82f-9841e525aa5b.html',
        'collected_at': TODAY + ' 08:40',
        'verify_state': '线索·待核',
        'remark': '供应商库补充征集（非具体采购订单）；申请截止2026-12-14 17:00；品类为日化清洁/清洁器具/厨房物资，与我方纸品/办公耗材目录匹配度待核；线索层不计入商机数。',
    },
    {
        'inq_id': 'LEAD-' + DATE_STR + '-002',
        'name': '贵州医科大学采购一批办公设备及耗材竞价公告',
        'buyer': '贵州医科大学',
        'province': '贵州', 'city': '贵阳',
        'pub': '2026-12-09', 'deadline': '2026-12-14 18:00',
        'deadline_type': '报价截止',
        'budget': 0.0,
        'cat_key': '3C数码/办公耗材',
        'source_platform': '采招网（商业聚合·非官方原文，待找官方源核验）',
        'source_url': 'https://m.bidcenter.com.cn/news-1-458624347.html',
        'collected_at': TODAY + ' 08:40',
        'verify_state': '线索·待核',
        'remark': '聚合平台条目，报价2026-12-09 08:07~2026-12-14 18:00；项目编号/预算/资格在聚合页打码，未取得官方公告正文，暂不进有效清单；需回官方或高校采购平台核验后再定级。',
    },
]

collect_doc = {
    'meta': {
        'generated_at': TODAY,
        'owner': '杨帆',
        'baseline_date': TODAY,
        'scope': '全国盘；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件、框架协议',
        'note': '存量询比继承上一版过滤口径并按基准日重算；web 条目回原文核验；线索层不计入商机数；未写 ops.db',
        'inherited_from': os.path.basename(latest('inquiry_collect')),
    },
    'caliber': {
        'total': len(existing_valid) + len(existing_expired),
        'existing_valid': len(existing_valid),
        'existing_expired': len(existing_expired),
        'web_valid': len(web_valid),
        'web_expired': len(web_expired),
        'web_new_today': len(web_new),
        'leads': len(leads),
    },
    'existing_filtered': existing_valid + existing_expired,
    'existing_valid': existing_valid,
    'existing_expired': existing_expired,
    'web_collected': web_valid,
    'web_expired': web_expired,
    'web_leads': leads,
}

out_collect = os.path.join(DATA, 'inquiry_collect_' + DATE_STR + '.json')
json.dump(collect_doc, open(out_collect, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('写出:', os.path.basename(out_collect),
      '| 存量有效', len(existing_valid), '存量过期', len(existing_expired),
      '| web有效', len(web_valid), 'web过期', len(web_expired),
      '| 线索', len(leads))

# ---------- 5. 客户匹配台账：继承上一版，仅刷新 meta ----------
prev_match = latest('cust_inq_match')
if prev_match and os.path.exists(prev_match):
    mdoc = json.load(open(prev_match, encoding='utf-8'))
    mdoc.setdefault('meta', {})
    mdoc['meta']['generated_at'] = TODAY
    mdoc['meta']['baseline_date'] = TODAY
    mdoc['meta']['inherited_from'] = os.path.basename(prev_match)
    mdoc['meta']['refresh_note'] = '本轮无新增客户研究输入，匹配分组沿用 20261203 台账；已过期标讯在商机视图按过期标记展示。'
    out_match = os.path.join(DATA, 'cust_inq_match_' + DATE_STR + '.json')
    json.dump(mdoc, open(out_match, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('写出:', os.path.basename(out_match))
