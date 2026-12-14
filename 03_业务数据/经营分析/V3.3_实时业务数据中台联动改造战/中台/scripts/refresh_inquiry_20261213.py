#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20261213 商机台账刷新（01杨炒面采集 → 05杨炒锅回填口径）。

口径纪律：
- 只读 ops.db 与上一版台账，不回写业务表；联系人/电话不进看板字段。
- 存量询比 / 上一版 web 条目按基准日 2026-12-13 重算剩余天数与过期标记。
- web_new 仅含本轮回原文核验通过的条目；leads 为线索层，不计入商机数。
- 无有效新增写 0 条，不复制旧闻；公告未列资质记待核，不记符合。
- 本日含 1 条既有台账更正：税务系统复印纸入围响应截止由 12-21 顺延至 12-23（12-07 更正公告）。
"""
import json, os, re, sqlite3
from datetime import datetime

# 中台根：优先 MLGA_ROOT，否则从本文件位置推导（scripts/ 的上一级）
ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = ROOT + r'\data'
DB = DATA + r'\ops.db'
DATE_STR = '20261213'
TODAY = '2026-12-13'
NOW = datetime.now()

# 既有台账更正：inq_id -> (新截止, 更正说明)
CORRECTIONS = {
    'WEB-20261203-001': (
        '2026-12-23 09:00',
        '【12-07 更正公告】税务系统2026年复印纸批量集中采购入围项目提交响应文件截止及开启时间由 2026-12-21 09:00 顺延至 2026-12-23 09:00；征集文件获取时间同步为 12-01 至 12-08；环境标志产品认证依据标准由 HJ2512 调整为 HJ410。原台账截止日已更正。',
    ),
}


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

# ---------- 2. 上一版 web 条目：按今日基准分流，并应用更正 ----------
web_valid, web_expired = [], []
for q in prev.get('web_collected', []) + prev.get('web_expired', []):
    row = dict(q)
    if row.get('inq_id') in CORRECTIONS:
        new_dl, note = CORRECTIONS[row['inq_id']]
        row['deadline'] = new_dl
        row['deadline_prev'] = q.get('deadline')
        row['remark'] = (q.get('remark', '') + ' ' + note).strip()
        row['verify_state'] = '已核验·已更正'
    dt = parse_dt(row.get('deadline'))
    row['expired'] = bool(dt and dt < NOW)
    (web_expired if row['expired'] else web_valid).append(row)

# ---------- 3. 本轮回原文核验新增（全国盘，近 7 日公开公告，未入库） ----------
web_new = [
    {
        'inq_id': 'WEB-' + DATE_STR + '-001',
        'name': '北京大学第一医院全院通用打印机耗材货物采购项目（色带/硒鼓/粉盒/感光鼓/墨盒）',
        'buyer': '北京大学第一医院（北京大学第一临床医学院）',
        'province': '北京', 'city': '西城',
        'pub': '2026-12-07', 'deadline': '2026-12-28 09:00',
        'deadline_type': '投标截止',
        'budget': 2460000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中央政府采购网（国采中心单独委托项目）',
        'source_url': 'https://www.zycg.gov.cn/freecms/site/zygjjgzfcgzx/ggxx/info/2026/6d2257b1-c0ee-41ea-8fc4-27c9ef37348c.html?id=759dbe18-f21a-11f1-9615-fa163ee0ead6',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已核验',
        'remark': '编号GC-HGX261477X；预算及最高限价246万元；采购需求为色带、硒鼓、粉盒、感光鼓、墨盒，供货至中心院区与大兴院区，合同期两年；落实政策为专门面向中小微企业采购，允许代理商投标，无特定资格要求，不接受联合体，核心产品硒鼓CC388A；国e采电子投标需CA与电子签章，投标截止及开标2026-12-28 09:00。我方主体规模与产品制造口径是否满足“专门面向中小微”待核，未核前不记可投。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-002',
        'name': '湖南省2027年复印纸封闭式框架协议采购项目（16个采购包，全省各级预算单位）',
        'buyer': '岳阳市市直行政事业单位集中采购中心（受湖南省财政厅安排组织）',
        'province': '湖南', 'city': '岳阳',
        'pub': '2026-12-06', 'deadline': '2026-12-28 09:00',
        'deadline_type': '响应截止',
        'budget': 0.0,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（湖南分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261206_27825190.htm',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已核验',
        'remark': '征集编号CGXM2026430600000685；省域统采、结果全省共享，面向全省各级国家机关、事业单位、团体组织供应复印纸；采购包按70g/80g 的A3、A4、A5、B4、B5 及★等级划分（已见16包）；框架协议有效期自签订起1年；资格硬门槛：供应商须为产品生产厂家或厂家针对本项目唯一授权供应商，厂家与授权商不得同时参与；获取征集文件2026-12-06至12-27，电子响应经湖南省公共资源交易中心框架协议模块提交，12-28 09:00 截止并同步开启，解密30分钟。我方为经销主体，须先取得厂家唯一授权方能响应，未取得前不记可投。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-003',
        'name': '隆昌市人民医院办公耗材及办公设备维保采购项目（二次）',
        'buyer': '隆昌市人民医院',
        'province': '四川', 'city': '内江·隆昌',
        'pub': '2026-12-09', 'deadline': '2026-12-30 09:30',
        'deadline_type': '投标截止',
        'budget': 500000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（四川分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261209_27844754.htm',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已核验',
        'remark': '编号N5110832026000243；公开招标，预算50万元，内容为办公耗材供应及办公设备维保；合同期三年、一年一签、考核合格后续签；获取采购文件2026-12-10至12-16（窗口仍开放，可报名）；不接受联合体；四川政府采购一体化平台电子化投标，投标截止及开标2026-12-30 09:30。二次招标，首次流标原因未披露，报名前需核维保服务能力是否覆盖。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-004',
        'name': '陕西省肿瘤医院清洁用品及后勤日用品、办公用品采购项目（2包）',
        'buyer': '陕西省肿瘤医院',
        'province': '陕西', 'city': '西安',
        'pub': '2026-12-04', 'deadline': '2026-12-29 09:00',
        'deadline_type': '投标截止',
        'budget': 1400000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '陕西省政府采购网',
        'source_url': 'http://www.ccgp-shaanxi.gov.cn/freecms/site/shaanxi/ggxx/info/2026/8a69c26ba23e72ff01a240cea3196c63.html?noticeId=6c58b8a4-efdd-11f1-8063-08c0eb20c666&noticeType=001011',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已核验',
        'remark': '编号SZT2026-SN-SC-ZC-HW-1104；公开招标，预算140万元（包1清洁用品、包2日用品及办公用品，分包预算公告未单列）；合同期1年、按采购计划分批供货，接单24小时内到货、紧急4小时；不接受联合体；获取采购文件2026-12-05至12-11（窗口已关闭，能否补获取待核）；投标截止2026-12-29 09:00，陕西政采综合管理平台电子投标。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-005',
        'name': '青海大学附属医院遴选后勤办公耗材供应商项目（第二次）',
        'buyer': '青海大学附属医院',
        'province': '青海', 'city': '西宁',
        'pub': '2026-12-01', 'deadline': '2026-12-22 09:00',
        'deadline_type': '投标截止',
        'budget': 400000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '青海省政府采购网',
        'source_url': 'http://www.ccgp-qinghai.gov.cn/site/detail?articleId=JqoBbVZN7INYqofk9I4NFQ==&parentId=4149',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已核验',
        'remark': '编号川招青海公招（货物）2026-081L；公开招标，预算及最高限价40万元，内容为后勤办公耗材（医疗辅助耗材一批）；合同期365天、按月度计划供货；不接受联合体；获取招标文件2026-12-01至12-08（窗口已关闭，能否补获取待核）；投标截止及开标2026-12-22 09:00，政采云客户端投标。二次招标，产品目录需按招标文件核对。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-006',
        'name': '博罗县人民医院办公用品配送服务采购项目（比选，1年按需结算）',
        'buyer': '博罗县人民医院',
        'province': '广东', 'city': '惠州·博罗',
        'pub': '2026-11-27', 'deadline': '2026-12-14 14:40',
        'deadline_type': '递交截止',
        'budget': 290000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '博罗县人民政府门户网站（医院采购公告）',
        'source_url': 'https://www.boluo.gov.cn/xzygdw/xrmyy/cgzb/content/post_5902830.html',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已核验·参与待核',
        'remark': '编号BXCG-WZ-FW20261119；比选采购，1年按需采购按实结算，预算29万元；本项目专门面向中小企业，非中小企业投标无效；须在公告有效期（11-27至12-04）内现场报名并资格审查，未报名或审查不合格不受理响应——报名窗口已关闭，能否参与须先与招标办确认；递交响应文件截止2026-12-14 14:40，比选15:00。广东本地院内配送，若可参与为本周最紧一单。',
        'deadline_unknown': False, 'expired': False,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-007',
        'name': '中国国际贸易促进委员会机关服务中心复印纸（框采）反拍采购',
        'buyer': '中国国际贸易促进委员会机关服务中心',
        'province': '北京', 'city': '西城',
        'pub': '2026-12-11', 'deadline': '2026-12-17 00:00',
        'deadline_type': '报价截止',
        'budget': 9150.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中央政府采购网（央采商城反拍）',
        'source_url': 'https://buyer.zycg.gov.cn/mall-view/information/detail?noticeId=836060',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已核验',
        'remark': '反拍单号FP26121110137820；标的为高品乐A3 70g 复印纸5包/箱，50箱，预算总金额9,150元，合同签订后1个日历日到货；报价截止2026-12-17 00:00；须为央采反拍单中该商品在售供应商，响应需数字证书，有效报价不足三家自动废标；小微企业与残疾人福利性单位享价格优惠。金额小、门槛低，可作央采渠道练手单，不列重点。',
        'deadline_unknown': False, 'expired': False,
    },
]
web_valid.extend(web_new)

# ---------- 4. 本日新增过期（近 7 日已截止，仅留证） ----------
web_expired.extend([
    {
        'inq_id': 'WEB-' + DATE_STR + '-E01',
        'name': '中央国家机关2026年打印机批量集中采购项目-12月（4包）',
        'buyer': '中央国家机关政府采购中心',
        'province': '北京', 'city': '',
        'pub': '2026-11-25', 'deadline': '2026-12-10 09:00',
        'deadline_type': '响应截止',
        'budget': 3944400.00,
        'cat_key': '3C数码',
        'source_platform': '中央政府采购网 / 中国政府采购网',
        'source_url': 'http://www.ccgp.gov.cn/cggg/zygg/zbgg/202612/t20261210_27854897.htm',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已过期·已有结果',
        'remark': '编号GC-HCD261613；预算394.44万元（4包A4/A3黑白与彩色双面打印机）；响应截止2026-12-10 09:00；已于12-10出中标公告，第2、3包由京瓷办公信息系统（中国）中标。属结果信息，仅留证不计机会。',
        'expired': True,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-E02',
        'name': '舒兰市2027年复印纸批量集中采购项目',
        'buyer': '舒兰市政府采购中心',
        'province': '吉林', 'city': '吉林·舒兰',
        'pub': '2026-12-03', 'deadline': '2026-12-10 09:30',
        'deadline_type': '响应截止',
        'budget': 1151654.40,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（吉林分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261203_27805519.htm',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已过期',
        'remark': '采购计划-[2026]-03204号-1；询价，预算=最高限价115.16544万元，合同期至2027-12-31；专门面向中小企业（工业），须提交中小企业声明函；响应截止2026-12-10 09:30，政采云投标。已过期，仅留证。',
        'expired': True,
    },
    {
        'inq_id': 'WEB-' + DATE_STR + '-E03',
        'name': '达州市中心医院复印纸采购项目（竞争性谈判）',
        'buyer': '达州市中心医院',
        'province': '四川', 'city': '达州',
        'pub': '2026-12-03', 'deadline': '2026-12-09 09:30',
        'deadline_type': '响应截止',
        'budget': 430000.00,
        'cat_key': '办公纸品/耗材',
        'source_platform': '中国政府采购网（四川分网）',
        'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261203_27807006.htm',
        'collected_at': TODAY + ' 08:58',
        'verify_state': '已过期',
        'remark': '编号N5117012026000482；竞争性谈判，预算43万元，A3/A4/A5复印纸、彩喷纸、针式打印纸；专门面向中小企业（预留100%）；响应截止2026-12-09 09:30。已过期，仅留证。',
        'expired': True,
    },
])

# ---------- 5. 线索层：继承 + 本轮更新（不计商机数） ----------
leads = list(prev.get('web_leads', []))
for l in leads:
    if l.get('inq_id') == 'LEAD-20261212-001':
        l['remark'] = l.get('remark', '') + ' 【12-13 跟踪】征求意见期至 2026-12-15 18:00，尚未发布正式征集公告，继续盯。'

collect_doc = {
    'meta': {
        'generated_at': TODAY,
        'owner': '杨帆',
        'baseline_date': TODAY,
        'scope': '全国盘；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件、框架协议',
        'note': '存量询比继承上一版过滤口径并按基准日重算；web 条目回原文核验；线索层不计入商机数；未写 ops.db',
        'inherited_from': os.path.basename(prev_path),
        'corrections': [{'inq_id': k, 'new_deadline': v[0]} for k, v in CORRECTIONS.items()],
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
    mdoc['meta']['refresh_note'] = '本轮无新增客户研究输入，匹配分组沿用 20261203 台账；新增 7 条 web 有效标讯待与客户分组做下一轮匹配。'
    out_match = os.path.join(DATA, 'cust_inq_match_' + DATE_STR + '.json')
    json.dump(mdoc, open(out_match, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('写出:', os.path.basename(out_match))
