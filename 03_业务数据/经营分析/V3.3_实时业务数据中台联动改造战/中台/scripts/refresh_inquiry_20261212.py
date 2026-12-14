#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20261212 商机台账刷新（01杨炒面采集 → 05杨炒锅回填口径）。

口径纪律：
- 只读 ops.db 与上一版台账，不回写业务表；联系人/电话不进看板字段。
- 存量询比 / 上一版 web 条目按基准日 2026-12-12 重算剩余天数与过期标记。
- web_new 仅含本轮回原文核验通过的条目；leads 为线索层，不计入商机数。
- 无有效新增写 0 条，不复制旧闻；公告未列资质记待核，不记符合。
"""
import json, os, re, sqlite3
from datetime import datetime

# 中台根：优先 MLGA_ROOT，否则从本文件位置推导（scripts/ 的上一级）
ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = ROOT + r'\data'
DB = DATA + r'\ops.db'
DATE_STR = '20261212'
TODAY = '2026-12-12'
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


prev_path = latest('inquiry_collect')
prev = json.load(open(prev_path, encoding='utf-8'))
print('继承上一版:', os.path.basename(prev_path))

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

# ---------- 3. 本轮回原文核验新增（全国盘，公开来源，均为近 7-9 日未入库公告） ----------
web_new = [
    {
        'inq_id': 'WEB-' + DATE_STR + '-001',
        'name': '保定市第一中心医院办公用复印纸采购项目（二次，A4/A3/A5/241压感/彩色复印纸）',
        'buyer': '保定市第一中心医院',
        'province': '河北', 'city': '保定',
        'pub': '2026-12-09', 'deadline': '2027-01-05 09:30',
        'deadline_type': '投标截止',
        'budget': 520000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（河北分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261209_27843227.htm',
        'collected_at': TODAY + ' 08:55',
        'verify_state': '已核验',
        'remark': '编号BDGK2026085；预算520,000元、最高限价519,922元；需求为A4/A3/A5打印纸、241压感打印纸、彩色复印纸，合同期自签订起1年；获取招标文件2026-12-10至2027-01-05，投标及开标2027-01-05 09:30，保定市公共资源交易综合信息平台；本项目专门面向小微企业采购，不接受联合体，实行双盲评审。我方主体是否符合小微企业口径待核，不因预算匹配即记可投。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-002',
        'name': '江门市直党政机关办公用品带量集中采购项目（3包：卫生用纸/饮用水/70g复印纸）',
        'buyer': '江门市机关事务管理局',
        'province': '广东', 'city': '江门',
        'pub': '2026-12-04', 'deadline': '2026-12-18 09:00',
        'deadline_type': '响应截止',
        'budget': 2897019.23,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（广东分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261204_27818299.htm',
        'collected_at': TODAY + ' 08:55',
        'verify_state': '已核验',
        'remark': '项目编号JM2026-A140、采购计划440701-2026-02726；询价，总预算2,897,019.23元：第1包卫生用纸1,246,343.31元（擦手纸4,940包、抽取式纸面巾25,013盒+42,520包）、第2包饮用水704,723.92元、第3包70g复印纸945,952.00元（40,424包+900包）；合同期2027年1-12月；不专门面向中小企业、不接受联合体；获取采购文件2026-12-07至12-11（窗口已关闭，能否补获取待核），响应文件提交截止2026-12-18 09:00 远程开标。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-003',
        'name': '2026年-2027年办公设备附属耗材采购项目（硒鼓墨盒/打印纸/光盘U盘）',
        'buyer': '汕头大学医学院第一附属医院',
        'province': '广东', 'city': '汕头',
        'pub': '2026-12-03', 'deadline': '2026-12-24 09:00',
        'deadline_type': '投标截止',
        'budget': 1599835.60,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（广东分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261203_27811212.htm',
        'collected_at': TODAY + ' 08:55',
        'verify_state': '已核验',
        'remark': '编号HS26ZC129（A）；公开招标，预算1,599,835.60元：1-1硒鼓/粉盒/墨盒/碳带929,336.00元、1-2打印纸/识别带/相纸655,317.00元、1-3光盘/优盘/移动硬盘15,182.60元；不专门面向中小企业、不接受联合体；合同期1年或累计结算达预算终止；广东政采网电子招投标需CA，投标截止2026-12-24 09:00，远程开标。',
        'deadline_unknown': False, 'expired': False,
    },
]
web_valid.extend(web_new)

# ---------- 4. 线索层：继承 + 本轮新增（不计商机数） ----------
leads = list(prev.get('web_leads', []))
leads += [
    {
        'inq_id': 'LEAD-' + DATE_STR + '-001',
        'name': '2027年度广西壮族自治区复印纸框架协议联合征集采购项目（33个采购包，征求意见阶段）',
        'buyer': '北海市政府采购中心（受广西壮族自治区财政厅委托代为组织）',
        'province': '广西', 'city': '北海',
        'pub': '2026-12-10', 'deadline': '2026-12-15 18:00',
        'deadline_type': '意见反馈截止',
        'budget': 0.0,
        'cat_key': '办公纸品/耗材',
        'source_platform': '北海市人民政府门户网站（采购公告）',
        'source_url': 'http://www.beihai.gov.cn/xxgkbm/bhszfcgzx_1/cgzx/cggg/t28433701.shtml',
        'collected_at': TODAY + ' 08:55',
        'verify_state': '线索·待核',
        'remark': '框架协议征集前置的采购需求征求意见函，适用广西各级预算单位，共33个采购包；意见反馈截止2026-12-15 18:00，单位意见须盖章原件或扫描件送达；尚非正式征集公告，无预算与投标截止，正式公告发布后再定级；线索层不计入商机数。',
    },
    {
        'inq_id': 'LEAD-' + DATE_STR + '-002',
        'name': '军队自采平台2026-12-11反拍竞价批次（复印机/台式机/网线/消毒柜等10项）',
        'buyer': '军队自采平台（具体采购单位需登录见详情）',
        'province': '未知', 'city': '',
        'pub': '2026-12-11', 'deadline': '待核',
        'deadline_type': '待核',
        'budget': 0.0,
        'cat_key': '3C数码',
        'source_platform': '军队自采平台（zc.plap.mil.cn 竞价公告列表）',
        'source_url': 'https://zc.plap.mil.cn/notice.html?type=jjgg',
        'collected_at': TODAY + ' 08:55',
        'verify_state': '线索·待核',
        'remark': '列表可见12-11发布的反拍竞价公告含复印机FPJJ20261211024、台式机FPJJ20261211017、网线FPJJ20261211020、洗地机FPJJ20261211012、消毒柜FPJJ20261211010等，状态“未开始”；采购单位、预算、报名与报价截止、资格条件均需登录平台查看详情，未取得原文，暂不进有效清单。',
    },
]

collect_doc = {
    'meta': {
        'generated_at': TODAY,
        'owner': '杨帆',
        'baseline_date': TODAY,
        'scope': '全国盘；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件、框架协议',
        'note': '存量询比继承上一版过滤口径并按基准日重算；web 条目回原文核验；线索层不计入商机数；未写 ops.db',
        'inherited_from': os.path.basename(prev_path),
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
      '| 今日新增核验', len(web_new), '| 线索', len(leads))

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
