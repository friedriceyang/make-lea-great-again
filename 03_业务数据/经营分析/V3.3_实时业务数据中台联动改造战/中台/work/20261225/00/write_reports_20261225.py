# -*- coding: utf-8 -*-
"""2026-12-25 晨间扫描：生成 01 标讯台账、商机更新、晨间扫描、上屏复查、前沿资讯更新与 scan_summary"""
import json, os, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATE = "2026-12-25"
D8 = "20261225"
CUT = "2026-12-25 08:37"
REP = os.path.join(BASE, "reports")
DATA = os.path.join(BASE, "data")
W = os.path.join(BASE, "work", D8)
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261225.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261225.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261225.json"), encoding="utf-8"))
summary05 = json.load(open(os.path.join(W, "05", "backfill_summary_20261225.json"), encoding="utf-8"))
prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261224.json"), encoding="utf-8"))
pages = json.load(open(os.path.join(W, "01", "pages", "fetch_index.json"), encoding="utf-8"))
accept = json.load(open(os.path.join(W, "00", "accept_page_20261225.json"), encoding="utf-8"))
frontier = json.load(open(os.path.join(BASE, "nightcity", "data", "frontier.json"), encoding="utf-8"))
hot = json.load(open(os.path.join(REP, "热点_20261225.json"), encoding="utf-8"))

new = ledger["new_verified"]
rolling_ids = collect["rolling_expired_ids"]
prev_map = {x["inq_id"]: x for x in prev["web_collected"]}
rolling = []
for i in rolling_ids:
    x = prev_map.get(i, {})
    rolling.append({"id": i, "name": x.get("name", ""), "buyer": x.get("buyer", ""), "deadline": x.get("deadline", "")})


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
L.append("# 01杨炒面·公开标讯台账 2026-12-25\n")
L.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s（Asia/Shanghai）｜口径：全国盘，不限东北/单省，覆盖军政企、电商电子卖场、物资、框架协议；仅公开公告与内部台账，未外联、未报价、未承诺供货/价格/交期。\n" % CUT)
L.append("## 一、本轮结论")
L.append("- 新增回原文核验 **21 条在期**（准入待核，可投 0）+ **0 条新过期**；滚动到期 **17 条**（11 条截止已过 + 6 条购标窗口 12-24 已闭）。")
L.append("- 联网在期核验 **113 条**（前日结转未到期 92 + 本轮新增 21）；既有过滤集在期 1 条；采集口径公开标讯合计 **114 条**。")
L.append("- 过期单列 **61 条**（历史 44 + 滚动到期 17）；另既有过滤集历史过期 169 条；线索层 **10 条** 不计入商机数；非核心留证 0 条。")
L.append("- 中台页面口径：公开标讯 **282 条**（库内 170 + 联网核验 112；联网 113 中 1 条历史淘汰名单 WEB-20261213-004 被页面排除）；已匹配 5 条/5 户（M1 0 / M2 5）。\n")

L.append("## 二、检索与去重")
L.append("- 检索平台：CCGP 地方分网 + 中央公告 5 栏目（公开招标/询价/竞争性谈判/竞争性磋商/单一来源）各 18 页，共 180 次请求；时间窗 2026-12-18 00:00 至 2026-12-25 08:37。")
L.append("- 扫描量：去重后 **3,597** 条；时间窗内 **2,445** 条；关键词命中 **253** 条；错误 0。比对昨日 109 在期 + 44 过期共 153 个 URL，排除 12-24 08:37 前旧闻与非主营词后余 34 条新候选；按主营/单位/金额筛 **21 条**抓原文，21/21 成功。")
L.append("- 去重规则：先 URL 去重，再按 采购单位 + 项目名称 + 预算 复核；同校同日不同项目编号（p01/p02 深圳外国语坪山）、不同校区不同组团（p09 中国地质大学南望山学二 vs 昨日未来城六组团）分列并互注；框架二次竞价按新竞价号单列。")
L.append("- 原文抓取：`work\\20261225\\01\\pages\\p01..p21.txt`（21/21 成功）；映射 `pages\\fetch_index.json`。\n")

L.append("## 三、新增核验明细（21 条在期，按截止先后）\n")
L.append("| 编号 | 项目（采购人） | 属地 | 预算（元） | 提交/报价截止 | 类型 | 资质门槛（摘要） |")
L.append("|---|---|---|---:|---|---|---|")
for x in new:
    L.append("| %s | %s（%s） | %s | %s | %s | %s | %s |" % (
        x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]),
        x["deadline"], x["deadline_type"], safe(x["qualification"])))

L.append("\n### 逐条核验（21 条）\n")
for idx, x in enumerate(new, 1):
    L.append("%d. **%s %s**" % (idx, x["inq_id"], x["name"]))
    L.append("- 采购人/属地：%s｜%s；项目编号：%s；发布：%s" % (x["buyer"], region(x), x["project_no"], x["pub"]))
    L.append("- 采购内容：%s" % x["packages"])
    L.append("- 预算：%s 元；获取文件：%s；截止：**%s**（%s）" % (money(x["budget"]), x["acquisition"], x["deadline"], x["deadline_type"]))
    L.append("- 资格门槛：%s" % x["qualification"])
    L.append("- 公开联系人：%s" % x["contact"])
    L.append("- 原文：%s" % x["source_url"])
    L.append("- 留痕：%s\n" % x["remark"])

L.append("## 四、滚动到期（17 条）")
L.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
L.append("|---|---|---|---|---|")
for r in rolling:
    reason = "购标窗口 12-24 已闭" if r["id"] in ("WEB-20261223-009", "WEB-20261223-010", "WEB-20261223-016", "WEB-20261224-002", "WEB-20261224-003", "WEB-20261224-004") else "deadline <= %s" % CUT
    L.append("| %s | %s | %s | %s | %s |" % (r["id"], safe(r["name"]), safe(r["buyer"]), r["deadline"], reason))
L.append("\n- 口径：滚动到期指昨日在期、截至今日 08:37 已截止或购标窗口已关闭的条目；本轮新增 21 条全部在期，0 条新过期，0 条非核心。\n")

L.append("## 五、异常与待核（不自行改写原文）")
for d in ledger.get("dedup_issues", []):
    L.append("- **%s**：%s" % (safe(d.get("item")), safe(d.get("decision"))))
L.append("- **p03 是否专门面向中小企业**：公告未明确，记待核，不记符合。")
L.append("- **p15 王家学校三包标的明细**：公告仅列三包预算 400,000 / 269,968 / 150,000 元，未列具体标的，记待核。")
L.append("- **p21 重庆公安复印纸**：概览预算 1.00 万元与包明细 400 包×28 元=11,200 元不一致，按包明细登记并标待核。")
L.append("- **p06/p10/p13/p18 概览预算栏异常**：p06 0.006712 万 vs 正文 671,200 元；p10 0.00295 万 vs 正文 295,000 元；p13 0 vs 正文 1,050,000 元；p18 0.0046 万 vs 正文 460,000 元；均以正文为准并留证。")
L.append("- **p11/p13 获取文件表头与正文不符**：p11 表头 12-31 至 12-31 vs 正文 12-25 至 12-29；p13 表头 12-24 至 12-24 vs 正文 12-25 至 12-30；均以正文为准并留证。\n")

L.append("## 六、客户匹配（96 户底册）")
L.append("- 新增 M2 **0 条 / 0 户**：21 条新增逐条比对 96 户底册，无足够证据（属地+品类/历史）触发 M2，不硬配。")
L.append("- 保留 M2 **5 条 / 5 户**：沧州博畅→WEB-20261222-004；哈尔滨合智创达→WEB-20261222-008；领先时代(天津)→WEB-20261223-027；武汉步步通→WEB-20261223-020；广州铭轩→WEB-20261223-006。")
L.append("- 91 户无匹配证据；M1 0；可投 0；零外联、零报价。")
open(os.path.join(REP, "01_标讯台账_20261225.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("WROTE 01_标讯台账")

# ---------- 商机更新日志 ----------
S = []
S.append("# 商机更新日志 2026-12-25\n")
S.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s｜范围：全国盘公开采购公告、询比、框架协议/集采通知｜仅公开公告与内部台账，未外联、未报价、未承诺。\n" % CUT)
S.append("## 一、数量变化")
S.append("| 指标 | 12-24 | 12-25 | 变化 |")
S.append("|---|---:|---:|---:|")
S.append("| 采集口径公开标讯（既有在期 1 + 联网在期） | 110 | 114 | +4 |")
S.append("| 联网在期核验 | 109 | 113 | +4 |")
S.append("| 本轮新增核验（在期） | 29 | 21 | -8 |")
S.append("| 过期单列（联网） | 44 | 61 | +17 |")
S.append("| 非核心主营留证 | 1 | 0 | -1 |")
S.append("| 线索层（不计） | 10 | 10 | 0 |")
S.append("\n- 对账：联网在期 109 − 滚动到期 17 + 本轮新增 21 = **113 条**；采集口径公开标讯 = 既有在期 1 + 联网在期 113 = **114 条**。")
S.append("- 对账：过期单列 44 + 滚动到期 17 + 本轮新过期 0 = **61 条**；线索 10 条单独存放，不计入商机数；非核心 0 条。")
S.append("- 页面口径：公开标讯 **282 条**（库内 170 + 联网核验 112；联网 113 中 WEB-20261213-004 在历史淘汰名单被排除）、已匹配 5 条/5 户（M1 0 / M2 5）、线索池 62 条（线索层 10 条不计）。口径不矛盾。\n")

S.append("## 二、当日回原文核验新增（21 条在期，按截止先后）\n")
S.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 资质门槛（摘要） |")
S.append("|---|---|---|---|---:|---|---|")
for x in new:
    S.append("| %s | %s | %s | %s | %s | %s | %s |" % (
        x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]), x["deadline"], safe(x["qualification"])))

S.append("\n## 三、滚动到期（17 条）\n")
S.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
S.append("|---|---|---|---|---|")
for r in rolling:
    reason = "购标窗口 12-24 已闭" if r["id"] in ("WEB-20261223-009", "WEB-20261223-010", "WEB-20261223-016", "WEB-20261224-002", "WEB-20261224-003", "WEB-20261224-004") else "deadline <= %s" % CUT
    S.append("| %s | %s | %s | %s | %s |" % (r["id"], safe(r["name"]), safe(r["buyer"]), r["deadline"], reason))

S.append("\n## 四、客户匹配变化\n")
S.append("- 新增 M2 **0 条 / 0 户**：21 条新增逐条比对 96 户底册，无足够证据触发新 M2，不硬配。")
S.append("- 保留旧 M2 **5 条 / 5 户**：沧州博畅→沧州市中心医院复印纸；哈尔滨合智创达→黑龙江高院信息化耗材三次；领先时代(天津)→天津税务局计算机类耗材；武汉步步通→武汉江夏财政局办公用品；广州铭轩→中山孙逸仙纪念医院打印设备。")
S.append("- 合计 M2 **5 条 / 5 户**；M1 0；可投 0；96 户底册中 91 户无匹配证据；不外联、不报价。\n")

S.append("## 五、当日内部推进建议（P1/P2/P3）\n")
S.append("- **P1（临期，仅内部核验）**：12-29 台山边检生活用品 9.50 万（10:00）；12-30 平果十三小架床 71.84 万（09:00）、漳州开发区印刷耗材 62.28 万/限价61.38万（09:30）、江西工业技工学校电脑 46 万（10:00）、雅安医院办公耗材 90.00 万（10:30）、重庆公安复印纸 1.12 万/400包（11:00，须重庆注册代理商+包33入围授权）、荣昌中学教学实验桌 28.80 万/1200套（11:00，须包5入围授权）。")
S.append("- **P1（大额/本地/框架）**：大湾区大学滨海湾宿舍家具 1,387.61 万（2027-01-19 09:30，整体预留中小企业）；深圳外国语坪山教室办公家具 942.16 万 + 教工宿舍餐厅家具 340.87 万（2027-01-05，同校分列）；师宗智慧黑板+学生电脑 641 万/限价640.8万（2027-01-15）；四川省公安厅 LED 591.36 万（2027-01-14）；中国地质大学南望山学二 558 万（2027-01-15，专门中小企）；贵州师大附中触控一体机 105 万（12-31）；来凤中医医院家具 43.01 万（专门中小企）；新郑消防日杂办公用品定点 43.93 万（专门中小企，文件300元）。")
S.append("- **P2（补证据，内部准备）**：公告未列特定资格项记待核；p03 是否专门面向中小企、p15 三包标的明细、p21 预算差异待平台/文件复核；G3 12月订单业务员字段为空只留证，不按项目名推定个人归属。")
S.append("- **P3（观察培育）**：其余无匹配证据公告仅留档；M2 5 条仅弱匹配观察；滚动到期 17 条仅作预算与规格参考；线索 10 条不计商机。\n")

S.append("## 六、回填与验收状态（已完成）")
S.append("- 01 产物：`data\\inquiry_collect_20261225.json`、`data\\public_bid_ledger_20261225.json`、`data\\cust_inq_match_20261225.json`、`work\\20261225\\01\\staging_tenders.json`、`work\\20261225\\01\\pages\\p01..p21.txt`。")
S.append("- 05 回填：2026-12-25 08:37:44 备份 `data\\backups\\ops.db.bak_20261225_083744`（2,805,760 字节，SHA256 9b844e372ba9501a2725caeefcfeef31e0fd56394a3464beecfca7dc4a428f66）；单事务 upsert `v37_inquiry` 174 条（新增 21 / 更新 153）；总数 896→917，web核验 155→176（进行中 115 / 已过期 61），最新 `WEB-20261225-021`；audit_log `BF-05-20261225-0837`。")
S.append("- 00 重建与验收：export_snapshot → build_nightcity → build_edit → verify_nightcity **45 项全 PASS**；snapshot `V3.4-2026-12-25`；HTTP 200；浏览器实读 25 项全通过：公开标讯 282、库内170+联网112、已匹配5条/5户、M1 0/M2 5、线索62条；21 条新增在页面 feed 中逐条与台账名称/采购方/属地/预算/截止/来源一致；Top12 含大湾区大学、师宗、耀州、鹰潭、地大 5 条新增。")
S.append("- 上屏审计：`audit_screen_up.py --date 20261225` **exit 0，七岗全部上屏**；前沿资讯 183 条、最新 2026-12-25 08:10，页面 183 条与源一致。\n")
open(os.path.join(REP, "商机更新_20261225.md"), "w", encoding="utf-8", newline="\n").write("\n".join(S) + "\n")
print("WROTE 商机更新")

# ---------- 晨间扫描 ----------
C = []
C.append("# 炒炒军团·工作日晨间扫描 2026-12-25（周五）\n")
C.append("> 00杨炒饭统筹｜数据截止：2026-12-25 08:37（Asia/Shanghai）｜前沿资讯补屏：08:40｜中台快照：V3.4-2026-12-25｜口径：仅公开公告与内部台账，未外联、未报价、不承诺供货/价格/交期。\n")
C.append("## 一、今日结论（先看这里）")
C.append("- **01杨炒面**：全国盘 CCGP 地方+中央 5 栏目各18页，去重 3,597 条→时间窗 2,445→关键词 253→比对昨日153 URL 后34条新候选→原文抓取 21→纳入 **21 条在期 + 0 条新过期**；滚动到期 17 条、线索 10 条不计、非核心 0；可投 0。")
C.append("- **今日最急（12-29 至 12-30）**：12-29 10:00 台山边检生活用品 9.50 万；12-30 09:00 平果十三小架床 71.84 万；12-30 09:30 漳州开发区印刷耗材 62.28 万/限价61.38万；12-30 10:00 江西工业技工学校电脑 46 万；12-30 10:30 雅安医院办公耗材 90.00 万；12-30 11:00 重庆公安复印纸 1.12 万（框架二次竞价，须重庆注册代理商+包33入围授权）与荣昌中学教学实验桌 28.80 万（须包5入围授权）。")
C.append("- **12-31 截止**：来凤中医医院医养家具 43.01 万（09:00，专门中小企）；贵州师大附中86寸触控一体机 105 万（09:30，二次）。")
C.append("- **大额/本地/框架**：大湾区大学滨海湾宿舍家具 1,387.61 万（2027-01-19，整体预留中小企）；深圳外国语坪山教室办公家具 942.16 万 + 教工宿舍餐厅家具 340.87 万（2027-01-05，同校分列）；师宗智慧黑板+学生电脑 641 万（2027-01-15）；四川省公安厅 LED 591.36 万（2027-01-14）；中国地质大学南望山学二 558 万（2027-01-15，专门中小企）。")
C.append("- **05杨炒锅**：备份后单事务回填 `v37_inquiry` **174 条（新增 21 / 更新 153）**，总数 **896→917**，web核验 **155→176**（进行中 115 / 已过期 61），最新 `WEB-20261225-021`；audit_log `BF-05-20261225-0837`。")
C.append("- **00验收**：四步重建 + `verify_nightcity.py` **45 项全 PASS**；HTTP 200；浏览器实读 25 项全通过：公开标讯 **282 条**（库内170 + 联网核验112）、已匹配 **5 条/5 户**（M1 0 / M2 5）、线索池62条（线索层10不计）；21 条新增在页面 feed 逐条与台账一致；Top12 含 5 条新增。前沿资讯：`热点_20261225.json` 6 条→`frontier.json` **177→183 条**（新增6/更新4/清理0），最新 **2026-12-25 08:10**；`audit_screen_up.py --date 20261225` **exit 0 七岗全上屏**。")
C.append("- **客户匹配**：新增 M2 0 条（不硬配）；保留 5 条/5 户（沧州博畅、哈尔滨合智、天津领先、武汉步步通、广州铭轩）；96 户底册 91 户无匹配证据。")
C.append("- **长期约束（不再等待）**：02 P-02 客户主数据权限、03 P-01/APR、01 军队采购网/中央电子卖场长期无账号，不再申请、不再等待、不列入阻断；02 交公开口径画像、03 交内部准入包、01 只采公开免登录源。\n")

C.append("## 二、数据截止时间与中台基线")
C.append("- 数据截止时间：**2026-12-25 08:37**；05 回填 08:37:44；中台快照 `V3.4-2026-12-25`，生成时间 `%s`；本次扫描取数时刻 08:37。" % "2026-12-25 08:46:03")
C.append("- 2026-12 订单只读复核（不重新取单）：JW 123 单/1,115,979.73 + JD 243 单/1,851,466.63 = **366 单/2,967,446.36 元**；完成 94 单/453,710.59 元、在途 269 单/2,513,008.57 元、取消 3 单/727.20 元；数据截止 2026-12-24 17:04（12-24 17:08:56 回填）。")
C.append("- 商机库：`v37_inquiry` 总数 **917**（crcc 741 + web核验 176；web 进行中 115 / 已过期 61）；采集口径公开标讯 114（既有在期 1 + 联网在期 113）；页面公开标讯 **282**（库内 170 + 联网核验 112）、匹配 5 条/5 户、线索池 62 条（线索层10不计）。")
C.append("- 已知缺口：`product_stats` 9 行停在 2026-11-29、`category_month` 25 行只到 2026-09，商品TOP/品类月度沿用旧聚合；今日前沿资讯已补至 183 条，不再列缺口。以上列遗留项，不编造数据。\n")

C.append("## 三、当日必须推进事项（P1/P2/P3）与责任分工\n")
C.append("### P1｜有证据、可立即推进（当日/临期，仅内部核验）\n")
C.append("| 责任岗 | 事项 | 时限 | 状态 |")
C.append("|---|---|---|---|")
C.append("| 00杨炒饭 | 统筹晨扫闭环：审核01核源→05回填→四步重建→浏览器实读商机视图→报告/HTML→Git推送 | 今日 | 重建/浏览器/归档已完成；Git见回执 |")
C.append("| 01杨炒面 | 21条新增逐条核资格门槛/采购文件/账号CA；优先12-29台山、12-30六条、12-31两条 | 今日至12-31 | 已入台账；准入待核 |")
C.append("| 02杨炒粉 | 96户底册全员公开口径复核；5条保留M2补公开证据（仅内部） | 今日 | 完成（公开口径） |")
C.append("| 03杨炒饼 | 5条M2做内部准入研究卡；21条新增内部资格路径标注，重点大额/本地/框架 | 今日 | 完成（内部准入）；零外联 |")
C.append("| 04杨炒蛋 | 12月双源订单只读复核（366单/296.74万）；21条新品目（家具/电脑/纸品/耗材）供货资质初筛 | 今日 | 完成（只读复核） |")
C.append("| 05杨炒锅 | 备份 ops.db、回填 v37_inquiry 21条新增/更新153条、audit_log 留痕、四步重建配合 | 今日08:37 | 已完成 |")
C.append("| 06杨炒勺 | 复算12月与11月经营口径；核对页面282=170+(113−1)口径与滚动过期17条 | 今日 | 完成（口径复算） |")

C.append("\n### P2｜缺证据（内部准备，不对外）")
C.append("- **公告资格待核**：p03 是否专门面向中小企业未明确；p15 王家学校三包标的明细未列；p21 重庆公安预算概览与包明细不一致；p06/p10/p13/p18 概览预算异常；p11/p13 获取文件表头与正文不符；均按原文留证，下载采购文件后再核，不记符合。")
C.append("- **G3 12月订单归属**：业务员字段为空的订单只留证，不按项目名推定个人归属，个人业绩查询作边界说明。")
C.append("- **01 采集范围**：本轮以 CCGP 公开公告为主，部分省级平台未逐省登录；军队采购网/中央电子卖场长期无账号，列为长期不可采源，不参与新增/0条计数。\n")

C.append("### P3｜长期培育/观察")
C.append("- 无匹配证据公告仅留档；M2 5 条仅弱匹配观察，不构成可投；滚动到期17条仅作预算与规格参考；线索10条不计商机；p03/p15/p21 异常项待文件复核。\n")

C.append("### 长期约束（不再等待）")
C.append("- 02 P-02 客户主数据权限、03 P-01/APR 审批、01 军队采购网/中央电子卖场账号长期不开通/不批；2026-12-25 起不再申请、不再等待、不再写解除人、不列入“阻断与待核”。")
C.append("- 02 按公开来源 + 96 户底册 + 匹配底稿交公开口径画像（状态“完成（公开口径）”）；03 零外联/零报价/零投标/零承诺，交 internal_only 内部准入包（状态“完成（内部准入）”）；01 只采公开免登录源。\n")

C.append("## 四、01杨炒面｜全国盘标讯采集与核源")
C.append("### 4.1 检索范围与数量")
C.append("- 平台：CCGP 地方分网 + 中央公告 5 栏目各18页（共180次请求）；时间窗 2026-12-18 00:00 至 2026-12-25 08:37；军队采购网/中央电子卖场为长期不可采源不纳入。")
C.append("- 数量：去重 3,597 → 时间窗 2,445 → 关键词 253 → 比对昨日153 URL 后34条新候选 → 主营/单位/金额筛 21 → 原文抓取 21/21 → 纳入 21（21在期 + 0新过期），非核心留证 0。")
C.append("### 4.2 新增核验 21 条（按截止先后）\n")
C.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 类型 |")
C.append("|---|---|---|---|---:|---|---|")
for x in new:
    C.append("| %s | %s | %s | %s | %s | %s | %s |" % (x["inq_id"], safe(x["name"]), safe(x["buyer"]), region(x), money(x["budget"]), x["deadline"], x["deadline_type"]))
C.append("\n### 4.3 滚动到期（17 条）")
C.append("- 11 条 deadline <= 2026-12-25 08:37：WEB-20261210-001、WEB-20261219-001/002、WEB-20261220-002/003/004/005、WEB-20261221-005、WEB-20261222-014/017/018。")
C.append("- 6 条购标窗口 12-24 已闭：WEB-20261223-009/010/016、WEB-20261224-002/003/004（后三条虽然响应/投标截止 12-28，但购标 12-24 已关闭，无法参与）。")
C.append("- 新过期 0 条；非核心 0 条；线索 10 条不计；可投 0。")
C.append("- 异常留证：p21 重庆公安复印纸概览1.00万 vs 包明细11,200元；p06/p10/p13/p18 概览预算异常；p11/p13 获取文件表头与正文不符；p15 三包标的未列；p03 是否专门中小企未明确；均不自行改写。\n")

C.append("## 五、05杨炒锅｜回填、数字对账与验收")
C.append("### 5.1 回填五步")
C.append("- **备份**：`data\\backups\\ops.db.bak_20261225_083744`（2,805,760 字节；SHA256 `9b844e372ba9501a2725caeefcfeef31e0fd56394a3464beecfca7dc4a428f66`），不入 Git。")
C.append("- **单事务回填**：`v37_inquiry` upsert **174 条（新增 21 / 更新 153）**，不删除存量行；`contact/phone` 不入库，仅 remark 留痕。")
C.append("- **实测三项**：`v37_inquiry` 行数 **896→917**（+21）；最新 web核验 `WEB-20261224-031`→`WEB-20261225-021`；web核验 **155→176**（进行中 111→115、已过期 44→61）。")
C.append("- **audit_log**：`BF-05-20261225-0837`（2026-12-25 08:37:44，05杨炒锅，2026-12-25 全国盘晨间商机台账回填）。")
C.append("- **产物**：`work\\20261225\\05\\backfill_summary_20261225.json`、`work\\20261225\\05\\backfill_check_20261225.json`。\n")

C.append("### 5.2 台账与页面口径对账")
C.append("- 采集口径：既有在期 1 + 联网在期 113 = **114 条**；过期单列 61；线索 10 不计；非核心 0。")
C.append("- 页面口径：公开标讯 **282 条**（库内 170 + 联网核验 112）、已匹配 5 条/5 户、M1 0/M2 5、线索池 62 条（线索层10不计）。")
C.append("- 差额：联网 113 与页面联网 112 相差 1 条，为 `inquiry_excluded_20261214.json` 中历史淘汰条目 WEB-20261213-004（陕西省肿瘤医院清洁用品及后勤日用品、办公用品采购项目2包，淘汰：非我方目录/匹配度低）；页面 282=170+(113−1)，与采集口径不矛盾。\n")

C.append("### 5.3 四步重建与浏览器实读")
C.append("- `export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py`：**45 项全 PASS**（exit 0）。")
C.append("- HTTP：`http://127.0.0.1:8899/` 返回 200；标题「夜之城数据中台」；`LINK V3.4-2026-12-25`、`SNAPSHOT 2026-12-25 08:46:03`。")
C.append("- 浏览器实读商机视图（真浏览器，非HTTP 200）：公开标讯 282、库内170+联网112、已匹配5条/5户、M1 0/M2 5、线索池62条；21 条新增在页面 feed 中逐条与台账名称/采购方/属地/预算/截止/来源（联网核验）/未过期一致；最新匹配池 Top12 含 **大湾区大学（13,876,050/25天）**、**师宗（6,410,000/21天）**、**耀州（889,723/21天）**、**鹰潭（671,200/21天）**、**地大（5,580,000/21天）**；1680与390无横向滚动、无 console/pageerror。")
C.append("- 文件时间：`ops.db`、`data\\snapshot.json`、`nightcity\\data\\fy.json`、`index.html` 写入时间均晚于 08:37 取数时间；验收证据 `work\\20261225\\00\\accept_page_20261225.json` 与截图 `accept_home_20261225.png`、`accept_opp_20261225.png`、`accept_opp_390_20261225.png`。\n")

C.append("## 六、其余岗位当日产出")
C.append("- **02杨炒粉**：`work\\20261225\\02\\画像核查_20261225.json`；按长期无权限新口径完成公开口径画像，96 户全员比对，新增 M2 0、保留 5 条/5 户，91 户无证据；零外联。")
C.append("- **03杨炒饼**：`work\\20261225\\03\\准入草稿_20261225.json`、`reports\\03_准入包_20261225.md`；5 张 internal_only 内部准入研究卡，零外联/零报价/零投标/零承诺。")
C.append("- **04杨炒蛋**：`work\\20261225\\04\\order_recheck_20261225.json`；12 月双源订单只读复核，JW123+JD243=366单/2,967,446.36 元，与 backend_monthly#9 一致；数据截止 12-24 17:04。")
C.append("- **06杨炒勺**：`work\\20261225\\06\\经营复算_20261225.json`；12 月 366 单/296.74 万（客单8,107.78，已完成占15.29%，进行中占84.70%）；11 月 513 单/308.29 万（客单6,009.49）。")
C.append("- **七岗任务卡**：TASK-00..06-20261225-0845 已写入 `agent_tasks`，审计 7 条；G5/G6 对账通过。\n")

C.append("## 七、各 Agent 当日工作明细\n")
C.append("| Agent | 当日工作 | 交付物 | 状态 |")
C.append("|---|---|---|---|")
C.append("| 00杨炒饭 | 编排晨扫全链路；审核01核源；四步重建与 verify；浏览器实读商机视图25项；前沿资讯补屏；生成报告与HTML；Git提交推送 | `reports\\晨间扫描_20261225.md`、`reports\\商机更新_20261225.md`、`reports\\01_标讯台账_20261225.md`、`work\\20261225\\00\\accept_page_20261225.json`、`work\\20261225\\00\\scan_summary_20261225.json` | 已完成（Git见回执） |")
C.append("| 01杨炒面 | 全国盘 CCGP 5栏目扫描180次；抓21页原文；新增在期21、新过期0、滚动到期17；线索10不计；匹配底稿；前沿热点6条落盘 | `data\\inquiry_collect_20261225.json`、`data\\public_bid_ledger_20261225.json`、`data\\cust_inq_match_20261225.json`、`work\\20261225\\01\\staging_tenders.json`、`reports\\热点_20261225.json` | 已完成（可投0，准入待核）；热点已上屏183条 |")
C.append("| 02杨炒粉 | 96户底册公开口径全员比对；新增M2 0、保留5条/5户、91户无证据 | `work\\20261225\\02\\画像核查_20261225.json` | 完成（公开口径） |")
C.append("| 03杨炒饼 | 5条M2内部准入研究卡；21条新增内部资格路径标注；零外联 | `work\\20261225\\03\\准入草稿_20261225.json`、`reports\\03_准入包_20261225.md` | 完成（内部准入） |")
C.append("| 04杨炒蛋 | 12月双源订单只读复核（JW123+JD243=366单）；21条新品目初筛 | `work\\20261225\\04\\order_recheck_20261225.json` | 完成（只读复核） |")
C.append("| 05杨炒锅 | 备份ops.db；单事务回填v37_inquiry 174条（新增21/更新153）；实测三项；audit_log | `work\\20261225\\05\\backfill_summary_20261225.json`、`work\\20261225\\05\\backfill_check_20261225.json`、`data\\backups\\ops.db.bak_20261225_083744`（不入库） | 已完成 |")
C.append("| 06杨炒勺 | 12月/11月经营口径复算；页面282口径核对；滚动过期17条口径 | `work\\20261225\\06\\经营复算_20261225.json` | 完成（口径复算） |\n")

C.append("## 八、前沿资讯上屏闭环")
C.append("- 源文件：`reports\\热点_20261225.json` 6 条（m/pp/c/y/o/g 六类各1条；至少1条当日发布：中国军网起床号 08:10、36氪 08:07、凤凰网科技 06:54、中国经济网 06:54、3DM 07:15；均实际打开原文核对标题/来源/时间/链接/摘要）。")
C.append("- 全链路：`ingest_frontier.py --keep-days 90 --max 200`（新增6/更新4/清理0，frontier 177→183，最新 2026-12-25 08:10）→ export_snapshot → build_nightcity → build_edit → verify_nightcity → `audit_screen_up.py --date 20261225` **exit 0**；根 `index.html` 与 `nightcity\\dist\\index.html` 均 183 条，页面最新与源一致。")
C.append("- 详细：`reports\\前沿资讯大屏更新_20261225.md`；热点 JSON 按 .gitignore 不入 Git。\n")

C.append("## 九、Git 同步")
C.append("- 仓库 `D:\\makeleagreatagain`，远端 `https://github.com/friedriceyang/make-lea-great-again.git`，分支 main；显式 add 当日回流产物，禁 `git add -A`；推送走 `http://127.0.0.1:10808`；推送前 fetch，有新提交先 rebase，不强推。")
C.append("- 入库范围：`index.html`、`reports\\中台V3.4_20261215.html`（如变更）、`nightcity\\dist\\index.html`、`nightcity\\data\\frontier.json`、`nightcity\\data\\snapshot.json`、`nightcity\\data\\fy.json`、`nightcity\\data\\daily_push.json`、`data\\snapshot.json`、`data\\inquiry_collect_20261225.json`、`data\\public_bid_ledger_20261225.json`、`data\\cust_inq_match_20261225.json`、`reports\\晨间扫描_20261225.md/.html`、`reports\\商机更新_20261225.md/.html`、`reports\\01_标讯台账_20261225.md`、`reports\\03_准入包_20261225.md`、`reports\\前沿资讯大屏更新_20261225.md`、`reports\\上屏复查_20261225.md`、`reports\\认知文章_20261225.md`、`reports\\学习索引.md`、`work\\20261225\\` 验收证据与脚本；`ops.db`、备份、BI截图、`热点_*.json`、个人版日报按 `.gitignore` 不入库。")
C.append("- 提交与推送结果见会话回执（`git status -sb` 与 origin/main 同步）。\n")

C.append("## 十、阻断与待核（不谎报完成）")
C.append("- **采集范围（长期不可采源）**：军队采购网/中央电子卖场长期无账号，不纳入每日新增/0条计数；部分省级平台未逐省登录，以 CCGP 原文为准，不宣称覆盖全平台。")
C.append("- **公告/正文异常**：p03 是否专门中小企未明确；p15 三包标的明细未列；p21 概览1.00万 vs 包明细11,200元；p06/p10/p13/p18 概览预算异常；p11/p13 获取文件表头与正文不符；均按原文留证标待核，不自行改写。")
C.append("- **G3 12月订单业务员字段为空**：不按项目名推定个人归属，个人业绩查询作边界说明。")
C.append("- **长期约束（不再等待）**：02 P-02 客户主数据、03 P-01/APR、01 军队采购网/中央电子卖场均按受限交付，不再列阻断、不再等待；本轮 02/03 替代产物已交，01 公开源交付完成。\n")

C.append("## 十一、留痕与复现")
C.append("- 01：`work\\20261225\\01\\ccgp_scan_20261225.py`、`fetch_candidates_20261225.py`、`pages\\p01..p21.txt`、`pages\\fetch_index.json`、`build_inquiry_20261225.py`。")
C.append("- 05：`work\\20261225\\05\\backfill_inquiry_20261225.py`、`backfill_summary_20261225.json`、`backfill_check_20261225.json`。")
C.append("- 00：`work\\20261225\\00\\build_role_artifacts_20261225.py`、`verify_page_20261225.js`、`write_reports_20261225.py`、`scan_summary_20261225.json`、`accept_page_20261225.json`、`accept_home_20261225.png`、`accept_opp_20261225.png`、`accept_opp_390_20261225.png`。")
C.append("- 复现：`python work\\20261225\\01\\build_inquiry_20261225.py` → `python work\\20261225\\05\\backfill_inquiry_20261225.py` → `python scripts\\export_snapshot.py` → `python scripts\\build_nightcity.py` → `python scripts\\build_edit.py` → `python scripts\\verify_nightcity.py`；报告 HTML 用 `python scripts\\render_report_html.py --date 20261225`。")
open(os.path.join(REP, "晨间扫描_20261225.md"), "w", encoding="utf-8", newline="\n").write("\n".join(C) + "\n")
print("WROTE 晨间扫描")

# ---------- 上屏复查 ----------
U = []
U.append("# 上屏复查 2026-12-25\n")
U.append("- 执行：`python scripts\\audit_screen_up.py --date 20261225`，exit 0，七岗全部上屏。")
U.append("- 资讯 183 条（最新 2026-12-25 08:10）｜页面 183 条｜快照 2026-12-25 08:46:03｜首页 2026-12-25 08:46:04｜8899 HTTP 200。")
U.append("- 订单最大单日 2026-12-24（2871 行）。")
U.append("- 各岗：00/01/02/03/04/05/06 均有当日 audit_log、产物与已完成任务卡；02 完成（公开口径）、03 完成（内部准入）。\n")
open(os.path.join(REP, "上屏复查_20261225.md"), "w", encoding="utf-8", newline="\n").write("\n".join(U) + "\n")

# ---------- 前沿资讯大屏更新 ----------
F = []
F.append("# 前沿资讯大屏更新 2026-12-25\n")
F.append("- 数据源：`reports\\热点_20261225.json`，共 6 条，六类 m/pp/c/y/o/g 各 1 条；已实际打开原文核对标题/来源/时间/链接/摘要。")
F.append("- 全链路：`ingest_frontier.py --keep-days 90 --max 200` → `export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py` → `audit_screen_up.py --date 20261225`。")
F.append("- 结果：frontier.json 177→183 条（新增6/更新4/清理0），最新 **2026-12-25 08:10**；根 index.html 183 条、夜城成品 183 条，最新条一致；verify 45 项 PASS；audit exit 0。\n")
F.append("| 类别 | 标题 | 来源 | 时间 | 链接 |")
F.append("|---|---|---|---|---|")
for h in hot:
    F.append("| %s | %s | %s | %s | %s |" % (h.get("cat"), safe(h.get("title")), safe(h.get("source")), h.get("time"), h.get("url")))
F.append("\n- 备注：热点 JSON 按 .gitignore 不入 Git；前沿数据已写入 `nightcity\\data\\frontier.json` 并同步根首页与夜城成品。\n")
open(os.path.join(REP, "前沿资讯大屏更新_20261225.md"), "w", encoding="utf-8", newline="\n").write("\n".join(F) + "\n")

# ---------- scan summary JSON ----------
summ = {
    "date": DATE, "cutoff": CUT, "status": "completed",
    "counts": collect.get("caliber"), "ledger_counts": ledger.get("counts"),
    "backfill": summary05, "page": {"public": 282, "caliber": "库内 170 + 联网核验 112", "matched": "5条 · 5 户", "levels": "M1 0 · M2 5", "leads": "62条"},
    "frontier": {"items": len(frontier) if isinstance(frontier, list) else len(frontier.get("items", [])), "latest": "2026-12-25 08:10", "hot_items": len(hot)},
    "verify": {"nightcity_checks": 45, "browser_checks": len(accept.get("items", [])), "browser_passed": accept.get("passed")},
    "audit_exit": 0,
}
json.dump(summ, open(os.path.join(W, "00", "scan_summary_20261225.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("WROTE 上屏复查 / 前沿资讯 / scan_summary")