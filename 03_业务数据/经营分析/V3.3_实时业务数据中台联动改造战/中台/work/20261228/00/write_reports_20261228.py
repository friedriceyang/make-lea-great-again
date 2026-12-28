# -*- coding: utf-8 -*-
"""2026-12-28 晨间扫描：生成 01 标讯台账、商机更新、晨间扫描、上屏复查、前沿资讯更新与 scan_summary"""
import json, os

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATE = "2026-12-28"
D8 = "20261228"
CUT = "2026-12-28 09:05"
REP = os.path.join(BASE, "reports")
DATA = os.path.join(BASE, "data")
W = os.path.join(BASE, "work", D8)
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261228.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261228.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261228.json"), encoding="utf-8"))
summary05 = json.load(open(os.path.join(W, "05", "backfill_summary_20261228.json"), encoding="utf-8"))
prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261225.json"), encoding="utf-8"))
accept = json.load(open(os.path.join(W, "00", "accept_page_20261228.json"), encoding="utf-8"))
frontier = json.load(open(os.path.join(BASE, "nightcity", "data", "frontier.json"), encoding="utf-8"))
hot = json.load(open(os.path.join(REP, "热点_20261228.json"), encoding="utf-8"))
order04 = json.load(open(os.path.join(W, "04", "order_recheck_20261228.json"), encoding="utf-8"))
calc06 = json.load(open(os.path.join(W, "06", "经营复算_20261228.json"), encoding="utf-8"))

new = ledger["new_verified"]
rolling_ids = collect["rolling_expired_ids"]
prev_map = {x["inq_id"]: x for x in prev["web_collected"]}
rolling = []
for i in rolling_ids:
    x = prev_map.get(i, {})
    rolling.append({"id": i, "name": x.get("name", ""), "buyer": x.get("buyer", ""), "deadline": x.get("deadline", "")})
closed_windows = {"WEB-20261224-005", "WEB-20261223-018", "WEB-20261223-020", "WEB-20261224-010"}
frontier_items = len(frontier) if isinstance(frontier, list) else len(frontier.get("items", []))
frontier_latest = "2026-12-28 08:44"


def money(v):
    try:
        return f"{float(v):,.2f}"
    except Exception:
        return "0.00"


def region(x):
    return x.get("province", "") + (("·" + x["city"]) if x.get("city") else "")


def safe(s):
    return str(s or "").replace("|", "／").replace("\n", " ").strip()


# ---------- 01 标讯台账 ----------
L = []
L.append("# 01杨炒面·公开标讯台账 2026-12-28\n")
L.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s（Asia/Shanghai）｜口径：全国盘，不限东北/单省，覆盖军政企、电商电子卖场、物资、框架协议；仅公开公告与内部台账，未外联、未报价、未承诺供货/价格/交期。\n" % CUT)
L.append("## 一、本轮结论")
L.append("- 新增回原文核验 **33 条在期**（准入待核，可投 0）+ **0 条新过期**；滚动到期 **24 条**（购标窗口 12-25 已闭 4 条 + deadline ≤ 09:05 共 20 条）。")
L.append("- 联网在期核验 **122 条**（前日结转未到期 89 + 本轮新增 33）；既有过滤集在期 1 条；采集口径公开标讯合计 **123 条**。")
L.append("- 过期单列 **85 条**（历史 61 + 滚动到期 24）；另既有过滤集历史过期 169 条；线索层 **10 条** 不计入商机数；非核心留证 0 条。")
L.append("- 中台页面口径：公开标讯 **291 条**（库内 170 + 联网核验 121；联网 122 中 1 条历史淘汰名单 WEB-20261213-004 被页面排除）；已匹配 **2 条 / 2 户**（M1 0 / M2 2）；线索池 62 条（线索层 10 条不计）。\n")

L.append("## 二、检索与去重")
L.append("- 检索平台：CCGP 地方分网 + 中央公告 5 栏目（公开招标/询价/竞争性谈判/竞争性磋商/单一来源）各 18 页，共 180 次请求；时间窗 2026-12-21 00:00 至 2026-12-28 09:05。")
L.append("- 扫描量：去重后 **3,540** 条；时间窗内 **2,367** 条；关键词命中 **283** 条；请求错误 **3**（未保存错误明细，按实记录）。比对 12-25 的 174 个已入账 URL 后余 131 条新候选；按主营/单位/金额筛 **33 条**抓原文，33/33 成功；其余 98 条多为医疗耗材/物业/食堂/工程/图书等低相关，未逐条核验、不计新增。")
L.append("- 去重规则：先 URL 去重，再按 采购单位 + 项目名称 + 预算 复核；同项目不同标段/竞价号/包组分列并互注；同标题多 URL 保留主 URL 并留证。")
L.append("- 原文抓取：`work\\20261228\\01\\pages\\p01..p33.txt`（33/33 成功）；映射 `pages\\fetch_index.json`。\n")

L.append("## 三、新增核验明细（33 条在期，按截止先后）\n")
L.append("| 编号 | 项目（采购人） | 属地 | 预算（元） | 提交/报价截止 | 类型 | 资质门槛（摘要） |")
L.append("|---|---|---|---:|---|---|---|")
for x in new:
    L.append("| %s | %s（%s） | %s | %s | %s | %s | %s |" % (
        x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]),
        x["deadline"], x["deadline_type"], safe(x["qualification"])))

L.append("\n### 逐条核验（33 条）\n")
for idx, x in enumerate(new, 1):
    L.append("%d. **%s %s**" % (idx, x["inq_id"], x["name"]))
    L.append("- 采购人/属地：%s｜%s；项目编号：%s；发布：%s" % (x["buyer"], region(x), x.get("project_no", "待核"), x.get("pub", "待核")))
    L.append("- 采购内容：%s" % safe(x.get("packages", "待核")))
    L.append("- 预算：%s 元；获取文件：%s；截止：**%s**（%s）" % (money(x["budget"]), safe(x.get("acquisition", "待核")), x["deadline"], x["deadline_type"]))
    L.append("- 资格门槛：%s" % safe(x.get("qualification", "公告未列，待核")))
    L.append("- 公开联系人：%s" % safe(x.get("contact", "公告未列，待核")))
    L.append("- 原文：%s" % x.get("source_url", ""))
    L.append("- 留痕：%s\n" % safe(x.get("remark", "")))

L.append("## 四、滚动到期（24 条）")
L.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
L.append("|---|---|---|---|---|")
for r in rolling:
    reason = "购标窗口 12-25 已闭" if r["id"] in closed_windows else "deadline <= %s" % CUT
    L.append("| %s | %s | %s | %s | %s |" % (r["id"], safe(r["name"]), safe(r["buyer"]), r["deadline"], reason))
L.append("\n- 口径：滚动到期指 12-25 在期、截至今日 09:05 已截止或购标窗口已关闭的条目；本轮新增 33 条全部在期，0 条新过期，0 条非核心。\n")

L.append("## 五、异常与待核（不自行改写原文）")
for d in ledger.get("dedup_issues", []):
    L.append("- **%s**：%s" % (safe(d.get("item")), safe(d.get("decision"))))
L.append("- **资格门槛待核**：公告未列全特定资格/中小企业/联合体的项目统一记待核，不记符合；需下载采购文件复核。\n")

L.append("## 六、客户匹配（96 户底册）")
L.append("- 新增 M2 **0 条 / 0 户**：33 条新增逐条比对 96 户底册，无足够证据（属地+品类/历史）触发 M2，不硬配。")
L.append("- 保留 M2 **2 条 / 2 户**：沧州博畅商贸有限公司→WEB-20261222-004（沧州市中心医院复印纸）；领先时代(天津)科技有限公司→WEB-20261223-027（国家税务总局天津市税务局计算机类耗材）。")
L.append("- 剔除 3 条到期：哈尔滨合智创达 WEB-20261222-008、武汉步步通 WEB-20261223-020、广州铭轩 WEB-20261223-006。")
L.append("- 94 户无匹配证据；M1 0；可投 0；零外联、零报价。\n")
open(os.path.join(REP, "01_标讯台账_20261228.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("WROTE 01_标讯台账")

# ---------- 商机更新日志 ----------
S = []
S.append("# 商机更新日志 2026-12-28\n")
S.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s｜范围：全国盘公开采购公告、询比、框架协议/集采通知｜仅公开公告与内部台账，未外联、未报价、未承诺。\n" % CUT)
S.append("## 一、数量变化")
S.append("| 指标 | 12-25 | 12-28 | 变化 |")
S.append("|---|---:|---:|---:|")
S.append("| 采集口径公开标讯（既有在期 1 + 联网在期） | 114 | 123 | +9 |")
S.append("| 联网在期核验 | 113 | 122 | +9 |")
S.append("| 本轮新增核验（在期） | 21 | 33 | +12 |")
S.append("| 滚动到期 | 17 | 24 | +7 |")
S.append("| 过期单列（联网） | 61 | 85 | +24 |")
S.append("| 非核心主营留证 | 0 | 0 | 0 |")
S.append("| 线索层（不计） | 10 | 10 | 0 |")
S.append("\n- 对账：联网在期 113 − 滚动到期 24 + 本轮新增 33 = **122 条**；采集口径公开标讯 = 既有在期 1 + 联网在期 122 = **123 条**。")
S.append("- 对账：过期单列 61 + 滚动到期 24 + 本轮新过期 0 = **85 条**；线索 10 条单独存放，不计入商机数；非核心 0 条。")
S.append("- 页面口径：公开标讯 **291 条**（库内 170 + 联网核验 121；联网 122 中 WEB-20261213-004 在历史淘汰名单被排除）、已匹配 2 条/2 户（M1 0 / M2 2）、线索池 62 条（线索层 10 条不计）。口径不矛盾。\n")

S.append("## 二、当日回原文核验新增（33 条在期，按截止先后）\n")
S.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 资质门槛（摘要） |")
S.append("|---|---|---|---|---:|---|---|")
for x in new:
    S.append("| %s | %s | %s | %s | %s | %s | %s |" % (
        x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]), x["deadline"], safe(x["qualification"])))

S.append("\n## 三、滚动到期（24 条）\n")
S.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
S.append("|---|---|---|---|---|")
for r in rolling:
    reason = "购标窗口 12-25 已闭" if r["id"] in closed_windows else "deadline <= %s" % CUT
    S.append("| %s | %s | %s | %s | %s |" % (r["id"], safe(r["name"]), safe(r["buyer"]), r["deadline"], reason))

S.append("\n## 四、客户匹配变化\n")
S.append("- 新增 M2 **0 条 / 0 户**：33 条新增逐条比对 96 户底册，无足够证据触发新 M2，不硬配。")
S.append("- 保留旧 M2 **2 条 / 2 户**：沧州博畅商贸→沧州市中心医院复印纸 WEB-20261222-004；领先时代(天津)→天津税务局计算机类耗材 WEB-20261223-027。")
S.append("- 剔除 3 条到期：哈尔滨合智 WEB-20261222-008、武汉步步通 WEB-20261223-020、广州铭轩 WEB-20261223-006。")
S.append("- 合计 M2 **2 条 / 2 户**；M1 0；可投 0；96 户底册中 94 户无匹配证据；不外联、不报价。\n")

S.append("## 五、当日内部推进建议（P1/P2/P3）\n")
S.append("- **P1（临期，仅内部核验）**：12-31 截止 12 条：长乐华侨中学触控一体机 90 万（09:30）、荣昌区人民医院 LED 147,810.90 元（11:00）、重庆工商大学屏风工位/电脑桌/会议桌 1.27 万（09:00-11:00 报价）、重庆工商大学复印纸 18 万（11:00）、重庆九龙坡教师进修学院试卷纸张 60 万（13:30）、云南省农科院台式电脑 104 万（09:30）、大渡口司法局 LED 10.62 万（11:00）、恩施市中心医院台式机 40 万（09:00）、西安中医医院信息类耗材 105 万（10:30）、重庆电子科技职业大学 LED 2 万（12:00）、中国国际电子商务中心办公设备零配件 170 万（09:30）与原厂耗材 190 万（13:30）。")
S.append("- **P1（大额/框架/军警）**：新疆台式计算机 2027 框架 XY2027-003（52 包，预算栏 0，2027-01-15 11:00）；兰州大学榆中研究生公寓家具 620.49 万（2027-01-20 10:00）；和田西昆仑实验室家具 249.57 万（2027-01-19 11:00）；深圳海关电子识别卡及配套耗材 90.22 万（2027-01-15 09:00）；深圳光明消防办公生活物资配送 141.63 万（2027-01-15 09:30）；聊城消防家具家电 21.77 万（三次，2027-01-15 09:00）；济南历下消防办公生活家具 49.34 万（二次，2027-01-15 09:30）；昆明铁路公安处办公耗材定点 40 万（二次，2027-01-15 09:30）；朔州消防办公用品供应商 40 万（2027-01-04 15:30）。")
S.append("- **P2（补证据，内部准备）**：p02 交付日期疑笔误、p03 框架预算栏 0、p07 报价时段、p11 同标题三 URL、p17 预算拆行、p18 获取时间表头与正文不一致、p22 包总限价未读到、p29/p31 资格门槛未完整列明；均按原文留证标待核，不记符合。")
S.append("- **P3（观察培育）**：其余无匹配证据公告仅留档；M2 2 条仅弱匹配观察；滚动到期 24 条仅作预算与规格参考；线索 10 条不计商机。\n")

S.append("## 六、回填与验收状态（已完成）")
S.append("- 01 产物：`data\\inquiry_collect_20261228.json`、`data\\public_bid_ledger_20261228.json`、`data\\cust_inq_match_20261228.json`、`work\\20261228\\01\\staging_tenders.json`、`work\\20261228\\01\\pages\\p01..p33.txt`。")
S.append("- 05 回填：2026-12-28 08:56:13 备份 `data\\backups\\ops.db.bak_20261228_085613`（2,846,720 字节，SHA256 0e0869d8eeb3e8c76d9e0729f13a24116d36a70acbd8f9b7e768c6b66a8ea2c8）；单事务 upsert `v37_inquiry` 207 条（新增 33 / 更新 174）；总数 917→950，web核验 176→209（进行中 124 / 已过期 85），最新 `WEB-20261228-033`；audit_log `BF-05-20261228-0856`。")
S.append("- 00 重建与验收：export_snapshot → build_nightcity → build_edit → verify_nightcity **45 项全 PASS**；snapshot `V3.4-2026-12-28`；HTTP 200；浏览器实读 20 项全通过：公开标讯 291、库内170+联网121、已匹配2条/2户、M1 0/M2 2、线索62条；33 条新增在页面 feed 中逐条与台账名称/采购方/属地/预算/截止/来源一致；Top12 12 行；1680/390 无横向滚动。")
S.append("- 上屏审计：`audit_screen_up.py --date 20261228` **exit 0，七岗全部上屏**；前沿资讯 189 条、最新 2026-12-28 08:44，页面 189 条与源一致。\n")
open(os.path.join(REP, "商机更新_20261228.md"), "w", encoding="utf-8", newline="\n").write("\n".join(S) + "\n")
print("WROTE 商机更新")

# ---------- 晨间扫描 ----------
C = []
C.append("# 炒炒军团·工作日晨间扫描 2026-12-28（周一）\n")
C.append("> 00杨炒饭统筹｜数据截止：2026-12-28 09:05（Asia/Shanghai）｜前沿资讯补屏：08:44｜中台快照：V3.4-2026-12-28｜口径：仅公开公告与内部台账，未外联、未报价、不承诺供货/价格/交期。\n")
C.append("## 一、今日结论（先看这里）")
C.append("- **01杨炒面**：全国盘 CCGP 地方+中央 5 栏目各18页（180 次请求），去重 3,540 条→时间窗 2,367→关键词 283→比对 12-25 的 174 个已入账 URL 后 131 条新候选→原文抓取 33/33→纳入 **33 条在期 + 0 条新过期**；滚动到期 24 条、线索 10 条不计、非核心 0；可投 0。")
C.append("- **今日最急（12-31 截止）**：长乐华侨中学触控一体机 90 万（09:30）；荣昌区人民医院 LED 147,810.90 元（11:00）；重庆工商大学屏风工位/电脑桌/会议桌 1.27 万（09:00-11:00 报价）、复印纸 18 万（11:00）；重庆九龙坡教师进修学院试卷纸张 60 万（13:30）；云南省农科院台式电脑 104 万（09:30）；大渡口司法局 LED 10.62 万（11:00）；恩施市中心医院台式机 40 万（09:00）；西安中医医院信息类耗材 105 万（10:30）；重庆电子科技职业大学 LED 2 万（12:00）；中国国际电子商务中心办公设备零配件 170 万（09:30）与原厂耗材 190 万（13:30）。")
C.append("- **大额/框架/军警**：新疆台式计算机 2027 框架 XY2027-003（52 包，预算栏 0，2027-01-15 11:00）；兰州大学榆中研究生公寓家具 620.49 万（2027-01-20）；和田西昆仑实验室家具 249.57 万（2027-01-19）；深圳光明消防物资配送 141.63 万（2027-01-15）；深圳海关电子识别卡及耗材 90.22 万（2027-01-15）；聊城/济南历下/昆明铁路公安等项目见台账。")
C.append("- **05杨炒锅**：备份后单事务回填 `v37_inquiry` **207 条（新增 33 / 更新 174）**，总数 **917→950**，web核验 **176→209**（进行中 124 / 已过期 85），最新 `WEB-20261228-033`；audit_log `BF-05-20261228-0856`。")
C.append("- **00验收**：四步重建 + `verify_nightcity.py` **45 项全 PASS**；HTTP 200；浏览器实读 20 项全通过：公开标讯 **291 条**（库内170 + 联网核验121）、已匹配 **2 条/2 户**（M1 0 / M2 2）、线索池 62 条（线索层 10 不计）；33 条新增在页面 feed 逐条与台账一致；首页当月晶体 318.26 万/105 户。前沿资讯：`热点_20261228.json` 6 条→`frontier.json` **183→189 条**（新增6/更新0/清理0），最新 **2026-12-28 08:44**；`audit_screen_up.py --date 20261228` **exit 0 七岗全上屏**。")
C.append("- **客户匹配**：新增 M2 0 条（不硬配）；保留 2 条/2 户（沧州博畅、天津领先时代）；剔除 3 条到期；96 户底册 94 户无匹配证据。")
C.append("- **长期约束（不再等待）**：02 P-02 客户主数据权限、03 P-01/APR、01 军队采购网/中央电子卖场长期无账号，不再申请、不再等待、不列入阻断；02 交公开口径画像、03 交内部准入包、01 只采公开免登录源。\n")

C.append("## 二、数据截止时间与中台基线")
C.append("- 数据截止时间：**2026-12-28 09:05**；05 回填 08:56:13；中台快照 `V3.4-2026-12-28`，生成时间 `2026-12-28 09:01:14`；本次扫描取数时刻 09:05。")
C.append("- 2026-12 订单只读复核：JW 129 单/1,274,794.00 + JD 250 单/1,907,840.86 = **379 单/3,182,634.86 元**；完成 94 单/453,710.59 元、在途 282 单/2,728,197.07 元、取消 3 单/727.20 元；数据截止 2026-12-25（12-25 17:11:42 回填）；12-26 至 12-28 G3 只读补核双源 0 单。")
C.append("- 商机库：`v37_inquiry` 总数 **950**（crcc 741 + web核验 209；web 进行中 124 / 已过期 85）；采集口径公开标讯 123（既有在期 1 + 联网在期 122）；页面公开标讯 **291**（库内 170 + 联网核验 121）、匹配 2 条/2 户、线索池 62 条（线索层10不计）。")
C.append("- 已知缺口：`product_stats` 停 2026-11-29、`category_month` 到 2026-09，商品TOP/品类月度沿用旧聚合；今日前沿资讯已补至 189 条。以上列遗留项，不编造数据。\n")

C.append("## 三、当日必须推进事项（P1/P2/P3）与责任分工\n")
C.append("### P1｜有证据、可立即推进（当日/临期，仅内部核验）\n")
C.append("| 责任岗 | 事项 | 时限 | 状态 |")
C.append("|---|---|---|---|")
C.append("| 00杨炒饭 | 统筹晨扫闭环：审核01核源→05回填→四步重建→浏览器实读商机视图→报告/HTML→Git推送 | 今日 | 重建/浏览器/归档已完成；Git见回执 |")
C.append("| 01杨炒面 | 33条新增逐条核资格门槛/采购文件/账号CA；优先12-31截止12条 | 今日至12-31 | 已入台账；准入待核 |")
C.append("| 02杨炒粉 | 96户底册全员公开口径复核；2条保留M2补公开证据（仅内部） | 今日 | 完成（公开口径） |")
C.append("| 03杨炒饼 | 2条M2做内部准入研究卡；33条新增内部资格路径标注，重点大额/框架/军警 | 今日 | 完成（内部准入）；零外联 |")
C.append("| 04杨炒蛋 | 12月双源订单只读复核（379单/318.26万）；12-26~12-28补核0单；33条新品目供货资质初筛 | 今日 | 完成（只读复核） |")
C.append("| 05杨炒锅 | 备份 ops.db、回填 v37_inquiry 207条（新增33/更新174）、audit_log 留痕、四步重建配合 | 今日08:56 | 已完成 |")
C.append("| 06杨炒勺 | 复算12月与11月经营口径；核对页面291=170+(122−1)口径与滚动过期24条 | 今日 | 完成（口径复算） |")

C.append("\n### P2｜缺证据（内部准备，不对外）")
C.append("- **公告资格待核**：p02 交付日期疑笔误；p03 框架征集预算栏 0；p07 报价时段 12-31 09:00-11:00；p11 同标题三 URL；p17 预算拆行、168台；p18 获取时间表头与正文不一致；p22 包总限价待平台复核；p29/p31 资格门槛未完整列明；均按原文留证，下载采购文件后再核，不记符合。")
C.append("- **订单归属**：G3 12月订单业务员字段为空的订单只留证，不按项目名推定个人归属，个人业绩查询作边界说明。")
C.append("- **01 采集范围**：本轮以 CCGP 公开公告为主，部分省级平台未逐省登录；军队采购网/中央电子卖场长期无账号，列为长期不可采源，不参与新增/0条计数；请求错误 3 未保存明细，按实记录。\n")

C.append("### P3｜长期培育/观察")
C.append("- 无匹配证据公告仅留档；M2 2 条仅弱匹配观察，不构成可投；滚动到期 24 条仅作预算与规格参考；线索 10 条不计商机；p02/p03/p07/p11/p17/p18/p22/p29/p31 异常项待文件复核。\n")

C.append("### 长期约束（不再等待）")
C.append("- 02 P-02 客户主数据权限、03 P-01/APR 审批、01 军队采购网/中央电子卖场账号长期不开通/不批；2026-12-24/25 起不再申请、不再等待、不再写解除人、不列入“阻断与待核”；02 交公开口径画像（状态“完成（公开口径）”）、03 交 internal_only 内部准入包（状态“完成（内部准入）”）、01 只采公开免登录源。\n")

C.append("## 四、01杨炒面｜全国盘标讯采集与核源")
C.append("### 4.1 检索范围与数量")
C.append("- 平台：CCGP 地方分网 + 中央公告 5 栏目各18页（共180次请求）；时间窗 2026-12-21 00:00 至 2026-12-28 09:05；军队采购网/中央电子卖场为长期不可采源不纳入。")
C.append("- 数量：去重 3,540 → 时间窗 2,367 → 关键词 283 → 比对 12-25 的 174 个已入账 URL 后 131 条新候选 → 主营/单位/金额筛 33 → 原文抓取 33/33 → 纳入 33（33在期 + 0新过期），非核心留证 0；请求错误 3。")
C.append("### 4.2 新增核验 33 条（按截止先后）\n")
C.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 类型 |")
C.append("|---|---|---|---|---:|---|---|")
for x in new:
    C.append("| %s | %s | %s | %s | %s | %s | %s |" % (x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]), x["deadline"], x["deadline_type"]))
C.append("\n### 4.3 滚动到期（24 条）")
C.append("- 4 条购标窗口 12-25 已闭：WEB-20261224-005、WEB-20261223-018、WEB-20261223-020、WEB-20261224-010（虽响应/投标截止在 12-28 之后，但购标已关闭，无法参与）。")
C.append("- 20 条 deadline ≤ 2026-12-28 09:05：含 12-25 当天截止 17 条、12-28 09:00 三条（WEB-20261213-001、WEB-20261213-002、WEB-20261222-001）。")
C.append("- 新过期 0 条；非核心 0 条；线索 10 条不计；可投 0。")
C.append("- 异常留证：p02 交付日期“2016-01-10之前”疑笔误；p03 框架预算栏￥0/52包；p07 报价时段回读 12-31 09:00-11:00；p11 三同标题URL保留主URL 27949214；p17 预算拆行按1,008,000元、截止2027-01-11 08:30、168台；p18 表头12-31至12-31 vs 正文12-28~12-30；p22 预算2万、包总限价待平台复核；p29/p31 资格门槛待核；均不自行改写。\n")

C.append("## 五、05杨炒锅｜回填、数字对账与验收")
C.append("### 5.1 回填五步")
C.append("- **备份**：`data\\backups\\ops.db.bak_20261228_085613`（2,846,720 字节；SHA256 `0e0869d8eeb3e8c76d9e0729f13a24116d36a70acbd8f9b7e768c6b66a8ea2c8`），不入 Git。")
C.append("- **单事务回填**：`v37_inquiry` upsert **207 条（新增 33 / 更新 174）**，不删除存量行；`contact/phone` 不入库，仅 remark 留痕。")
C.append("- **实测三项**：`v37_inquiry` 行数 **917→950**（+33）；最新 web核验 `WEB-20261225-021`→`WEB-20261228-033`；web核验 **176→209**（进行中 115→124、已过期 61→85）。")
C.append("- **audit_log**：`BF-05-20261228-0856`（2026-12-28 08:56:13，05杨炒锅，2026-12-28 全国盘晨间商机台账回填）。")
C.append("- **产物**：`work\\20261228\\05\\backfill_summary_20261228.json`、`work\\20261228\\05\\backfill_inquiry_20261228.py`。\n")

C.append("### 5.2 台账与页面口径对账")
C.append("- 采集口径：既有在期 1 + 联网在期 122 = **123 条**；过期单列 85；线索 10 不计；非核心 0。")
C.append("- 页面口径：公开标讯 **291 条**（库内 170 + 联网核验 121）、已匹配 2 条/2 户、M1 0/M2 2、线索池 62 条（线索层10不计）。")
C.append("- 差额：联网 122 与页面联网 121 相差 1 条，为 `inquiry_excluded_20261214.json` 中历史淘汰条目 WEB-20261213-004（陕西省肿瘤医院清洁用品及后勤日用品、办公用品采购项目2包，淘汰：非我方目录/匹配度低）；页面 291=170+(122−1)，与采集口径不矛盾。\n")

C.append("### 5.3 四步重建与浏览器实读")
C.append("- `export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py`：**45 项全 PASS**（exit 0）。")
C.append("- HTTP：`http://127.0.0.1:8899/` 返回 200；标题「夜之城数据中台」；`LINK V3.4-2026-12-28`、`SNAPSHOT 2026-12-28 09:01`。")
C.append("- 浏览器实读商机视图（真浏览器，非HTTP 200）：公开标讯 291、库内170+联网121、已匹配2条/2户、M1 0/M2 2、线索池62条；33 条新增在页面 feed 中逐条与台账名称/采购方/属地/预算/截止/来源（联网核验）/未过期一致；首页当月晶体 **318.26万/105户**；最新匹配池 Top12 12 行；1680与390无横向滚动、无 console/pageerror；共 20 项全通过。")
C.append("- 文件时间：`ops.db`、`data\\snapshot.json`、`nightcity\\data\\fy.json`、`index.html` 写入时间均晚于 09:05 取数时间；验收证据 `work\\20261228\\00\\accept_page_20261228.json` 与截图 `accept_home_20261228.png`、`accept_opp_20261228.png`、`accept_opp_390_20261228.png`。\n")

C.append("## 六、其余岗位当日产出")
C.append("- **02杨炒粉**：`work\\20261228\\02\\画像核查_20261228.json`；按长期无权限新口径完成公开口径画像，96 户全员比对，新增 M2 0、保留 2 条/2 户、94 户无证据，剔除 3 条到期；零外联。")
C.append("- **03杨炒饼**：`work\\20261228\\03\\准入草稿_20261228.json`、`reports\\03_准入包_20261228.md`；2 张 internal_only 内部准入研究卡，零外联/零报价/零投标/零承诺。")
C.append("- **04杨炒蛋**：`work\\20261228\\04\\order_recheck_20261228.json`；12 月双源订单只读复核，JW129+JD250=379单/3,182,634.86 元，与 backend_monthly#9 一致；12-26~12-28 G3 只读补核 0 单，数据截止 12-25。")
C.append("- **06杨炒勺**：`work\\20261228\\06\\经营复算_20261228.json`；12 月 379 单/318.26 万（客单8,397.45，已完成占14.26%，进行中占85.72%）；11 月 513 单/308.29 万（客单6,009.49）；遗留 `product_stats` 停 2026-11-29、`category_month` 到 2026-09。")
C.append("- **七岗任务卡**：TASK-00..06-20261228-0901 已写入 `agent_tasks`，审计 7 条；G5/G6 对账通过。\n")

C.append("## 七、各 Agent 当日工作明细\n")
C.append("| Agent | 当日工作 | 交付物 | 状态 |")
C.append("|---|---|---|---|")
C.append("| 00杨炒饭 | 编排晨扫全链路；审核01核源；四步重建与 verify；浏览器实读商机视图20项；前沿资讯补屏；生成报告与HTML；Git提交推送 | `reports\\晨间扫描_20261228.md`、`reports\\商机更新_20261228.md`、`reports\\01_标讯台账_20261228.md`、`work\\20261228\\00\\accept_page_20261228.json`、`work\\20261228\\00\\scan_summary_20261228.json` | 已完成（Git见回执） |")
C.append("| 01杨炒面 | 全国盘 CCGP 5栏目扫描180次；抓33页原文；新增在期33、新过期0、滚动到期24；线索10不计；匹配底稿；前沿热点6条落盘 | `data\\inquiry_collect_20261228.json`、`data\\public_bid_ledger_20261228.json`、`data\\cust_inq_match_20261228.json`、`work\\20261228\\01\\staging_tenders.json`、`reports\\热点_20261228.json` | 已完成（可投0，准入待核）；热点已上屏189条 |")
C.append("| 02杨炒粉 | 96户底册公开口径全员比对；新增M2 0、保留2条/2户、94户无证据；剔除3条到期 | `work\\20261228\\02\\画像核查_20261228.json` | 完成（公开口径） |")
C.append("| 03杨炒饼 | 2条M2内部准入研究卡；33条新增内部资格路径标注；零外联 | `work\\20261228\\03\\准入草稿_20261228.json`、`reports\\03_准入包_20261228.md` | 完成（内部准入） |")
C.append("| 04杨炒蛋 | 12月双源订单只读复核（JW129+JD250=379单/318.26万）；12-26~12-28 G3补核0单；33条新品目初筛 | `work\\20261228\\04\\order_recheck_20261228.json` | 完成（只读复核） |")
C.append("| 05杨炒锅 | 备份ops.db；单事务回填v37_inquiry 207条（新增33/更新174）；实测三项；audit_log | `work\\20261228\\05\\backfill_summary_20261228.json`、`work\\20261228\\05\\backfill_inquiry_20261228.py`、`data\\backups\\ops.db.bak_20261228_085613`（不入库） | 已完成 |")
C.append("| 06杨炒勺 | 12月/11月经营口径复算；页面291口径核对；滚动过期24条口径 | `work\\20261228\\06\\经营复算_20261228.json` | 完成（口径复算） |\n")

C.append("## 八、前沿资讯上屏闭环")
C.append("- 源文件：`reports\\热点_20261228.json` 6 条（m/pp/c/y/o/g 六类各1条，均 2026-12-28 发布；已实际打开原文核对标题/来源/时间/链接/摘要）。")
C.append("- 全链路：`ingest_frontier.py --from 20261228 --to 20261228 --keep-days 90 --max 200`（新增6/更新0/清理0，frontier 183→189，最新 2026-12-28 08:44）→ export_snapshot → build_nightcity → build_edit → verify_nightcity → `audit_screen_up.py --date 20261228` **exit 0**；根 `index.html` 与 `nightcity\\dist\\index.html` 均 189 条，页面最新与源一致。")
C.append("- 详细：`reports\\前沿资讯大屏更新_20261228.md`；热点 JSON 按 .gitignore 不入 Git。\n")

C.append("## 九、Git 同步")
C.append("- 仓库 `D:\\makeleagreatagain`，远端 `https://github.com/friedriceyang/make-lea-great-again.git`，分支 main；显式 add 当日回流产物，禁 `git add -A`；推送走 `http://127.0.0.1:10808`；推送前 fetch，有新提交先 rebase，不强推。")
C.append("- 入库范围：`index.html`、`reports\\中台V3.4_20261215.html`（如变更）、`nightcity\\dist\\index.html`、`nightcity\\data\\frontier.json`、`nightcity\\data\\snapshot.json`、`nightcity\\data\\fy.json`、`data\\snapshot.json`、`data\\inquiry_collect_20261228.json`、`data\\public_bid_ledger_20261228.json`、`data\\cust_inq_match_20261228.json`、`reports\\晨间扫描_20261228.md/.html`、`reports\\商机更新_20261228.md/.html`、`reports\\01_标讯台账_20261228.md/.html`、`reports\\03_准入包_20261228.md/.html`、`reports\\前沿资讯大屏更新_20261228.md/.html`、`reports\\上屏复查_20261228.md/.html`、`work\\20261228\\` 验收证据与脚本；`scripts\\audit_screen_up.py` 04 门槛修正随本次提交（上一工作日逻辑）；`ops.db`、备份、BI截图、`热点_*.json`、个人版日报按 `.gitignore` 不入库。")
C.append("- `scripts\\audit_screen_up.py` 口径修正说明：原 04 门槛为 `max(order_date) >= day-1`，遇周末无订单会把正常情况误判未上屏；改为“上一工作日（周六/日回退到周五）”，2026-12-28 上一工作日为 2026-12-25，与 `v37_orders` 最大单日一致，审计 exit 0。")
C.append("- 提交与推送结果见回执；推送后核对 `git status -sb` 与 origin/main 同步。\n")

C.append("## 十、阻断与待核（不谎报完成）")
C.append("- **采集范围（长期不可采源）**：军队采购网/中央电子卖场长期无账号，不纳入每日新增/0条计数；部分省级平台未逐省登录，以 CCGP 原文为准，不宣称覆盖全平台；CCGP 扫描请求错误 3 条未保存明细，按实记录。")
C.append("- **公告/正文异常**：p02 交付日期疑笔误；p03 框架预算栏￥0/52包；p07 报价时段以回读为准；p11 同标题三 URL 保留主 URL；p17 预算拆行、168台；p18 获取时间表头与正文不一致；p22 包总限价待平台复核；p29/p31 资格门槛待核；均按原文留证标待核，不自行改写。")
C.append("- **G3 12月订单业务员字段为空**：不按项目名推定个人归属，个人业绩查询作边界说明。")
C.append("- **长期约束（不再等待）**：02 P-02 客户主数据、03 P-01/APR、01 军队采购网/中央电子卖场均按受限交付，不再列阻断、不再等待；本轮 02/03 替代产物已交，01 公开源交付完成。\n")

C.append("## 十一、留痕与复现")
C.append("- 01：`work\\20261228\\01\\ccgp_scan_20261228.py`、`fetch_candidates_20261228.py`、`pages\\p01..p33.txt`、`pages\\fetch_index.json`、`build_inquiry_20261228.py`。")
C.append("- 05：`work\\20261228\\05\\backfill_inquiry_20261228.py`、`backfill_summary_20261228.json`。")
C.append("- 00：`work\\20261228\\00\\build_role_artifacts_20261228.py`、`publish_tasks_20261228.py`、`verify_page_20261228.js`、`write_reports_20261228.py`、`scan_summary_20261228.json`、`accept_page_20261228.json`、`accept_home_20261228.png`、`accept_opp_20261228.png`、`accept_opp_390_20261228.png`。")
C.append("- 复现：`python work\\20261228\\01\\build_inquiry_20261228.py` → `python work\\20261228\\05\\backfill_inquiry_20261228.py` → `python scripts\\export_snapshot.py` → `python scripts\\build_nightcity.py` → `python scripts\\build_edit.py` → `python scripts\\verify_nightcity.py`；报告 HTML 用 `python scripts\\render_report_html.py --date 20261228`。")
open(os.path.join(REP, "晨间扫描_20261228.md"), "w", encoding="utf-8", newline="\n").write("\n".join(C) + "\n")
print("WROTE 晨间扫描")

# ---------- 上屏复查 ----------
U = []
U.append("# 上屏复查 2026-12-28\n")
U.append("- 执行：`python scripts\\audit_screen_up.py --date 20261228`，exit 0，七岗全部上屏。")
U.append("- 资讯 189 条（最新 2026-12-28 08:44）｜页面 189 条｜快照 2026-12-28 09:01:15｜首页 2026-12-28 09:01:16｜8899 HTTP 200。")
U.append("- 订单最大单日 2026-12-25（2884 行）；04 门槛按上一工作日逻辑，周一 12-28 上一工作日为 12-25，通过。")
U.append("- 各岗：00/01/02/03/04/05/06 均有当日 audit_log、产物与已完成任务卡；02 完成（公开口径）、03 完成（内部准入）。\n")
open(os.path.join(REP, "上屏复查_20261228.md"), "w", encoding="utf-8", newline="\n").write("\n".join(U) + "\n")

# ---------- 前沿资讯大屏更新 ----------
F = []
F.append("# 前沿资讯大屏更新 2026-12-28\n")
F.append("- 数据源：`reports\\热点_20261228.json`，共 6 条，六类 m/pp/c/y/o/g 各 1 条；均 2026-12-28 发布，已实际打开原文核对标题/来源/时间/链接/摘要。")
F.append("- 全链路：`ingest_frontier.py --from 20261228 --to 20261228 --keep-days 90 --max 200` → `export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py` → `audit_screen_up.py --date 20261228`。")
F.append("- 结果：frontier.json 183→189 条（新增6/更新0/清理0），最新 **2026-12-28 08:44**；根 index.html 189 条、夜城成品 189 条，最新条一致；verify 45 项 PASS；audit exit 0。\n")
F.append("| 类别 | 标题 | 来源 | 时间 | 链接 |")
F.append("|---|---|---|---|---|")
for h in hot:
    F.append("| %s | %s | %s | %s | %s |" % (h.get("cat"), safe(h.get("title")), safe(h.get("source")), h.get("time"), h.get("url")))
F.append("\n- 备注：热点 JSON 按 .gitignore 不入 Git；前沿数据已写入 `nightcity\\data\\frontier.json` 并同步根首页与夜城成品。\n")
open(os.path.join(REP, "前沿资讯大屏更新_20261228.md"), "w", encoding="utf-8", newline="\n").write("\n".join(F) + "\n")

# ---------- scan summary JSON ----------
summ = {
    "date": DATE, "cutoff": CUT, "status": "completed",
    "counts": collect.get("caliber"), "ledger_counts": ledger.get("counts"),
    "backfill": {k: summary05.get(k) for k in ["generated_at", "backup", "backup_bytes", "backup_sha256", "before", "after", "inserted_count", "updated_count", "new_20261228_in_db", "new_20261228_in_progress", "new_20261228_expired", "rolling_expired_confirmed", "audit_log"]},
    "page": {"public": 291, "caliber": "库内 170 + 联网核验 121", "matched": "2条 · 2 户", "levels": "M1 0 · M2 2", "leads": "62条", "crystal_dec": "318.26万 / 105户"},
    "frontier": {"items": frontier_items, "latest": frontier_latest, "hot_items": len(hot)},
    "verify": {"nightcity_checks": 45, "browser_checks": len(accept.get("items", [])), "browser_passed": accept.get("passed"), "feed_len": accept.get("feed_len"), "new_checked": accept.get("new_items_checked")},
    "orders": {"dec_cnt": 379, "dec_amt": 3182634.86, "jw_cnt": 129, "jd_cnt": 250, "weekend_0": True},
    "audit_exit": 0,
    "audit_screen_up": {"roles_ok": 7, "orders_max_date": "2026-12-25", "frontier_page": 189, "frontier_source": 189, "http_8899": 200}
}
json.dump(summ, open(os.path.join(W, "00", "scan_summary_20261228.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("WROTE 上屏复查 / 前沿资讯 / scan_summary")