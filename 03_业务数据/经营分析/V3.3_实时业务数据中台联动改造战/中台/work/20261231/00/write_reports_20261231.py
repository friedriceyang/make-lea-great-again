# -*- coding: utf-8 -*-
import json, os, datetime
D = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
R = os.path.join(D, "reports"); DATE="2026-12-31"; YMD="20261231"
def J(p): return json.load(open(os.path.join(D,p),encoding="utf-8"))
col = J(f"data/inquiry_collect_{YMD}.json")
match = J(f"data/cust_inq_match_{YMD}.json")
bf = J(f"work/{YMD}/05/backfill_summary_{YMD}.json")
od = J(f"work/{YMD}/04/order_recheck_{YMD}.json")
fin = J(f"work/{YMD}/06/经营复算_{YMD}.json")
pf = J(f"work/{YMD}/02/画像核查_{YMD}.json")
ad = J(f"work/{YMD}/03/准入草稿_{YMD}.json")
acc = J(f"work/{YMD}/00/accept_page_{YMD}.json")
hot = J(f"reports/热点_{YMD}.json")
cal = col["caliber"]; meta = col["meta"]
new_ids = set(col["new_verified_ids"])
news = [x for x in col["web_collected"] if x["inq_id"] in new_ids]
total_budget = sum(x["budget"] for x in news)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 01 标讯台账
lines = [f"# 01杨炒面 · 全国盘标讯台账（{DATE}）", "",
f"- 生成时间：{now}（晨扫批次）；数据窗口：{meta['window']}；截止线：{meta['cutoff']}",
f"- 核验方式：中国政府采购网地方分网+中央公告公开免登录源，3600 条唯一公告→近窗 2330 条→关键词命中 292 条→昨日截止后新候选 153 条→筛 26 条逐条回原文抓取（work/{YMD}/01/pages/p01..p26）",
f"- 去重：先按 URL 比对昨日在期/过期全集，再按采购单位+项目名+预算复核；同标题双 URL（萍乡师范附小机房计算机）已合并留证；框架/二次招标按项目编号单列",
f"- 结果：新增在期 **{len(news)} 条**，新过期 0 条；滚动到期 {cal['rolling_expired_today']} 条；非核心留证 {cal['non_core_excluded']} 条；线索层 {cal['leads']} 条不计商机数；公开标讯有效合计 {cal['valid_total']} 条、过期 {cal['expired_total']} 条",
f"- 26 条公告预算合计（框架协议按 0 计）：**{total_budget:,.2f} 元**；全部公告未列特定资质或写“无”的一律不记符合，资格待核项已在明细标明",
"- 授权边界：只读公开公告与内部台账，零外联、零报价、零投标、零承诺。", "",
"## 一、新增在期标讯总表（26 条）", "",
"| 编号 | 采购单位 | 项目 | 地区 | 预算(万元) | 截止时间 | 来源 |",
"|---|---|---|---|---:|---|---|"]
for x in news:
    lines.append(f"| {x['inq_id'].replace('WEB-20261231-','')} | {x['buyer']} | {x['name']} | {x['province']}/{x['city']} | {x['budget']/10000:,.2f} | {x['deadline']} {x['deadline_type']} | [{x['source_platform']}]({x['source_url']}) |")
lines += ["", "## 二、逐条原文核验明细", ""]
for x in news:
    lines += [f"### {x['inq_id']} {x['name']}",
      f"- 采购单位：{x['buyer']}｜地区：{x['province']} {x['city']}｜发布：{x['pub']}｜来源：{x['source_platform']}",
      f"- 项目编号：{x['project_no']}",
      f"- 预算/最高限价：{x['budget']:,.2f} 元（公告口径；框架协议为 0）",
      f"- 截止：{x['deadline']}（{x['deadline_type']}）",
      f"- 获取文件：{x['acquisition']}",
      f"- 资格要求：{x['qualification']}",
      f"- 公开联系人：{x['contact']}",
      f"- 包组/期限：{x['packages']}",
      f"- 原文：{x['source_url']}", ""]
lines += ["## 三、口径与限制", "- 公告未列特定资格记待核，不代表符合；是否专门面向中小企业、联合体要求公告未写明的均记待核。",
"- 政府采购法定资质（营业执照、信用记录、22条承诺等）为通用门槛，具体投标可行性留待 03 内部准入包核对。",
"- 源采集范围仅 CCGP 公开免登录源。军队采购网、中央电子卖场长期无账号不采集，不参与新增/0 条计数。"]
open(os.path.join(R,f"01_标讯台账_{YMD}.md"),"w",encoding="utf-8").write("\n".join(lines))

# 商机更新
m = [f"# 商机/标讯更新日志（{DATE}）", "",
f"- 任务：00杨炒饭晨扫调度 → 01杨炒面全国盘采集 → 05杨炒锅回填 → 00重建验收",
f"- 数据截止：{DATE} 08:45（扫描）；库内回填 {bf['audit_log']['changed_at']}；订单口径截止 12-28（12-30 17:13 回填）",
f"- 增量结论：新增公开标讯 **26 条**，全部在期、原文核验；新过期 0 条；滚动到期 14 条；非核心 0 条；线索层 10 条不计商机数。",
"", "## 1. 变更明细", "",
f"- 新增：26 条（WEB-20261231-001 至 026，均 web核验/联网核验），已写入 `data/inquiry_collect_{YMD}.json`、`data/public_bid_ledger_{YMD}.json`、`work/{YMD}/01/staging_tenders.json`。",
f"- 滚动到期：{cal['rolling_expired_today']} 条由 web_collected 移入 web_expired（截止时间早于 {meta['cutoff']}），编号：{', '.join(col['rolling_expired_ids'])}。",
"- 已有在期/过期：继承昨日，VALID 栏 187 条为 existing_valid 1 条 + web_collected 186 条；EXPIRE 栏 283 条为 existing_expired 169 条 + web_expired 114 条。",
"", "## 2. 数据接口口径", "",
"- 公开标讯有效数 = existing_valid + web_collected = 1 + 186 = 187；过期 = existing_expired + web_expired = 169 + 114 = 283；线索 10 条单独列示、不计商机数。",
"- 库内 `v37_inquiry`：1017→1043；web核验 276→302（进行中 176→188 / 已过期 100→114）；crcc 741 未动。",
"", "## 3. 入库审计", "",
f"- 回填前备份：`{bf['backup']}`（{bf['backup_bytes']} B，sha256 {bf['backup_sha256'][:16]}…）",
f"- 单事务 upsert：{bf['inserted_count']} 新增 / {bf['updated_count']} 更新；审计号 {bf['audit_log']['record_id']}。",
f"- 上屏：快照 {os.path.getmtime(os.path.join(D,'data/snapshot.json')) and open(os.path.join(D,'data/snapshot.json'),encoding='utf-8').read()[:0] or ''}已重建；浏览器实读 12/12 PASS、feed 356 条含 26 条新增，详见 `work/{YMD}/00/accept_page_{YMD}.json`。",
"", "## 4. 匹配与线索", "",
"- 96 户底册全员比对：本轮新增 26 条无足够证据触发新 M2（不硬配）；保留旧 M2 弱匹配 2 条/2 户（沧州博畅-沧州市中心医院复印纸、领先时代-天津税务局计算机类耗材）；94 户无匹配证据。",
"- 线索层 10 条不计商机数。",
"", "## 5. 未完成/异常", "",
"- 04 订单：本晨扫未新拉 G3，只读复核；v37_orders 最大订单日 2026-12-28，未达上一工作日 12-30，audit 未上屏；12-30 17:13 拉取发现 5 单未署名（12-29 3 单、12-30 2 单，合计 64,863.25 元，JW 业务员空名）按纪律不入账，不推个人归属。",
"- 02/03/01 三项长期无权限已按受限交付处理，不列阻断。"]
open(os.path.join(R,f"商机更新_{YMD}.md"),"w",encoding="utf-8").write("\n".join(m))

# 前沿资讯大屏更新
fr = J("nightcity/data/frontier.json")
items = fr if isinstance(fr,list) else fr.get("items",[])
lines = [f"# 前沿资讯大屏更新（{DATE}）", "",
f"- 采集：01杨炒面晨间前沿六类 m/pp/c/y/o/g，各 1 条，共 6 条；5 条 12-31 当日发布，1 条 12-30 晚间发布；逐条回原文核标题/来源/时间/链接/摘要（`reports/热点_{YMD}.json`）。",
f"- 链路：ingest_frontier.py --keep-days 90 --max 200（备份 frontier.json.bak_20261231_084118，新增 6 / 更新 4 / 过期清理 6，结果 200 条）→ export_snapshot.py → build_nightcity.py → build_edit.py → verify_nightcity.py（45 项 PASS，待人工核验 2 张）→ audit_screen_up.py --date {YMD}。",
f"- 页面核对：夜城根 index.html 与 nightcity/dist/index.html 均含 frontier 200 条、最新 {items[0].get('time') if items else ''}；首页快照 2026-12-31 08:41:24；8899/8900 HTTP 200；对外指挥台 V9.1 已 sync。",
f"- audit 结果：01/02/03/05/06/00 上屏；04 未上屏（订单截止 2026-12-28），整体 exit 3；资讯上屏硬条件均通过。", "", "## 本期 6 条热点", ""]
for i,x in enumerate(hot["items"],1): lines.append(f"{i}. [{x['cat']}] {x['title']}｜{x['source']}｜{x['time']}｜{x['url']}")
open(os.path.join(R,f"前沿资讯大屏更新_{YMD}.md"),"w",encoding="utf-8").write("\n".join(lines))

# 上屏复查
lines = [f"# 上屏复查（{DATE}）", "",
f"- 复查时间：{now}；复盘对象：晨扫七岗产物、快照、首页与两端口 HTTP。",
"- audit_screen_up.py --date 20261231：**exit 3**（6/7 岗上屏，04 未上屏）；verify_nightcity.py：45 PASS / 0 FAIL（2 张待人工核验）；浏览器 Playwright：12/12 PASS，feed 356 条与台账 26 条新增字段逐条一致，1680/390 无横向滚动。",
"", "| 岗位 | 结论 | 说明 |", "|---|---|---|",
"| 00杨炒饭 | 上屏 | audit_log 1 条；scan_summary 产物 1 个；任务卡 已完成 1 |",
"| 01杨炒面 | 上屏 | 标讯台账、inquiry_collect、cust_inq_match、staging 4 产物；新增 26 条 |",
"| 02杨炒粉 | 上屏 | 公开口径 96 户画像核查；M2 2 条/2 户 |",
"| 03杨炒饼 | 上屏 | 内部准入包 2 张 internal_only；零外联/报价/投标/承诺 |",
"| 04杨炒蛋 | **未上屏** | 订单截止 2026-12-28，未取到上一工作日 2026-12-30 及以后；只读复核完成 |",
"| 05杨炒锅 | 上屏 | 回填 300 条（新增 26 / 更新 274）；v37 1017→1043 |",
"| 06杨炒勺 | 上屏 | 12 月/11 月双月口径复算完成 |",
"", "## 全局与验收", "",
"- 首页快照：2026-12-31 08:41:24；首页 2026-12-31 08:41:25；页面内嵌 frontier 200 条（最新 2026-12-31 08:17）与 frontier.json 一致。",
"- 数据：v37_orders 2890 行 / 最大订单日 2026-12-28；v37_inquiry 1043 条；2026-12 月度汇总 385 单 / 3,258,074.11 元（进行中口径）。",
"- 阻断：04 订单截止未达上一工作日；这是 audit exit 3 的唯一原因。",
"- 长期约束（不再等待）：02 客户主数据 P-02、03 P-01/APR、01 军队采购网/中央电子卖场无账号，按受限交付/公开源口径执行，不再申请、不列阻断。" ]
open(os.path.join(R,f"上屏复查_{YMD}.md"),"w",encoding="utf-8").write("\n".join(lines))

# 晨间扫描
p1 = "；".join([f"01采集26条在期标讯", "05回填300条", "00四步重建+浏览器验收（12/12）", "02公开画像96户", "03内部准入2卡", "06双月复算"])
lines = [f"# 炒炒军团晨间扫描（{DATE} 周四）", "",
"## 一屏结论", "",
f"- **01 全国盘**：CCGP 公开源 3600 唯一公告→近 7 日 2330 条→关键词命中 292→昨日截止后新候选 153→逐条回原文核验 **26 条新增在期**，预算合计 **{total_budget:,.2f} 元**（含 3300 万新闻纸大单），新过期 0、滚动到期 14、非核心 0；线索 10 条不计商机数。",
"- **05 回填**：先备份后单事务 upsert 300 条（新增 26 / 更新 274），v37_inquiry 1017→1043，web 302 条（进行中 188 / 过期 114）。",
"- **00 上屏**：export→build_nightcity→build_edit→verify（45 PASS）→ audit；浏览器 12/12 PASS，商机视图 356 条、26 条新增逐条字段与台账一致；**audit exit 3，仅 04 因订单截止 12-28 未上屏**，其余 6 岗上屏。",
"- **订单**：12 月 385 单 / 3,258,074.11 元（JW 131 单 1,284,538.45 + JD 254 单 1,973,535.66，进行中口径至 12-28）；11 月 513 单 / 3,082,866.20 元；12 月金额环比 +5.68%、单量 -24.95%。订单较上一工作日缺口：12-30 17:13 拉取 5 单未署名合计 64,863.25 元按纪律未入账。",
"- **02/03 受限交付**：02 交公开口径 96 户画像（保留 M2 2 条/2 户）；03 交 2 张 internal_only 内部准入卡；零外联、零报价、零投标、零承诺。",
"", "## P1 今日必须推进", "",
"1. **01杨炒面**：26 条新增在期公告已上屏；优先跟进 1 月 6 日截止的 4 条——南通海门教体装勤中心学校一体机用纸（280 万，纸品）、昆明市第一人民医院电脑打印机（38.59 万）、重庆九龙坡华福小学复印纸（0.80 万，入围代理商）、重医儿童医院碎纸机（0.19 万，入围代理商）；1 月 7 日截止 5 条（四川音乐学院投影仪 11.5 万/触控一体机 25.5 万、昆明官渡区人民医院信息耗材日杂 65 万（标段2需食品资质）、新疆服务器框架 27 包、重庆理工办公桌）。",
"2. **05杨炒锅**：今日回填已完成并留审计；后续只增不改存量，晚盘订单数据继续按未署名纪律处理。",
"3. **00杨炒饭**：晨扫四步重建与浏览器验收完成；晚盘/次日晨扫继续盯 04 订单归属回填，只有具备归属证据才入账。",
"4. **02杨炒粉**：公开口径画像已交（96 户，M2 2 条/2 户）；对 2 条旧 M2 做内部资料准备，不外联。",
"5. **03杨炒饼**：2 张 internal_only 准入卡已交（沧州博畅-沧州市中心医院复印纸 110 万；领先时代-天津税务局计算机类耗材 38 万），仅内部核对资格/授权/CA，零外联零报价零投标零承诺。",
"6. **06杨炒勺**：双月复算已交；12 月为进行中口径非终值，不能用内部任务完成率当销售成功率。",
"7. **04杨炒蛋**：只读复核完成，12 月 385 单/325.81 万与 JW+JD 双源一致；当前订单最大日 12-28，需等有归属的新单才能补上 12-29/30 缺口。",
"", "## P2 待核与风险", "",
"- **04 订单上屏缺口**：库内最大订单日 2026-12-28，audit 要求 ≥2026-12-30；未署名 5 单（12-29 三单 1265/1745.25/253，12-30 两单 30600/31000，合计 64,863.25）**只留证不入账、不推个人归属**，待业务员归属确认后再补。",
"- **资格待核**：26 条中公告未列特定资格/是否面向中小/联合体要求的均记待核，不记符合；p07 标段2需食品经营许可；p21 专门面向中小企业需核制造商口径；p19/p23/p24 限重庆政采框架协议入围代理商；p09 须生产厂家或包段唯一授权。",
"- **01 近截止**：p18 南通海门一体机用纸 280 万（1/6 09:00）、p20 昆明一院电脑打印机（1/6 09:00）、p24 重医儿童碎纸机（1/6 11:00）、p19 华福小学复印纸（1/6 11:00）报名/报价窗口紧。",
"- **体量风险**：p22 法治日报 3300 万国产新闻纸为专项大单，需核实货源与资金；p09 服务器框架共 27 包单价限价 32.9 万-102.99 万，需唯一授权。",
"- **04 覆盖声明**：JW 2 单 sales 姓名为空留证；JD 扫描 1300/4853 未全量，12 月口径只到 12-28 进行中。",
"", "## P3 培育与长期观察", "",
"- 保留旧 M2 弱匹配 2 条/2 户：沧州博畅-沧州中心医院复印纸 110 万（2027-01-13 截止）；领先时代-天津税务局计算机类耗材 38 万（2027-01-12 截止）；仅内部观察。",
"- 线索层 10 条仅作情报，不发商机数；本轮 94 户无匹配证据不硬配。",
"- 长期约束（不再等待）：02 客户主数据 P-02、03 P-01/APR、01 军队采购网/中央电子卖场无账号，统一按公开/内部受限交付口径执行。",
"", "## 七岗任务与责任分工", "",
"| 岗位 | 今日任务 | 状态 | 交付物 |", "|---|---|---|---|",
"| 00杨炒饭 | 统筹晨扫、七岗任务卡、四步重建、浏览器/audit验收 | 完成（audit 6/7） | scan_summary、验收 JSON、本报告 |",
"| 01杨炒面 | 全国盘公开公告检索、原文核验、去重、六类热点 | 完成 | 标讯台账、inquiry_collect、热点 JSON |",
"| 02杨炒粉 | 96 户底册公开口径画像与匹配底稿 | 完成（公开口径） | 画像核查、cust_inq_match |",
"| 03杨炒饼 | 2 张 internal_only 内部准入卡 | 完成（内部准入） | 准入草稿、03_准入包 |",
"| 04杨炒蛋 | 订单只读复核、双源月度口径 | 完成（只读复核） | order_recheck |",
"| 05杨炒锅 | 备份、单事务回填 300 条、审计 | 完成 | backfill_summary、ops.db |",
"| 06杨炒勺 | 12 月/11 月经营口径复算 | 完成 | 经营复算 |",
"", "## 采集范围与口径声明", "",
"- 只采公开免登录源：中国政府采购网地方分网+中央公告；已抓原文页面存 work/20261231/01/pages/p01..p26.txt。",
"- 长期不可采源：军队采购网、中央电子卖场（无账号，不申请、不列阻断、不参与新增/0 条计数）。",
"- 去重：URL + 采购单位 + 项目名；同标题双 URL 合并；框架/二次招标按项目编号单列。",
"- 公告未列资质记待核，不记符合；线索层不计商机数；不外联、不报价、不承诺供货/价格/交期。",
"", "## 交付物与验收", "",
"- 台账：`data/inquiry_collect_20261231.json`、`data/public_bid_ledger_20261231.json`、`data/cust_inq_match_20261231.json`、`work/20261231/01/staging_tenders.json`、`reports/01_标讯台账_20261231.md`。",
"- 岗位产物：`work/20261231/02/画像核查_20261231.json`、`work/20261231/03/准入草稿_20261231.json`、`reports/03_准入包_20261231.md`、`work/20261231/04/order_recheck_20261231.json`、`work/20261231/05/backfill_summary_20261231.json`、`work/20261231/06/经营复算_20261231.json`。",
"- 报告：`reports/晨间扫描_20261231.md/.html`、`商机更新_20261231.md`、`01_标讯台账_20261231.md`、`前沿资讯大屏更新_20261231.md`、`上屏复查_20261231.md`、`热点_20261231.json`。",
"- 验收：verify_nightcity 45 PASS；Playwright 12/12 PASS（accept_page_20261231.json + 2 张截图）；audit_screen_up exit 3（仅 04 未上屏）。",
"", "## 各 Agent 当日工作明细", "",
"| 责任岗 | 动作 | 数据源/工具 | 产出路径 | 状态 | 未完成与原因 |", "|---|---|---|---|---|---|",
"| 00杨炒饭 | 晨扫总控、七岗任务卡发布、四步重建、浏览器和 audit 验收 | ops.db、snapshot/export/build/edit/verify、Playwright、audit_screen_up | work/20261231/00/scan_summary_20261231.json、accept_page_20261231.json、accept_*.png | 完成 | audit exit 3：04 订单截止 12-28 未达上一工作日 |",
"| 01杨炒面 | 全国盘 CCGP 检索、原文核验 26 条、六类热点采集 | CCGP 地方+中央、bid-radar 口径、web_fetch | data/inquiry_collect_20261231.json、reports/01_标讯台账_20261231.md、热点_20261231.json | 完成 | 军队采购网/中央电子卖场长期无账号，不采 |",
"| 02杨炒粉 | 96 户底册全员公开口径画像与新公告匹配 | cust_inq_match、96 户底册、公开来源 | work/20261231/02/画像核查_20261231.json、data/cust_inq_match_20261231.json | 完成（公开口径） | P-02 主数据权限长期不开通；新 26 条无足够证据，不硬配 |",
"| 03杨炒饼 | 2 张 internal_only 内部准入研究卡 | 旧 M2 匹配 2 条/2 户、公告原文 | work/20261231/03/准入草稿_20261231.json、reports/03_准入包_20261231.md | 完成（内部准入） | P-01/APR 长期不批；零外联/报价/投标/承诺，资格授权待内部核 |",
"| 04杨炒蛋 | 只读复核月度 3 行双源口径 | ops.db backend_monthly id=9/26/27、v37_orders | work/20261231/04/order_recheck_20261231.json | 完成（只读复核） | 库内订单截止 2026-12-28；12-29/30 五单未署名 64,863.25 元只留证不入账 |",
"| 05杨炒锅 | 备份 ops.db、单事务回填 300 条、写审计 | SQLite、inquiry_collect_20261231、backups | work/20261231/05/backfill_summary_20261231.json、work/20261231/05/backfill_inquiry_20261231.py | 完成 | 无 |",
"| 06杨炒勺 | 复算 12 月与 11 月月度经营口径 | ops.db backend_monthly id=9/8 | work/20261231/06/经营复算_20261231.json | 完成 | 12 月为进行中口径至 12-28，非终值 |",
""]
open(os.path.join(R,f"晨间扫描_{YMD}.md"),"w",encoding="utf-8").write("\n".join(lines))
summary = {"date":DATE,"status":"completed_with_04_exception","completed_at":now,
 "stats":{"fetched_unique":3600,"window_recent":2330,"keyword_hits":292,"new_candidates":153,"fetched_pages":26,"new_verified":26,"new_expired":0,"rolling_expired":14,"non_core":0,"leads":10,"new_budget":total_budget,"valid_total":cal["valid_total"],"expired_total":cal["expired_total"]},
 "db":{"v37_inquiry_before":bf["before"]["v37_total"],"after":bf["after"]["v37_total"],"inserted":26,"updated":274,"web_total":302,"web_in_progress":188,"web_expired":114},
 "frontier":{"count":len(items),"latest":items[0].get("time") if items else None},
 "verify":{"nightcity":"45 PASS / 0 FAIL","browser":"12/12 PASS","feed_len":acc.get("feed_len"),"audit_exit":3,"audit_note":"仅04未上屏：订单截止2026-12-28"},
 "artifacts":{"report_md":f"reports/晨间扫描_{YMD}.md","inquiry":f"data/inquiry_collect_{YMD}.json","accept":f"work/{YMD}/00/accept_page_{YMD}.json"}}
json.dump(summary,open(os.path.join(D,f"work/{YMD}/00/scan_summary_{YMD}.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("reports written; budget",total_budget)


