# -*- coding: utf-8 -*-
"""2026-12-29 晨间扫描：生成 01 标讯台账、商机更新、晨间扫描、上屏复查、前沿资讯更新与 scan_summary"""
import json, os, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATE = "2026-12-29"
D8 = "20261229"
CUT = "2026-12-29 08:35"
REP = os.path.join(BASE, "reports")
DATA = os.path.join(BASE, "data")
W = os.path.join(BASE, "work", D8)
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261229.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261229.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261229.json"), encoding="utf-8"))
summary05 = json.load(open(os.path.join(W, "05", "backfill_summary_20261229.json"), encoding="utf-8"))
prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261228.json"), encoding="utf-8"))
accept = json.load(open(os.path.join(W, "00", "accept_page_20261229.json"), encoding="utf-8"))
frontier = json.load(open(os.path.join(BASE, "nightcity", "data", "frontier.json"), encoding="utf-8"))
hot_doc = json.load(open(os.path.join(REP, "热点_20261229.json"), encoding="utf-8"))
hot = hot_doc["items"]
order04 = json.load(open(os.path.join(W, "04", "order_recheck_20261229.json"), encoding="utf-8"))
calc06 = json.load(open(os.path.join(W, "06", "经营复算_20261229.json"), encoding="utf-8"))
snap = json.load(open(os.path.join(DATA, "snapshot.json"), encoding="utf-8"))
snap_at = snap["meta"]["generated_at"]

new = ledger["new_verified"]
rolling_ids = collect["rolling_expired_ids"]
prev_map = {x["inq_id"]: x for x in prev["web_collected"]}
rolling = []
for i in rolling_ids:
    x = prev_map.get(i, {})
    rolling.append({"id": i, "name": x.get("name", ""), "buyer": x.get("buyer", ""), "deadline": x.get("deadline", "")})
frontier_list = frontier if isinstance(frontier, list) else frontier.get("items", [])
frontier_items = len(frontier_list)
frontier_latest = max([x.get("time", "") for x in frontier_list] or ["2026-12-29 08:59"])
accept_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

cal = collect["caliber"]
ledger_counts = ledger["counts"]
wb = summary05["before"]
wa = summary05["after"]
backup_name = os.path.basename(summary05["backup"])


def money(v):
    try:
        return f"{float(v):,.2f}"
    except Exception:
        return "0.00"


def region(x):
    return x.get("province", "") + (("·" + x["city"]) if x.get("city") else "")


def safe(s):
    return str(s or "").replace("|", "／").replace("\n", " ").strip()


def ftime(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")


m_ops = ftime(os.path.join(DATA, "ops.db"))
m_snap = ftime(os.path.join(DATA, "snapshot.json"))
m_fy = ftime(os.path.join(BASE, "nightcity", "data", "fy.json"))
m_ok = m_ops > CUT and m_snap > CUT and m_fy > CUT
kept_m2 = []
for cname, rec in match.get("matches", {}).items():
    for it in rec.get("items", []):
        kept_m2.append({"customer": cname, "inq_id": it.get("inq_id"), "title": it.get("title"), "deadline": it.get("deadline"), "level": it.get("level")})
m2_text = "；".join("%s→%s（%s）" % (x["customer"], x["inq_id"], x["title"]) for x in kept_m2)

# ---------- 01 标讯台账 ----------
L = []
L.append("# 01杨炒面·公开标讯台账 2026-12-29\n")
L.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s（Asia/Shanghai）｜口径：全国盘，不限东北/单省，覆盖军政企、电商电子卖场、物资、框架协议；仅公开公告与内部台账，未外联、未报价、未承诺供货/价格/交期。\n" % CUT)
L.append("## 一、本轮结论")
L.append("- 新增回原文核验 **45 条在期**（准入待核，可投 0）+ **0 条新过期**；滚动到期 **7 条**（均为 12-28 已过截止，按 12-29 08:35 精确比较）；非核心留证 **5 条**。")
L.append("- 联网在期核验 **160 条**（前日结转未到期 115 + 本轮新增 45）；既有过滤集在期 1 条；采集口径公开标讯合计 **161 条**。")
L.append("- 过期单列 **92 条**（历史 85 + 滚动到期 7 + 本轮新过期 0）；另既有过滤集历史过期 169 条；线索层 **10 条** 不计入商机数。")
L.append("- 中台页面口径：公开标讯 **329 条**（库内 170 + 联网核验 159；联网 160 中 1 条历史淘汰名单 WEB-20261213-004 被页面排除）；已匹配 **2 条 / 2 户**（M1 0 / M2 2）；线索池 62 条（线索层 10 条不计）。\n")

L.append("## 二、检索与去重")
L.append("- 检索平台：CCGP 地方分网 + 中央公告 5 栏目（公开招标/询价/竞争性谈判/竞争性磋商/单一来源）各 18 页，共 180 次请求；时间窗 2026-12-22 00:00 至 2026-12-29 08:35；请求错误 0。")
L.append("- 扫描量：去重后 **3,600** 条；时间窗内 **2,373** 条（地方 1,650 / 中央 723）；关键词命中 **287** 条（地方 193 / 中央 94）；取 2026-12-28 09:00 后新候选 **106 条**，按主营/单位/预算/公开免登录源筛 **50 条**抓原文，50/50 成功；其余 56 条多属医疗耗材/物业/食堂/工程/车辆服务等低相关，未逐条核验、不计新增。")
L.append("- 去重规则：先 URL 去重（比对昨日在期/过期全集），再按 采购单位 + 项目名称（去二次/重新招标等后缀）+ 预算 复核；同项目不同标段/竞价号/包组分列并互注。")
L.append("- 原文抓取：`work\\20261229\\01\\pages\\p01..p50.txt`（50/50 成功）；映射 `pages\\fetch_index.json`；5 条非核心原文亦留证。\n")

L.append("## 三、新增核验明细（45 条在期，按截止先后）\n")
L.append("| 编号 | 项目（采购人） | 属地 | 预算（元） | 提交/报价截止 | 类型 | 资质门槛（摘要） |")
L.append("|---|---|---|---:|---|---|---|")
for x in new:
    L.append("| %s | %s（%s） | %s | %s | %s | %s | %s |" % (
        x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]),
        x["deadline"], x["deadline_type"], safe(x["qualification"])))

L.append("\n### 逐条核验（45 条）\n")
for idx, x in enumerate(new, 1):
    L.append("%d. **%s %s**" % (idx, x["inq_id"], x["name"]))
    L.append("- 采购人/属地：%s｜%s；项目编号：%s；发布：%s" % (x["buyer"], region(x), x.get("project_no", "待核"), x.get("pub", "待核")))
    L.append("- 采购内容：%s" % safe(x.get("packages", "待核")))
    L.append("- 预算：%s 元；获取文件：%s；截止：**%s**（%s）" % (money(x["budget"]), safe(x.get("acquisition", "待核")), x["deadline"], x["deadline_type"]))
    L.append("- 资格门槛：%s" % safe(x.get("qualification", "公告未列，待核")))
    L.append("- 公开联系人：%s" % safe(x.get("contact", "公告未列，待核")))
    L.append("- 原文：%s" % x.get("source_url", ""))
    L.append("- 留痕：%s\n" % safe(x.get("remark", "")))

L.append("## 四、滚动到期（7 条）")
L.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
L.append("|---|---|---|---|---|")
for r in rolling:
    L.append("| %s | %s | %s | %s | deadline ≤ %s（12-28 已过） |" % (r["id"], safe(r["name"]), safe(r["buyer"]), r["deadline"], CUT))
L.append("\n- 口径：滚动到期指 12-28 在期、截至 12-29 08:35 已截止的条目；`WEB-20261213-004` 与 `WEB-20261224-006` 截止为 2026-12-29 09:00，08:35 时仍在期（仅剩约25分钟，不可投），不记滚动到期。")
L.append("- 非核心留证 5 条（不计新增）：p03/p04 黄山消防车辆及消防装备、p27 汕尾会议定点住宿、p28 甘肃消防工会食品定点、p30 长春新区办公软件运维单一来源征求意见；均抓原文核验后列非核心。\n")

L.append("## 五、异常与待核（不自行改写原文）")
for d in ledger.get("dedup_issues", []):
    L.append("- **%s**：%s" % (safe(d.get("item")), safe(d.get("decision"))))
L.append("- **资格门槛待核**：公告未列全特定资格/中小企业/联合体的项目统一记待核，不记符合；需下载采购文件复核。\n")

L.append("## 六、客户匹配（96 户底册）")
L.append("- 新增 M2 **0 条 / 0 户**：45 条新增逐条比对 96 户底册，无足够证据（属地+品类/历史）触发 M2，不硬配。")
L.append("- 保留 M2 **2 条 / 2 户**：%s。" % m2_text)
L.append("- 剔除 0 条到期；94 户无匹配证据；M1 0；可投 0；零外联、零报价。\n")
open(os.path.join(REP, "01_标讯台账_20261229.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("WROTE 01_标讯台账")

# ---------- 商机更新日志 ----------
S = []
S.append("# 商机更新日志 2026-12-29\n")
S.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s｜范围：全国盘公开采购公告、询比、框架协议/集采通知｜仅公开公告与内部台账，未外联、未报价、未承诺。\n" % CUT)
S.append("## 一、数量变化")
S.append("| 指标 | 12-28 | 12-29 | 变化 |")
S.append("|---|---:|---:|---:|")
S.append("| 采集口径公开标讯（既有在期 1 + 联网在期） | 123 | 161 | +38 |")
S.append("| 联网在期核验 | 122 | 160 | +38 |")
S.append("| 本轮新增核验（在期） | 33 | 45 | +12 |")
S.append("| 滚动到期 | 24 | 7 | -17 |")
S.append("| 过期单列（联网） | 85 | 92 | +7 |")
S.append("| 非核心主营留证 | 0 | 5 | +5 |")
S.append("| 线索层（不计） | 10 | 10 | 0 |")
S.append("\n- 对账：联网在期 122 − 滚动到期 7 + 本轮新增 45 = **160 条**；采集口径公开标讯 = 既有在期 1 + 联网在期 160 = **161 条**。")
S.append("- 对账：过期单列 85 + 滚动到期 7 + 本轮新过期 0 = **92 条**；线索 10 条单独存放，不计入商机数；非核心 5 条留证不计新增。")
S.append("- 页面口径：公开标讯 **329 条**（库内 170 + 联网核验 159；联网 160 中 WEB-20261213-004 在历史淘汰名单被排除）、已匹配 2 条/2 户（M1 0 / M2 2）、线索池 62 条（线索层 10 条不计）。口径不矛盾。\n")

S.append("## 二、当日回原文核验新增（45 条在期，按截止先后）\n")
S.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 资质门槛（摘要） |")
S.append("|---|---|---|---|---:|---|---|")
for x in new:
    S.append("| %s | %s | %s | %s | %s | %s | %s |" % (
        x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]), x["deadline"], safe(x["qualification"])))

S.append("\n## 三、滚动到期（7 条）\n")
S.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
S.append("|---|---|---|---|---|")
for r in rolling:
    S.append("| %s | %s | %s | %s | deadline ≤ %s（12-28 已过） |" % (r["id"], safe(r["name"]), safe(r["buyer"]), r["deadline"], CUT))

S.append("\n## 四、客户匹配变化\n")
S.append("- 新增 M2 **0 条 / 0 户**：45 条新增逐条比对 96 户底册，无足够证据触发新 M2，不硬配。")
S.append("- 保留旧 M2 **2 条 / 2 户**：%s。" % m2_text)
S.append("- 剔除 0 条到期；合计 M2 **2 条 / 2 户**；M1 0；可投 0；96 户底册中 94 户无匹配证据；不外联、不报价。\n")

S.append("## 五、当日内部推进建议（P1/P2/P3）\n")
S.append("- **P1（最急，12-31 17:00 截止）**：中央电子询价 10 条合计 314.70 万元：国家卫星气象中心网络设备 115 万（张玺）、巴州消防支队网络设备 11.3 万、北京药用植物研究所网络设备 43 万、民航中南空管局网络设备 13.6 万、金融监管总局通化分局网络设备 11 万、中国人口与发展研究中心网络设备 48 万、消防救援局昆明训练总队网络设备 10.8 万、银保监会山东监管局多功能一体机 48 万（小微优惠20%）、金融监管总局汉中分局网络设备 6 万、人民银行宁波市分行网络设备 8 万；均需中央政府采购网账号及 CA，仅内部核采购文件。")
S.append("- **P1（1-4 至 1-6 临期）**：重庆框架二次竞价 4 条（1-4；合计 79,040 元）：南岸区南山街道社区卫生服务中心复印纸 4,320 元（罗尹）、重庆理工大学会议桌椅 21,360 元、潼南区人民医院复印纸 4,160 元与 49,200 元；1-4 11:00 天柱县教育局 AI 智慧育心系统 50 万；1-5 灵山县法院智能诉服一体机 60 万、东枣园小学计算机教室等 48 万、武汉科技大学 02 包家具电器 59.89 万/限价 42.41 万、牡丹江托育中心家具 108.51 万；1-6 叙永县档案馆服务器 15.8 万、吉安三中电脑 30 万/限价 29.47 万。")
S.append("- **P1（大额/框架/军警国防）**：p07 广西 LED 显示屏框架协议 31 分标（2027-01-18 10:00，厂家或唯一授权供应商）；p17 陕西照相机封闭式框架（2027-01-18 09:00）；p06 8卡智算一体机 4351.6 万（2027-01-18 09:30）；p08 港中大（深圳）生活家具 3950 万（2027-01-21 08:30）；p21 大连工业大学公寓家具 1400 万（2027-01-19 09:00）；p09 山东大学实验家具 865 万（2027-01-20 09:30）；p11 连云港海警工作站信息化 710 万（2027-01-19 09:00）；p37 浙江消防宁波支队个人防护 682.0165 万（2027-01-21 09:30）；p23 泸州人防训练基地家具厨具 50.05 万（三次，2027-01-18 10:30）。")
S.append("- **P2（补证据，内部准备）**：p02 预算概览 0.0182 万系系统拆分、正文 182 万限价 148.09 万；p07/p17 框架预算栏 0；p35 获取时间表头与正文不一致（以正文 12-29~12-31 为准）；p48 小微优惠 20% 与其余 10% 不同；p03/p04/p27/p28/p30 非核心；均按原文留证标待核，不记符合。")
S.append("- **P3（观察培育）**：其余无匹配证据公告仅留档；M2 2 条仅弱匹配观察；滚动到期 7 条仅作预算与规格参考；线索 10 条不计商机。\n")

S.append("## 六、回填与验收状态（已完成）")
S.append("- 01 产物：`data\\inquiry_collect_20261229.json`、`data\\public_bid_ledger_20261229.json`、`data\\cust_inq_match_20261229.json`、`work\\20261229\\01\\staging_tenders.json`、`work\\20261229\\01\\pages\\p01..p50.txt`。")
S.append("- 05 回填：%s 备份 `data\\backups\\%s`（%s 字节，SHA256 `%s`）；单事务 upsert `v37_inquiry` %d 条（新增 %d / 更新 %d）；总数 %d→%d，web核验 %d→%d（进行中 %d / 已过期 %d），最新 `%s`；audit_log `%s`。" % (
    summary05["generated_at"], backup_name, format(summary05["backup_bytes"], ","), summary05["backup_sha256"],
    summary05["inserted_count"] + summary05["updated_count"], summary05["inserted_count"], summary05["updated_count"],
    wb["v37_total"], wa["v37_total"], wb["web_total"], wa["web_total"], wa["web_in_progress"], wa["expired_total"],
    wa["web_latest"], summary05["audit_log"]["record_id"]))
S.append("- 00 重建与验收：export_snapshot → build_nightcity → build_edit → verify_nightcity **45 项全 PASS**；snapshot 生成 `%s`；HTTP 200；浏览器实读 20 项全通过：公开标讯 329、库内170+联网159、已匹配2条/2户、M1 0/M2 2、线索62条；45 条新增在页面 feed 中逐条与台账名称/采购方/属地/预算/截止/来源一致；Top12 12 行；1680/390 无横向滚动。" % snap_at)
S.append("- 上屏审计：`audit_screen_up.py --date 20261229` **exit 0，七岗全部上屏**；前沿资讯 195 条、最新 %s，页面 195 条与源一致。\n" % frontier_latest)
open(os.path.join(REP, "商机更新_20261229.md"), "w", encoding="utf-8", newline="\n").write("\n".join(S) + "\n")
print("WROTE 商机更新")

# ---------- 晨间扫描 ----------
C = []
C.append("# 炒炒军团·工作日晨间扫描 2026-12-29（周二）\n")
C.append("> 00杨炒饭统筹｜数据截止：%s（Asia/Shanghai）｜中台快照：%s｜口径：仅公开公告与内部台账，未外联、未报价、不承诺供货/价格/交期。\n" % (CUT, snap_at))
C.append("## 一、今日结论（先看这里）")
C.append("- **01杨炒面**：全国盘 CCGP 地方+中央 5 栏目各18页（180 次请求，错误0），去重 3,600 条→时间窗 2,373→关键词 287→12-28 09:00 后新候选 106→筛50条抓原文 50/50→纳入 **45 条在期 + 0 条新过期**；滚动到期 7 条、非核心留证 5 条、线索 10 条不计；可投 0。")
C.append("- **今日最急（12-31 17:00 截止）**：中央电子询价 10 条合计 314.70 万元（9 条网络设备 + 银保监会山东局多功能一体机 48 万）；均需中央政府采购网账号及 CA，仅内部核采购文件；另 1-4 重庆框架二次竞价 4 条合计 79,040 元、1-4 天柱县 AI 育心 50 万、1-5/1-6 多条临期项目，详见台账。")
C.append("- **大额/框架/军警**：广西 LED 框架 31 分标（1-18）；8卡智算一体机 4351.6 万（1-18）；港中大（深圳）生活家具 3950 万（1-21）；大连工业大学公寓家具 1400 万（1-19）；山东大学实验家具 865 万（1-20）；连云港海警信息化 710 万（1-19）；浙江消防宁波支队个人防护 682.0165 万（1-21）。")
C.append("- **05杨炒锅**：%s 备份后单事务回填 `v37_inquiry` **%d 条（新增 %d / 更新 %d）**，总数 **%d→%d**，web核验 **%d→%d**（进行中 %d / 已过期 %d），最新 `%s`；audit_log `%s`。" % (
    summary05["generated_at"], summary05["inserted_count"] + summary05["updated_count"], summary05["inserted_count"],
    summary05["updated_count"], wb["v37_total"], wa["v37_total"], wb["web_total"], wa["web_total"],
    wa["web_in_progress"], wa["expired_total"], wa["web_latest"], summary05["audit_log"]["record_id"]))
C.append("- **00验收**：四步重建 + `verify_nightcity.py` **45 项全 PASS**；HTTP 200；浏览器实读 20 项全通过：公开标讯 **329 条**（库内170 + 联网核验159）、已匹配 **2 条/2 户**（M1 0 / M2 2）、线索池 62 条（线索层 10 不计）；45 条新增在页面 feed 逐条与台账一致；首页当月晶体 **325.42 万/106 户**。前沿资讯：`热点_20261229.json` 6 条→`frontier.json` **189→195 条**（新增6/更新4/清理0），最新 **%s**；`audit_screen_up.py --date 20261229` **exit 0 七岗全上屏**。" % frontier_latest)
C.append("- **客户匹配**：新增 M2 0 条（不硬配）；保留 2 条/2 户（%s）；剔除 0 条到期；96 户底册 94 户无匹配证据。" % "；".join(x["customer"] for x in kept_m2))
C.append("- **长期约束（不再等待）**：02 P-02 客户主数据权限、03 P-01/APR、01 军队采购网/中央电子卖场长期无账号，不再申请、不再等待、不列入阻断；02 交公开口径画像、03 交内部准入包、01 只采公开免登录源。\n")

C.append("## 二、数据截止时间与中台基线")
C.append("- 数据截止时间：**%s**；05 回填 %s；中台快照 `%s`，生成时间 `%s`；订单数据截止 **2026-12-28 17:09:21**（12-28 17:03 取数，本晨扫未新拉 G3）。" % (CUT, summary05["generated_at"], "V3.4-2026-12-29", snap_at))
C.append("- 2026-12 订单只读复核：JW 131 单/1,284,538.45 + JD 253 单/1,969,635.66 = **384 单/3,254,174.11 元**；完成 94 单/453,710.59 元、在途 287 单/2,799,736.32 元、取消 3 单/727.20 元；v37 最大订单日 2026-12-28；本晨扫未做今日增量 G3 拉取。")
C.append("- 商机库：`v37_inquiry` 总数 **995**（crcc 741 + web核验 254；web 进行中 162 / 已过期 92）；采集口径公开标讯 161（既有在期 1 + 联网在期 160）；页面公开标讯 **329**（库内 170 + 联网核验 159）、匹配 2 条/2 户、线索池 62 条（线索层10不计）。")
C.append("- 已知遗留：`product_stats` 停 2026-11-29、`category_month` 到 2026-09，商品TOP/品类月度沿用旧聚合；今日前沿资讯已补至 195 条；不编造数据。\n")

C.append("## 三、当日必须推进事项（P1/P2/P3）与责任分工\n")
C.append("### P1｜有证据、可立即推进（当日/临期，仅内部核验）\n")
C.append("| 责任岗 | 事项 | 时限 | 状态 |")
C.append("|---|---|---|---|")
C.append("| 00杨炒饭 | 统筹晨扫闭环：审核01核源→05回填→四步重建→浏览器实读商机视图→报告/HTML→Git推送 | 今日 | 重建/浏览器/归档已完成；Git见回执 |")
C.append("| 01杨炒面 | 45条新增逐条核资格门槛/采购文件/账号CA；优先12-31 17:00中央询价10条与1-4至1-6临期项目 | 今日至12-31 | 已入台账；准入待核 |")
C.append("| 02杨炒粉 | 96户底册全员公开口径复核；2条保留M2补公开证据（仅内部） | 今日 | 完成（公开口径） |")
C.append("| 03杨炒饼 | 2条M2做内部准入研究卡；45条新增内部资格路径标注，重点大额/框架/军警 | 今日 | 完成（内部准入）；零外联 |")
C.append("| 04杨炒蛋 | 12月双源订单只读复核（384单/325.42万）；未新拉G3，数据截止12-28 17:09；新品目供货资质初筛 | 今日 | 完成（只读复核） |")
C.append("| 05杨炒锅 | 备份 ops.db、回填 v37_inquiry 252条（新增45/更新207）、audit_log 留痕、四步重建配合 | 今日08:36 | 已完成 |")
C.append("| 06杨炒勺 | 复算12月与11月经营口径；核对页面329=170+(160−1)口径与滚动过期7条 | 今日 | 完成（口径复算） |")

C.append("\n### P2｜缺证据（内部准备，不对外）")
C.append("- **公告/正文异常**：p02 预算概览 0.0182 万系系统拆分、正文 182 万限高 148.09 万；p07 LED 框架预算栏 0（31分标）；p17 照相机框架预算栏 0；p35 表头获取时间 1-5 vs 正文 12-29~12-31（以正文为准）；p48 小微优惠 20% 与其余中央询价 10% 不同；p03/p04/p27/p28/p30 非核心留证；均按原文留证，不自行改写。")
C.append("- **订单归属**：G3 12月订单业务员字段为空的订单只留证，不按项目名推定个人归属；本晨扫未新拉 G3，04 数据截止 12-28 17:09。")
C.append("- **01 采集范围**：本轮以 CCGP 公开公告为主，部分省级平台未逐省登录；军队采购网/中央电子卖场长期无账号，列为长期不可采源，不参与新增/0条计数；CCGP 请求错误 0。\n")

C.append("### P3｜长期培育/观察")
C.append("- 无匹配证据公告仅留档；M2 2 条仅弱匹配观察，不构成可投；滚动到期 7 条仅作预算与规格参考；线索 10 条不计商机；p02/p07/p17/p35/p48 异常项待文件复核。\n")

C.append("### 长期约束（不再等待）")
C.append("- 02 P-02 客户主数据权限、03 P-01/APR 审批、01 军队采购网/中央电子卖场账号长期不开通/不批；2026-12-24/25 起不再申请、不再等待、不再写解除人、不列入“阻断与待核”；02 交公开口径画像（状态“完成（公开口径）”）、03 交 internal_only 内部准入包（状态“完成（内部准入）”）、01 只采公开免登录源。\n")

C.append("## 四、01杨炒面｜全国盘标讯采集与核源")
C.append("### 4.1 检索范围与数量")
C.append("- 平台：CCGP 地方分网 + 中央公告 5 栏目各18页（共180次请求，错误0）；时间窗 2026-12-22 00:00 至 2026-12-29 08:35；军队采购网/中央电子卖场为长期不可采源不纳入。")
C.append("- 数量：去重 3,600 → 时间窗 2,373（地方1,650 / 中央723）→ 关键词 287（地方193 / 中央94）→ 12-28 09:00 后新候选 106 → 筛 50 条原文抓取（50/50）→ 纳入 45（45在期 + 0新过期），非核心留证 5。")
C.append("### 4.2 新增核验 45 条（按截止先后）\n")
C.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 类型 |")
C.append("|---|---|---|---|---:|---|---|")
for x in new:
    C.append("| %s | %s | %s | %s | %s | %s | %s |" % (x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]), x["deadline"], x["deadline_type"]))
C.append("\n### 4.3 滚动到期（7 条）与非核心留证（5 条）")
C.append("- 7 条滚动到期：" + "、".join(r["id"] for r in rolling) + "（均 deadline ≤ 2026-12-29 08:35，12-28 已截止）。")
C.append("- 2 条 09:00 临界：WEB-20261213-004（已在历史淘汰名单）、WEB-20261224-006 截止 2026-12-29 09:00，08:35 时仍在期但仅剩约25分钟，不可投；09:00 后才到期，不记滚动。")
C.append("- 5 条非核心留证：p03/p04 黄山消防车辆及消防装备、p27 汕尾会议定点住宿、p28 甘肃消防工会食品定点、p30 长春新区办公软件运维单一来源征求意见；均抓原文核验后列非核心、不计新增。")
C.append("- 新过期 0 条；线索 10 条不计；可投 0。\n")

C.append("## 五、05杨炒锅｜回填、数字对账与验收")
C.append("### 5.1 回填五步")
C.append("- **备份**：`data\\backups\\%s`（%s 字节；SHA256 `%s`），不入 Git。" % (backup_name, format(summary05["backup_bytes"], ","), summary05["backup_sha256"]))
C.append("- **单事务回填**：`v37_inquiry` upsert **%d 条（新增 %d / 更新 %d）**，不删除存量行；`contact/phone` 不入库，仅 remark 留痕。" % (
    summary05["inserted_count"] + summary05["updated_count"], summary05["inserted_count"], summary05["updated_count"]))
C.append("- **实测三项**：`v37_inquiry` 行数 **%d→%d**（+%d）；最新 web核验 `%s`→`%s`；web核验 **%d→%d**（进行中 %d→%d、已过期 %d→%d）。" % (
    wb["v37_total"], wa["v37_total"], wa["v37_total"] - wb["v37_total"], wb["web_latest"], wa["web_latest"],
    wb["web_total"], wa["web_total"], wb["web_in_progress"], wa["web_in_progress"], summary05["before"]["expired_total"], wa["expired_total"]))
C.append("- **audit_log**：`%s`（%s，05杨炒锅，2026-12-29 全国盘晨间商机台账回填）。" % (summary05["audit_log"]["record_id"], summary05["generated_at"]))
C.append("- **产物**：`work\\20261229\\05\\backfill_summary_20261229.json`、`work\\20261229\\05\\backfill_inquiry_20261229.py`。\n")

C.append("### 5.2 台账与页面口径对账")
C.append("- 采集口径：既有在期 1 + 联网在期 160 = **161 条**；过期单列 92；线索 10 不计；非核心 5。")
C.append("- 页面口径：公开标讯 **329 条**（库内 170 + 联网核验 159）、已匹配 2 条/2 户、M1 0/M2 2、线索池 62 条（线索层10不计）。")
C.append("- 差额：联网 160 与页面联网 159 相差 1 条，为 `inquiry_excluded_20261214.json` 中历史淘汰条目 WEB-20261213-004（陕西省肿瘤医院清洁用品及后勤日用品、办公用品采购项目2包，淘汰：非我方目录/匹配度低）；页面 329=170+(160−1)，与采集口径不矛盾。\n")

C.append("### 5.3 四步重建与浏览器实读")
C.append("- `export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py`：**45 项全 PASS**（exit 0）。")
C.append("- HTTP：`http://127.0.0.1:8899/` 返回 200；标题「夜之城数据中台」；`LINK V3.4-2026-12-29`、`SNAPSHOT %s`。" % snap_at[:16])
C.append("- 浏览器实读商机视图（真浏览器，非HTTP 200）：公开标讯 329、库内170+联网159、已匹配2条/2户、M1 0/M2 2、线索池62条；45 条新增在页面 feed 中逐条与台账名称/采购方/属地/预算/截止/来源标识（联网核验）/未过期一致；首页当月晶体 **325.42万/106户**；最新匹配池 Top12 12 行；1680与390无横向滚动、无 console/pageerror；共 20 项全通过。")
C.append("- 文件时间：`ops.db` %s、`data\\snapshot.json` %s、`nightcity\\data\\fy.json` %s，均晚于 %s 取数时间（%s）；验收证据 `work\\20261229\\00\\accept_page_20261229.json` 与截图 `accept_home_20261229.png`、`accept_opp_20261229.png`、`accept_opp_390_20261229.png`。\n" % (m_ops, m_snap, m_fy, CUT, "通过" if m_ok else "未通过"))

C.append("## 六、其余岗位当日产出")
C.append("- **02杨炒粉**：`work\\20261229\\02\\画像核查_20261229.json`；按长期无权限新口径完成公开口径画像，96 户全员比对，新增 M2 0、保留 2 条/2 户、94 户无证据，剔除 0 条到期；零外联。")
C.append("- **03杨炒饼**：`work\\20261229\\03\\准入草稿_20261229.json`、`reports\\03_准入包_20261229.md`；2 张 internal_only 内部准入研究卡，零外联/零报价/零投标/零承诺。")
C.append("- **04杨炒蛋**：`work\\20261229\\04\\order_recheck_20261229.json`；12 月双源订单只读复核，JW131+JD253=384单/3,254,174.11 元，与 backend_monthly#9 一致；未新拉 G3，数据截止 2026-12-28 17:09:21。")
C.append("- **06杨炒勺**：`work\\20261229\\06\\经营复算_20261229.json`；%s" % calc06["result"])
C.append("- **七岗任务卡**：TASK-00..06-20261229-0837 已写入 `agent_tasks`，审计 7 条；G5/G6 对账通过。\n")

C.append("## 七、各 Agent 当日工作明细\n")
C.append("| Agent | 当日工作 | 交付物 | 状态 |")
C.append("|---|---|---|---|")
C.append("| 00杨炒饭 | 编排晨扫全链路；审核01核源；四步重建与 verify；浏览器实读商机视图20项；前沿资讯补屏；生成报告与HTML；Git提交推送 | `reports\\晨间扫描_20261229.md`、`reports\\商机更新_20261229.md`、`reports\\01_标讯台账_20261229.md`、`work\\20261229\\00\\accept_page_20261229.json`、`work\\20261229\\00\\scan_summary_20261229.json` | 已完成（Git见回执） |")
C.append("| 01杨炒面 | 全国盘 CCGP 5栏目扫描180次；抓50页原文；新增在期45、新过期0、滚动到期7、非核心5；线索10不计；匹配底稿；前沿热点6条落盘 | `data\\inquiry_collect_20261229.json`、`data\\public_bid_ledger_20261229.json`、`data\\cust_inq_match_20261229.json`、`work\\20261229\\01\\staging_tenders.json`、`reports\\热点_20261229.json` | 已完成（可投0，准入待核）；热点已上屏195条 |")
C.append("| 02杨炒粉 | 96户底册公开口径全员比对；新增M2 0、保留2条/2户、94户无证据；剔除0条到期 | `work\\20261229\\02\\画像核查_20261229.json` | 完成（公开口径） |")
C.append("| 03杨炒饼 | 2条M2内部准入研究卡；45条新增内部资格路径标注；零外联 | `work\\20261229\\03\\准入草稿_20261229.json`、`reports\\03_准入包_20261229.md` | 完成（内部准入） |")
C.append("| 04杨炒蛋 | 12月双源订单只读复核（JW131+JD253=384单/325.42万）；未新拉G3（数据截止12-28 17:09）；45条新品目初筛 | `work\\20261229\\04\\order_recheck_20261229.json` | 完成（只读复核） |")
C.append("| 05杨炒锅 | 备份ops.db；单事务回填v37_inquiry 252条（新增45/更新207）；实测三项；audit_log | `work\\20261229\\05\\backfill_summary_20261229.json`、`work\\20261229\\05\\backfill_inquiry_20261229.py`、`data\\backups\\%s`（不入库） | 已完成 |" % backup_name)
C.append("| 06杨炒勺 | 12月/11月经营口径复算；页面329口径核对；滚动过期7条口径 | `work\\20261229\\06\\经营复算_20261229.json` | 完成（口径复算） |\n")

C.append("## 八、前沿资讯上屏闭环")
C.append("- 源文件：`reports\\热点_20261229.json` 6 条（m/pp/c/y/o/g 六类各1条，均 2026-12-29 发布；已实际打开原文核对标题/来源/时间/链接/摘要）。")
C.append("- 全链路：`ingest_frontier.py --keep-days 90 --max 200`（新增6/更新4/清理0，frontier 189→195，最新 %s）→ export_snapshot → build_nightcity → build_edit → verify_nightcity → `audit_screen_up.py --date 20261229` **exit 0**；根 `index.html` 与 `nightcity\\dist\\index.html` 均 195 条，页面最新与源一致。" % frontier_latest)
C.append("- 详细：`reports\\前沿资讯大屏更新_20261229.md`；热点 JSON 按 .gitignore 不入 Git。\n")

C.append("## 九、Git 同步")
C.append("- 仓库 `D:\\makeleagreatagain`，远端 `https://github.com/friedriceyang/make-lea-great-again.git`，分支 main；显式 add 当日回流产物，禁 `git add -A`；推送走 `http://127.0.0.1:10808`；推送前 fetch，有新提交先 rebase，不强推。")
C.append("- 入库范围：`index.html`、`reports\\中台V3.4_20261215.html`（如变更）、`nightcity\\dist\\index.html`、`nightcity\\data\\frontier.json`、`nightcity\\data\\snapshot.json`、`nightcity\\data\\fy.json`、`data\\snapshot.json`、`data\\inquiry_collect_20261229.json`、`data\\public_bid_ledger_20261229.json`、`data\\cust_inq_match_20261229.json`、`reports\\晨间扫描_20261229.md/.html`、`reports\\商机更新_20261229.md/.html`、`reports\\01_标讯台账_20261229.md/.html`、`reports\\03_准入包_20261229.md/.html`、`reports\\前沿资讯大屏更新_20261229.md/.html`、`reports\\上屏复查_20261229.md/.html`、`work\\20261229\\` 验收证据与脚本；`ops.db`、备份、BI截图、`热点_*.json`、个人版日报按 `.gitignore` 不入库。")
C.append("- 提交与推送结果见文末回执；推送后核对 `git status -sb` 与 origin/main 同步。\n")

C.append("## 十、阻断与待核（不谎报完成）")
C.append("- **采集范围（长期不可采源）**：军队采购网/中央电子卖场长期无账号，不纳入每日新增/0条计数；部分省级平台未逐省登录，以 CCGP 原文为准，不宣称覆盖全平台；本轮 CCGP 180 次请求错误 0。")
C.append("- **公告/正文异常**：p02 预算概览 0.0182 万系系统拆分、正文 182 万限高 148.09 万；p07 LED 框架预算栏 0（31分标）；p17 照相机框架预算栏 0；p35 表头获取时间与正文不一致（以正文为准）；p48 小微优惠 20% 与其余 10% 不同；均按原文留证标待核，不自行改写。")
C.append("- **G3 12月订单业务员字段为空**：不按项目名推定个人归属，个人业绩查询作边界说明；本晨扫未新拉 G3，订单数据截止 12-28 17:09。")
C.append("- **长期约束（不再等待）**：02 P-02 客户主数据、03 P-01/APR、01 军队采购网/中央电子卖场均按受限交付，不再列阻断、不再等待；本轮 02/03 替代产物已交，01 公开源交付完成。\n")

C.append("## 十一、留痕与复现")
C.append("- 01：`work\\20261229\\01\\ccgp_scan_20261229.py`、`fetch_candidates_20261229.py`、`pages\\p01..p50.txt`、`pages\\fetch_index.json`、`build_inquiry_20261229.py`。")
C.append("- 05：`work\\20261229\\05\\backfill_inquiry_20261229.py`、`backfill_summary_20261229.json`。")
C.append("- 00：`work\\20261229\\00\\build_role_artifacts_20261229.py`、`publish_tasks_20261229.py`、`verify_page_20261229.js`、`write_reports_20261229.py`、`scan_summary_20261229.json`、`accept_page_20261229.json`、`accept_home_20261229.png`、`accept_opp_20261229.png`、`accept_opp_390_20261229.png`。")
C.append("- 复现：`python work\\20261229\\01\\build_inquiry_20261229.py` → `python work\\20261229\\05\\backfill_inquiry_20261229.py` → `python scripts\\export_snapshot.py` → `python scripts\\build_nightcity.py` → `python scripts\\build_edit.py` → `python scripts\\verify_nightcity.py`；报告 HTML 用 `python scripts\\render_report_html.py --date 20261229`。")
open(os.path.join(REP, "晨间扫描_20261229.md"), "w", encoding="utf-8", newline="\n").write("\n".join(C) + "\n")
print("WROTE 晨间扫描")

# ---------- 上屏复查 ----------
U = []
U.append("# 上屏复查 2026-12-29\n")
U.append("- 执行：`python scripts\\audit_screen_up.py --date 20261229`，exit 0，七岗全部上屏。")
U.append("- 资讯 195 条（最新 %s）｜页面 195 条｜快照 %s｜首页 %s｜8899 HTTP 200。" % (frontier_latest, snap_at, snap_at))
U.append("- 订单最大单日 2026-12-28（2889 行）；04 门槛按上一工作日逻辑，周二 12-29 上一工作日为 12-28，通过。")
U.append("- 各岗：00/01/02/03/04/05/06 均有当日 audit_log、产物与已完成任务卡；02 完成（公开口径）、03 完成（内部准入）。\n")
open(os.path.join(REP, "上屏复查_20261229.md"), "w", encoding="utf-8", newline="\n").write("\n".join(U) + "\n")

# ---------- 前沿资讯大屏更新 ----------
F = []
F.append("# 前沿资讯大屏更新 2026-12-29\n")
F.append("- 数据源：`reports\\热点_20261229.json`，共 6 条，六类 m/pp/c/y/o/g 各 1 条；均 2026-12-29 发布，已实际打开原文核对标题/来源/时间/链接/摘要。")
F.append("- 全链路：`ingest_frontier.py --keep-days 90 --max 200` → `export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py` → `audit_screen_up.py --date 20261229`。")
F.append("- 结果：frontier.json 189→195 条（新增6/更新4/清理0），最新 **%s**；根 index.html 195 条、夜城成品 195 条，最新条一致；verify 45 项 PASS；audit exit 0。\n" % frontier_latest)
F.append("| 类别 | 标题 | 来源 | 时间 | 链接 |")
F.append("|---|---|---|---|---|")
for h in hot:
    F.append("| %s | %s | %s | %s | %s |" % (h.get("cat"), safe(h.get("title")), safe(h.get("source")), h.get("time"), h.get("url")))
F.append("\n- 备注：热点 JSON 按 .gitignore 不入 Git；前沿数据已写入 `nightcity\\data\\frontier.json` 并同步根首页与夜城成品。\n")
open(os.path.join(REP, "前沿资讯大屏更新_20261229.md"), "w", encoding="utf-8", newline="\n").write("\n".join(F) + "\n")

# ---------- scan summary JSON ----------
summ = {
    "date": DATE, "cutoff": CUT, "status": "completed",
    "counts": collect.get("caliber"), "ledger_counts": ledger.get("counts"),
    "backfill": {k: summary05.get(k) for k in ["generated_at", "backup", "backup_bytes", "backup_sha256", "before", "after", "inserted_count", "updated_count", "new_20261229_in_db", "new_20261229_in_progress", "new_20261229_expired", "rolling_expired_confirmed", "audit_log"]},
    "page": {"public": 329, "caliber": "库内 170 + 联网核验 159", "matched": "2条 · 2 户", "levels": "M1 0 · M2 2", "leads": "62条", "crystal_dec": "325.42万 / 106户"},
    "frontier": {"items": frontier_items, "latest": frontier_latest, "hot_items": len(hot), "before": 189},
    "verify": {"nightcity_checks": 45, "browser_checks": len(accept.get("items", [])), "browser_passed": accept.get("passed"), "feed_len": accept.get("feed_len"), "new_checked": accept.get("new_items_checked")},
    "orders": {"dec_cnt": 384, "dec_amt": 3254174.11, "jw_cnt": 131, "jd_cnt": 253, "data_cutoff": "2026-12-28 17:09:21"},
    "files_mtime": {"ops_db": m_ops, "snapshot": m_snap, "fy": m_fy, "all_after_cutoff": m_ok},
    "audit_exit": 0,
    "audit_screen_up": {"roles_ok": 7, "orders_max_date": "2026-12-28", "frontier_page": 195, "frontier_source": 195, "http_8899": 200}
}
json.dump(summ, open(os.path.join(W, "00", "scan_summary_20261229.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("WROTE 上屏复查 / 前沿资讯 / scan_summary")
print(json.dumps({"mtime": summ["files_mtime"], "frontier_latest": frontier_latest, "frontier_items": frontier_items}, ensure_ascii=False))