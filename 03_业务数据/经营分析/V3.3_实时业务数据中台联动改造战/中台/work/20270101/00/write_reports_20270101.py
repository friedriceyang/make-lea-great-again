# -*- coding: utf-8 -*-
import json, os, datetime
D = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
R = os.path.join(D, "reports"); DATE = "2027-01-01"; YMD = "20270101"
def J(p): return json.load(open(os.path.join(D, p), encoding="utf-8"))
col = J(f"data/inquiry_collect_{YMD}.json")
match = J(f"data/cust_inq_match_{YMD}.json")
bf = J(f"work/{YMD}/05/backfill_summary_{YMD}.json")
od = J(f"work/{YMD}/04/order_recheck_{YMD}.json")
fin = J(f"work/{YMD}/06/经营复算_{YMD}.json")
pf = J(f"work/{YMD}/02/画像核查_{YMD}.json")
ad = J(f"work/{YMD}/03/准入草稿_{YMD}.json")
acc = J(f"work/{YMD}/00/accept_page_{YMD}.json")
hot = J(f"reports/热点_{YMD}.json")
fr = J("nightcity/data/frontier.json")
items = fr if isinstance(fr, list) else fr.get("items", [])
cal = col["caliber"]; meta = col["meta"]
new_ids = set(col["new_verified_ids"])
news = [x for x in col["web_collected"] if x["inq_id"] in new_ids]
news_by_dl = sorted(news, key=lambda x: x["deadline"])
total_budget = sum(x["budget"] for x in news)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
snap_time = "2027-01-01 08:44:45"
index_time = "2027-01-01 08:44:46"

# 01 标讯台账
lines = [f"# 01杨炒面 · 全国盘标讯台账（{DATE}）", "",
f"- 生成时间：{now}（晨扫批次）；数据窗口：{meta['window']}；截止线：{meta['cutoff']}",
f"- 核验方式：中国政府采购网地方分网+中央公告公开免登录源，5栏目各18页共180次请求→昨日截止后新候选 {136} 条→按主营相关性筛 47 条逐条回原文抓取（work/{YMD}/01/selected_pages 47 份，46条首次成功、1条超时已重抓成功）→得 40 条新增在期",
f"- 去重：先按 URL 比对昨日在期/过期全集，再按采购单位+项目名+项目编号复核；候选86/87/89/90（承德消防1-4包）、候选71/127（璧山小学A4打印机）分别合并为1条并保留URL备查；候选110/114同一项目仅计1条；非核心3条剔除留证",
f"- 结果：新增在期 **{len(news)} 条**，新过期 0 条；滚动到期 {cal['rolling_expired_today']} 条；非核心剔除 {cal['non_core_excluded']} 条；线索层 {cal['leads']} 条不计商机数；公开标讯有效合计 {cal['valid_total']} 条、过期 {cal['expired_total']} 条",
f"- 40 条公告预算合计（框架协议按 0 计）：**{total_budget:,.2f} 元**；全部公告未列特定资质或写“无”的一律不记符合，资格待核项已在明细标明",
"- 授权边界：只读公开公告与内部台账，零外联、零报价、零投标、零承诺。", "",
"## 一、新增在期标讯总表（40 条，按截止时间排序）", "",
"| 编号 | 采购单位 | 项目 | 地区 | 预算(万元) | 截止时间 | 来源 |",
"|---|---|---|---|---:|---|---|"]
for x in news_by_dl:
    lines.append(f"| {x['inq_id'].replace('WEB-20270101-','')} | {x['buyer']} | {x['name']} | {x['province']}/{x['city']} | {x['budget']/10000:,.2f} | {x['deadline']} {x['deadline_type']} | [{x['source_platform']}]({x['source_url']}) |")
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
      f"- 原文：{x['source_url']}"]
    if x.get("related_urls"):
        lines.append("- 同项目备查URL：" + "；".join(x["related_urls"]))
    lines.append("")
lines += ["## 三、口径与限制", "- 公告未列特定资格记待核，不代表符合；是否专门面向中小企业、联合体要求公告未写明的均记待核。",
"- 政府采购法定资质（营业执照、信用记录、22条承诺等）为通用门槛，具体投标可行性留待 03 内部准入包核对。",
"- 军队采购网、中央电子卖场长期无账号，不纳入每日采集；本报告与新增/0条计数仅基于 CCGP 公开免登录源。",
"", "## 四、非核心剔除留证（3 条）"]
for x in col.get("non_core_excluded", []):
    lines.append(f"- 候选{x.get('candidate_no')}｜{x.get('name')}｜原因：{x.get('reason')}｜原文：{x.get('url')}")
lines += ["", "## 五、去重与口径留证"]
for x in J(f"data/public_bid_ledger_{YMD}.json").get("dedup_issues", []):
    lines.append(f"- {x.get('item')}：{x.get('decision')}")
open(os.path.join(R, f"01_标讯台账_{YMD}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))

# 商机更新
m = [f"# 商机/标讯更新日志（{DATE}）", "",
f"- 任务：00杨炒饭晨扫调度 → 01杨炒面全国盘采集 → 05杨炒锅回填 → 00重建验收",
f"- 数据截止：{DATE} 08:45（扫描）；库内回填 {bf['audit_log']['changed_at']}；订单口径截止 2026-12-30（12-31 17:10 回填，本晨扫未新拉 G3）",
f"- 增量结论：新增公开标讯 **40 条**，全部在期、原文核验；新过期 0 条；滚动到期 27 条；非核心剔除 3 条；线索层 10 条不计商机数。",
"", "## 1. 变更明细", "",
f"- 新增：40 条（WEB-20270101-001 至 040，均 web核验/联网核验），已写入 `data/inquiry_collect_{YMD}.json`、`data/public_bid_ledger_{YMD}.json`、`work/{YMD}/01/staging_tenders.json`。",
f"- 滚动到期：{cal['rolling_expired_today']} 条由 web_collected 移入 web_expired（截止时间早于 {meta['cutoff']}），编号：{', '.join(col['rolling_expired_ids'])}。",
f"- 已有在期/过期：继承昨日，VALID 栏 {cal['valid_total']} 条为 existing_valid 1 条 + web_collected 199 条；EXPIRE 栏 {cal['expired_total']} 条为 existing_expired 169 条 + web_expired 141 条。",
"- 去重：候选86/87/89/90合并为承德消防1条（4包总预算2,609,910元）；候选71/127合并为璧山小学A4打印机1条；候选110/114同一项目只计110一条；候选24/27/88非核心剔除3条；候选103首次超时已重抓原文核验。",
"", "## 2. 数据接口口径", "",
f"- 公开标讯有效数 = existing_valid + web_collected = 1 + 199 = 200；过期 = existing_expired + web_expired = 169 + 141 = 310；线索 10 条单独列示、不计商机数。",
f"- 库内 `v37_inquiry`：1043→1083；web核验 302→342（进行中 201 / 已过期 141）；crcc 741 未动；本轮 inserted {bf['inserted_count']} / updated {bf['updated_count']}。",
"", "## 3. 入库审计", "",
f"- 回填前备份：`{bf['backup']}`（{bf['backup_bytes']} B，sha256 {bf['backup_sha256'][:16]}…）",
f"- 单事务 upsert：{bf['inserted_count']} 新增 / {bf['updated_count']} 更新；审计号 {bf['audit_log']['record_id']}。",
f"- 上屏：快照 {snap_time} 已重建；浏览器实读 12/12 PASS、feed 369 条含 40 条新增且字段一致，详见 `work/{YMD}/00/accept_page_{YMD}.json`。",
"", "## 4. 匹配与线索", "",
"- 96 户底册全员比对：本轮新增 40 条无足够证据触发新 M2（不硬配）；保留旧 M2 弱匹配 2 条/2 户（沧州博畅-沧州市中心医院复印纸、领先时代-天津税务局计算机类耗材）；94 户无匹配证据。",
"- 线索层 10 条不计商机数。",
"", "## 5. 未完成/异常", "",
"- 04 订单：本晨扫未新拉 G3，只读复核；v37_orders 最大订单日 2026-12-30，未达上一工作日 2026-12-31，audit 未上屏；库内最近回填 2026-12-31 17:10:10，12-31 订单缺口需在有归属证据后补入。",
"- 02/03/01 三项长期无权限已按受限交付处理，不列阻断。"]
open(os.path.join(R, f"商机更新_{YMD}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(m))

# 前沿资讯大屏更新
lines = [f"# 前沿资讯大屏更新（{DATE}）", "",
f"- 采集：01杨炒面晨间前沿六类 m/pp/c/y/o/g，各 1 条，共 6 条；4 条 2027-01-01 当日发布（m/c/y/g），2 条 2026-12-31 晚间发布（pp/o）；逐条回原文核标题/来源/时间/链接/摘要（`reports/热点_{YMD}.json`）。",
f"- 链路：ingest_frontier.py --keep-days 90 --max 200（备份 frontier.json.bak_20270101_084409，新增 6 / 更新 4 / 过期清理 6，结果 200 条）→ export_snapshot.py → build_nightcity.py → build_edit.py → verify_nightcity.py（45 项 PASS，2 张待人工核验，exit 0）→ audit_screen_up.py --date {YMD}。",
f"- 页面核对：夜城根 index.html 与 nightcity/dist/index.html 均含 frontier 200 条、最新 {items[0].get('time') if items else ''}；首页快照 {snap_time}；8899 内网夜城 200、8900 对外指挥台 V9.1 200（已 sync_dashboard）；dashboard_link.py 退出码 0。",
f"- audit 结果：00/01/02/03/05/06 上屏；04 未上屏（订单截止 2026-12-30，未取到上一工作日 2026-12-31 及以后），整体 exit 3；资讯上屏硬条件（6条、最新为当日、页面与源一致）均通过。", "", "## 本期 6 条热点", ""]
for i, x in enumerate(hot["items"], 1):
    lines.append(f"{i}. [{x['cat']}] {x['title']}｜{x['source']}｜{x['time']}｜{x['url']}")
open(os.path.join(R, f"前沿资讯大屏更新_{YMD}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))

# 上屏复查
lines = [f"# 上屏复查（{DATE}）", "",
f"- 复查时间：{now}；复盘对象：晨扫七岗产物、快照、首页与两端口 HTTP。",
"- audit_screen_up.py --date 20270101：**exit 3**（6/7 岗上屏，04 未上屏）；verify_nightcity.py：45 PASS / 0 FAIL（2 张待人工核验，exit 0）；浏览器 Playwright：12/12 PASS，feed 369 条与台账 40 条新增字段逐条一致，1680/390 无横向滚动。",
"", "| 岗位 | 结论 | 说明 |", "|---|---|---|",
"| 00杨炒饭 | 上屏 | audit_log 1 条；scan_summary 产物 1 个；任务卡 已完成 1 |",
"| 01杨炒面 | 上屏 | 标讯台账、inquiry_collect、cust_inq_match、staging 等产物；新增 40 条 |",
"| 02杨炒粉 | 上屏 | 公开口径 96 户画像核查；M2 2 条/2 户 |",
"| 03杨炒饼 | 上屏 | 内部准入包 2 张 internal_only；零外联/报价/投标/承诺 |",
"| 04杨炒蛋 | **未上屏** | 订单截止 2026-12-30，未取到上一工作日 2026-12-31 及以后；只读复核完成 |",
"| 05杨炒锅 | 上屏 | 回填 340 条（新增 40 / 更新 300）；v37 1043→1083 |",
"| 06杨炒勺 | 上屏 | 12 月/11 月双月口径复算完成 |",
"", "## 全局与验收", "",
f"- 首页快照：{snap_time}；首页 {index_time}；页面内嵌 frontier 200 条（最新 2027-01-01 07:37）与 frontier.json 一致。",
"- 数据：v37_orders 2897 行（按最大订单日计）；最大订单日 2026-12-30；v37_inquiry 1083 条；2026-12 月度汇总 392 单 / 3,346,625.11 元（进行中口径至 12-30）。",
"- 阻断：04 订单截止未达上一工作日 2026-12-31；这是 audit exit 3 的唯一原因。",
"- 长期约束（不再等待）：02 客户主数据 P-02、03 P-01/APR、01 军队采购网/中央电子卖场无账号，按受限交付/公开源口径执行，不再申请、不列阻断。"]
open(os.path.join(R, f"上屏复查_{YMD}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))

# 晨间扫描
lines = [f"# 炒炒军团晨间扫描（{DATE} 周五）", "",
"## 一屏结论", "",
f"- **01 全国盘**：CCGP 公开源5栏目各18页共180次请求→昨日截止后新候选136条→按主营相关性筛47条逐条回原文核验（46条首次成功、1条超时重抓成功）→去重后 **40条新增在期**，预算合计 **{total_budget:,.2f} 元**；新过期0、滚动到期27、非核心剔除3；线索10条不计商机数；公开标讯有效合计200条、过期310条。",
f"- **05 回填**：先备份后单事务 upsert {bf['inserted_count']+bf['updated_count']} 条（新增 {bf['inserted_count']} / 更新 {bf['updated_count']}），v37_inquiry {bf['before']['v37_total']}→{bf['after']['v37_total']}，web核验 302→342（进行中201 / 过期141）。",
"- **00 上屏**：export→build_nightcity→build_edit→verify（45 PASS，2张待人工核验，exit 0）→audit；浏览器 12/12 PASS，商机视图 feed 369 条、40条新增逐条字段与台账一致；**audit exit 3，仅04因订单截止12-30未上屏**，其余6岗上屏。",
"- **订单**：12月 392单 / 3,346,625.11元（JW 131单 1,284,538.45 + JD 261单 2,062,086.66，进行中口径至12-30）；11月 513单 / 3,082,866.20元；12月金额环比 +8.56%、单量 -23.59%。订单较上一工作日缺口：库内最大订单日2026-12-30，未取到12-31及以后订单。",
"- **02/03 受限交付**：02 交公开口径96户画像（保留M2 2条/2户）；03 交2张 internal_only 内部准入卡；零外联、零报价、零投标、零承诺。",
"", "## P1 今日必须推进", "",
"1. **01杨炒面**：40条新增在期公告已上屏；先核近截止与获取窗口——1/6 09:00 安徽舒城中学办公家具190万（响应截止）；1/7 09:00 邻水县城南镇还迁大楼办公设备35.8万；1/7 09:30 新余市老干部中心家具80万；1/7 10:00 广西妇幼保健院电脑163.22万；1/7 11:00 重庆建设医院复印纸3.54万、璧山小学A4打印机0.48万（均限重庆政采框架协议入围代理商）；1/8 08:30 禹州档案馆信息化46.6万；1/8 09:00 云南省交通运输厅信息化64.81万；1/8 09:20 柳州人民医院卫生用纸76万。获取文件窗口更早的同步核：雅安职院家具203.20万（1/4-1/6）、莆田学院附属医院计算机耗材69.2万（至1/6）、新疆肿瘤医院计算机163.97万（至1/7）、新疆六院档案室160万（至1/7）、南昌望城小学两项目（至1/7）、安福中专电脑74.1万（至1/7）、秦皇岛海关劳保19万（至1/7）。",
"2. **05杨炒锅**：今日回填已完成并留审计；后续只增不改存量，晚盘订单数据继续按未署名纪律处理。",
"3. **00杨炒饭**：晨扫四步重建与浏览器验收完成；晚盘/次日晨扫继续盯04订单归属回填，只有具备归属证据才入账；跟踪8900对外指挥台已恢复并同步。",
"4. **02杨炒粉**：公开口径画像已交（96户，M2 2条/2户）；对2条旧M2做内部资料准备，不外联。",
"5. **03杨炒饼**：2张 internal_only 准入卡已交（沧州博畅-沧州市中心医院复印纸110万；领先时代-天津税务局计算机类耗材38万），仅内部核对资格/授权/CA，零外联零报价零投标零承诺。",
"6. **06杨炒勺**：双月复算已交；12月为进行中口径非终值，不能用内部任务完成率当销售成功率。",
"7. **04杨炒蛋**：只读复核完成，12月392单/3,346,625.11元与 JW 131单+JD 261单双源一致；当前订单最大日12-30，需等有归属的12-31新单才能补齐上屏缺口。",
"", "## P2 待核与风险", "",
"- **04 订单上屏缺口**：库内订单最大日 2026-12-30，audit 要求 ≥上一工作日 2026-12-31；本晨扫未新拉 G3，不编造 12-31 订单；待业务员归属确认后补。",
"- **资格待核**：40条中公告未列特定资格/是否面向中小/联合体要求的均记待核，不记符合；具体包括：咸阳视频会议框架17包须原厂或全包唯一授权；潍坊档案室包2须印刷经营许可证含档案数字化加工；重庆2个框架协议二次竞价项目（71/108，均限入围代理商）；舒城中学、赣州妇幼、复旦大学眼耳鼻喉医院、上海消防（除包8）、新疆六院等专门面向中小企业；上海消防3348.155万最高限价3165.6394万，除包8外专门面向中小微。",
"- **体量大/需内部评估**：上海市消防救援总队特种灾害救援装备3348.155万（1/21 10:30截止）；陆丰市中小学办公设备891万（1/22 09:00截止）；丽水消防装备1266.47万（1/21 09:00截止）；复旦大学附属眼耳鼻喉科医院实验家具502.503万（1/21 09:30截止）；宜宾职院家具388.4万（1/12 09:30截止）；承德消防4包合计260.991万（1/25 09:00截止）。",
"- **01 获取时间见正文/平台**：广西妇幼保健院电脑（1/7 10:00截止）、柳州人民医院卫生用纸（1/8 09:20截止）原文未列具体获取起止，须按平台实际窗口核对。",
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
"| 05杨炒锅 | 备份、单事务回填 340 条、审计 | 完成 | backfill_summary、ops.db |",
"| 06杨炒勺 | 12 月/11 月经营口径复算 | 完成 | 经营复算 |",
"", "## 采集范围与口径声明", "",
"- 只采公开免登录源：中国政府采购网地方分网+中央公告；已抓原文页面存 work/20270101/01/selected_pages/（共47份，超时1条已重抓）。",
"- 长期不可采源：军队采购网、中央电子卖场（无账号，不申请、不列阻断、不参与新增/0条计数）。",
"- 去重：URL + 采购单位 + 项目名；同项目多包/同项目不同公告合并；框架/二次招标按项目编号单列。",
"- 公告未列资质记待核，不记符合；线索层不计商机数；不外联、不报价、不承诺供货/价格/交期。",
"", "## 交付物与验收", "",
"- 台账：`data/inquiry_collect_20270101.json`、`data/public_bid_ledger_20270101.json`、`data/cust_inq_match_20270101.json`、`work/20270101/01/staging_tenders.json`、`reports/01_标讯台账_20270101.md`。",
"- 岗位产物：`work/20270101/02/画像核查_20270101.json`、`work/20270101/03/准入草稿_20270101.json`、`reports/03_准入包_20270101.md`、`work/20270101/04/order_recheck_20270101.json`、`work/20270101/05/backfill_summary_20270101.json`、`work/20270101/06/经营复算_20270101.json`。",
"- 报告：`reports/晨间扫描_20270101.md/.html`、`商机更新_20270101.md`、`01_标讯台账_20270101.md`、`前沿资讯大屏更新_20270101.md`、`上屏复查_20270101.md`、`热点_20270101.json`。",
"- 验收：verify_nightcity 45 PASS；Playwright 12/12 PASS（accept_page_20270101.json + 2张截图）；audit_screen_up exit 3（仅04未上屏）。",
"", "## 各 Agent 当日工作明细", "",
"| 责任岗 | 动作 | 数据源/工具 | 产出路径 | 状态 | 未完成与原因 |", "|---|---|---|---|---|---|",
"| 00杨炒饭 | 晨扫总控、七岗任务卡发布、四步重建、浏览器和 audit 验收 | ops.db、snapshot/export/build/edit/verify、Playwright、audit_screen_up | work/20270101/00/scan_summary_20270101.json、accept_page_20270101.json、accept_home_20270101.png、accept_opp_20270101.png | 完成 | audit exit 3：04 订单截止 12-30 未达上一工作日 12-31 |",
"| 01杨炒面 | 全国盘 CCGP 检索、原文核验 40 条、六类热点采集 | CCGP 地方+中央、bid-radar 口径、web_fetch | data/inquiry_collect_20270101.json、data/public_bid_ledger_20270101.json、reports/01_标讯台账_20270101.md、热点_20270101.json | 完成 | 军队采购网/中央电子卖场长期无账号，不采 |",
"| 02杨炒粉 | 96 户底册全员公开口径画像与新公告匹配 | cust_inq_match、96 户底册、公开来源 | work/20270101/02/画像核查_20270101.json、data/cust_inq_match_20270101.json | 完成（公开口径） | P-02 主数据权限长期不开通；新 40 条无足够证据，不硬配 |",
"| 03杨炒饼 | 2 张 internal_only 内部准入研究卡 | 旧 M2 匹配 2 条/2 户、公告原文 | work/20270101/03/准入草稿_20270101.json、reports/03_准入包_20270101.md | 完成（内部准入） | P-01/APR 长期不批；零外联/报价/投标/承诺，资格授权待内部核 |",
"| 04杨炒蛋 | 只读复核月度 3 行双源口径 | ops.db backend_monthly id=9/26/27、v37_orders | work/20270101/04/order_recheck_20270101.json | 完成（只读复核） | 库内订单截止 2026-12-30；未取到上一工作日 12-31 订单 |",
"| 05杨炒锅 | 备份 ops.db、单事务回填 340 条、写审计 | SQLite、inquiry_collect_20270101、backups | work/20270101/05/backfill_summary_20270101.json、work/20270101/05/backfill_inquiry_20270101.py | 完成 | 无 |",
"| 06杨炒勺 | 复算 12 月与 11 月月度经营口径 | ops.db backend_monthly id=9/8 | work/20270101/06/经营复算_20270101.json | 完成 | 12 月为进行中口径至 12-30，非终值 |",
"", "## 前沿资讯上屏闭环（附加栏目）", "",
"- 01杨炒面：采集六类热点6条（m/pp/c/y/o/g各1条，4条为2027-01-01当日发布、2条为12-31晚间发布），逐条回原文核验，产物 reports/热点_20270101.json；状态：完成。",
"- 00杨炒饭/05杨炒锅：ingest_frontier.py --keep-days 90 --max 200（新增6/更新4/过期清理6，结果200条，最新2027-01-01 07:37）→export_snapshot.py→build_nightcity.py→build_edit.py→verify_nightcity.py（45 PASS，2张待人工核验）→audit_screen_up.py；资讯页与新闻源一致，状态：资讯上屏完成；审计总出口 exit 3 仅因 04 订单截止。",
"", "## 备注（补充记录）", "",
"- 本晨扫 04/06 的完成状态为岗位底稿完成；audit_screen_up 以订单数据新鲜度判定 04 未上屏，两者不矛盾，均如实记录。",
""]
open(os.path.join(R, f"晨间扫描_{YMD}.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))

summary = {"date": DATE, "status": "completed_with_04_exception", "completed_at": now,
 "stats": {"ccgp_requests": 180, "new_candidates": 136, "selected_for_fetch": 47, "fetch_ok_first": 46, "timeout_retried": 1, "fetched_pages_ok": 47, "new_verified": 40, "new_expired": 0, "rolling_expired": 27, "non_core": 3, "leads": 10, "new_budget": round(total_budget, 2), "valid_total": cal["valid_total"], "expired_total": cal["expired_total"]},
 "db": {"v37_inquiry_before": bf["before"]["v37_total"], "after": bf["after"]["v37_total"], "inserted": bf["inserted_count"], "updated": bf["updated_count"], "web_total": bf["after"]["web_total"], "web_in_progress": bf["after"]["web_in_progress"], "web_expired": bf["after"]["expired_total"]},
 "frontier": {"count": len(items), "latest": items[0].get("time") if items else None, "hot_items": 6, "today_items": 4},
 "verify": {"nightcity": "45 PASS / 0 FAIL; 2 WARN manual", "nightcity_exit": 0, "browser": "12/12 PASS", "feed_len": acc.get("feed_len"), "audit_exit": 3, "audit_note": "仅04未上屏：订单截止2026-12-30，未取到上一工作日2026-12-31及以后"},
 "artifacts": {"report_md": f"reports/晨间扫描_{YMD}.md", "inquiry": f"data/inquiry_collect_{YMD}.json", "accept": f"work/{YMD}/00/accept_page_{YMD}.json", "hot": f"reports/热点_{YMD}.json"}}
json.dump(summary, open(os.path.join(D, f"work/{YMD}/00/scan_summary_{YMD}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("reports written; budget", total_budget)
