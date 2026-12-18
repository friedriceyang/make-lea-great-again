# -*- coding: utf-8 -*-
"""2026-12-18 全国盘晨间商机采集台账构建（01杨炒面口径，实抓原文核验）。"""
import json, os, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
REPORTS = os.path.join(M, "reports")
WORK = os.path.join(M, "work", "20261218", "01")
os.makedirs(WORK, exist_ok=True)
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
DATE = "20261218"
DATE_DASH = "2026-12-18"


def parse_dt(s):
    s = str(s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


prev_collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261217.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261217.json"), encoding="utf-8"))

# ---------- 本轮新回原文核验且在期/仍可递交（9 条） ----------
new_items = [
    {
        "inq_id": "WEB-20261218-001",
        "name": "重庆两江新区人民医院复印纸采购项目（LJQ26A00211）框架协议二次竞价",
        "buyer": "重庆两江新区人民医院",
        "province": "重庆", "city": "重庆·两江新区",
        "pub": "2026-12-17 11:00",
        "deadline": "2026-12-23 11:00",
        "deadline_type": "报价截止（框架协议二次竞价）",
        "budget": 110000.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "重庆市政府采购框架协议电子采购平台 / 中国政府采购网重庆分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261217_27896185.htm",
        "project_no": "LJQ26A00211（竞价号 4154074888142849）",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "框架协议二次竞价；预算 11.0 万元；共 6 包：包1 A4 80g 彩色 100 包限价 2,600 元；包2 A3 70g 白色 250 包限价 7,500 元；包3 A4 70g 白色 4,800 包限价 72,000 元；包4 A5 70g 白色 500 包限价 5,500 元；包5 A5 70g 彩色 450 包限价 7,200 元；包6 A4 80g 白色 850 包限价 14,450 元；包限价合计 109,250 元。获取采购文件 2026-12-23 09:00-12:00、14:00-18:00，网上报价 2026-12-23 09:00-11:00；交付要求 2027-06-30 前送至武汉协和重庆医院指定区域。资格：重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限，有现货能力；准入待核，不记可投。联系人：刘赵佳鑫 13658321913。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-002",
        "name": "重庆市第五人民医院复印纸采购项目（NAQ26A00383）框架协议二次竞价",
        "buyer": "重庆市第五人民医院",
        "province": "重庆", "city": "重庆·南岸",
        "pub": "2026-12-17 08:55",
        "deadline": "2026-12-23 11:00",
        "deadline_type": "报价截止（框架协议二次竞价）",
        "budget": 4939.2,
        "cat_key": "办公纸品/耗材",
        "source_platform": "重庆市政府采购框架协议电子采购平台 / 中国政府采购网重庆分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261217_27895324.htm",
        "project_no": "NAQ26A00383（竞价号 4154511966076929）",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "框架协议二次竞价；公告概要预算金额栏为 0 元，竞价包1总限价 4,939.20 元（A4 70g 白色优等品 480 包、单价限价 10.29 元/包），本台账按包限价记 4,939.20 元。获取采购文件及网上报价 2026-12-23（报价 09:00-11:00）；交付要求 2026-12-24 前送至重庆市南岸区重庆市第五人民医院。资格：重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限，有现货能力；准入待核，不记可投。联系人：涂婷 62490347。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-003",
        "name": "达州市中心医院复印纸采购项目（二次）（N5117012026000482）竞争性谈判",
        "buyer": "达州市中心医院",
        "province": "四川", "city": "达州·通川",
        "pub": "2026-12-16 14:29",
        "deadline": "2026-12-22 09:30",
        "deadline_type": "响应文件提交截止/开启",
        "budget": 430000.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中国政府采购网四川分网 / 四川省政府采购一体化平台",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261216_27888086.htm",
        "project_no": "N5117012026000482",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "竞争性谈判（二次）；预算 430,000 元；获取采购文件 2026-12-17 至 2026-12-21（电子化交易系统在线获取，售价 0 元）；响应文件提交及开启 2026-12-22 09:30；合同期 1 年。资格：政府采购法第二十二条 + 提供《中小企业声明函》等政策材料（货物由中小企业制造），无特定资格要求，不接受联合体；公告未列其他资质，记待核不记符合（准入待核，不记可投）。联系人：胡老师 0818-3091342（开标评审 0818-3091347）；采购人 0818-2278288。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-004",
        "name": "外交部机关及驻外机构服务中心（外交部机关及驻外机构服务局）复印纸（框采）反拍采购（FP26121710039120）",
        "buyer": "外交部机关及驻外机构服务中心（外交部机关及驻外机构服务局）",
        "province": "北京", "city": "北京·东城",
        "pub": "2026-12-17 10:42:59",
        "deadline": "2026-12-22 15:15:00",
        "deadline_type": "报价截止",
        "budget": 2730.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "https://buyer.zycg.gov.cn/mall-view/information/detail?noticeId=838705",
        "project_no": "FP26121710039120",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "反拍单；采购内容 复印纸（框采）30，预算总金额 2,730 元；商品：金旗舰复印纸 A4 70克；报价截止 2026-12-22 15:15:00；合同签订后 3 个日历日到货，收货地址北京市东城区干面胡同57号；有效报价不足3家自动废标；须使用数字证书（CA），有反拍单中商品在售的供应商可参与（品牌在售/CA 准入待核，不记可投）。公告未公开联系人，平台线上报价。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-005",
        "name": "德阳市公安局交通管理支队办公耗材采购项目（N5106012026000436）公开招标",
        "buyer": "德阳市公安局交通管理支队",
        "province": "四川", "city": "德阳·旌阳",
        "pub": "2026-12-14 16:29",
        "deadline": "2027-01-04 09:30",
        "deadline_type": "投标截止/开标",
        "budget": 300000.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中国政府采购网四川分网 / 四川省政府采购一体化平台",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261214_27874066.htm",
        "project_no": "N5106012026000436",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 0, "paper_kind": "",
        "remark": "公开招标；预算 300,000 元；获取招标文件 2026-12-15 至 2026-12-21（电子化交易系统在线获取，售价 0 元）；投标截止及开标 2027-01-04 09:30；合同期 1 年。资格：政府采购法第二十二条 + 提供《中小企业声明函》等政策材料，无特定资格要求，不接受联合体；办公耗材具体品目以采购需求.pdf为准，公告未列品牌/资质，记待核不记符合（准入待核，不记可投）。联系人：张先生 0838-2312233；采购人 0838-2598766。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-006",
        "name": "中直机关、全国人大机关2026年打印设备框架协议采购项目（ZC-AKJ26139）封闭式框架协议征集",
        "buyer": "中共中央直属机关采购中心",
        "province": "北京", "city": "北京·西城",
        "pub": "2026-12-14 11:06",
        "deadline": "2027-01-04 14:30",
        "deadline_type": "响应文件提交截止/开启",
        "budget": 0.0,
        "cat_key": "3C数码",
        "source_platform": "中国政府采购网 / 中共中央直属机关采购中心网站",
        "source_url": "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261214_27871324.htm",
        "project_no": "ZC-AKJ26139",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 0, "paper_kind": "打印设备",
        "remark": "封闭式框架协议采购；项目编号 ZC-AKJ26139；共 17 个采购包，覆盖 A4/A3 黑白/彩色打印机及票据打印机；预算金额栏 0 元（最高限制单价详见征集文件）；获取征集文件 2026-12-14 至 2026-12-27；响应文件递交截止及开启 2027-01-04 14:30（解密 14:30-15:00）；框架协议期限 1 年。资格：政府采购法第二十二条；不接受联合体；不允许进口产品；每个采购包只能用一个产品响应；供应商须为所投产品生产厂家或生产厂家唯一授权供应商（准入门槛高，待核，不记可投）。联系人：丁冀婕 010-82272321；系统技术 010-82273206/35。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-007",
        "name": "黑龙江省高级人民法院院机关信息化耗材采购（二次）（[230001]ZJXG[XJ]20260003-1）询价",
        "buyer": "黑龙江省高级人民法院",
        "province": "黑龙江", "city": "哈尔滨·南岗",
        "pub": "2026-12-14 14:50",
        "deadline": "2026-12-18 13:30",
        "deadline_type": "响应文件提交截止/开启",
        "budget": 1500000.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中国政府采购网黑龙江分网 / 黑龙江省政府采购管理平台",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261214_27872475.htm",
        "project_no": "[230001]ZJXG[XJ]20260003-1",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 0, "paper_kind": "硒鼓墨盒",
        "remark": "询价（二次）；预算 150 万元：包1 硒鼓墨盒等 856,800 元、包2 643,200 元；获取采购文件 2026-12-14 至 2026-12-17（已截止）；响应文件提交及开启 2026-12-18 13:30；合同签订后一年内。资格：政府采购法第二十二条，无特定资格要求，不接受联合体；公告未列其他资质，记待核不记符合。重要：购标/获取文件窗口已于 12-17 关闭，仅已获取采购文件者可按期递交；准入待核，不记可投。联系人：姜女士、李志超 0451-87003479；采购人 0451-82794627。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-008",
        "name": "重庆理工大学A4彩色打印机采购项目（CQS26A07248）框架协议二次竞价",
        "buyer": "重庆理工大学",
        "province": "重庆", "city": "重庆·两江",
        "pub": "2026-12-17 10:00",
        "deadline": "2026-12-25 11:00",
        "deadline_type": "报价截止（框架协议二次竞价）",
        "budget": 1840.0,
        "cat_key": "3C数码",
        "source_platform": "重庆市政府采购框架协议电子采购平台 / 中国政府采购网重庆分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261217_27895692.htm",
        "project_no": "CQS26A07248（竞价号 4154449095557121）",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 0, "paper_kind": "打印机",
        "remark": "框架协议二次竞价；预算金额栏 0 元，竞价包1总限价 1,840 元（A4彩色喷墨打印机 1 台，单价限价 1,840 元，采购包限价 2,000 元）；获取文件及报价 2026-12-25（报价 09:00-11:00）；交付 2027-01-08 前至重庆理工大学两江校区。资格：重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限，有现货能力；准入待核，不记可投。联系人：陈昶颖 18817872786。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261218-009",
        "name": "重庆理工大学A4黑白打印机采购项目（CQS26A07249）框架协议二次竞价",
        "buyer": "重庆理工大学",
        "province": "重庆", "city": "重庆·花溪",
        "pub": "2026-12-17 09:55",
        "deadline": "2026-12-25 11:00",
        "deadline_type": "报价截止（框架协议二次竞价）",
        "budget": 2100.0,
        "cat_key": "3C数码",
        "source_platform": "重庆市政府采购框架协议电子采购平台 / 中国政府采购网重庆分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261217_27895666.htm",
        "project_no": "CQS26A07249（竞价号 4154449334632449）",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 0, "paper_kind": "打印机",
        "remark": "框架协议二次竞价；预算金额栏 0 元，竞价包1总限价 2,100 元（A4黑白激光打印机 2 台，单价限价 1,050 元，采购包限价 1,200 元）；获取文件及报价 2026-12-25（报价 09:00-11:00）；交付 2027-01-08 前至重庆理工大学花溪校区。资格：重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限，有现货能力；准入待核，不记可投。联系人：包玮琨 15901815257。",
        "expired": False,
    },
]

# ---------- 本轮新回原文核验但已过期（2 条，单列不计在期） ----------
new_expired_items = [
    {
        "inq_id": "WEB-20261218-010",
        "name": "中华人民共和国商务部复印纸（框采）反拍采购（FP26121410015620）",
        "buyer": "中华人民共和国商务部",
        "province": "北京", "city": "北京·东城",
        "pub": "2026-12-14 09:01:32",
        "deadline": "2026-12-18 00:00:00",
        "deadline_type": "报价截止",
        "budget": 85000.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "https://buyer.zycg.gov.cn/mall-view/information/detail?noticeId=836788",
        "project_no": "FP26121410015620",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "反拍单；采购内容 复印纸（框采）1000，预算总金额 85,000 元；商品：金旗舰复印纸 A4 70克；报价截止 2026-12-18 00:00:00（本轮扫描时刻已过）；合同签订后 7 个日历日到货，收货地址北京市东城区东长安街2号商务部；须使用CA、有反拍单商品在售供应商可报价；有效报价不足3家自动废标。公告未公开联系人，平台线上报价。",
        "expired": True,
        "expired_note": "截止时间 2026-12-18 00:00:00 早于 2026-12-18 扫描时刻，移入过期单列",
    },
    {
        "inq_id": "WEB-20261218-011",
        "name": "牡丹江医科大学附属红旗医院信息类办公用品采购项目（[230001]HLJYW[TP]20260001）竞争性谈判",
        "buyer": "牡丹江医科大学附属红旗医院",
        "province": "黑龙江", "city": "牡丹江·爱民",
        "pub": "2026-12-11 15:54",
        "deadline": "2026-12-17 09:00",
        "deadline_type": "响应文件提交截止/开启",
        "budget": 573080.5,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中国政府采购网黑龙江分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261211_27863189.htm",
        "project_no": "[230001]HLJYW[TP]20260001",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "信息类办公用品",
        "remark": "竞争性谈判；预算 573,080.50 元；获取采购文件 2026-12-14 至 2026-12-16；响应文件提交及开启 2026-12-17 09:00（本轮 12-18 扫描已过期）；合同期 365 日。资格：政府采购法第二十二条，无其他特定要求，不接受联合体；公告未列资质记待核不记符合。联系人：李女士 15645382075；采购人 0453-6602235。",
        "expired": True,
        "expired_note": "截止时间 2026-12-17 09:00 早于 2026-12-18 扫描时刻，移入过期单列",
    },
]

# 线索层不新增，继承前日
new_leads = []

# ---------- 重算上一版台账在期/过期 ----------
web_valid, web_expired = [], []
prev_collected_ids = set()
for q in prev_collect.get("web_collected", []) + prev_collect.get("web_expired", []):
    q = dict(q)
    prev_collected_ids.add(q.get("inq_id"))
    dt = parse_dt(q.get("deadline"))
    exp = (dt <= NOW) if dt else bool(q.get("expired"))
    q["expired"] = exp
    if exp:
        q["verify_state"] = q.get("verify_state") or "已核验"
        q["expired_note"] = "截止时间 %s 早于 2026-12-18 扫描时刻，移入过期单列" % q.get("deadline")
        web_expired.append(q)
    else:
        web_valid.append(q)

new_ids = []
for q in new_items:
    if q["inq_id"] in prev_collected_ids:
        continue
    new_ids.append(q["inq_id"])
    web_valid.append(q)

new_expired_ids = []
for q in new_expired_items:
    if q["inq_id"] in prev_collected_ids:
        continue
    new_expired_ids.append(q["inq_id"])
    web_expired.append(q)

# 线索层继承+新增去重
seen_lead = set()
leads = []
for q in prev_collect.get("web_leads", []) + new_leads:
    key = (q.get("source_url"), q.get("buyer"), q.get("name"))
    if key in seen_lead:
        continue
    seen_lead.add(key)
    leads.append(q)

# existing_filtered：继承 170 条并按当前时刻重算过期
existing = []
for q in prev_collect.get("existing_filtered", []):
    q = dict(q)
    dt = parse_dt(q.get("deadline"))
    q["expired"] = bool(dt and dt <= NOW) if dt else bool(q.get("expired"))
    existing.append(q)
existing_valid = [q for q in existing if not q.get("expired")]
existing_expired = [q for q in existing if q.get("expired")]

# ---------- 拼装当日采集台账 ----------
collect = {
    "meta": {
        "generated_at": NOW_S,
        "owner": "01杨炒面（2026-12-18 全国盘晨间扫描）",
        "baseline_date": DATE_DASH,
        "scope": "全国盘（不限东北/单省）；军政企、电商电子卖场、物资、框架协议；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件",
        "inherited_from": "inquiry_collect_20261217.json",
        "search_time": "2026-12-18 08:30-09:25 (Asia/Shanghai)",
        "time_window": "近 7 日（2026-12-11 至 2026-12-18）",
        "search_rounds": [
            "第1轮 中国政府采购网：12-16~12-18 复印纸/办公用品/办公耗材/信息化耗材/打印机公告",
            "第2轮 中央政府采购网电子卖场：12-14~12-17 复印纸框采反拍公告",
            "第3轮 框架协议/集采：中直机关及全国人大机关打印设备框架协议征集、复印纸二次竞价",
            "第4轮 地方分网：重庆/四川/黑龙江/北京等地询价、竞争性谈判、公开招标公告",
            "第5轮 逐条回原文核验：项目编号、预算、获取/投标截止、资格要求、公开联系人",
            "第6轮 军队采购网/公开检索：近 7 日未见可核官方原文的新增办公物资项目，不把登录态内公告或旧公告充数",
        ],
        "dedup_note": "本轮新增 9 条在期 L1 原文核验 + 2 条已过期原文核验；按 URL+采购单位+项目名与 12-17 台账及近 7 日底稿比对无重复；前日 3 条到期移入过期单列；线索层 11 条全部继承、不新增、不计入商机数。",
        "db_write": {"mode": "pending_05_backfill", "note": "由 05杨炒锅回填 v37_inquiry 并写 audit_log"},
        "personal_edition": False,
    },
    "caliber": {
        "total": len(existing),
        "existing_valid": len(existing_valid),
        "existing_expired": len(existing_expired),
        "web_valid": len(web_valid),
        "web_expired": len(web_expired),
        "web_new_today": len(new_ids),
        "new_verified_ids": new_ids,
        "new_expired_today": len(new_expired_ids),
        "new_expired_ids": new_expired_ids,
        "leads": len(leads),
        "note": "existing_* 为相关性过滤集 170 条按 2026-12-18 重算；web_valid 为近 7 日及滚动在期核验条目；本轮新增 9 条在期均回原文核验，采购准入待核、可投 0；2 条新过期与 3 条前日到期单列；11 条线索仅线索层、不计入商机数。",
    },
    "existing_filtered": existing,
    "existing_valid": existing_valid,
    "existing_expired": existing_expired,
    "web_collected": web_valid,
    "web_expired": web_expired,
    "web_leads": leads,
}
json.dump(collect, open(os.path.join(DATA, f"inquiry_collect_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 公开标讯核验台账 ----------
file_window = {
    "WEB-20261218-001": "2026-12-23 09:00-12:00、14:00-18:00（网上报价 12-23 09:00-11:00）",
    "WEB-20261218-002": "2026-12-23 09:00-12:00、14:00-18:00（网上报价 12-23 09:00-11:00）",
    "WEB-20261218-003": "2026-12-17 至 2026-12-21（电子化交易系统在线获取）",
    "WEB-20261218-004": "不适用（电子卖场反拍，报价截止前在线报价）",
    "WEB-20261218-005": "2026-12-15 至 2026-12-21（电子化交易系统在线获取）",
    "WEB-20261218-006": "2026-12-14 至 2026-12-27（中共中央直属机关采购中心框架协议采购系统）",
    "WEB-20261218-007": "2026-12-14 至 2026-12-17（已截止）",
    "WEB-20261218-008": "2026-12-25 09:00-12:00、14:00-18:00（网上报价 12-25 09:00-11:00）",
    "WEB-20261218-009": "2026-12-25 09:00-12:00、14:00-18:00（网上报价 12-25 09:00-11:00）",
}
packages = {
    "WEB-20261218-001": "6 包：A4 80g 彩色 100 包；A3 70g 白 250 包；A4 70g 白 4,800 包；A5 70g 白 500 包；A5 70g 彩色 450 包；A4 80g 白 850 包；包限价合计 109,250 元",
    "WEB-20261218-002": "1 包：A4 70g 白色优等品复印纸 480 包",
    "WEB-20261218-003": "采购包1：复印纸采购，合同期 1 年",
    "WEB-20261218-004": "复印纸（框采）30；商品：金旗舰复印纸 A4 70克",
    "WEB-20261218-005": "采购包1：办公耗材，合同期 1 年（具体见采购需求.pdf）",
    "WEB-20261218-006": "17 包：A4/A3 黑白/彩色打印机、票据打印机",
    "WEB-20261218-007": "2 包：包1 硒鼓墨盒等 856,800 元；包2 643,200 元",
    "WEB-20261218-008": "1 包：A4 彩色喷墨打印机 1 台",
    "WEB-20261218-009": "1 包：A4 黑白激光打印机 2 台",
}
quals = {
    "WEB-20261218-001": "重庆市政府采购网有效注册代理商，且具备对应采购包入围产品代理销售权限；有现货能力；满足交货时间地点条款",
    "WEB-20261218-002": "重庆市政府采购网有效注册代理商，且具备对应采购包入围产品代理销售权限；有现货能力；满足交货时间地点条款",
    "WEB-20261218-003": "政府采购法第二十二条；提供《中小企业声明函》等政策材料（货物由中小企业制造）；无特定资格要求；不接受联合体",
    "WEB-20261218-004": "中央政府采购网电子卖场有反拍单商品在售的供应商；须使用数字证书（CA）；有效报价不足 3 家自动废标",
    "WEB-20261218-005": "政府采购法第二十二条；提供《中小企业声明函》等政策材料；无特定资格要求；不接受联合体",
    "WEB-20261218-006": "政府采购法第二十二条；不接受联合体；不允许进口产品；每个采购包只能用一个产品响应；须为生产厂家或生产厂家唯一授权供应商",
    "WEB-20261218-007": "政府采购法第二十二条；无特定资格要求；不接受联合体；购标窗口 12-17 已关闭，仅已获取采购文件者可按期递交",
    "WEB-20261218-008": "重庆市政府采购网有效注册代理商，且具备对应采购包入围产品代理销售权限；有现货能力",
    "WEB-20261218-009": "重庆市政府采购网有效注册代理商，且具备对应采购包入围产品代理销售权限；有现货能力",
}
contacts = {
    "WEB-20261218-001": "刘赵佳鑫 13658321913",
    "WEB-20261218-002": "涂婷 62490347",
    "WEB-20261218-003": "胡老师 0818-3091342（开标评审 0818-3091347）；采购人 0818-2278288",
    "WEB-20261218-004": "公告未公开联系人；中央政府采购网电子卖场线上报价",
    "WEB-20261218-005": "张先生 0838-2312233；采购人 0838-2598766",
    "WEB-20261218-006": "丁冀婕 010-82272321；系统技术 010-82273206/35",
    "WEB-20261218-007": "姜女士、李志超 0451-87003479；采购人 0451-82794627",
    "WEB-20261218-008": "陈昶颖 18817872786",
    "WEB-20261218-009": "包玮琨 15901815257",
}
new_ledger = []
for q in new_items:
    new_ledger.append({
        "key": q["inq_id"],
        "project_name": q["name"],
        "buyer": q["buyer"],
        "province": q["province"], "city": q["city"],
        "platform": q["source_platform"],
        "project_no": q["project_no"],
        "published_at": q["pub"],
        "file_acquisition_window": file_window[q["inq_id"]],
        "bid_deadline": q["deadline"],
        "packages": packages[q["inq_id"]],
        "budget_cny": "%.2f 元" % q["budget"] if q["budget"] else "0 元（公告预算栏 0，最高限价/单价限价详见征集文件）",
        "qualification": quals[q["inq_id"]],
        "contact": contacts[q["inq_id"]],
        "gates_unverified": [
            "采购准入/授权/在售资格待核，不记可投",
            "公告未列资质记待核，不记符合",
        ],
        "classification": "有效公告·准入待核（不记可投）" if q["inq_id"] != "WEB-20261218-007" else "有效公告·购标窗口已关闭（仅已获取文件者可递交；准入待核，不记可投）",
        "url": q["source_url"],
        "source_level": "L1官方平台原文（已web_fetch核验）",
    })

expired_ledger = []
for q in web_expired:
    expired_ledger.append({
        "project_name": q.get("name"),
        "project_no": q.get("project_no", ""),
        "buyer": q.get("buyer"),
        "platform": q.get("source_platform", ""),
        "published_at": q.get("pub", ""),
        "file_acquisition_window": "",
        "bid_deadline": q.get("deadline", ""),
        "specific_qualification": "详见原公告",
        "contact": "略（详见原公告）",
        "verdict": q.get("expired_note") or ("截止时间已过（%s），已从在期清单移入过期单列；不再匹配客户" % q.get("deadline", "")),
        "url": q.get("source_url", ""),
        "source_level": "L1官方平台原文（已web_fetch核验）",
    })

ledger = {
    "ledger": f"public_bid_ledger_{DATE}",
    "date": DATE_DASH,
    "weekday": "Friday",
    "generated_at": NOW_S + " (Asia/Shanghai)",
    "owner_role": "01杨炒面（本轮由定时任务执行器在本地电脑实跑）",
    "scope": "全国盘（不限东北/单省），覆盖军政企、电商电子卖场、物资、框架协议；近 7 日公开采购公告、询比、框架协议/集采通知",
    "authorization": "仅公开公告与内部台账；不主动外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合",
    "dedup_keys": "URL + 采购单位 + 项目名（同单位同项目保留最新公告并合并分标包）",
    "data_cutoff": NOW_S + " (Asia/Shanghai)",
    "search_rounds": collect["meta"]["search_rounds"],
    "new_verified": new_ledger,
    "window_closed_or_expired": expired_ledger,
    "carried_open_from_db_not_reverified_this_run": {
        "count": len(existing_valid),
        "note": "库内既有非中铁过滤集 170 条中在期 %d 条为历史滚动，不在本轮 7 日窗内逐条重核" % len(existing_valid),
    },
    "leads_not_counted": [
        {
            "id": q["inq_id"], "layer": "L2电商/电子卖场或L3框架/询比转载源",
            "text": q["name"] + "；采购单位 " + q["buyer"] + "；截止 " + str(q.get("deadline", "")) + "；项目编号 " + str(q.get("project_no", "")) + "。" + q.get("remark", ""),
            "url": q["source_url"],
        } for q in leads
    ],
    "dedup_issues": [
        "12-17 台账中 3 条今日到期（河北省应急管理厅 12-17 10:00、国家消防救援局 12-17 09:00、商务部复印纸反拍 FP26121410025620 12-18 00:00），本轮从在期清单移入过期单列。",
        "本轮补核到 2 条已过期原文公告（商务部 FP26121410015620、牡丹江红旗医院），均已单列过期，不计在期。",
        "中直机关打印设备框架协议要求生产厂家或唯一授权供应商，公告未披露预算（预算栏 0），仅记有效公告待核，不记可投。",
        "11 条线索层全部继承前日，本轮未新增转载源；线索不计入商机数。",
    ],
    "counts": {
        "new_verified": len(new_ledger),
        "new_expired": len(new_expired_ids),
        "expired_total": len(expired_ledger),
        "leads_not_counted": len(leads),
        "carried_open_existing": len(existing_valid),
        "web_valid_total": len(web_valid),
        "web_expired_total": len(web_expired),
        "public_inquiry_count": len(existing_valid) + len(web_valid),
        "investable": 0,
    },
    "blocked": [
        "所有新核验公告均仅完成原文核对与准入待核，未做对外联系、报价或投标承诺。",
        "黑龙江高法信息化耗材购标窗口 12-17 已关闭，仅已获取采购文件者可按期递交；本轮不视为可投。",
        "军队采购网公开检索近 7 日未见可核官方原文新增办公物资项目（登录态内容未获取）；不把旧公告或登录态内信息充数。",
    ],
}
json.dump(ledger, open(os.path.join(DATA, f"public_bid_ledger_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 客户匹配：在 12-17 底稿上清理已截止，并记录新标讯核验 ----------
mdoc = json.loads(json.dumps(prev_match, ensure_ascii=False))
removed, kept = [], []
for cname, rec in mdoc.get("matches", {}).items():
    old_items = rec.get("items") or []
    if not old_items:
        continue
    new_kept = []
    for it in old_items:
        dt = parse_dt(it.get("deadline"))
        if dt and dt > NOW:
            new_kept.append(it)
            kept.append((cname, it.get("inq_id"), it.get("deadline")))
        else:
            removed.append((cname, it.get("inq_id"), it.get("title"), it.get("deadline")))
    if len(new_kept) != len(old_items):
        rec["items"] = new_kept
        if not new_kept:
            if rec.get("match_state") in ("已匹配", "强匹配", "弱匹配"):
                rec["match_state"] = "无匹配证据"
            rec["empty_note"] = ("原匹配标讯已开标/截止（%s 口径：只匹配未开标项目），已从客户分组移除；待有在期标讯再行匹配。"
                                 % NOW.strftime("%Y-%m-%d"))
        else:
            rec["note_prune"] = "已剔除截止时间早于 %s 的标讯 %d 条" % (NOW.strftime("%Y-%m-%d %H:%M"), len(old_items) - len(new_kept))

# 新增弱匹配 1：北京铭邦科技有限公司（外交部复印纸反拍）
mb = mdoc["matches"]["北京铭邦科技有限公司"]
mb["match_state"] = "弱匹配"
mb["empty_note"] = ""
mb.setdefault("items", []).append({
    "inq_id": "WEB-20261218-004",
    "source": "web",
    "title": new_items[3]["name"],
    "buyer": new_items[3]["buyer"],
    "province": "北京",
    "city": "北京",
    "cat_key": "办公纸品/耗材",
    "budget": 2730.0,
    "deadline": "2026-12-22 15:15:00",
    "deadline_type": "报价截止",
    "level": "M2",
    "dims": {
        "geo": "命中：台账属地北京/北京，与标讯北京/东城同城（事实：roster 登记属地）",
        "category": "推断：top_l2=办公（后保物资），与复印纸框采反拍同属办公保障大类；未核到复印纸/金旗舰在售记录",
        "history": "弱：台账 10 单/复购 9，v37 去重单 0，缺办公纸品历史品类证据",
    },
    "reason": "推理链：属地北京一致 → 客户品类标签为办公，与外交部复印纸（框采）反拍大类相邻；但 v37 无去重成交、无纸品历史单，且反拍要求反拍单商品（金旗舰 A4 70g）在售与 CA 数字证书，客户是否在售/持证待核，本轮仅作观察型匹配。",
    "evidence": "待核实",
    "strategy": {
        "entry": "验证型切入点：属地北京与标讯北京/东城同城（roster 事实）；top_l2=办公，与外交部复印纸反拍大类相邻；但无纸品历史成交与金旗舰在售记录，仅停留在标签层。",
        "next": "先核对客户是否具备中央政府采购网电子卖场金旗舰 A4 70g 在售资格及有效 CA；再核反拍规则（2026-12-22 15:15 截止、有效报价不足 3 家自动废标）。两项核实前不联系客户、不报价，不构成可投判断。",
        "basis": "草稿 dims：geo 命中（台账北京）、category 推断（top_l2=办公，与办公纸品/耗材大类相邻）、history 弱（台账 10 单/复购 9，v37 去重 0）；台账 strategy 风险低、复购高但品类窄。",
        "evidence": "待核实",
    },
    "status": "在期",
    "expired": False,
    "admission": "门槛待核：品牌在售/CA/供货能力未核，不构成可投或成交判断",
    "investable": False,
})

# 新增弱匹配 2：哈尔滨合智创达科技发展有限公司（黑龙江高法信息化耗材）
hz = mdoc["matches"]["哈尔滨合智创达科技发展有限公司"]
hz["match_state"] = "弱匹配"
hz["empty_note"] = ""
hz.setdefault("items", []).append({
    "inq_id": "WEB-20261218-007",
    "source": "web",
    "title": new_items[6]["name"],
    "buyer": new_items[6]["buyer"],
    "province": "黑龙江",
    "city": "哈尔滨",
    "cat_key": "办公纸品/耗材",
    "budget": 1500000.0,
    "deadline": "2026-12-18 13:30",
    "deadline_type": "响应文件提交截止/开启",
    "level": "M2",
    "dims": {
        "geo": "命中：台账属地黑龙江/哈尔滨，与标讯哈尔滨/南岗同城（事实：roster 登记属地）",
        "category": "推断：top_l2=办公（行业物资），与硒鼓、粉盒等信息化耗材同属办公保障；无硒鼓粉盒历史成交",
        "history": "弱：台账 3 单/复购 2/0.08 万元，v37 去重单 0，样本薄",
    },
    "reason": "推理链：属地哈尔滨一致 → 客户品类标签为办公，与省高院信息化耗材（硒鼓墨盒）大类相邻；但仅 3 单/0.08 万元、v37 无去重成交，且购标窗口 12-17 已关闭、响应截止 12-18 13:30，仅已获取文件者可递交；本轮仅作观察型匹配，不构成可投。",
    "evidence": "待核实",
    "strategy": {
        "entry": "验证型切入点：属地黑龙江/哈尔滨与标讯哈尔滨/南岗同城（roster 事实）；top_l2=办公，与硒鼓墨盒等信息化耗材大类相邻；但无对应历史成交、样本薄。",
        "next": "核对客户 3 单历史 SKU 与是否已获取采购文件/具备硒鼓粉盒供货授权；如未获取文件，直接记录窗口关闭阻断，不追单、不对外联系、不报价。",
        "basis": "草稿 dims：geo 命中（台账哈尔滨）、category 推断（top_l2=办公，与硒鼓粉盒同类相邻）、history 弱（台账 3 单/复购 2/0.08 万元，v37 去重 0）。",
        "evidence": "待核实",
    },
    "status": "在期",
    "expired": False,
    "admission": "门槛待核：购标窗口已关闭，仅已获取文件者可递交；不构成可投或成交判断",
    "investable": False,
})

# 重算 funnel
grp_with_items = [r for r in mdoc.get("matches", {}).values() if r.get("items")]
items_m1 = items_m2 = 0
matched_m1 = weak_m2 = 0
for r in grp_with_items:
    lvls = [it.get("level") for it in r["items"]]
    m1n = sum(1 for x in lvls if x == "M1")
    m2n = sum(1 for x in lvls if x == "M2")
    items_m1 += m1n; items_m2 += m2n
    if m1n: matched_m1 += 1
    if m2n: weak_m2 += 1
fun = mdoc.setdefault("funnel", {})
fun.update({
    "customers_total": len(mdoc.get("matches", {})),
    "matched_m1": matched_m1,
    "weak_m2": weak_m2,
    "no_evidence": len(mdoc.get("matches", {})) - len(grp_with_items),
    "items_m1": items_m1,
    "items_m2": items_m2,
    "web_items": items_m1 + items_m2,
})
review_basis = {
    "WEB-20261218-001": "底册无重庆属地客户；属地维未命中 → 无匹配证据。",
    "WEB-20261218-002": "底册无重庆属地客户；属地维未命中 → 无匹配证据。",
    "WEB-20261218-003": "底册四川客户在宜宾/未知，无达州属地；办公纸品历史证据缺 → 无匹配证据。",
    "WEB-20261218-004": "弱匹配北京铭邦科技（M2）：属地北京命中、top_l2=办公与复印纸大类相邻；但无纸品历史/金旗舰在售/CA 证据，仅观察型匹配，不构成可投。",
    "WEB-20261218-005": "底册四川客户在宜宾/未知，无德阳属地；办公耗材历史证据缺 → 无匹配证据。",
    "WEB-20261218-006": "北京客户中北京铭邦 top_l2=办公但无打印设备历史；项目要求生产厂家或唯一授权供应商，证据不足 → 无匹配证据，不硬配。",
    "WEB-20261218-007": "弱匹配哈尔滨合智创达（M2）：属地哈尔滨命中、top_l2=办公与硒鼓墨盒相邻；但仅3单/0.08万元且购标窗口 12-17 已关闭，仅观察型匹配，不构成可投。",
    "WEB-20261218-008": "底册无重庆属地客户；属地维未命中 → 无匹配证据。",
    "WEB-20261218-009": "底册无重庆属地客户；属地维未命中 → 无匹配证据。",
}
review_today = [
    {"inq_id": q["inq_id"], "title": q["name"], "buyer": q["buyer"], "province": q["province"],
     "city": q["city"], "cat_key": q["cat_key"], "deadline": q["deadline"], "deadline_type": q["deadline_type"],
     "match_state": "弱匹配（M2）" if q["inq_id"] in ("WEB-20261218-004", "WEB-20261218-007") else "无匹配证据",
     "basis": review_basis[q["inq_id"]]}
    for q in new_items
]
fun["review_20261218"] = review_today
unmatched_ids = ["WEB-20261218-001", "WEB-20261218-002", "WEB-20261218-003", "WEB-20261218-005", "WEB-20261218-006", "WEB-20261218-008", "WEB-20261218-009"]
fun["web_unmatched"] = (fun.get("web_unmatched") or []) + [
    {"inq_id": x["inq_id"], "reason": x["basis"]} for x in review_today if x["inq_id"] in unmatched_ids
]
fun["review_note_20261218"] = "20261218 新核验在期 9 条逐条比对 96 户底册：2 条形成弱匹配 M2（北京铭邦-外交部复印纸反拍、哈尔滨合智创达-黑龙江高法信息化耗材），均仅观察不构成可投；7 条无匹配证据；未新增强匹配、未外联。"

cal = mdoc.setdefault("caliber", {})
cal.update({
    "web_collected_verified": len(web_valid),
    "web_expired": len(web_expired),
    "web_new_today": len(new_items),
    "web_leads": len(leads),
    "existing_filtered": len(existing),
    "existing_valid": len(existing_valid),
    "existing_expired": len(existing_expired),
    "public_inquiry_count": len(existing_valid) + len(web_valid),
    "db_read_at": NOW_S,
    "match_pruned_expired": len(removed),
    "matched_items": items_m1 + items_m2,
    "matched_customers": len(grp_with_items),
    "match_rule": "只匹配未开标项目（deadline > 当前时刻），已截止项目不再匹配客户；需属地/品类/历史至少两类证据，不硬配",
    "note": "公开标讯=%d（既有在期 %d + 联网在期 %d）；过期单列 %d；线索 %d 不计入；本轮新增 M2 弱匹配 2 条，不构成可投。" % (
        len(existing_valid) + len(web_valid), len(existing_valid), len(web_valid), len(web_expired), len(leads)),
})
meta = mdoc.setdefault("meta", {})
meta.update({
    "generated_at": DATE_DASH,
    "baseline_date": DATE_DASH,
    "inherited_from": "cust_inq_match_20261217.json",
    "pruned_at": NOW_S,
    "prune_note": "2026-12-18 晨扫口径：删除已截止匹配 %d 条，保留在期匹配 %d 条 / %d 户；新增 M2 弱匹配 2 条（2 户）。" % (
        len(removed), len(kept), len(grp_with_items)),
    "prune_removed": [{"cust": c, "inq_id": i, "title": t, "deadline": d} for c, i, t, d in removed],
    "refresh_note": "本轮动作：①继承 12-17 匹配底稿并按 12-18 当前时刻清理已截止匹配；②新增北京铭邦-外交部复印纸反拍、哈尔滨合智创达-黑龙江高法信息化耗材 2 条 M2 弱匹配；③其余 7 条新核验均无匹配证据；④未新增强匹配、未外联、未报价。",
})
json.dump(mdoc, open(os.path.join(DATA, f"cust_inq_match_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 01 产物锚点 ----------
staging = {
    "date": DATE_DASH, "role": "01杨炒面", "generated_at": NOW_S,
    "source_ledger": os.path.join(DATA, f"public_bid_ledger_{DATE}.json"),
    "items": new_ledger,
}
json.dump(staging, open(os.path.join(WORK, "staging_tenders.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------- 01 标讯台账 md ----------
lines = [
    "# 01杨炒面 · 标讯台账 2026-12-18", "",
    "- 生成时间：%s（Asia/Shanghai）" % NOW_S,
    "- 检索范围：全国盘，近 7 日（2026-12-11 至 2026-12-18），军政企/电商/物资/框架协议",
    "- 授权边界：仅公开公告与内部台账；不主动外联、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合", "",
    "## 一、本轮新回原文核验（在期 %d 条，准入待核、可投 0）" % len(new_ledger), "",
    "| 编号 | 采购单位 | 项目 | 截止 | 预算 | 来源 |", "|---|---|---|---|---|---|",
]
for x in new_ledger:
    lines.append("| %s | %s | %s | %s | %s | %s |" % (
        x["key"], x["buyer"], x["project_name"], x["bid_deadline"], x["budget_cny"], x["platform"]))
lines += ["", "## 二、本轮补核过期（2 条）", ""]
for q in new_expired_items:
    lines.append("- %s｜%s｜截止 %s｜%s" % (q["inq_id"], q["buyer"], q["name"], q["deadline"]))
lines += ["", "## 三、过期单列合计（%d 条）" % len(web_expired), ""]
for x in web_expired:
    lines.append("- %s｜%s｜截止 %s" % (x.get("inqu_id"), x.get("buyer"), x.get("deadline")))
lines += ["", "## 四、线索层（%d 条，不计入商机数）" % len(leads), ""]
for x in leads:
    lines.append("- %s｜%s｜%s｜%s" % (x["inq_id"], x["buyer"], x["name"], x.get("deadline", "")))
lines += ["", "## 五、口径", "",
          "- 现有在期库内 %d 条 + 联网核验在期 %d 条 = 公开标讯 %d 条；过期 %d 条；线索 %d 条。"
          % (len(existing_valid), len(web_valid), len(existing_valid) + len(web_valid), len(web_expired), len(leads)),
          "- 来源链接、项目编号、预算、报名/购标/投标截止均以公告原文核对；转载源只入线索层，不冒充官方原文。"]
open(os.path.join(REPORTS, f"01_标讯台账_{DATE}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

print(json.dumps({
    "generated_at": NOW_S,
    "new_verified": len(new_ledger),
    "new_expired_today": len(new_expired_ids),
    "expired_total": len(web_expired),
    "web_valid": len(web_valid),
    "web_expired": len(web_expired),
    "leads": len(leads),
    "existing_valid": len(existing_valid),
    "match_removed": len(removed),
    "match_kept": len(kept),
    "matched_customers": len(grp_with_items),
    "matched_items": items_m1 + items_m2,
}, ensure_ascii=False))