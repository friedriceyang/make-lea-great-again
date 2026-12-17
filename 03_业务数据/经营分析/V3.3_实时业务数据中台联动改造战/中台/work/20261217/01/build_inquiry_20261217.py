# -*- coding: utf-8 -*-
"""2026-12-17 全国盘晨间商机采集台账构建（01杨炒面口径，实抓原文核验）。"""
import json, os, re
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
REPORTS = os.path.join(M, "reports")
WORK = os.path.join(M, "work", "20261217", "01")
os.makedirs(WORK, exist_ok=True)
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
DATE = "20261217"
DATE_DASH = "2026-12-17"


def parse_dt(s):
    s = str(s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


prev_collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261216.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261216.json"), encoding="utf-8"))

# ---------- 本轮新回原文核验的 L1 条目（4 条，均未开标） ----------
new_items = [
    {
        "inq_id": "WEB-20261217-001",
        "name": "重庆市万盛经济技术开发区人民医院复印纸采购项目（WSQ26A00226）框架协议二次竞价",
        "buyer": "重庆市万盛经济技术开发区人民医院",
        "province": "重庆", "city": "重庆·万盛",
        "pub": "2026-12-16 18:00",
        "deadline": "2026-12-22 11:00",
        "deadline_type": "报价截止（框架协议二次竞价）",
        "budget": 40000.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "重庆市政府采购框架协议电子采购平台 / 中国政府采购网重庆分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261216_27893111.htm",
        "project_no": "WSQ26A00226（竞价号 4154484965244930）",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "2 包：包1 A4 70g 优等品 2640 包限价 28,459.2 元；包2 A5 70g 优等品 1200 包限价 6,588 元；总预算 4.0 万元。获取文件及网上报价 2026-12-22 09:00-11:00（获取 09:00-12:00、14:00-18:00）；交付要求 2026-12-25 前送至医院指定两个库房。资格：重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限、有现货能力（准入待核，不记可投）。联系人：李新星 15123925053。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261217-002",
        "name": "成都市双流区妇幼保健院 2026 年办公设备耗材采购项目",
        "buyer": "成都市双流区妇幼保健院",
        "province": "四川", "city": "成都·双流",
        "pub": "2026-12-15 11:36",
        "deadline": "2027-01-12 10:00",
        "deadline_type": "投标截止/开标",
        "budget": 393194.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中国政府采购网四川分网 / 四川省政府采购一体化平台",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261215_27878740.htm",
        "project_no": "N5101162026000704",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 0, "paper_kind": "",
        "remark": "公开招标；预算 393,194 元；获取招标文件 2026-12-16 至 2026-12-22（电子化交易系统在线获取，售价 0 元）；投标截止及开标 2027-01-12 10:00；合同期 1 年按需配送。资格：政府采购法第二十二条 + 专门面向中小企业（提供《中小企业声明函》等），无特定资格要求，不接受联合体；公告未列其他资质，记待核不记符合（准入待核，不记可投）。联系人：何益、范方锐、李潇潇、周秦伊 028-85320556。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261217-003",
        "name": "宝兴县应急管理局 2026 年个人防护装备采购项目（竞争性谈判）",
        "buyer": "宝兴县应急管理局",
        "province": "四川", "city": "雅安·宝兴",
        "pub": "2026-12-15 17:28",
        "deadline": "2026-12-25 10:30",
        "deadline_type": "响应文件提交截止/开启",
        "budget": 400000.0,
        "cat_key": "户外劳保",
        "source_platform": "中国政府采购网四川分网 / 四川省政府采购一体化平台",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261215_27883283.htm",
        "project_no": "N5118272026000052",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 0, "paper_kind": "",
        "remark": "竞争性谈判；预算 400,000 元；获取采购文件 2026-12-16 至 2026-12-18（电子化交易系统在线获取，售价 0 元）；响应文件提交及开启 2026-12-25 10:30；合同签订之日起 7 日内交货安装。资格：政府采购法第二十二条 + 提供《中小企业声明函》等政策材料，无特定资格要求，不接受联合体；具体防护装备品类及授权未核实（准入待核，不记可投）。联系人：李女士 028-85155015（文件咨询）；采购人 0835-6821113。",
        "expired": False,
    },
    {
        "inq_id": "WEB-20261217-004",
        "name": "中国人民银行吉林市分行复印纸（框采）反拍采购（FP26121610041620）",
        "buyer": "中国人民银行吉林市分行",
        "province": "吉林", "city": "吉林",
        "pub": "2026-12-16 18:08:52",
        "deadline": "2026-12-21 20:00:00",
        "deadline_type": "报价截止",
        "budget": 11200.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "https://buyer.zycg.gov.cn/mall-view/information/detail?noticeId=838414",
        "project_no": "FP26121610041620",
        "collected_at": NOW_S,
        "verify_state": "已核验",
        "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "反拍单；采购内容 复印纸（框采），采购数量 100，预算总金额 11,200 元；商品为 亚美 80gA4 多功能复印纸 5包/箱；报价截止 2026-12-21 20:00:00；有效报价不足 3 家自动废标；须使用数字证书（CA），有反拍单中商品在售的供应商可参与（品牌/在售/CA 准入待核，不记可投）。公告未公开联系人，平台线上报价。",
        "expired": False,
    },
]

# ---------- 线索层：转载源可见但未取得官方原文直链，不计入商机数 ----------
new_leads = [
    {
        "inq_id": "LEAD-20261217-001",
        "name": "贵州南明经济开发区管理委员会 办公用品及耗材采购竞价公告",
        "buyer": "贵州南明经济开发区管理委员会",
        "province": "贵州", "city": "贵阳·南明",
        "deadline": "2026-12-17 18:00",
        "cat_key": "办公纸品/耗材",
        "verify_state": "转载源·待复核",
        "source_platform": "贵州政采云（转载：乙方宝/采招网）",
        "source_url": "https://www.yfbzb.com/inviteBid/detail/20261216_658102608.html",
        "project_no": "62026121636165278",
        "remark": "竞价 12-16 21:39 至 12-17 18:00；控制金额 13,000 元，文具套装/礼盒 1 批，品牌 得力/惠普/夏普；联系 王磊 18185040515。未取得贵州政采云官方原文直链，按转载源列线索层，不计入商机数。",
    },
    {
        "inq_id": "LEAD-20261217-002",
        "name": "重庆市渝西中学 2026 年打印机耗材采购（12 月）网上询价",
        "buyer": "重庆市渝西中学",
        "province": "重庆", "city": "重庆·九龙坡",
        "deadline": "2026-12-21 10:00",
        "cat_key": "办公纸品/耗材",
        "verify_state": "转载源·待复核",
        "source_platform": "九龙坡区小额采购数智服务平台（转载：乙方宝/采购与招标网）",
        "source_url": "https://www.yfbzb.com/inviteBid/detail/20261216_658098089.html",
        "project_no": "",
        "remark": "网上询价；预算 19,835 元，其他硒鼓/粉盒 1 批；网上报价发布公告后至 2026-12-21 10:00，须上传营业执照、报价单；公告联系人电话在转载源脱敏。未取得服务平台官方原文直链，列线索层，不计入商机数。",
    },
    {
        "inq_id": "LEAD-20261217-003",
        "name": "宁波象保合作区天然气有限公司 2026 年劳保用品采购方案",
        "buyer": "宁波象保合作区天然气有限公司",
        "province": "浙江", "city": "宁波",
        "deadline": "待核（转载源显示 2026-12-22 12:00）",
        "cat_key": "户外劳保",
        "verify_state": "转载源·待复核",
        "source_platform": "浙能集团智慧供应链一体化平台（转载：比地招标网/浙江招标网）",
        "source_url": "https://m.bidizhaobiao.com/info-871943321.html",
        "project_no": "P-XJ-20261216-000127",
        "remark": "询价采购；2026 年劳保用品采购；资格：独立法人营业执照，近年度 1 个及以上同类供货业绩，具体以浙能平台询价文件为准；报价文件在浙能集团智慧供应链一体化平台递交，需注册浙能供应商；联系人详见询价文件。截止时间与原文细节在转载源脱敏，列线索层，不计入商机数。",
    },
    {
        "inq_id": "LEAD-20261217-004",
        "name": "中国石油化工股份有限公司荆门分公司 20261214-18 特护劳保用品采购",
        "buyer": "中国石油化工股份有限公司荆门分公司",
        "province": "湖北", "city": "荆门",
        "deadline": "2026-12-18 13:08:09",
        "cat_key": "户外劳保",
        "verify_state": "转载源·待复核",
        "source_platform": "中国石化物资采购电子商务平台/易派客（转载：比地招标网/湖北招标网）",
        "source_url": "https://m.bidizhaobiao.com/info-871034690.html",
        "project_no": "XB20261215-1970-16315（询价单 XJD2026121500343627）",
        "remark": "询比采购；安全眼镜、耐磨手套、防护面屏支架、一次性丁腈手套、防化学护目镜、防冲击面屏等 6 项；报价截止 2026-12-18 13:08:09；接受生产商、代理商、流通商报价；须在中石化物资采购电商平台或易派客下载文件并递交；监督联系人彭成。官方原文需平台登录，列线索层，不计入商机数。",
    },
    {
        "inq_id": "LEAD-20261217-005",
        "name": "贵州贵安新区统筹城乡发展局 办公耗材及维修竞价公告",
        "buyer": "贵州贵安新区统筹城乡发展局",
        "province": "贵州", "city": "贵安新区",
        "deadline": "2026-12-17 18:00",
        "cat_key": "办公纸品/耗材",
        "verify_state": "转载源·待复核",
        "source_platform": "贵州政采云（转载：采招网）",
        "source_url": "https://www.bidcenter.com.cn/fuyinji/",
        "project_no": "62026121689769236",
        "remark": "竞价 12-16 23:22 至 12-17 18:00；办公耗材及维修；联系人 杨梅 0851-88911819。未取得官方原文直链，列线索层，不计入商机数。",
    },
]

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
        q["expired_note"] = "截止时间 %s 早于 2026-12-17 扫描时刻，移入过期单列" % q.get("deadline")
        web_expired.append(q)
    else:
        web_valid.append(q)

# 新核验条目去重后加入
new_ids = []
for q in new_items:
    if q["inq_id"] in prev_collected_ids:
        continue
    new_ids.append(q["inq_id"])
    web_valid.append(q)

# 线索层继承+新增去重（按 source_url + buyer + name）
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
        "owner": "01杨炒面（2026-12-17 全国盘晨间扫描）",
        "baseline_date": DATE_DASH,
        "scope": "全国盘（不限东北/单省）；军政企、电商电子卖场、物资、框架协议；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件",
        "inherited_from": "inquiry_collect_20261216.json",
        "search_time": "2026-12-17 08:30-08:55 (Asia/Shanghai)",
        "time_window": "近 7 日（2026-12-10 至 2026-12-17）",
        "search_rounds": [
            "第1轮 中国政府采购网：12-16 复印纸/办公用品/办公耗材/劳保/个人防护装备公告",
            "第2轮 中央政府采购网电子卖场：12-16 复印纸框采反拍公告",
            "第3轮 框架协议/集采：复印纸封闭式框架协议征集与二次竞价",
            "第4轮 北京/重庆/四川/贵州/浙江/湖北地方平台及转载源：办公用品、耗材、劳保询比",
            "第5轮 逐条回原文核验：项目编号、预算、发布/获取/投标截止、资格要求、公开联系人",
        ],
        "dedup_note": "本轮新增 4 条 L1 原文核验，按 URL+采购单位+项目名与 12-16 台账及近 7 日底稿比对无重复；5 条转载源未取得官方原文直链，放线索层不计商机数；过期标单列。",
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
        "leads": len(leads),
        "note": "existing_* 为相关性过滤集 170 条按 2026-12-17 重算；web_valid 为近 7 日及滚动在期核验条目；本轮新增 4 条均回原文核验，采购准入待核、可投 0；5 条转载源仅列线索层，不计入商机数。",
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
        "file_acquisition_window": {
            "WEB-20261217-001": "2026-12-22 09:00-12:00、14:00-18:00（网上报价 12-22 09:00-11:00）",
            "WEB-20261217-002": "2026-12-16 至 2026-12-22（电子化交易系统在线获取）",
            "WEB-20261217-003": "2026-12-16 至 2026-12-18（电子化交易系统在线获取）",
            "WEB-20261217-004": "不适用（电子卖场反拍，报价截止前在线报价）",
        }[q["inq_id"]],
        "bid_deadline": q["deadline"],
        "packages": {
            "WEB-20261217-001": "2 包：A4 70g 优等品 2640 包限价 28,459.2 元；A5 70g 优等品 1200 包限价 6,588 元",
            "WEB-20261217-002": "采购包1：2026 年办公设备耗材，合同期 1 年按需配送",
            "WEB-20261217-003": "采购包1：2026 年个人防护装备，合同签订后 7 日内交货安装",
            "WEB-20261217-004": "复印纸（框采）100，商品：亚美 80gA4 多功能复印纸 5包/箱",
        }[q["inq_id"]],
        "budget_cny": "%.2f 元" % q["budget"],
        "qualification": {
            "WEB-20261217-001": "重庆市政府采购网有效注册代理商，且具备对应采购包入围产品代理销售权限；有现货能力；满足交货时间地点条款",
            "WEB-20261217-002": "政府采购法第二十二条；专门面向中小企业（提供《中小企业声明函》等）；无特定资格要求；不接受联合体",
            "WEB-20261217-003": "政府采购法第二十二条；提供《中小企业声明函》等政策材料；无特定资格要求；不接受联合体",
            "WEB-20261217-004": "中央政府采购网电子卖场有反拍单商品在售的供应商；须使用数字证书（CA）；有效报价不足 3 家自动废标",
        }[q["inq_id"]],
        "contact": {
            "WEB-20261217-001": "李新星 15123925053",
            "WEB-20261217-002": "何益、范方锐、李潇潇、周秦伊 028-85320556；采购人 85808438",
            "WEB-20261217-003": "李女士 028-85155015（文件咨询）；采购人 0835-6821113",
            "WEB-20261217-004": "公告未公开联系人；中央政府采购网电子卖场线上报价",
        }[q["inq_id"]],
        "gates_unverified": [
            "采购准入/授权/在售资格待核，不记可投",
            "公告未列资质记待核，不记符合",
        ],
        "classification": "有效公告·准入待核（不记可投）",
        "url": q["source_url"],
        "source_level": "L1官方平台原文（已web_fetch核验）",
    })

expired_ledger = []
for q in prev_collect.get("web_collected", []):
    dt = parse_dt(q.get("deadline"))
    if dt and dt <= NOW:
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
            "verdict": "截止时间已过（%s），已从在期清单移入过期单列；不再匹配客户" % q.get("deadline", ""),
            "url": q.get("source_url", ""),
            "source_level": "L1官方平台原文（已web_fetch核验）",
        })

ledger = {
    "ledger": f"public_bid_ledger_{DATE}",
    "date": DATE_DASH,
    "weekday": "Thursday",
    "generated_at": NOW_S + " (Asia/Shanghai)",
    "owner_role": "01杨炒面（本轮由定时任务执行器在本地电脑实跑，未拉起独立子Agent，见晨间报告执行说明）",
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
            "text": q["name"] + "；采购单位 " + q["buyer"] + "；截止 " + q["deadline"] + "；项目编号 " + q["project_no"] + "。" + q["remark"],
            "url": q["source_url"],
        } for q in new_leads
    ],
    "dedup_issues": [
        "12-16 台账中 4 条至今已截止（重庆工商大学 12-16 11:00、重庆川仪 12-16 10:00、中国民用航空局 12-16 14:58、中国国际贸易促进委员会 12-17 00:00），本轮从在期清单移入过期单列。",
        "12-16 台账 25 条 web_collected 均未写入 ops.db（个人版只读），本轮由 05 统一幂等回填；不覆盖既有旧编号。",
        "转载源 5 条未取得官方原文直链，按线索层处理，不计入商机数；不把转载源冒充官方原文。",
    ],
    "counts": {
        "new_verified": len(new_ledger),
        "new_expired": len(expired_ledger),
        "leads_not_counted": len(new_leads),
        "carried_open_existing": len(existing_valid),
        "web_valid_total": len(web_valid),
        "web_expired_total": len(web_expired),
        "public_inquiry_count": len(existing_valid) + len(web_valid),
        "investable": 0,
    },
    "blocked": [
        "贵州南明经开区、贵州贵安新区、重庆渝西中学 3 条转载源未取得官方原文直链，暂列线索层待复核。",
        "宁波象保合作区天然气、中石化荆门分公司 2 条企业采购平台需注册/登录才能读原文，暂列线索层待复核。",
        "所有新核验公告均仅完成原文核对与准入待核，未做对外联系、报价或投标承诺。",
    ],
}
json.dump(ledger, open(os.path.join(DATA, f"public_bid_ledger_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 客户匹配：在 12-16 底稿上清理已截止，并记录新标讯核验 ----------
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
review_today = [
    {"inq_id": q["inq_id"], "title": q["name"], "buyer": q["buyer"], "province": q["province"],
     "city": q["city"], "cat_key": q["cat_key"], "deadline": q["deadline"], "deadline_type": q["deadline_type"],
     "match_state": "无匹配证据",
     "basis": {
         "WEB-20261217-001": "底册无重庆属地客户；属地维未命中，办公纸品/耗材无对应历史证据 → 无匹配证据。",
         "WEB-20261217-002": "底册四川客户在宜宾/未知，无成都双流属地；办公纸品/耗材历史证据缺 → 无匹配证据。",
         "WEB-20261217-003": "底册四川客户在宜宾/未知，无雅安宝兴属地；四川客户户外品类仅零散样本，属地+品类两维不足 → 无匹配证据。",
         "WEB-20261217-004": "底册吉林客户中吉林市聚智商贸仅 3C数码 1 单、top_l2 链路；属地命中但品类与历史双不足；其他吉林客户在长春/通化/未知 → 无匹配证据。",
     }[q["inq_id"]]}
    for q in new_items
]
fun["review_20261217"] = review_today
fun["web_unmatched"] = (fun.get("web_unmatched") or []) + [
    {"inq_id": x["inq_id"], "reason": x["basis"]} for x in review_today
]
fun["review_note_20261217"] = "20261217 新核验 4 条逐条比对 96 户底册：属地/品类/历史三类证据均不足，均无匹配证据；未新增分组、未虚增匹配；已截止匹配按口径清理。"

cal = mdoc.setdefault("caliber", {})
cal.update({
    "web_collected_verified": len(web_valid),
    "web_expired": len(web_expired),
    "web_new_today": len(new_items),
    "web_leads": len(leads),
    "public_inquiry_count": len(existing_valid) + len(web_valid),
    "db_read_at": NOW_S,
    "match_pruned_expired": len(removed),
    "matched_items": items_m1 + items_m2,
    "matched_customers": len(grp_with_items),
    "match_rule": "只匹配未开标项目（deadline > 当前时刻），已截止项目不再匹配客户",
})
meta = mdoc.setdefault("meta", {})
meta.update({
    "generated_at": DATE_DASH,
    "baseline_date": DATE_DASH,
    "inherited_from": "cust_inq_match_20261216.json",
    "pruned_at": NOW_S,
    "prune_note": "2026-12-17 晨扫口径：删除已截止（已开标）匹配 %d 条，保留在期匹配 %d 条 / %d 户" % (len(removed), len(kept), len(grp_with_items)),
    "prune_removed": [{"cust": c, "inq_id": i, "title": t, "deadline": d} for c, i, t, d in removed],
    "refresh_note": "本轮动作：①继承 12-16 匹配底稿并按 12-17 当前时刻清理已截止匹配；②对 12-17 新核验 4 条逐条比对 96 户底册，均无匹配证据；③未新增分组、未虚增匹配、未外联客户、未报价。",
})
json.dump(mdoc, open(os.path.join(DATA, f"cust_inq_match_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 01 产物锚点：staging_tenders.json（items 数=新核验数） ----------
staging = {
    "date": DATE_DASH, "role": "01杨炒面", "generated_at": NOW_S,
    "source_ledger": os.path.join(DATA, f"public_bid_ledger_{DATE}.json"),
    "items": new_ledger,
}
json.dump(staging, open(os.path.join(WORK, "staging_tenders.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------- 01 标讯台账 md ----------
lines = [
    "# 01杨炒面 · 标讯台账 2026-12-17", "",
    "- 生成时间：%s（Asia/Shanghai）" % NOW_S,
    "- 检索范围：全国盘，近 7 日（2026-12-10 至 2026-12-17），军政企/电商/物资/框架协议",
    "- 授权边界：仅公开公告与内部台账；不主动外联、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合", "",
    "## 一、本轮新回原文核验（%d 条，准入待核、可投 0）" % len(new_ledger), "",
    "| 编号 | 采购单位 | 项目 | 截止 | 预算 | 来源 |", "|---|---|---|---|---|---|",
]
for x in new_ledger:
    lines.append("| %s | %s | %s | %s | %s | %s |" % (
        x["key"], x["buyer"], x["project_name"], x["bid_deadline"], x["budget_cny"], x["platform"]))
lines += ["", "## 二、过期/截止移出（%d 条）" % len(expired_ledger), ""]
for x in expired_ledger:
    lines.append("- %s｜%s｜截止 %s" % (x["buyer"], x["project_name"], x["bid_deadline"]))
lines += ["", "## 三、线索层（%d 条，不计入商机数）" % len(leads), ""]
for x in leads:
    lines.append("- %s｜%s｜%s｜%s" % (x["inq_id"], x["buyer"], x["name"], x["deadline"]))
lines += ["", "## 四、口径", "",
          "- 现有在期库内 %d 条 + 联网核验在期 %d 条 = 公开标讯 %d 条；过期 %d 条；线索 %d 条。"
          % (len(existing_valid), len(web_valid), len(existing_valid) + len(web_valid), len(web_expired), len(leads)),
          "- 来源链接、项目编号、预算、报名/购标/投标截止均以公告原文核对；转载源只入线索层，不冒充官方原文。"]
open(os.path.join(REPORTS, f"01_标讯台账_{DATE}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

print(json.dumps({
    "generated_at": NOW_S, "new_verified": len(new_items), "new_expired": len(expired_ledger),
    "web_valid": len(web_valid), "web_expired": len(web_expired), "leads": len(leads),
    "existing_valid": len(existing_valid), "match_removed": len(removed), "match_kept": len(kept),
    "matched_customers": len(grp_with_items),
}, ensure_ascii=False))