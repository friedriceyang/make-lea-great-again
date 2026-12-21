# -*- coding: utf-8 -*-
"""01杨炒面：2026-12-21 全国盘晨间标讯核验台账生成（只读 12-20 台账 + 12-21 新增原文核验）。
产出：inquiry_collect_20261221.json / public_bid_ledger_20261221.json / cust_inq_match_20261221.json
      work/20261221/01/staging_tenders.json / reports/01_标讯台账_20261221.md / reports/商机更新_20261221.md
不回写 ops.db，不改 index.html 与夜城成品。
"""
import json, os, copy
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
REP = os.path.join(M, "reports")
WORK = os.path.join(M, "work", "20261221", "01")
os.makedirs(WORK, exist_ok=True)
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
DAY = "2026-12-21"
COL_AT = NOW_S


def parse_dt(s):
    s = str(s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


base = json.load(open(os.path.join(DATA, "inquiry_collect_20261220.json"), encoding="utf-8"))
out = copy.deepcopy(base)

# 12-21 新增原文核验（9 条，均为 L1 官方公告原文）
new_items = [
    {
        "inq_id": "WEB-20261221-001",
        "name": "孝感市直行政事业单位通用办公设备及办公耗材集中采购项目（电脑、打印机）",
        "buyer": "孝感市机关事务服务中心本级",
        "province": "湖北", "city": "孝感",
        "pub": "2026-12-18 15:33",
        "deadline": "2027-01-11 09:30",
        "deadline_type": "投标截止/开标",
        "budget": 1849950.0,
        "cat_key": "办公设备",
        "source_platform": "中国政府采购网湖北分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261218_27906921.htm",
        "project_no": "8a848075a1ee01b701a262dc79707ef5（采购计划 420900-2026-01296）",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 0, "paper_kind": "电脑、打印机",
        "remark": "公开招标；预算/最高限价 184.995 万元；获取招标文件 2026-12-19 至 2026-12-25，湖北省政府采购电子交易数据汇聚平台供应商客户端（需注册+CA，售价0元）；提交投标文件截止/开标 2027-01-11 09:30（公告概览表另显示“开标时间2026-12-25 08:30/开始时间2026-12-25 08:30”，与正文项目概况冲突，以正文/项目概况为准并留证待核）；资格：政府采购法第二十二条、信用记录，无特定资格要求，不接受联合体/进口/分包，非专门面向中小微，小微价格扣除10%；采购人 0712-2280108，代理机构 孝感市政府采购中心，联系人 袁侨 0712-2280389。此前 LEAD-20261216-001 为征求意见，本条为正式招标公告（线索升级，移出线索层）。采购准入/CA/在售待核，不记可投。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-002",
        "name": "浙江省中医院年度生活用纸采购项目",
        "buyer": "浙江省中医院",
        "province": "浙江", "city": "杭州",
        "pub": "2026-12-19 20:25",
        "deadline": "2027-01-08 14:00",
        "deadline_type": "投标截止/开标",
        "budget": 1700000.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "中国政府采购网浙江分网",
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261219_27913916.htm",
        "project_no": "330000263210280000480-0625-26217K57",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 1, "paper_kind": "生活用纸（擦手纸/卷纸/抽纸）",
        "remark": "公开招标；预算/最高限价 170 万元；采购内容：擦手纸、大卷纸、小卷纸、内抽卷纸、平纹卫生纸、盒装抽纸等生活用纸（非复印纸，品类与主营业务匹配待核）；获取招标文件 2026-12-18 至 2027-01-08，政采云线上，售价0元；投标截止/开标 2027-01-08 14:00；资格：政府采购法第二十二条、信用记录，专门面向中小企业（投标产品制造商应为中小微企业，监狱/残疾人福利单位视同小微），无特定资格要求，接受联合体；采购人 袁老师 0571-87073125、叶老师 0571-87072309，代理 李良君/陈婷婷/沈佩文 0571-85860255、85826980。中小微声明/准入待核，不记可投。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-003",
        "name": "关于办公用纸的FPJJ20261220004反拍竞价采购项目",
        "buyer": "军队自采平台采购单位（公告未列，登录后查看）",
        "province": "全国（军队自采）", "city": "—",
        "pub": "2026-12-20 15:42:53",
        "deadline": "2026-12-25 12:00",
        "deadline_type": "反拍竞价截止（三轮报价，每轮20分钟）",
        "budget": 27400.0,
        "cat_key": "办公纸品/耗材",
        "source_platform": "军队自采平台（zc.plap.mil.cn）",
        "source_url": "https://zc.plap.mil.cn/noticedetail.html?type=hwjj&gonggaoguid=68bee463-66c1-4cc2-a809-0a497567e973",
        "project_no": "FPJJ20261220004",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 1, "paper_kind": "复印纸",
        "remark": "军队自采平台公开反拍竞价（三轮报价，每轮20分钟）；竞价 2026-12-25 11:00-12:00；商品：办公用纸 新绿天章 A4 70G 500张/包 8包/箱 复印纸 白色，商品编码0801043927，预算单价137.0元×200=27,400元；商品类型 文具耗材，付款方式延期支付，正常配送。公告页未列采购单位、收货地址、联系人及资格条件；军队自采平台供应商注册/CA与准入待核，不记可投。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-004",
        "name": "关于篷布的FPJJ20261220005反拍竞价采购项目",
        "buyer": "军队自采平台采购单位（公告未列，登录后查看）",
        "province": "全国（军队自采）", "city": "—",
        "pub": "2026-12-20 17:04:13",
        "deadline": "2026-12-25 13:00",
        "deadline_type": "反拍竞价截止（三轮报价，每轮20分钟）",
        "budget": 75869.64,
        "cat_key": "户外劳保",
        "source_platform": "军队自采平台（zc.plap.mil.cn）",
        "source_url": "https://zc.plap.mil.cn/noticedetail.html?type=hwjj&gonggaoguid=13d1204a-70f0-4832-afc2-10ef029bb43b",
        "project_no": "FPJJ20261220005",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 0, "paper_kind": "篷布",
        "remark": "军队自采平台公开反拍竞价（三轮报价，每轮20分钟）；竞价 2026-12-25 12:00-13:00；商品：[苏宁宜品] 篷布 SNYP-PB01 规格 绿色 1平方米，商品编码1202006615，预算单价23.46元×3234=75,869.64元；商品类型 汽车用品，付款方式延期支付，工作日配送。公告页未列采购单位、收货地址、联系人及资格条件；军队自采平台供应商注册/CA与准入待核，不记可投。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-005",
        "name": "成都市气象局激光打印机（框采）等协议比价项目",
        "buyer": "成都市气象局",
        "province": "四川", "city": "成都",
        "pub": "2026-12-18 15:28:47",
        "deadline": "2026-12-24 09:30",
        "deadline_type": "协议比价报价截止",
        "budget": 1200.0,
        "cat_key": "3C数码",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "https://buyer.zycg.gov.cn/mall-view/information/detail?noticeId=839404",
        "project_no": "XYBJ261218310020420",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 0, "paper_kind": "激光打印机",
        "remark": "协议比价（框采）；1台，预算1,200元，报价截止2026-12-24 09:30；候选品牌/型号 Lexmark MS331、沧田 CTP-3003DN、联想至像 L3500DN；须使用数字证书CA并按平台规则报价；准入/在售/CA待核，不记可投；公告未公开联系人，平台线上报价。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-006",
        "name": "中国人民银行清算总中心扫描仪（框采）等协议比价项目",
        "buyer": "中国人民银行清算总中心",
        "province": "北京", "city": "北京",
        "pub": "2026-12-18 10:06:56",
        "deadline": "2026-12-23 11:30",
        "deadline_type": "协议比价报价截止",
        "budget": 1500.0,
        "cat_key": "办公设备",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "https://buyer.zycg.gov.cn/mall-view/information/detail?noticeId=839265",
        "project_no": "XYBJ261218310013220",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 0, "paper_kind": "扫描仪",
        "remark": "协议比价（框采）；1台，预算1,500元，报价截止2026-12-23 11:30；候选品牌/型号 成者睿1800、方正FC1112、中晶 H-Screen 880L；须使用CA；准入/在售/CA待核，不记可投；公告未公开联系人，平台线上报价。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-007",
        "name": "四川大学台式计算机（2026框采）反拍采购项目",
        "buyer": "四川大学",
        "province": "四川", "city": "成都",
        "pub": "2026-12-17 11:58:21",
        "deadline": "2026-12-22 12:00",
        "deadline_type": "反拍报价截止",
        "budget": 400000.0,
        "cat_key": "3C数码",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "https://buyer.zycg.gov.cn/mall-view/information/detail?noticeId=838743",
        "project_no": "FP26121710046920",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 0, "paper_kind": "台式计算机",
        "remark": "反拍单；80台，预算400,000元，报价截止2026-12-22 12:00；品牌/型号 联想开天 E50h G1t-D025；此前同需求旧反拍有废标记录，本条为新单；须CA及在售；准入/在售/CA待核，不记可投；公告未公开联系人，平台线上报价。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-008",
        "name": "中国人民银行吉林市分行针式打印机（框采）反拍采购项目（FP26121710051620）",
        "buyer": "中国人民银行吉林市分行",
        "province": "吉林", "city": "吉林市",
        "pub": "2026-12-17 14:08:47",
        "deadline": "2026-12-22 15:00",
        "deadline_type": "反拍报价截止",
        "budget": 4490.0,
        "cat_key": "办公设备",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "https://shop.zycg.gov.cn/mall-view/information/detail?noticeId=838788",
        "project_no": "FP26121710051620",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 0, "paper_kind": "针式打印机",
        "remark": "反拍单；2台，预算4,490元，报价截止2026-12-22 15:00；型号 DPK910；须CA及在售；与同单位复印纸反拍（WEB-20261217-004）为不同项目，分别去重；准入/在售/CA待核，不记可投；公告未公开联系人，平台线上报价。",
        "expired": False
    },
    {
        "inq_id": "WEB-20261221-009",
        "name": "中国地质调查局扫描仪（框采）反拍采购项目（FP26121610057320）",
        "buyer": "中国地质调查局",
        "province": "北京", "city": "北京",
        "pub": "2026-12-16 19:24:25",
        "deadline": "2026-12-22 00:00",
        "deadline_type": "反拍报价截止",
        "budget": 4000.0,
        "cat_key": "办公设备",
        "source_platform": "中央政府采购网电子卖场（国采中心）",
        "source_url": "http://mkt.zycg.gov.cn/mall-view/information/detail?noticeId=838427",
        "project_no": "FP26121610057320",
        "collected_at": COL_AT, "verify_state": "已核验", "paper_flag": 0, "paper_kind": "扫描仪",
        "remark": "反拍单；1台，预算4,000元，报价截止2026-12-22 00:00；型号 影源 X2110A；须CA及在售；准入/在售/CA待核，不记可投；公告未公开联系人，平台线上报价。",
        "expired": False
    },
]

# 继承 12-20 在期，按当前时刻滚动：已到截止的移入过期
web_collected = []
web_expired = copy.deepcopy(out.get("web_expired", []))
rolling_expired_ids = []
for q in out.get("web_collected", []):
    dt = parse_dt(q.get("deadline"))
    if dt and dt <= NOW:
        q2 = copy.deepcopy(q)
        q2["expired"] = True
        q2["expired_note"] = "截止时间 %s 早于 %s 扫描时刻，移入过期单列" % (q.get("deadline"), NOW_S)
        q2["days_left"] = None
        web_expired.append(q2)
        rolling_expired_ids.append(q["inq_id"])
    else:
        q2 = copy.deepcopy(q)
        q2["expired"] = False
        web_collected.append(q2)

# 去重检查：URL + 采购单位 + 项目名
seen = set()
for q in web_collected + web_expired:
    seen.add((q.get("source_url", "").strip(), (q.get("buyer") or "").strip(), (q.get("name") or "").strip()))
for q in new_items:
    k = (q["source_url"], q["buyer"], q["name"])
    if k in seen:
        raise SystemExit("DUPLICATE " + q["inq_id"])
    seen.add(k)
web_collected.extend(new_items)

# 线索层：孝感征求意见线索已升级为正式公告，移出线索层（不计商机，避免双层重复）
leads = []
for x in out.get("web_leads", []):
    if x.get("inq_id") == "LEAD-20261216-001":
        continue
    y = copy.deepcopy(x)
    if x.get("inq_id") == "LEAD-20261217-002":
        y["verify_state"] = "转载源·待复核（12-21 10:00 截止，未取得官方原文）"
    leads.append(y)

existing_filtered = copy.deepcopy(out.get("existing_filtered", []))
existing_valid = []
existing_expired = []
for q in existing_filtered:
    dt = parse_dt(q.get("deadline"))
    if q.get("expired") or (dt and dt <= NOW):
        q2 = copy.deepcopy(q); q2["expired"] = True; existing_expired.append(q2)
    else:
        q2 = copy.deepcopy(q); q2["expired"] = False; existing_valid.append(q2)

out["existing_filtered"] = existing_filtered
out["existing_valid"] = existing_valid
out["existing_expired"] = existing_expired
out["web_collected"] = web_collected
out["web_expired"] = web_expired
out["web_leads"] = leads

out["meta"] = {
    "generated_at": COL_AT,
    "owner": "01杨炒面（2026-12-21 全国盘晨间扫描）",
    "baseline_date": DAY,
    "scope": "全国盘（不限东北/单省）；军政企、电商电子卖场、物资、框架协议；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件",
    "inherited_from": "inquiry_collect_20261220.json",
    "search_time": "2026-12-21 08:30-08:45 (Asia/Shanghai)",
    "time_window": "近 7 日（2026-12-14 至 2026-12-21）",
    "search_rounds": [
        "第1轮 中国政府采购网 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）：抓取 1,580 条唯一公告，其中日期≥2026-12-17 的 1,244 条，关键词命中 104 条；dylygg 第10页一次超时",
        "第2轮 地方分网回原文：孝感市直办公设备及办公耗材集中采购（电脑、打印机）、浙江省中医院年度生活用纸",
        "第3轮 军队自采平台：12-20 公开反拍竞价公告，新绿天章办公用纸、篷布 2 条；豆浆机属厨用电器、不纳入",
        "第4轮 中央政府采购网电子卖场：补核近 7 日在期协议比价/反拍 5 条（成都气象局打印机、清算总中心扫描仪、四川大学台式机、吉林市分行针式打印机、中国地质调查局扫描仪）；广州海关网络防火墙属网络安全设备、不纳入",
        "第5轮 逐条回原文核验：项目编号、预算/最高限价、获取文件窗口、投标/报价截止、资格要求、公开联系人",
        "第6轮 去重与滚动：与 12-20 台账按 URL+采购单位+项目名比对；滚动到期移出 %d 条；孝感线索升级为正式公告并移出线索层" % len(rolling_expired_ids)
    ],
    "dedup_note": "本轮新增 9 条在期 L1 原文核验；按 URL+采购单位+项目名与 12-20 台账比对无重复；滚动到期移出 %d 条；线索层 11→10 条（孝感征求意见线索升级为正式公告，移出线索层，不双层计数）。" % len(rolling_expired_ids),
    "db_write": {"mode": "pending_05_backfill", "note": "待 05杨炒锅备份后单事务回填 v37_inquiry"},
    "personal_edition": False
}

out["caliber"] = {
    "total": len(existing_filtered),
    "existing_valid": len(existing_valid),
    "existing_expired": len(existing_expired),
    "web_valid": len(web_collected),
    "web_expired": len(web_expired),
    "web_new_today": len(new_items),
    "new_verified_ids": [q["inq_id"] for q in new_items],
    "new_expired_today": 0,
    "new_expired_ids": [],
    "rolling_expired_today": len(rolling_expired_ids),
    "rolling_expired_ids": rolling_expired_ids,
    "leads": len(leads),
    "note": "existing_* 为相关性过滤集 170 条按 2026-12-21 重算；web_valid 为近 7 日及滚动在期核验条目；本轮新增 9 条在期均回原文核验，采购准入待核、可投 0；滚动到期 %d 条；线索层 10 条不计入商机数（孝感线索升级正式公告移出）。" % len(rolling_expired_ids)
}

json.dump(out, open(os.path.join(DATA, "inquiry_collect_20261221.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------- staging_tenders ----------
staging = {
    "date": DAY, "role": "01杨炒面", "generated_at": COL_AT,
    "source_ledger": os.path.join(DATA, "public_bid_ledger_20261221.json"),
    "items": new_items,
}
json.dump(staging, open(os.path.join(WORK, "staging_tenders.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------- public_bid_ledger ----------
new_verified = []
for q in new_items:
    new_verified.append({
        "key": q["inq_id"], "project_name": q["name"], "buyer": q["buyer"],
        "province": q["province"], "city": q["city"], "platform": q["source_platform"],
        "project_no": q["project_no"], "published_at": q["pub"],
        "file_acquisition_window": (q["remark"].split("获取招标文件")[1].split("；")[0].strip() if "获取招标文件" in q["remark"] else "见 remark / 公告原文"),
        "bid_deadline": q["deadline"], "packages": q["paper_kind"],
        "budget_cny": "%.2f 元" % q["budget"],
        "qualification": { 
            "WEB-20261221-001": "政府采购法第二十二条、信用记录；无特定资格要求；不接受联合体/进口/分包；非专门面向中小微，小微价格扣除10%",
            "WEB-20261221-002": "政府采购法第二十二条、信用记录；专门面向中小企业（投标产品制造商应为中小微企业）；无特定资格要求；接受联合体",
            "WEB-20261221-003": "公告未列资格条件，待核",
            "WEB-20261221-004": "公告未列资格条件，待核",
        }.get(q["inq_id"], "须CA并符合平台在售/报价规则；公告未列其他特定资格，待核"),
        "contact": {
            "WEB-20261221-001": "袁侨 0712-2280389；采购人 0712-2280108；代理 孝感市政府采购中心",
            "WEB-20261221-002": "李良君/陈婷婷/沈佩文 0571-85860255、85826980；采购人 袁老师 0571-87073125、叶老师 0571-87072309",
        }.get(q["inq_id"], "公告未公开联系人，平台线上报价/登录后查看"),
        "gates_unverified": ["采购准入/授权/在售资格待核，不记可投", "公告未列资质记待核，不记符合"],
        "classification": "有效公告·准入待核（不记可投）",
        "url": q["source_url"], "source_level": "L1官方平台原文（已web_fetch核验）",
        "remark": q["remark"],
    })
window_list = []
for q in web_expired:
    window_list.append({
        "project_name": q.get("name"), "project_no": q.get("project_no", ""), "buyer": q.get("buyer"),
        "platform": q.get("source_platform", ""), "published_at": q.get("pub", ""),
        "bid_deadline": q.get("deadline", ""), "verdict": q.get("expired_note") or "已过期，单列不计在期",
        "url": q.get("source_url", ""), "source_level": "L1官方平台原文",
    })
ledger = {
    "ledger": "public_bid_ledger_20261221", "date": DAY, "weekday": "Monday",
    "owner_role": "01杨炒面（本轮由定时任务执行器在本地电脑实跑）",
    "scope": "全国盘（不限东北/单省），覆盖军政企、电商电子卖场、物资、框架协议；近 7 日公开采购公告、询比、框架协议/集采通知",
    "authorization": "仅公开公告与内部台账；不主动外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合",
    "dedup_keys": "URL + 采购单位 + 项目名（同单位同项目保留最新公告并合并分标包）",
    "data_cutoff": COL_AT + " (Asia/Shanghai)",
    "search_rounds": out["meta"]["search_rounds"],
    "new_verified": new_verified,
    "window_closed_or_expired": window_list,
    "carried_open_from_db_not_reverified_this_run": [{"inq_id": q.get("inq_id"), "name": q.get("name"), "deadline": q.get("deadline"), "note": "库内既有 crcc 过滤集在期，本轮未重开原文"} for q in existing_valid],
    "leads_not_counted": leads,
    "dedup_issues": [
        "12-21 00:00-08:37 无滚动到期；涿鹿县（12-21 09:00）、吉林市分行复印纸（12-21 20:00）仍在期，若构建晚于截止须由后续扫描重判。",
        "孝感公告概览表出现“开标时间2026-12-25 08:30/开始时间2026-12-25 08:30”，与正文项目概况“2027-01-11 09:30”冲突，台账按正文记录并在 remark 留证待核。",
        "浙江省中医院为生活用纸（擦手纸/卷纸/抽纸），非复印纸，品类与主营匹配待核。",
        "广州海关网络防火墙（FP26121910016220，36万元，12-23 17:00）属网络安全设备、非办公纸品/3C主营，本轮不纳入有效标讯；豆浆机（FPJJ20261220001，1,341.10元）属厨用电器、不纳入。",
        "孝感征求意见线索 LEAD-20261216-001 已升级为正式公告 WEB-20261221-001，移出线索层；线索层保留 10 条，不计入商机数。"
    ],
    "blocked": [
        "所有新核验公告仅完成原文核对与准入待核，未做对外联系、报价或投标承诺。",
        "9 条新增均为有效公告但准入/CA/在售/中小微声明待核，可投 0。",
        "中国政府采购网 dylygg 栏目第10页一次抓取超时，其余栏目及页码正常；不把未打开条目充数。"
    ],
    "counts": {
        "new_verified": len(new_items), "new_expired": 0, "expired_total": len(web_expired),
        "leads_not_counted": len(leads), "carried_open_existing": len(existing_valid),
        "web_valid_total": len(web_collected), "web_expired_total": len(web_expired),
        "public_inquiry_count": len(existing_valid) + len(web_collected), "investable": 0
    },
}
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20261221.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------- cust_inq_match ----------
m = json.load(open(os.path.join(DATA, "cust_inq_match_20261218.json"), encoding="utf-8"))
removed = []
kept_items = 0
kept_cust = 0
for cname, rec in m["matches"].items():
    newlist = []
    for it in rec.get("items", []):
        dt = parse_dt(it.get("deadline"))
        if dt and dt <= NOW:
            removed.append({"cust": cname, "inq_id": it.get("inq_id"), "title": it.get("title"), "deadline": it.get("deadline")})
        else:
            newlist.append(it)
    rec["items"] = newlist
    if newlist:
        kept_items += len(newlist); kept_cust += 1
m["meta"]["generated_at"] = DAY
m["meta"]["baseline_date"] = DAY
m["meta"]["inherited_from"] = "cust_inq_match_20261218.json"
m["meta"]["refresh_note"] = "本轮继承 12-18 匹配底稿，按 12-21 08:xx 清理已截止匹配 1 条（哈尔滨合智创达-黑龙江高法）；新核验 9 条逐条比对 96 户底册均无匹配证据（属地/品类/历史不足，不硬配）；保留北京铭邦 2 条 M2 弱匹配；未新增强匹配、未外联、未报价。"
m["meta"]["pruned_at"] = COL_AT
m["meta"]["prune_note"] = "2026-12-21 晨扫口径：删除已截止匹配 1 条（哈尔滨合智创达 WEB-20261218-007，12-18 13:30 截止），保留在期匹配 2 条 / 1 户（北京铭邦 2 条 M2）。"
m["meta"]["prune_removed"] = removed
m["meta"]["warnings"] = [
    "匹配底稿按 12-21 采集台账（公开在期 = 既有在期 1 + 联网在期 %d）与 96 户底册重算；仅观察型弱匹配，不构成可投。" % len(web_collected),
    "12-21 晨扫未新取订单，订单基线沿用 12-17 17:09 双源回填。"
]
review = []
reasons = {
    "WEB-20261221-001": "底册湖北 5 户在荆州/荆门/武汉/未知，无孝感属地；武汉步步通 top_l2=办公但属地不同城且无纸品/设备历史 → 无匹配证据。",
    "WEB-20261221-002": "底册浙江 3 户在舟山/宁波，无杭州属地；生活用纸非复印纸，品类历史缺 → 无匹配证据。",
    "WEB-20261221-003": "军队自采平台公告未列采购单位/地址，属地维无法命中；底册无军队客户登记 → 无匹配证据。",
    "WEB-20261221-004": "军队自采平台公告未列采购单位/地址，属地维无法命中；底册无对应物资历史 → 无匹配证据。",
    "WEB-20261221-005": "底册四川客户在宜宾/未知，无成都属地；打印机品类无对应历史 → 无匹配证据。",
    "WEB-20261221-006": "北京铭邦 top_l2=办公，但扫描仪无历史成交；仅标签相邻不足以构成匹配 → 无匹配证据。",
    "WEB-20261221-007": "底册四川客户在宜宾/未知，无成都属地；台式机 80 台大额项目无历史 → 无匹配证据。",
    "WEB-20261221-008": "吉林市聚智商贸属地吉林市命中，但仅 3C数码 1 单/链路标签，针式打印机无历史，品类+历史双不足 → 无匹配证据。",
    "WEB-20261221-009": "北京铭邦 top_l2=办公，但扫描仪无历史成交；仅标签相邻不足以构成匹配 → 无匹配证据。",
}
for q in new_items:
    review.append({
        "inq_id": q["inq_id"], "title": q["name"], "buyer": q["buyer"], "province": q["province"], "city": q["city"],
        "cat_key": q["cat_key"], "deadline": q["deadline"], "deadline_type": q["deadline_type"],
        "match_state": "无匹配证据", "reason": reasons[q["inq_id"]]
    })
m["funnel"]["matched_m1"] = 0
m["funnel"]["weak_m2"] = kept_cust
m["funnel"]["no_evidence"] = 96 - kept_cust
m["funnel"]["items_m1"] = 0
m["funnel"]["items_m2"] = kept_items
m["funnel"]["web_items"] = kept_items
m["funnel"]["web_unmatched"] = [x for x in m["funnel"].get("web_unmatched", []) if x.get("inq_id") != "LEAD-20261216-001"] + review
m["funnel"]["review_20261221"] = review
m["funnel"]["review_note_20261221"] = "20261221 新核验 9 条逐条比对 96 户底册：属地/品类/历史三类证据均不足，均无匹配证据；保留北京铭邦 2 条 M2；清理已截止 1 条（哈尔滨合智创达-黑龙江高法）；未新增强匹配、未外联。"

cal = m["caliber"]
cal["inquiry_total"] = 787  # 更新为回填后实测在 05/00 阶段覆盖
cal["inquiry_total_note"] = "回填前 v37_inquiry 787 条（12-18 回填后口径；12-19/20 个人版未写库）；12-21 05 回填后以实测更新。"
cal["excluded_zhongtie"] = 741
cal["existing_filtered"] = 170; cal["existing_valid"] = 1; cal["existing_expired"] = 169
cal["db_web_rows"] = 46; cal["db_web_rows_note"] = "回填前库内 web 核验行 46 条（12-18 回填后）；12-21 05 回填后以实测更新。"
cal["web_collected_verified"] = len(web_collected)
cal["web_expired"] = len(web_expired)
cal["web_new_today"] = len(new_items)
cal["web_leads"] = len(leads)
cal["public_inquiry_count"] = len(existing_valid) + len(web_collected)
cal["db_read_at"] = COL_AT
cal["note"] = "公开标讯=%d（既有在期 %d + 联网在期 %d）；过期单列 %d；线索 %d 不计入；本轮新增 M2 弱匹配 0 条（保留北京铭邦 2 条），不构成可投。" % (
    len(existing_valid) + len(web_collected), len(existing_valid), len(web_collected), len(web_expired), len(leads))
cal["match_pruned_expired"] = len(removed)
cal["matched_items"] = kept_items
cal["matched_customers"] = kept_cust
m["caliber"] = cal
json.dump(m, open(os.path.join(DATA, "cust_inq_match_20261221.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------- 统计供报告 ----------
kinds = {}
for q in web_collected:
    kinds[q["cat_key"]] = kinds.get(q["cat_key"], 0) + 1
print(json.dumps({
    "generated_at": COL_AT, "existing_valid": len(existing_valid), "existing_expired": len(existing_expired),
    "web_valid": len(web_collected), "web_expired": len(web_expired), "web_new": len(new_items),
    "rolling_expired": rolling_expired_ids, "leads": len(leads), "public": len(existing_valid) + len(web_collected),
    "kinds": kinds, "matched_items": kept_items, "matched_customers": kept_cust, "removed": removed
}, ensure_ascii=False, indent=1))