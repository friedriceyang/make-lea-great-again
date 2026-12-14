#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20261214 商机台账刷新（01杨炒面采集 → 05杨炒锅回填口径）。

口径纪律：
- 只读 ops.db 与上一版台账，不回写业务表；联系人/电话不进看板字段。
- 存量询比 / 上一版 web 条目按基准日 2026-12-14 重算剩余天数与过期标记。
- web_new 仅含本轮回原文核验通过的条目；leads 为线索层，不计入商机数。
- 无有效新增写 0 条，不复制旧闻；公告未列资质记待核，不记符合。
"""
import json, os, re, sqlite3
from datetime import datetime

# 中台根：优先 MLGA_ROOT，否则从本文件位置推导（scripts/ 的上一级）
ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = ROOT + r'\data'
DB = DATA + r'\ops.db'
DATE_STR = '20261214'
TODAY = '2026-12-14'
NOW = datetime.now()
BASE = datetime.strptime(TODAY, '%Y-%m-%d')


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
    days_left = (dt - BASE).days if dt else None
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
    row = dict(q)
    dt = parse_dt(row.get('deadline'))
    row['expired'] = bool(dt and dt < NOW)
    row['days_left'] = (dt - BASE).days if dt else row.get('days_left')
    (web_expired if row['expired'] else web_valid).append(row)

# ---------- 3. 本轮回原文核验新增（全国盘） ----------
web_new = [
    {
        'inq_id': 'WEB-' + DATE_STR + '-001',
        'name': '2026年昆明市延安医院硒鼓、粉盒、色带、墨水盒等打印机耗材采购项目',
        'buyer': '昆明市延安医院',
        'province': '云南', 'city': '昆明',
        'pub': '2026-12-10', 'deadline': '2026-12-31 08:30',
        'deadline_type': '投标截止',
        'budget': 2380712.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（云南分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm',
        'collected_at': TODAY + ' 08:36',
        'verify_state': '已核验·待核资质',
        'remark': '编号KMZC2026-G1-03418-YYZX-0781；公开招标，预算238.0712万元、最高限价196.715983万元（限价低于预算，按限价报价）；采购内容覆盖全院彩色激光/彩色喷墨/黑白激光/热转印/数码速印/封口/针式/证卡共8类打印机、456个规格型号耗材，合同期1年或累计结算达中标总额即止，分批供货按月据实结算；非专门面向中小企业（小微价格扣除10%，工业口径）；不接受联合体，无特定资格要求；获取招标文件2026-12-10至12-18（政采云，需CA），投标截止及开标2026-12-31 08:30，需缴投标保证金（保函/转账/支票）。我方耗材品类覆盖度高，456个型号需先对碰产品目录；限价压缩毛利空间需核价。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-002',
        'name': '浙江大学医学院附属第一医院办公用品配送服务（竞争性磋商）',
        'buyer': '浙江大学医学院附属第一医院',
        'province': '浙江', 'city': '杭州',
        'pub': '2026-12-10', 'deadline': '2026-12-22 09:00',
        'deadline_type': '响应截止',
        'budget': 300000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（浙江分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm',
        'collected_at': TODAY + ' 08:36',
        'verify_state': '已核验·门槛待核',
        'remark': '编号330000263210150000772-0625-26217K62；竞争性磋商，预算及最高限价30万元；服务期1年、分批次零星供货、单价结算；获取采购文件至2026-12-22（政采云线上，0元），响应文件截止即开启2026-12-22 09:00；不接受进口产品；无特定资格要求，不收取磋商保证金，接受联合体。硬门槛：本项目专门面向中小企业，要求服务全部由中小企业承接（监狱企业/残疾人福利性单位视同小微），须提交中小企业声明函——我方主体规模分类未核前不记可投。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-003',
        'name': '中共贵州省委办公厅数码印刷机所需耗材及配件采购项目（补录·公告日超7日窗）',
        'buyer': '中共贵州省委办公厅',
        'province': '贵州', 'city': '贵阳',
        'pub': '2026-12-04', 'deadline': '2026-12-25 09:30',
        'deadline_type': '投标截止',
        'budget': 1705585.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '贵州省公共资源交易中心 / 贵州省政府采购网',
        'source_url': 'https://gz-gov-open-doc.oss-cn-gz-ysgzlt-d01-a.ltops.gzdata.com.cn/1171DL/open/77a46bc4-3e53-4d57-b645-af712866be43.pdf',
        'collected_at': TODAY + ' 08:40',
        'verify_state': '已核验·门槛待核',
        'remark': '财政编号GZSR2026-G115，交易编号P5200002026000G0G；公开招标，预算=最高限价170.5585万元；核心产品为黑色硒鼓（每套≥80万印/A4，5%覆盖率），合同签订后5个工作日内完成供货；专门面向中小企业采购（工业，须《中小企业声明函》，小微不再享10%扣除）；不接受联合体、不接受进口产品（本国产品占比≥80%可享20%价格扣除）；一般资格含2025年度审计报告/银行资信、2026年任1个月纳税与社保凭证、信用中国与贵州信用联合惩戒平台核验；无特定资格要求；投标截止及开标2026-12-25 09:30（贵州省公共资源交易中心网）。公告日2026-12-04，超出近7日窗口，按补录登记，有效期仍在。',
        'deadline_unknown': False, 'expired': False,
    },
]
web_valid.extend(web_new)

# ---------- 4. 本轮新增过期（仅留证） ----------
web_expired.extend([
    {
        'inq_id': 'WEB-' + DATE_STR + '-E01',
        'name': '关于采购办公耗材和办公用品货物的项目（二次，榆林）',
        'buyer': '榆林市（采购人未在转载页明示）',
        'province': '陕西', 'city': '榆林',
        'pub': '2026-12-07', 'deadline': '2026-12-11 13:30',
        'deadline_type': '响应截止',
        'budget': 536599.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '比地招标网（转载，待复核）',
        'source_url': 'http://www.bidizhaobiao.com/info-864446111.html',
        'collected_at': TODAY + ' 08:42',
        'verify_state': '已过期·转载待复核',
        'remark': '编号YLPD[2026招]第17号.1.2B1；竞争性谈判，总预算53.6599万元（包1办公耗材28.1079万、包2办公用品25.552万）；响应截止2026-12-11 13:30（陕西省·榆林市公共资源交易平台，CA下载）。转载源未给采购人全称与资格条款，未取得官方原文，仅留证不计机会。',
        'expired': True,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-E02',
        'name': '贵阳市第十四中学采购复印纸、硒鼓等耗材（竞价）',
        'buyer': '贵阳市第十四中学',
        'province': '贵州', 'city': '贵阳',
        'pub': '2026-12-09', 'deadline': '2026-12-10 18:00',
        'deadline_type': '报价截止',
        'budget': 5860.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '采招网（转载，待复核）',
        'source_url': 'https://m.bidcenter.com.cn/news-1-458726445.html',
        'collected_at': TODAY + ' 08:42',
        'verify_state': '已过期·转载待复核',
        'remark': '网上竞价，复印纸1批4400元（小钢炮/红钢炮/得力）+硒鼓1批1460元（名图/惠普/理光），合计5860元；报价时间2026-12-09 12:06至12-10 18:00，已截止。金额极小，仅留证。',
        'expired': True,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-E03',
        'name': '青海省节能中心办公耗材采购（邀请竞价）',
        'buyer': '青海省节能中心',
        'province': '青海', 'city': '西宁',
        'pub': '2026-12-10', 'deadline': '2026-12-11 12:23',
        'deadline_type': '报价截止',
        'budget': 1680.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '采招网（转载，待复核）',
        'source_url': 'https://m.bidcenter.com.cn/news-1-459017127.html',
        'collected_at': TODAY + ' 08:42',
        'verify_state': '已过期·仅限邀请',
        'remark': '网上竞价，立思辰2820硒鼓4个1380元+联想碳粉3个300元；供应商资质要求"仅限邀请供应商报价"，未受邀无法参与；报价截止2026-12-11 12:23，已截止。',
        'expired': True,
    },
])

# ---------- 5. 线索层：继承 + 本轮更新（不计商机数） ----------
leads = list(prev.get('web_leads', []))
for l in leads:
    if l.get('inq_id') == 'LEAD-20261212-001':
        l['remark'] = '征求意见期2026-12-10至12-15 18:00（北海市政府采购中心受广西财政厅委托，33个采购包），正式征集公告仍未发布；12-14 跟踪：意见期剩 1 天，继续盯正式公告与包组划分。'
    if l.get('inq_id') == 'LEAD-20261212-002':
        l['remark'] = l.get('remark', '') + ' 【12-14 跟踪】仍未取得登录后明细，保持线索不升级。'
leads.append({
    'inq_id': 'LEAD-' + DATE_STR + '-001',
    'name': '天津市2027年度复印纸框架协议采购项目（TGPC-2026-KA-0020）入围结果已出',
    'province': '天津',
    'pub': '2026-12-09',
    'deadline': '',
    'budget': 0,
    'cat_key': '办公纸品/耗材',
    'source_platform': '天津市政府采购中心（框架协议平台）/ 第三方企业动态',
    'source_url': 'http://tjgpc.zwfwb.tj.gov.cn/webInfo/getWebInfoByPkWebInfoId1.do?pkWebInfoId=53AE295F-E605-42B1-A9E4-A348A6BEB1CF',
    'verify_state': '线索·结果信息待复核',
    'remark': '征集阶段响应截止2026-12-02 08:30已结束，第三方企业动态显示2026-12-09已出入围公告（未取得官方入围名单原文）。本期窗口已关闭，价值在于：①反推天津2027年度复印纸入围供应商与最高限制单价（A3各包42/46/48元）；②为下一周期（2028年度）提前布局厂家授权。不计商机数。',
})

collect_doc = {
    'meta': {
        'generated_at': TODAY,
        'owner': '杨帆',
        'baseline_date': TODAY,
        'scope': '全国盘；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件、框架协议',
        'note': '存量询比继承上一版过滤口径并按基准日重算；web 条目回原文核验；线索层不计入商机数；未写 ops.db',
        'inherited_from': os.path.basename(prev_path),
        'corrections': [],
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

# ---------- 6. 客户匹配台账：继承上一版，仅刷新 meta ----------
prev_match = latest('cust_inq_match')
if prev_match and os.path.exists(prev_match):
    mdoc = json.load(open(prev_match, encoding='utf-8'))
    mdoc.setdefault('meta', {})
    mdoc['meta']['generated_at'] = TODAY
    mdoc['meta']['baseline_date'] = TODAY
    mdoc['meta']['inherited_from'] = os.path.basename(prev_match)
    mdoc['meta']['refresh_note'] = '本轮无新增客户研究输入，匹配分组沿用 20261203 台账；新增 3 条 web 有效标讯待与客户分组做下一轮匹配（昆明市延安医院、浙大一院无既有客户档案）。'
    out_match = os.path.join(DATA, 'cust_inq_match_' + DATE_STR + '.json')
    json.dump(mdoc, open(out_match, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('写出:', os.path.basename(out_match))
