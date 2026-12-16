# -*- coding: utf-8 -*-
import json, io, sys, re, datetime
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台'
WORK = BASE + '/work/20261214/01'
RAW = json.load(io.open(WORK+'/verify_raw.json', encoding='utf-8'))
BASELINE = datetime.date(2026,12,14)

# 逐条核验结论与品类归属（结论依据 verify_raw.json 实抓结果）
# state: 核验通过 / 需更正 / 已失效 / 无法核验
OV = {
 'WEB-20261203-001': dict(
    state='需更正', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='复印纸(A4/A3/A5/B4/B5)',
    keep=True,
    reason='本页载响应文件提交 2026-12-21 09:00、开标 2026-12-22 09:00；台账截止 2026-12-23 09:00 备注源自 12-07 更正公告顺延，本次公开检索未复核到该更正公告原文，截止日待 LEA 复核后回填。',
    note='入围集采、预算0元；仅接受复印纸生产厂家、不接受联合体；厂家身份与资质待 LEA 评标复核。'),
 'WEB-20261203-008': dict(
    state='核验通过', cat_key='户外劳保', paper_flag=0, paper_kind='',
    keep=False,
    reason='页面标题与正文项目名吻合，投标截止 2026-12-17 10:00 页面命中。',
    note='淘汰：专业应急执法防护装备（安全帽/防护服/手套/防护鞋/耳罩/手电），非我方办公物资目录；另含便携打印一体机/投影/执法终端/记录仪等3C包，目录与业绩门槛待核。'),
 'WEB-20261203-009': dict(
    state='核验通过', cat_key='户外劳保', paper_flag=0, paper_kind='',
    keep=False,
    reason='页面标题吻合，投标截止 2026-12-17 09:00 页面命中。',
    note='淘汰：专业森林消防个人防护装备（头盔/防护服套装/防护靴），非办公物资目录；各包须2份同类销售业绩证明，匹配度低。'),
 'WEB-20261203-010': dict(
    state='核验通过', cat_key='3C数码', paper_flag=0, paper_kind='',
    keep=False,
    reason='公告标题（json.noticeTitle）吻合，投标截止 2026-12-15 09:00 页面命中。',
    note='边缘：专业视频会议/通信集成设备（会议终端/录播/MCU/摄像机/会议平台），非通用办公外设，目录匹配度待 LEA 评标复核。'),
 'WEB-20261210-001': dict(
    state='无法核验', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='复印纸(A4/A3)',
    keep=True,
    reason='静态页仅见公告标题、发布日期与附件「采购需求.doc」，未展示投标截止时间；截止 2026-12-24 09:00 载于附件/招标文件，需下载后核对。',
    note='公开招标，预算1,584,976.99元；不接受联合体/进口；购标窗口已截止，未购标不可投；资质与投标条件待复核。'),
 'WEB-20261210-002': dict(
    state='无法核验', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='复印纸(A4 70g/80g)',
    keep=True,
    reason='页面仅载获取采购文件时间 2026-12-15；报价截止时间公告未列，台账截止日标「待核」，无法静态核验。',
    note='框架协议二次竞价（单轮），仅面向入围供应商及授权代理商；包1 A4 70g 6600包限价22元/包、包2 A4 80g 3000包限价25.5元/包；是否入围/授权待核，不记可投。'),
 'WEB-20261210-003': dict(
    state='核验通过', cat_key='3C数码', paper_flag=0, paper_kind='',
    keep=True,
    reason='页面标题吻合，响应截止 2026-12-14 13:30（正文「13点30分」）页面命中。',
    note='比选，预算49.6万元；品类为移动硬盘/U盘/键鼠/电源插座/拓展坞等3C外设；不接受联合体；资质待复核。'),
 'WEB-20261211-001': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='复印纸(A4/B4/A3 80g)',
    keep=True,
    reason='页面标题吻合，报价/响应截止 2026-12-16 11:00 页面命中。',
    note='框架协议二次竞价（单轮一次性报价）；包1 A4 80g 7200包限价25元、包2 B4 80g 8000包限价36元、包3 A3 80g 200包限价50元；获取文件 2026-12-16。'),
 'WEB-20261212-001': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='复印纸(A4/A3/A5/241压感/彩色)',
    keep=True,
    reason='页面标题吻合，投标截止 2027-01-05 09:30 页面命中。',
    note='二次招标；预算52万元；专门面向小微企业、不接受联合体、双盲评审；我方主体是否符合小微口径待核，未核前不记可投。'),
 'WEB-20261212-002': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='复印纸(70g)/卫生用纸',
    keep=True,
    reason='页面标题吻合，响应截止 2026-12-18 09:00 页面命中。',
    note='询价，总预算2,897,019.23元：包1卫生用纸1,246,343.31元、包2饮用水704,723.92元、包3 70g复印纸945,952.00元；饮用水/卫生用纸非我方重点；不接受联合体。'),
 'WEB-20261212-003': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='打印耗材(硒鼓墨盒)/打印纸/光盘U盘',
    keep=True,
    reason='页面标题吻合，投标截止 2026-12-24 09:00 页面命中。',
    note='公开招标，预算1,599,835.60元：硒鼓粉盒墨盒碳带929,336元、打印纸/识别带/相纸655,317元、光盘优盘移动硬盘15,182.60元；电子招投标需CA。'),
 'WEB-20261213-001': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='打印耗材(色带/硒鼓/粉盒/感光鼓/墨盒)',
    keep=True,
    reason='公告标题（json.noticeTitle）吻合，投标截止 2026-12-28 09:00 页面命中。',
    note='国采中心单独委托项目，预算246万元；专门面向中小微企业、允许代理商、不接受联合体；我方规模与制造口径是否满足待核，未核前不记可投。'),
 'WEB-20261213-002': dict(
    state='核验通过', cat_key='框架协议', paper_flag=1, paper_kind='复印纸(70g/80g A3/A4/A5/B4/B5)',
    keep=True,
    reason='页面标题吻合，响应截止 2026-12-28 09:00 页面命中。',
    note='湖南省域封闭式框架协议、结果全省共享；资格硬门槛：生产厂家或厂家唯一授权供应商，二者不得同时参与；电子响应经湖南省公共资源平台。'),
 'WEB-20261213-003': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='办公耗材(综合)/设备维保',
    keep=True,
    reason='页面标题吻合，投标截止 2026-12-30 09:30 页面命中。',
    note='二次招标，预算50万元；办公耗材供应+办公设备维保，合同三年一年一签；首次流标原因未披露，维保能力覆盖度报名前需核。'),
 'WEB-20261213-004': dict(
    state='核验通过', cat_key='居家日用', paper_flag=0, paper_kind='清洁用品/后勤日用品/办公用品',
    keep=False,
    reason='页面正文标题吻合，投标截止 2026-12-29 09:00 页面命中。',
    note='边缘/淘汰候选：包1清洁用品、包2日用品及办公用品，清洁日用品非我方办公纸品/耗材核心；获取文件窗口已关闭，能否补获取待核。'),
 'WEB-20261213-005': dict(
    state='无法核验', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='后勤办公耗材(目录待核)',
    keep=True,
    reason='青海省政府采购网为前端 SPA（政采云组件）经接口渲染，静态抓取仅得站点外壳，未取得公告正文与截止时间，需浏览器渲染/登录后核对。',
    note='公开招标，预算40万元，内容为后勤办公耗材（医疗辅助耗材一批）；合同365天按月供货；获取文件窗口已关闭，产品目录需按招标文件核对。'),
 'WEB-20261213-006': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='办公用品(配送服务)',
    keep=True,
    reason='首次请求连接被重置（WinError 10054），重试后 HTTP 200；标题吻合，递交响应文件截止 2026-12-14 14:40 页面命中。',
    note='比选，1年按需结算，预算29万元；专门面向中小企业；报名窗口(11-27至12-04)已关闭，能否参与须先与招标办确认。'),
 'WEB-20261213-007': dict(
    state='无法核验', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='复印纸(A3 70g)',
    keep=True,
    reason='央采商城反拍详情由前端经接口加载，静态页仅得电子卖场外壳，未取得项目名称/预算/截止时间等正文要素，需浏览器渲染核对。',
    note='反拍单号FP26121110137820；高品乐A3 70g复印纸50箱、预算9,150元、合同后1日历日到货；报价截止 2026-12-17 00:00（台账备注，待复核）；须为在售供应商并持数字证书。'),
 'WEB-20261214-001': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='打印耗材(硒鼓/粉盒/色带/墨水盒)',
    keep=True,
    reason='页面标题吻合，投标截止 2026-12-31 08:30 页面命中。',
    note='公开招标，预算238.0712万元、最高限价196.715983万元；覆盖8类打印机456个规格耗材；非专门面向中小企业（小微价格扣除10%）；不接受联合体。'),
 'WEB-20261214-002': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='办公用品(配送服务)',
    keep=True,
    reason='页面标题吻合，响应截止/开启 2026-12-22 09:00 页面命中。',
    note='竞争性磋商，预算30万元，服务1年分批零星供货；专门面向中小企业（须全部由中小企业承接）；不接受进口产品；接受联合体。'),
 'WEB-20261214-003': dict(
    state='核验通过', cat_key='办公纸品/耗材', paper_flag=1, paper_kind='打印耗材(数码印刷机硒鼓/配件)',
    keep=True,
    reason='PDF 公告文本已提取，标题含「中共贵州省委办公厅数码印刷机所需耗材及配件」，投标截止 2026-12-25 09:30 页面命中。',
    note='补录·公告日(2026-12-04)超7日窗；预算=最高限价170.5585万元；核心产品黑色硒鼓(每套≥80万印/A4 5%覆盖率)；专门面向中小企业、不接受联合体/进口。'),
}

def parse_dl(dl):
    if not dl or '待核' in dl: return None
    m=re.search(r'(20\d{2})[-年](\d{1,2})[-月](\d{1,2})[日]?\s*(\d{0,2})[:：时]?(\d{0,2})', dl)
    if not m: return None
    y,mo,da,h,mi=m.groups(); h=h or '0'; mi=mi or '0'
    return datetime.datetime(int(y),int(mo),int(da),int(h),int(mi))

def days_left(dl):
    dt=parse_dl(dl)
    if not dt: return None
    return (dt.date()-BASELINE).days

records=[]
for r in RAW:
    o=OV[r['inq_id']]
    dl=r['deadline']
    dl_dt=parse_dl(dl)
    expired = bool(dl_dt and dl_dt.replace(tzinfo=None) < datetime.datetime.combine(BASELINE, datetime.time()))
    snip=(r.get('snippet') or '').strip()
    if len(snip)>120: snip=snip[:120]
    rec={
        'inq_id': r['inq_id'],
        'name': r['name'],
        'buyer': r['buyer'],
        'province': r.get('province',''),
        'city': r.get('city',''),
        'pub': r.get('pub',''),
        'deadline': dl,
        'days_left': days_left(dl),
        'budget': r.get('budget',0),
        'cat_key': o['cat_key'],
        'source_platform': r.get('source_platform',''),
        'source_url': r['source_url'],
        'verify_state': o['state'],
        'raw_http_status': r['raw_http_status'],
        'evidence_snippet': snip,
        'paper_flag': o['paper_flag'],
        'paper_kind': o['paper_kind'],
        'expired': expired,
        'note': o['reason'] + ' ' + o['note'],
    }
    records.append(rec)

# 统计
states={}
for x in records:
    states[x['verify_state']]=states.get(x['verify_state'],0)+1
print('核验状态统计:', states)
passed=states.get('核验通过',0)
print(f'通过率: {passed}/{len(records)} = {passed/len(records)*100:.1f}%')

json.dump(records, io.open(WORK+'/staging_tenders.json','w',encoding='utf-8'), ensure_ascii=False, indent=2)
print('saved staging_tenders.json, 条数=', len(records))
