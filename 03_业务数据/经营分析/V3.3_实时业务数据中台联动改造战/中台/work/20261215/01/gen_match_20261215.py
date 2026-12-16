#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""01杨炒面 · 20261215 客户×标讯匹配台账重算。

口径纪律：
- 以 cust_inq_match_20261214.json 为底稿；meta/caliber/funnel 按 12-15 台账 + 库内实读重算。
- 已有匹配条目原样继承其 dims/reason/evidence/strategy；补算在期/已过期状态与准入待核标记，
  不把「准入待核·可投0」抬成「可投」，不改 level。
- 12-15 新增标讯仅在有证据规则下加入分组；无证据一律留空并记「无匹配证据」，不虚增组数。
- 只读 ops.db，不写业务表；不碰 frontier.json / customer_strategy。
"""
import json
import os
from datetime import datetime, date

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
BASE = os.path.join(ROOT, r'data\cust_inq_match_20261214.json')
OUT = os.path.join(ROOT, r'data\cust_inq_match_20261215.json')
COLLECT = os.path.join(ROOT, r'data\inquiry_collect_20261215.json')

TODAY = date(2026, 12, 15)
DB_READ_AT = '2026-12-15 10:26:27'

base = json.load(open(BASE, encoding='utf-8'))
collect = json.load(open(COLLECT, encoding='utf-8'))
cc = collect['caliber']

# ---- 12-15 新增标讯逐条核验结论（无证据不硬配） ----
UNMATCHED_BASIS = {
    'WEB-20261210-001': '底册河南客户仅 1 户且城市未知，无驻马店属地客户；台账/v37 无办公纸品历史品类证据；geo 与 category 两维均未命中 → 无匹配证据。',
    'WEB-20261210-002': '底册无重庆属地客户；属地维未命中 → 无匹配证据。',
    'WEB-20261211-001': '底册无重庆属地客户；属地维未命中 → 无匹配证据。',
    'WEB-20261212-001': '底册河北客户在定州/石家庄/沧州/雄安，无保定属地；台账/v37 无办公纸品历史成交证据 → 无匹配证据。',
    'WEB-20261212-002': '底册江门客户 1 户（单 3/复购 2，G采通），v37 无画像、无纸品/耗材历史证据；品类与历史维不足，geo 单点不构成匹配 → 无匹配证据。',
    'WEB-20261212-003': '底册广东客户在江门/深圳/广州/珠海，无汕头属地；品类证据缺 → 无匹配证据。',
    'WEB-20261213-001': '底册北京客户历史品类归居家/3C/工业品/户外/链路，无办公纸品/耗材归类；反拍准入（框架在册/CA/SKU 在售）待核、可投 0；品类证据不足，不硬配 → 无匹配证据。',
    'WEB-20261213-002': '底册湖南客户在长沙/未知，无岳阳属地；无纸品历史证据 → 无匹配证据。',
    'WEB-20261213-003': '底册四川客户在宜宾/未知，无内江隆昌属地；品类证据缺 → 无匹配证据。',
    'WEB-20261213-004': '底册无陕西属地客户 → 无匹配证据。',
    'WEB-20261213-005': '底册无青海属地客户 → 无匹配证据。',
    'WEB-20261213-007': '底册北京客户历史品类无办公纸品/耗材归类；反拍准入（框架在册/CA/SKU 在售）待核、可投 0；品类证据不足，不硬配 → 无匹配证据。',
    'WEB-20261214-001': '底册云南客户在曲靖/未知，无昆明属地；无纸品/耗材历史证据 → 无匹配证据。',
    'WEB-20261214-002': '底册浙江客户在舟山/宁波，无杭州属地；品类证据缺 → 无匹配证据。',
    'WEB-20261214-003': '底册无贵州属地客户 → 无匹配证据。',
    'WEB-20261215-001': '反拍单准入待核（框架在册/CA/SKU 在售未核）、可投 0；底册北京客户无办公纸品/耗材历史归类，品类证据不足，不硬配 → 无匹配证据。',
    'WEB-20261215-002': '反拍单准入待核（框架在册/CA/SKU 在售未核）、可投 0；底册北京客户无办公纸品/耗材历史归类，品类证据不足，不硬配 → 无匹配证据。',
}

matched_inq = {it['inq_id'] for v in base['matches'].values() for it in v['items']}

review = []
for w in collect['web_collected']:
    iid = w['inq_id']
    if iid in matched_inq:
        continue
    review.append({
        'inq_id': iid,
        'title': w['name'],
        'buyer': w['buyer'],
        'province': w.get('province', ''),
        'city': w.get('city', ''),
        'cat_key': w.get('cat_key', ''),
        'deadline': w.get('deadline', ''),
        'deadline_type': w.get('deadline_type', ''),
        'match_state': '无匹配证据',
        'basis': UNMATCHED_BASIS.get(iid, '属地/品类/历史证据不足，不硬配 → 无匹配证据。'),
    })

# 库内（v37_inquiry）web 核验行中，不在 12-15 采集台账 web_collected 的行：
# 05 回填后库内 web 行 25 条；其中 2 条已过期、2 条与台账重复，待 05 合并去重。逐条留证，不硬配。
db_extra_rows = [
    {
        'inq_id': 'WEB-20261210-003',
        'title': '中国科学院大学2026年通用办公耗材采购项目（比选）',
        'buyer': '中国科学院大学',
        'province': '北京', 'city': '北京', 'cat_key': '办公纸品/耗材',
        'deadline': '2026-12-14 13:30', 'deadline_type': '比选截止',
        'match_state': '无匹配证据',
        'verdict': '已过期（截止日 2026-12-14 13:30 早于读取时刻）；底册北京客户历史品类无办公纸品/耗材归类，品类证据不足，不硬配。',
    },
    {
        'inq_id': 'WEB-20261213-006',
        'title': '博罗县人民医院办公用品配送服务采购项目（比选，1年按需结算）',
        'buyer': '博罗县人民医院',
        'province': '广东', 'city': '惠州·博罗', 'cat_key': '办公纸品/耗材',
        'deadline': '2026-12-14 14:40', 'deadline_type': '比选截止',
        'match_state': '无匹配证据',
        'verdict': '已过期（截止日 2026-12-14 14:40 早于读取时刻）；底册广东客户在江门/深圳/广州/珠海，无惠州博罗属地；品类证据缺，不硬配。',
    },
    {
        'inq_id': 'WEB-20261214-001',
        'title': '驻马店市级复印纸集中采购（A4/A3复印纸分包公开招标）',
        'buyer': '驻马店市行政事业单位国有资产事务中心',
        'province': '河南', 'city': '驻马店', 'cat_key': '办公纸品/耗材',
        'deadline': '2026-12-24 09:00', 'deadline_type': '投标截止',
        'match_state': '无匹配证据',
        'verdict': '与 WEB-20261210-001 同采购单位同项目，重复行；待 05 按 URL+单位+项目名合并并保留最早编号。匹配结论沿用 1210-001：无匹配证据。',
    },
    {
        'inq_id': 'WEB-20261214-003',
        'title': '中国科学院大学2026年通用办公耗材采购项目（比选）',
        'buyer': '中国科学院大学',
        'province': '北京', 'city': '北京', 'cat_key': '办公纸品/耗材',
        'deadline': '2026-12-14 13:30', 'deadline_type': '比选截止',
        'match_state': '无匹配证据',
        'verdict': '与 WEB-20261210-003 重复行；待 05 合并。匹配结论沿用 1210-003：已过期、无匹配证据。',
    },
]

# ---- 截止日状态补算（不改 level、不改可投判断） ----
def deadline_status(dl):
    if not dl:
        return '未知', False
    try:
        d = datetime.strptime(dl[:10], '%Y-%m-%d').date()
    except Exception:
        return '未知', False
    if d < TODAY:
        return '已过期', True
    if d == TODAY:
        try:
            t = datetime.strptime(dl[11:16], '%H:%M').time()
            now_t = datetime.strptime(DB_READ_AT[11:16], '%H:%M').time()
            if t < now_t:
                return '已截止', True
        except Exception:
            pass
        return '在期', False
    return '在期', False

for cust, grp in base['matches'].items():
    for it in grp['items']:
        status, expired = deadline_status(it.get('deadline', ''))
        it['status'] = status
        it['expired'] = expired
        # 准入/门槛待核标记：所有匹配条目均未完成资质/授权/供货核验，不构成可投判断
        it['admission'] = '门槛待核：资质/授权/供货能力未核，不构成可投或成交判断'
        it['investable'] = False

# ---- funnel 重算 ----
groups = base['matches']
m1 = sum(1 for v in groups.values() if any(i['level'] == 'M1' for i in v['items']))
m2 = sum(1 for v in groups.values() if v['items'] and not any(i['level'] == 'M1' for i in v['items']))
no_ev = sum(1 for v in groups.values() if not v['items'])
items_m1 = sum(1 for v in groups.values() for i in v['items'] if i['level'] == 'M1')
items_m2 = sum(1 for v in groups.values() for i in v['items'] if i['level'] == 'M2')
web_items = sum(1 for v in groups.values() for i in v['items'] if i['source'] == 'web')

funnel = {
    'customers_total': len(groups),
    'matched_m1': m1,
    'weak_m2': m2,
    'no_evidence': no_ev,
    'items_m1': items_m1,
    'items_m2': items_m2,
    'existing_items': 0,
    'web_items': web_items,
    'web_unmatched': base['funnel'].get('web_unmatched', []),
    'review_20261215': review,
    'db_extra_rows': db_extra_rows,
    'review_note': '20261215 采集台账联网有效标讯中，除继承的 7 组 8 条匹配外，其余 %d 条逐条核验后均无匹配证据；库内另 4 条 web 行（2 过期 + 2 重复，待 05 合并）见 db_extra_rows；未新增分组、未虚增条数。' % len(review),
}

# ---- caliber 重算（12-15 台账 + 库内实读） ----
caliber = {
    'inquiry_total': 766,
    'inquiry_total_note': 'v37_inquiry 库内实读 %s = crcc 741 + web核验 25；12-15 采集台账（08:58 快照）记 db_all_total=%d，库内总数经 05 回填后为 766，差异与 4 条非台账 web 行（2 过期 + 2 重复）列待 05 合并核对，本轮不改库。' % (DB_READ_AT, cc['db_all_total']),
    'excluded_zhongtie': 741,
    'excluded_zhongtie_note': 'src=crcc 中铁建/工程局预购比价与工程物资标段，整体 M0，不进客户分组 Top5。',
    'existing_filtered': cc['total'],
    'existing_valid': cc['existing_valid'],
    'existing_expired': cc['existing_expired'],
    'residual_tiejian': 83,
    'residual_tiejian_note': '沿用 1214 口径：crcc 标段中除 170 过滤集外的工程局/ TieJian 标段；本轮未重跑过滤，标注继承。',
    'db_web_rows': 25,
    'db_web_rows_note': '库内 web 核验行 25 条；其中 21 条与采集台账 web_collected 对应，另 4 条见 funnel.db_extra_rows（2 已过期、2 重复待合并）。',
    'web_collected_verified': cc['web_valid'],
    'web_expired': cc['web_expired'],
    'web_new_today': cc['web_new_today'],
    'web_leads': cc['leads'],
    'lead_layer_not_counted': True,
    'public_inquiry_count': cc['total'] + cc['web_valid'],
    'alternative_filtered': 87,
    'db_read_at': DB_READ_AT,
    'note': '公开标讯=相关性过滤集 170 + 联网已核验 21；线索层 4 不计入；与台账/v37/后台三套业绩口径不相加、不互算同比。',
    'existing_m0_note': '现有 170 条 existing_filtered（src=crcc）为中铁建/工程局预购比价单与工程物资标段，与我方五品类无直接匹配证据；本轮统一记 M0，不进入任何客户分组 Top5。',
    'v37_match_note': 'v37_match 现有 20 条全为 M0，不进任何 Top5。',
}

meta = {
    'generated_at': '2026-12-15',
    'owner': '杨帆',
    'basis': '12-15 采集台账（existing_filtered 170 + web_valid 21；web_leads 4 线索层不计入）+ roster 96 户 + 1214 匹配底稿；三态分离（事实/推断/待核实）',
    'read_only_db': True,
    'warnings': ['库内 inquiry 总数经 05 回填后实读 766（crcc 741 + web核验 25），台账 08:58 快照记 762；4 条非台账 web 行（2 过期 + 2 重复）待 05 合并去重，本轮不改库。',
                 '12-12 至 12-15 订单未取数（v37_orders max order_date=2026-12-11），历史体量以台账/v37 既有记录为准。'],
    'baseline_date': '2026-12-15',
    'inherited_from': 'cust_inq_match_20261214.json',
    'refresh_note': '本轮动作：①按 12-15 台账与库内实读（%s）重算 caliber/funnel；②继承 1214 底稿 96 组与 7 组 8 条匹配，逐条补算在期/已过期/已截止状态与门槛待核标记，level 不抬档、可投记 false；③对台账联网 21 条逐条核验，除继承匹配外 %d 条均无匹配证据；库内另 4 条 web 行（2 过期 + 2 重复）见 db_extra_rows，均无匹配证据。仍继承项：客户底册 96 户分组、dims/reason/strategy 文本、170 条 CRCC 工程标段整体 M0 结论；本轮未补采、未外联、未报价、未投标。' % (DB_READ_AT, len(review)),
    'deadline_aligned_at': '2026-12-15',
    'deadline_fixed_count': 0,
}

out = {
    'meta': meta,
    'caliber': caliber,
    'funnel': funnel,
    'matches': groups,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 复算回传
print('customers:', len(groups))
print('state: M1=%d M2=%d 无证据=%d' % (m1, m2, no_ev))
print('items: M1=%d M2=%d web=%d' % (items_m1, items_m2, web_items))
print('review unmatched:', len(review))
exp = [(c, i['inq_id'], i['status']) for c, v in groups.items() for i in v['items'] if i['expired']]
print('expired/closed:', exp)
print('out:', OUT)
