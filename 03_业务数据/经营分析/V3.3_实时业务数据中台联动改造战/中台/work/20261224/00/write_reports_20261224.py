# -*- coding: utf-8 -*-
"""00杨炒饭：生成 2026-12-24 晨间扫描 / 商机更新 / 01标讯台账 三份 md 归档。"""
import json, os

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
REP = os.path.join(M, "reports")
os.makedirs(REP, exist_ok=True)

collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261224.json"), encoding="utf-8"))
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261224.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261224.json"), encoding="utf-8"))
backfill = json.load(open(os.path.join(M, "work", "20261224", "05", "backfill_summary_20261224.json"), encoding="utf-8"))
scan = json.load(open(os.path.join(M, "work", "20261224", "00", "scan_summary_20261224.json"), encoding="utf-8"))
order_recheck = json.load(open(os.path.join(M, "work", "20261224", "04", "order_recheck_20261224.json"), encoding="utf-8"))
analysis = json.load(open(os.path.join(M, "work", "20261224", "06", "经营复算_20261224.json"), encoding="utf-8"))
p02 = json.load(open(os.path.join(M, "work", "20261224", "02", "画像核查_20261224.json"), encoding="utf-8"))
p03 = json.load(open(os.path.join(M, "work", "20261224", "03", "准入草稿_20261224.json"), encoding="utf-8"))
accept = json.load(open(os.path.join(M, "work", "20261224", "00", "accept_page_20261224.json"), encoding="utf-8"))
snap = json.load(open(os.path.join(M, "nightcity", "data", "snapshot.json"), encoding="utf-8"))
cal = snap["inq_caliber"]
meta = collect["meta"]
ids = set(collect["new_verified_ids"])
new_rows = sorted([x for x in collect["web_collected"] if x["inq_id"] in ids], key=lambda x: x["inq_id"])
new_exp = sorted([x for x in collect["web_expired"] if x["inq_id"] in set(collect["new_expired_ids"])], key=lambda x: x["inq_id"])
rolling_ids = set(collect["rolling_expired_ids"])
rolling = sorted([x for x in collect["web_expired"] if x["inq_id"] in rolling_ids], key=lambda x: x["inq_id"])
excluded = collect["non_core_excluded"]

# 给采集口径补充页面口径（构建后实读），避免两个口径混淆
collect["caliber"]["page_public_after_build"] = cal["public"]
collect["caliber"]["page_web_after_build"] = cal["web"]
collect["caliber"]["page_valid_total_after_build"] = cal["valid_total"]
collect["caliber"]["page_expired_total_after_build"] = cal["expired_total"]
collect["caliber"]["caliber_note"] = "采集口径公开=%d（既有在期1+联网在期109）；页面口径公开=%d（库内170+联网核验107），差额2为 inquiry_excluded 中2条仍在期历史行被页面排除；两套口径不矛盾。" % (
    len(collect["existing_valid"]) + len(collect["web_collected"]), cal["public"])
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20261224.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def short(s, n=70):
    s = str(s or "")
    return s if len(s) <= n else s[:n - 1] + "…"


def block_detail(x):
    return "\n".join([
        "**%s %s**" % (x["inq_id"], x["name"]),
        "- 采购人/属地：%s｜%s%s；项目编号：%s；发布：%s" % (
            x["buyer"], x["province"], ("·" + x["city"]) if x.get("city") and x["city"] != x["province"] else "",
            x.get("project_no", ""), x.get("pub", "")),
        "- 采购内容：%s" % x.get("packages", ""),
        "- 预算：%.2f 元；获取文件：%s；截止：**%s**（%s）" % (
            float(x.get("budget") or 0), x.get("acquisition", ""), x.get("deadline", ""), x.get("deadline_type", "")),
        "- 资格门槛：%s" % x.get("qualification", ""),
        "- 公开联系人：%s" % x.get("contact", ""),
        "- 原文：%s" % x.get("source_url", ""),
        "- 留痕：%s" % x.get("remark", ""),
    ])


# ---------- 01 标讯台账 ----------
L = []
L.append("# 01杨炒面·公开标讯台账 2026-12-24\n")
L.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s（Asia/Shanghai）｜口径：全国盘，不限东北/单省，覆盖军政企、电商电子卖场、物资、框架协议；仅公开公告与内部台账，未外联、未报价、未承诺供货/价格/交期。\n" % meta["cutoff"])
L.append("## 一、本轮结论")
L.append("- 新增回原文核验 **29 条在期**（准入待核，可投 0）+ **2 条新过期/购标窗口已过**（单列，不列入可投）。")
L.append("- 联网在期核验 **%d 条**（前日结转未到期 %d 条 + 本轮新增 29 条，剔除滚动到期 9 条）；既有过滤集在期 %d 条，采集口径公开标讯合计 **%d 条**。" % (
    len(collect["web_collected"]), len(collect["web_collected"]) - 29, len(collect["existing_valid"]), len(collect["existing_valid"]) + len(collect["web_collected"])))
L.append("- 过期单列 **%d 条**（历史遗留 33 + 本轮滚动到期 9 + 本轮新过期/购标窗口已过 2）；线索层 **%d 条** 不计入商机数。" % (
    len(collect["web_expired"]), len(collect["web_leads"])))
L.append("- 非核心主营留证 **%d 条**（新疆医科大一附院3D打印机，医疗专用设备），不进入商机台账。" % len(excluded))
L.append("- 中台页面口径：公开标讯 **%d 条**（库内 %d + 联网核验 %d）、有效 %d 条、过期 %d 条、已匹配 %d 条/%d 户（M1 0 / M2 5）。\n" % (
    cal["public"], cal["existing"], cal["web"], cal["valid_total"], cal["expired_total"], cal["matched_items"], cal["matched_customers"]))

L.append("## 二、检索与去重")
L.append("- 检索平台：CCGP 地方分网+中央公告 5 栏目（公开招标/询价/竞争性谈判/竞争性磋商/单一来源）各 18 页；军队采购网/中央电子卖场本轮未取得新增可核验公告，列阻断，不补条数。")
L.append("- 扫描量：去重后 3,597 条；时间窗 >= 2026-12-17 共 2,523 条；关键词命中 296 条；比对 12-23 已入账 132 个 URL，得 252 条未入账候选；按主营目录/采购单位类型/金额筛 32 条抓原文；29 条纳入在期核验、2 条新过期/购标窗口已过、1 条非核心留证。")
L.append("- 去重规则：URL 去重；采购单位+项目名称（去“二次/重新招标”等后缀）+预算复核；同项目不同标段/竞价号分列并互注（p04/p05 奎屯公安处两标段；p07 重庆五院新竞价号）。")
L.append("- 原文抓取：`work\\20261224\\01\\pages\\p01..p32_*.txt`（32/32 成功）；映射 `pages\\fetch_index.json`。\n")

L.append("## 三、新增核验明细（29 条在期，按截止先后）\n")
L.append("| 编号 | 项目（采购人） | 属地 | 预算（元） | 提交/报价截止 | 获取文件窗口 |")
L.append("|---|---|---|---:|---|---|")
for x in new_rows:
    L.append("| %s | %s（%s） | %s%s | %s | %s | %s |" % (
        x["inq_id"], x["name"], x["buyer"], x["province"], ("·" + x["city"]) if x.get("city") and x["city"] != x["province"] else "",
        "{:,.2f}".format(float(x.get("budget") or 0)), x.get("deadline", ""), short(x.get("acquisition", ""), 48)))
L.append("")
L.append("### 逐条核验（29 条）\n")
for i, x in enumerate(new_rows, 1):
    L.append("%d. %s\n" % (i, block_detail(x)))

L.append("## 四、本轮新过期/购标窗口已过（2 条，单列）\n")
L.append("| 编号 | 项目 | 采购人 | 预算（元） | 截止 | 过期原因 |")
L.append("|---|---|---|---:|---|---|")
for x in new_exp:
    L.append("| %s | %s | %s | %s | %s | %s |" % (
        x["inq_id"], x["name"], x["buyer"], "{:,.2f}".format(float(x.get("budget") or 0)), x.get("deadline", ""), short(x.get("remark", "").split("；")[-1], 70)))
L.append("")

L.append("## 五、滚动到期（9 条）\n")
L.append("| 编号 | 项目 | 采购人 | 截止 | 说明 |")
L.append("|---|---|---|---|---|")
for x in rolling:
    L.append("| %s | %s | %s | %s | 截止已过/购标窗口12-23关闭 |" % (x["inq_id"], x["name"], x["buyer"], x.get("deadline", "")))
L.append("")

L.append("## 六、非核心主营留证（1 条，不计入）\n")
L.append("| 原文页 | 项目 | 采购人 | 预算（元） | 留证原因 |")
L.append("|---|---|---|---:|---|")
for x in excluded:
    L.append("| %s | %s | %s | %s | %s |" % (x["page"], x["name"], x["buyer"], "{:,.2f}".format(float(x.get("budget") or 0)), x["reason"]))
L.append("")

L.append("## 七、线索层（10 条，不计入商机数）\n")
for x in collect["web_leads"]:
    L.append("- %s｜%s｜%s｜%s" % (x.get("name", ""), x.get("buyer", ""), x.get("province", ""), x.get("source_url", "")))
L.append("")

L.append("## 八、数据质量与阻断\n")
for x in ledger.get("dedup_issues", []):
    L.append("- **去重/口径**：%s → %s" % (x["item"], x["decision"]))
for x in ledger.get("blocked", []):
    L.append("- **阻断**：%s → %s（数据截止 %s）" % (x["item"], x["reason"], x.get("data_cutoff", "")))
L.append("- 本轮可投 0：所有新增仅完成原文核对，采购准入、CA/平台注册、在售/授权、中小微声明、厂家唯一授权、框架协议代理商资格等门槛均待核，不记符合。")
L.append("- 历史遗留：前日已在在期的 `WEB-20261213-003/004`、`WEB-20261216-004`、`WEB-20261217-002/003`、`WEB-20261218-005` 等备注含“购标窗口已过/已关闭”，本轮按“只滚动近24小时到期”口径不追溯移出，继续留档；后续如需集中清理，单列治理任务，不在日常采集中静默改历史。\n")
L.append("## 九、产物\n")
L.append("- `data\\inquiry_collect_20261224.json`、`data\\public_bid_ledger_20261224.json`、`data\\cust_inq_match_20261224.json`、`work\\20261224\\01\\staging_tenders.json`、`reports\\01_标讯台账_20261224.md`。")
open(os.path.join(REP, "01_标讯台账_20261224.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")

# ---------- 商机更新 ----------
U = []
U.append("# 商机更新日志 2026-12-24\n")
U.append("> 角色：01杨炒面（商机获客队员）｜数据截止：%s｜范围：全国盘公开采购公告、询比、框架协议/集采通知｜仅公开公告与内部台账，未外联、未报价、未承诺。\n" % meta["cutoff"])
U.append("## 一、数量变化\n")
U.append("| 指标 | 12-23 | 12-24 | 变化 |")
U.append("|---|---:|---:|---:|")
U.append("| 采集口径公开标讯（既有在期 1 + 联网在期） | 90 | %d | +%d |" % (len(collect["existing_valid"]) + len(collect["web_collected"]), len(collect["existing_valid"]) + len(collect["web_collected"]) - 90))
U.append("| 联网在期核验 | 89 | %d | +%d |" % (len(collect["web_collected"]), len(collect["web_collected"]) - 89))
U.append("| 本轮新增核验（在期） | 33 | 29 | -4 |")
U.append("| 过期单列（联网） | 33 | %d | +%d |" % (len(collect["web_expired"]), len(collect["web_expired"]) - 33))
U.append("| 非核心主营留证 | 2 | 1 | -1 |")
U.append("| 线索层（不计） | 10 | 10 | 0 |")
U.append("")
U.append("- 对账：联网在期 89 − 滚动到期 9 + 本轮新增 29 = **%d 条**；采集口径公开标讯 = 既有在期 1 + 联网在期 %d = **%d 条**。" % (len(collect["web_collected"]), len(collect["web_collected"]), len(collect["existing_valid"]) + len(collect["web_collected"])))
U.append("- 对账：过期单列 33 + 滚动到期 9 + 本轮新过期/购标窗口已过 2 = **%d 条**；线索 10 条单独存放，不计入商机数；非核心 1 条仅留证。" % len(collect["web_expired"]))
U.append("- 页面口径：页面公开标讯 **%d 条**（库内 170 + 联网核验 %d）、有效 %d、过期 %d、已匹配 %d 条/%d 户（M1 0 / M2 5）。采集口径 110 与页面有效 108 相差 2 条，为 `inquiry_excluded_20261214.json` 中仍在期的历史 2 条被页面排除；页面公开 277=170+(109−2)，含库内过滤集 170（其中 169 条历史已过期），口径不矛盾。\n" % (cal["public"], cal["web"], cal["valid_total"], cal["expired_total"], cal["matched_items"], cal["matched_customers"]))

U.append("## 二、新增核验清单（29 条在期，按截止先后）\n")
U.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 资质门槛（摘要） |")
U.append("|---|---|---|---|---:|---|---|")
for x in new_rows:
    U.append("| %s | %s | %s | %s%s | %s | %s | %s |" % (
        x["inq_id"], x["name"], x["buyer"], x["province"], ("·" + x["city"]) if x.get("city") and x["city"] != x["province"] else "",
        "{:,.2f}".format(float(x.get("budget") or 0)), x.get("deadline", ""), short(x.get("qualification", ""), 76)))
U.append("")

U.append("## 三、新过期 / 购标窗口已过（2 条）\n")
U.append("| 编号 | 项目 | 采购人 | 截止 | 说明 |")
U.append("|---|---|---|---|---|")
for x in new_exp:
    U.append("| %s | %s | %s | %s | %s |" % (x["inq_id"], x["name"], x["buyer"], x.get("deadline", ""), short(x.get("remark", "").split("；")[-1], 78)))
U.append("")

U.append("## 四、滚动到期（9 条）\n")
U.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
U.append("|---|---|---|---|---|")
for x in rolling:
    U.append("| %s | %s | %s | %s | %s |" % (x["inq_id"], short(x["name"], 44), short(x["buyer"], 26), x.get("deadline", ""), short(x.get("rolling_reason", ""), 56)))
U.append("")

U.append("## 五、客户匹配变化\n")
U.append("- 新增 M2 **0 条 / 0 户**：29 条在期新增逐条比对 96 户底册，无足够证据触发新 M2（珠海奕源/荆州仁聚仅有属地或弱关联，品类证据不足，不硬配）。")
U.append("- 保留旧 M2 **5 条 / 5 户**：沧州博畅→沧州市中心医院复印纸；哈尔滨合智创达→黑龙江高院信息化耗材三次；领先时代(天津)→天津税务局计算机类耗材；武汉步步通→武汉江夏财政局办公用品；广州铭轩→中山孙逸仙纪念医院打印设备。")
U.append("- 剔除滚动过期旧匹配 1 条：北京铭邦→WEB-20261203-001（12-23 09:00 截止）。")
U.append("- 合计 M2 **5 条 / 5 户**；M1 0；可投 0；96 户底册中 91 户无匹配证据，不硬配、不外联。\n")

U.append("## 六、当日内部推进建议（P1/P2/P3）\n")
U.append("- **P1（今日购标截止，仅内部核验）**：WEB-20261224-002 青海消防西宁家具设备96.99万（12-28 09:30截止，购标今日截止）；WEB-003 民航总医院数据备份一体机83万（12-28 09:30，购标今日截止）；WEB-004 昆明铁路公安局开远处办公耗材定点45万（12-28 16:00，购标今日截止）；WEB-001 中国艺术研究院网络设备106.3万（12-25 17:00截止，需央采账号+CA，时间极紧）。")
U.append("- **P1（临期，仅内部核验）**：WEB-006 婺源公安办公家具42.32万（12-29 09:00）；WEB-007 广安友谊中学电脑机房45万（12-29 09:30）；WEB-008 旺苍教育局触控一体机398万（12-29 09:30）；WEB-005 国家网安四川分中心服务器131万（12-29 08:30）；WEB-009 重庆五院复印纸13.42万（12-29 11:00报价，纸品主营，须重庆政采注册代理商+入围产品代理权限）。")
U.append("- **P1（大额/框架/本地）**：WEB-024 北师大珠海校区光华苑家具482.52万（2027-01-13 09:30，珠海本地，专门面向中小企业，购标12-24至12-30需买标书300元）；WEB-029 鄂州2027家具开放式框架（2027-12-31截止，须生产厂家或唯一授权供应商）；WEB-016 中国地质大学武汉宿舍家具614.4万（专门中小企）；WEB-028 昆山娄苑路高中家具及专用教室设备697.30万（专门中小企）；WEB-017 济南天桥消防家具电器33.15万（15日交付）；WEB-021 鹰潭AI云机房49.8万/限价36.83万；WEB-025 四川疾控打印扫描71.25万。")
U.append("- **P2（补证据）**：02 对保留的 5 条 M2 补主体/历史SKU/中小微/平台CA/A代理授权证据；03 对今日购标截止3条与明日央采1条先核账号/CA/标书可获取性，无法获取则如实阻断不报价；所有公告特定资格未列全的按待核，不记符合；02 P-02权限未开、03 P-01未批，继续阻断。")
U.append("- **P3（观察培育）**：其余无匹配证据公告仅留档；2 条新过期/购标窗口已过仅作预算与规格参考；1 条非核心医疗3D打印机留证不纳入；线索 10 条不计商机。\n")

U.append("## 七、回填与验收状态（已完成）\n")
U.append("- 01 产物：`data\\inquiry_collect_20261224.json`、`data\\public_bid_ledger_20261224.json`、`data\\cust_inq_match_20261224.json`、`work\\20261224\\01\\staging_tenders.json`。")
U.append("- 05 回填：%s 备份 `%s`（%s 字节，SHA256 %s），单事务 upsert `v37_inquiry` %d 条（新增 %d / 更新 %d）；v37_inquiry 总数 **%d→%d**，web核验 **%d→%d**（进行中 %d / 已过期 %d），新核验 31 条（在期29/过期2），滚动到期 9 条；audit_log `%s`。" % (
    backfill["generated_at"], os.path.relpath(backfill["backup"], M), backfill["backup_bytes"], backfill["backup_sha256"],
    backfill["inserted_count"] + backfill["updated_count"], backfill["inserted_count"], backfill["updated_count"],
    backfill["before"]["v37_total"], backfill["after"]["v37_total"], backfill["before"]["web_total"], backfill["after"]["web_total"],
    backfill["after"]["web_in_progress"], backfill["after"]["expired_total"], backfill["audit_log"]["record_id"]))
U.append("- 00 重建与验收：`export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py` **39 项全 PASS**；snapshot `%s`、生成时间 `%s`；HTTP 200；浏览器实读公开标讯 277、库内170+联网107、匹配5户5条（M1 0/M2 5），鄂州家具框架（预算0/372天）、昆山娄苑路（6,972,991/22天）、新余LED（560,000/21天）均在最新匹配池，金额/截止/口径与台账一致。" % (
    snap["meta"]["data_version"], snap["meta"]["generated_at"]))
U.append("- 上屏审计：`audit_screen_up.py` 显示 00/02/03/04/05/06 上屏、01 仅因 `frontier.json` 未回写（今日热点源未生成）判未上屏，exit 3；与本轮标讯采集/回填无关，如实留痕，不复制旧闻充数。")
open(os.path.join(REP, "商机更新_20261224.md"), "w", encoding="utf-8", newline="\n").write("\n".join(U) + "\n")

# ---------- 晨间扫描 ----------
R = []
R.append("# 炒炒军团·工作日晨间扫描 2026-12-24（周四）\n")
R.append("> 00杨炒饭统筹｜数据截止：%s（Asia/Shanghai）｜中台快照：%s｜口径：仅公开公告与内部台账，未外联、未报价、不承诺供货/价格/交期。\n" % (meta["cutoff"], snap["meta"]["data_version"]))
R.append("## 一、今日结论（先看这里）")
R.append("- **01杨炒面**：全国盘 CCGP 地方+中央 5 栏目各18页，去重 3,597 条→时间窗 2,523→关键词 296→未入账候选 252→原文抓取 32→纳入 31（**29 条在期 + 2 条新过期/购标窗口已过**）；另有滚动到期 9 条、非核心留证 1 条、线索 10 条不计；可投 0。")
R.append("- **今日最急（购标截止12-24）**：WEB-20261224-002 青海消防西宁家具设备 96.99 万（响应12-28 09:30）；WEB-003 民航总医院数据备份一体机及磁带库 83 万（响应12-28 09:30）；WEB-004 昆明铁路公安开远处2027办公耗材定点 45 万（响应12-28 16:00）；三条购标窗口均今日截止，错过购标即无法参与。")
R.append("- **明日截止**：WEB-20261224-001 中国艺术研究院计算机网络设备 106.3 万，**12-25 17:00 响应截止**，即日起中央政采网下载但需中央政采账号+CA 加密响应，按当前时点仅约1天，若无账号/CA即阻断。")
R.append("- **临期**：12-28 昆明/青海/民航；12-29 国家网安四川分中心服务器131万、婺源公安家具42.32万、广安友谊中学电脑机房45万、旺苍教育局触控一体机398万、重庆五院复印纸13.42万（框架协议报价）；12-30 马关图书馆家具45.14万、江陵幼儿园家具71.5万、达州公安被装68.82万、牡丹江红旗医院家具20.19万。")
R.append("- **大额/框架/本地**：北京师范大学珠海校区光华苑家具 482.52 万（2027-01-13 09:30，珠海本地，专门面向中小企业，购标12-24至12-30需买标书300元）；鄂州2027家具开放式框架（生产厂家或唯一授权供应商）；中国地质大学武汉宿舍家具614.4万；昆山娄苑路高中家具及专用教室设备697.30万；旺苍教育局触控一体机398万。")
R.append("- **05杨炒锅**：备份后单事务回填 `v37_inquiry` **153 条（新增 31 / 更新 122）**，总数 **865→896**，web核验 **124→155**（进行中 111 / 已过期 44）；audit_log `BF-05-20261224-0840`。")
R.append("- **00验收**：三连重建 + `verify_nightcity.py` **39 项全 PASS**；HTTP 200；浏览器实读商机视图：**277 条**（库内170 + 联网核验107）、**5 条/5 户**（M1 0 / M2 5）、线索62条（线索层10不计）；鄂州/昆山/新余3条当日新增在最新匹配池，金额/截止/口径与台账一致。")
R.append("- **客户匹配**：新增 M2 0 条（不硬配）；保留 5 条/5 户（沧州博畅、哈尔滨合智、天津领先、武汉步步通、广州铭轩）；96 户底册 91 户无匹配证据。\n")

R.append("## 二、数据截止时间与中台基线")
R.append("- 数据截止时间：**%s**；中台快照 `%s`，生成时间 `%s`；本次扫描取数时刻 08:36，05 回填 08:40，重建 08:41。" % (meta["cutoff"], snap["meta"]["data_version"], snap["meta"]["generated_at"]))
R.append("- 2026-12 订单只读复核：JW %d 单/%.2f 万 + JD %d 单/%.2f 万 = **%d 单/%.2f 万**；完成 %.2f 万/在途 %.2f 万/取消 %.2f 万（12-23 晚间双源回填口径，本轮不重复取数）。" % (
    order_recheck["items"][0]["order_cnt"], order_recheck["items"][0]["amt"] / 10000,
    order_recheck["items"][1]["order_cnt"], order_recheck["items"][1]["amt"] / 10000,
    order_recheck["items"][2]["order_cnt"], order_recheck["items"][2]["amt"] / 10000,
    order_recheck["items"][2]["finished_amt"] / 10000, order_recheck["items"][2]["intransit_amt"] / 10000, order_recheck["items"][2]["canceled_amt"] / 10000))
R.append("- 商机库：`v37_inquiry` 总数 **%d**（web核验 %d，其中进行中 %d、已过期 %d）；页面公开标讯 **%d**（库内 %d + 联网 %d）、有效 %d、过期 %d、匹配 %d 条/%d 户、线索 %d 条不计。" % (
    scan["baseline"]["ops_db_v37_inquiry_total"], scan["baseline"]["web_inquiry_rows"], scan["baseline"]["web_in_progress"],
    scan["baseline"]["web_expired"], cal["public"], cal["existing"], cal["web"], cal["valid_total"], cal["expired_total"], cal["matched_items"], cal["matched_customers"], cal["leads"]))
R.append("- 已知缺口：`product_stats` 9 行停在 2026-11-29、`category_month` 25 行只到 2026-09，商品TOP/品类月度沿用旧聚合；`frontier.json` 169 条最新 2026-12-23 07:33，今日热点源 `热点_20261224.json` 尚未生成，01 前沿资讯未回写。以上列遗留/阻断项，不编造数据。\n")

R.append("## 三、当日必须推进事项（P1/P2/P3）与责任分工\n")
R.append("### P1｜有证据、可立即推进（当日/临期，仅内部核验）\n")
R.append("| 责任岗 | 事项 | 时限 | 状态 |")
R.append("|---|---|---|---|")
R.append("| 00杨炒饭 | 统筹晨扫闭环：审核01核源→05回填→三连重建→浏览器实读商机视图→三份md/HTML→Git推送 | 今日 | 重建/浏览器/归档已完成；Git见第八节 |")
R.append("| 01杨炒面 | 今日购标截止3条（青海/民航/昆明）先核文件可获取性；明日央采中国艺术研究院核账号+CA；逐条核29条在期资格门槛 | 今日至12-29 | 已入台账；准入待核 |")
R.append("| 02杨炒粉 | 5条保留M2补主体/历史SKU/CA/中小微/代理授权证据；29条新增已比对无新M2 | 今日 | 阻断：P-02权限未开 |")
R.append("| 03杨炒饼 | 29条在期做准入路径草案，重点今日购标3条+明日央采+珠海北师大/鄂州开放式框架/重庆五院纸品框架 | 今日 | 阻断：APR 0、P-01未批，零外联 |")
R.append("| 04杨炒蛋 | 12月双源订单口径只读复核（354单/278.65万）；29条在期新品目初筛 | 今日 | 已完成（只读） |")
R.append("| 05杨炒锅 | 备份 ops.db、回填 v37_inquiry 153条、audit_log 留痕、三连重建配合 | 今日08:40 | 已完成 |")
R.append("| 06杨炒勺 | 复算12月经营指标与11月基数（90.4%进度参照），沉淀滚动到期9条口径 | 今日 | 已完成 |")
R.append("")
R.append("### P2｜缺证据或权限（内部准备，不对外）")
R.append("- **02杨炒粉（阻断）**：P-02 客户主数据/外部研究权限未开通；复用 96 户底册复核，保留 M2 5 条/5 户，29 条新增无新 M2，91 户无匹配证据；解除条件：权限开通后补主体/资质/授权证据。")
R.append("- **03杨炒饼（阻断）**：APR 审批 0 条、P-01 授权未批；仅做内部准入待核标注，不对外联系、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合。")
R.append("- **01 阻断**：军队采购网/中央电子卖场本轮未取得新增可核验公告（需登录/验证码）；部分省级平台未逐省登录，以 CCGP 公开公告为主；G3 12月订单业务员字段为空，不按项目名推定个人归属，只留证。")
R.append("- **01 前沿资讯阻断**：`reports\\热点_20261224.json` 未生成，`frontier.json` 停在 12-23；`audit_screen_up.py` 因此判 01 未上屏（exit 3），其余六岗均上屏；待热点源落盘后按 `ingest_frontier.py --keep-days 90 --max 200`→重建→验收补，不复制旧闻。")
R.append("")
R.append("### P3｜长期培育/观察")
R.append("- 无匹配证据公告仅留档；2 条新过期/购标窗口已过仅作预算与规格参考；1 条非核心医疗3D打印机仅留证；线索 10 条不计商机；历史遗留含“购标窗口已过”备注的既有在期条目本轮不追溯移出，待专项治理。\n")

R.append("## 四、01杨炒面｜全国盘标讯采集与核源")
R.append("### 4.1 检索范围与数量")
R.append("- 平台：CCGP 地方分网+中央公告 5 栏目各18页；军队自采/中央电子卖场阻断未纳入。")
R.append("- 数量：去重 3,597 → 时间窗 >= 2026-12-17 共 2,523 → 关键词 296 → 未入账候选 252 → 主营/单位/金额筛 32 → 原文抓取 32/32 → 纳入 31（29 在期 + 2 过期/购标窗口已过），非核心留证 1。")
R.append("### 4.2 新增核验 29 条（按截止先后）\n")
R.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 类型 |")
R.append("|---|---|---|---|---:|---|---|")
for x in new_rows:
    R.append("| %s | %s | %s | %s | %s | %s | %s |" % (
        x["inq_id"], short(x["name"], 48), short(x["buyer"], 28), x["province"], "{:,.2f}".format(float(x.get("budget") or 0)), x.get("deadline", ""), x.get("deadline_type", "")))
R.append("")
R.append("### 4.3 新过期/购标窗口已过（2 条）与滚动到期（9 条）\n")
R.append("| 类别 | 编号 | 项目 | 截止 | 说明 |")
R.append("|---|---|---|---|---|")
for x in new_exp:
    R.append("| 新过期/窗口过 | %s | %s | %s | %s |" % (x["inq_id"], short(x["name"], 38), x.get("deadline", ""), short(x.get("remark", "").split("；")[-1], 60)))
for x in rolling:
    R.append("| 滚动到期 | %s | %s | %s | 截止已过/购标12-23关闭 |" % (x["inq_id"], short(x["name"], 38), x.get("deadline", "")))
R.append("")
R.append("- 非核心留证 1 条：新疆医科大学第一附属医院3D打印机（12.89万，医疗专用设备，非办公物资主营）。")
R.append("- 关键口径：p04/p05 奎屯公安处两标段（编号044/045，60万/30万，11:00/16:00）分列互注；p07 重庆五院复印纸与昨日 WEB-20261218-002 同项目号但新竞价号/13,040包/新限价，旧轮已滚动过期、本轮单列；p13 页面12-23发布但正文时间线10-30~11-09，按原文单列过期并标日期异常；p20 购标窗口仅12-23当日，按购标窗口已过单列；p23 获取文件时间仅12-30当日，按原文登记并标异常待核。\n")

R.append("## 五、05杨炒锅｜回填、数字对账与验收")
R.append("### 5.1 回填五步")
R.append("- **备份**：`%s`（%s 字节；SHA256 `%s`），不入 Git。" % (os.path.relpath(backfill["backup"], M), backfill["backup_bytes"], backfill["backup_sha256"]))
R.append("- **单事务回填**：`v37_inquiry` upsert **153 条（新增 31 / 更新 122）**，不删除存量行；`contact/phone` 不入库，仅 remark 留痕。")
R.append("- **实测三项**：`v37_inquiry` 行数 **%d→%d**（+31）；最新 web核验 `WEB-20261223-037`→`WEB-20261224-031`；web核验 **%d→%d**（进行中 91→111、已过期 33→44）；12 月订单只读复核未变。" % (
    backfill["before"]["v37_total"], backfill["after"]["v37_total"], backfill["before"]["web_total"], backfill["after"]["web_total"]))
R.append("- **audit_log**：`%s`（%s，05杨炒锅，2026-12-24 全国盘晨间商机台账回填）。" % (backfill["audit_log"]["record_id"], backfill["audit_log"]["changed_at"]))
R.append("- **产物**：`work\\20261224\\05\\backfill_summary_20261224.json`。\n")

R.append("### 5.2 台账与页面口径对账")
R.append("- 采集口径：既有在期 1 + 联网在期 %d = **%d 条**；过期单列 %d；线索 10 不计。" % (len(collect["web_collected"]), 1 + len(collect["web_collected"]), len(collect["web_expired"])))
R.append("- 页面口径：公开标讯 **%d 条**（库内 %d + 联网核验 %d）、有效 %d、过期 %d、已匹配 %d 条/%d 户（M1 0 / M2 5）。" % (
    cal["public"], cal["existing"], cal["web"], cal["valid_total"], cal["expired_total"], cal["matched_items"], cal["matched_customers"]))
R.append("- 差额：采集 110 与页面有效 108 相差 2 条，为 `inquiry_excluded_20261214.json` 中仍在期的历史 2 条被页面排除；页面公开 277=170+(109−2)，含库内过滤集 170（其中 169 条历史已过期），与采集口径不矛盾。\n")

R.append("### 5.3 三连重建与浏览器实读")
R.append("- `export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py`：**39 项全 PASS**（exit 0）。")
R.append("- HTTP：`http://127.0.0.1:8899/` 返回 200；标题「夜之城数据中台」；`LINK %s`、`SNAPSHOT %s`。" % (snap["meta"]["data_version"], snap["meta"]["generated_at"]))
R.append("- 浏览器实读商机视图（真浏览器，非HTTP 200）：公开标讯 277、库内170+联网107、已匹配5条/5户、M1 0/M2 5、线索62条（线索层10不计）；最新匹配池 Top12 含当日新增 **鄂州家具框架（预算0/372天）**、**昆山娄苑路（6,972,991/22天）**、**新余LED（560,000/21天）**，金额/截止/口径与台账一致；新过期贵州理工、荆州开发区高中未出现；5户客户分组名与截止均与台账一致，北京铭邦已剔除；1680与390无横向滚动、无 console/pageerror。")
R.append("- 文件时间：`ops.db`、`data\\snapshot.json`、`nightcity\\data\\fy.json`、`index.html` 写入时间均晚于 08:36 取数时间；验收证据 `work\\20261224\\00\\accept_page_20261224.json` 与截图 `accept_opp_20261224.png`。\n")

R.append("## 六、其余岗位当日产出")
R.append("- **02杨炒粉（阻断）**：`work\\20261224\\02\\画像核查_20261224.json`；P-02 权限未开通，复用 96 户底册完成匹配复核，无新 M2，保留 5 条/5 户，不补造画像。")
R.append("- **03杨炒饼（阻断）**：`work\\20261224\\03\\准入草稿_20261224.json`；APR 0、P-01 未批，零外联，仅内部准入路径标注12条重点。")
R.append("- **04杨炒蛋**：`work\\20261224\\04\\order_recheck_20261224.json`；12 月双源订单只读复核，JW+JD 与 backend_monthly 一致；29 条新品目初筛，供货能力待 P-03。")
R.append("- **06杨炒勺**：`work\\20261224\\06\\经营复算_20261224.json`；12 月 %d 单/%.2f 万，为 11 月的 %.1f%%（进度参照，不报达成率）；过期标讯 44 条。" % (
    analysis["items"][0]["value"], analysis["items"][1]["value"] / 10000, analysis["vs_nov"]["dec_amt_ratio_pct"]))
R.append("- **七岗任务卡**已写入 `agent_tasks`（TASK-00..06-20261224-0830）；00/01/04/05/06 已完成，02/03 阻断。\n")

R.append("## 七、各 Agent 当日工作明细\n")
R.append("| Agent | 当日工作 | 交付物 | 状态 |")
R.append("|---|---|---|---|")
R.append("| 00杨炒饭 | 编排晨扫全链路；审核01核源；跑三连重建与 verify；浏览器实读商机视图；生成三份md与HTML预览；Git提交推送 | `reports\\晨间扫描_20261224.md`、`reports\\商机更新_20261224.md`、`reports\\01_标讯台账_20261224.md`、`work\\20261224\\00\\scan_summary_20261224.json`、`accept_page_20261224.json` | 已完成（Git见回执） |")
R.append("| 01杨炒面 | 全国盘 CCGP 5栏目扫描；回原文核32页；新增在期29、新过期/窗口2、滚动到期9、非核心1；线索10不计；匹配底稿 | `data\\inquiry_collect_20261224.json`、`data\\public_bid_ledger_20261224.json`、`data\\cust_inq_match_20261224.json`、`work\\20261224\\01\\staging_tenders.json` | 已完成（可投0，准入待核）；前沿资讯待热点源 |")
R.append("| 02杨炒粉 | 复用96户底册核对29条在期新增；新增M2 0、保留5条/5户、91户无证据；剔除北京铭邦过期匹配 | `work\\20261224\\02\\画像核查_20261224.json` | 阻断：P-02权限未开通 |")
R.append("| 03杨炒饼 | 29条在期准入路径标注，重点12条（今日购标3条、明日央采1条、珠海/鄂州框架/重庆纸品等）；零外联 | `work\\20261224\\03\\准入草稿_20261224.json` | 阻断：APR 0、P-01未批 |")
R.append("| 04杨炒蛋 | 12月双源订单口径只读复核（JW120+JD234=354单）；29条在期品目初筛 | `work\\20261224\\04\\order_recheck_20261224.json` | 已完成（只读） |")
R.append("| 05杨炒锅 | 备份ops.db；单事务回填v37_inquiry 153条（新增31/更新122）；实测三项；audit_log | `work\\20261224\\05\\backfill_summary_20261224.json`、`data\\backups\\ops.db.bak_20261224_084026`（不入库） | 已完成 |")
R.append("| 06杨炒勺 | 12月经营指标复算、11月基数对比、滚动过期9条口径 | `work\\20261224\\06\\经营复算_20261224.json` | 已完成 |")
R.append("")

R.append("## 八、Git 同步")
R.append("- 仓库 `D:\\makeleagreatagain`，远端 `https://github.com/friedriceyang/make-lea-great-again.git`，分支 main；显式 add 当日回流产物，禁 `git add -A`；推送走本机实际监听代理 `127.0.0.1:7897`；推送前 fetch，有新提交先 rebase，不强推。")
R.append("- 入库范围：`index.html`、`reports\\中台V3.4_20261215.html`（构建产物）、`nightcity\\dist\\index.html`、`nightcity\\data\\fy.json`、`nightcity\\data\\snapshot.json`、`data\\snapshot.json`、`reports\\晨间扫描_20261224.md/.html`、`reports\\商机更新_20261224.md`、`reports\\01_标讯台账_20261224.md`、`data\\inquiry_collect_20261224.json`、`data\\public_bid_ledger_20261224.json`、`data\\cust_inq_match_20261224.json`、`work\\20261224\\` 下脚本/日志/任务产物；`ops.db`、备份、BI截图按 `.gitignore` 不入库。")
R.append("- 提交与推送结果见执行回执（`git status -sb` 与 origin/main 同步）。\n")

R.append("## 九、阻断与待核（不谎报完成）")
R.append("- 军队采购网/中央电子卖场：需登录/验证码，本轮未取得新增可核验公告；不编造、不补条数；部分省级平台未逐省登录，以CCGP原文为准。")
R.append("- 02/03 岗位阻断：P-02 客户主数据权限未开通；APR 0 条、P-01 授权未批；零外联、零报价、不承诺。")
R.append("- 01 前沿资讯未上屏：今日 `热点_20261224.json` 尚未生成，`frontier.json` 169条停在12-23 07:33；`audit_screen_up.py` exit 3 仅因01此项；不复制旧闻，待源落盘后补回写/重建/验收。")
R.append("- 今日购标截止3条（青海/民航/昆明）与明日央采1条（中国艺术研究院）：若无法及时取得文件/账号/CA，按阻断处理，不谎报可投；已过时点后续滚动到期。")
R.append("- 公告/正文异常：p13 发布时间与正文时间线冲突、p20 购标窗口仅12-23当日、p19 概览预算栏异常、p23 获取文件仅12-30当日，均按原文留证标待核/单列，不自行改写。")
R.append("- G3 12月订单业务员字段为空：不按项目名推定个人归属，个人业绩查询作阻断留证。\n")

R.append("## 十、留痕与复现")
R.append("- 01：`work\\20261224\\01\\ccgp_scan_20261224.py`、`fetch_candidates_20261224.py`、`pages\\p01..p32_*.txt`、`pages\\fetch_index.json`、`build_inquiry_20261224.py`。")
R.append("- 05：`work\\20261224\\05\\backfill_inquiry_20261224.py`、`backfill_summary_20261224.json`。")
R.append("- 00：`work\\20261224\\00\\make_outputs_20261224.py`、`verify_page_20261224.py`、`write_reports_20261224.py`、`scan_summary_20261224.json`、`accept_page_20261224.json`、`accept_opp_20261224.png`。")
R.append("- 复现：`python work\\20261224\\01\\build_inquiry_20261224.py` → `python work\\20261224\\05\\backfill_inquiry_20261224.py` → `python scripts\\export_snapshot.py` → `python scripts\\build_nightcity.py` → `python scripts\\build_edit.py` → `python scripts\\verify_nightcity.py`；报告 HTML 用 `python scripts\\render_report_html.py --date 20261224`。")
open(os.path.join(REP, "晨间扫描_20261224.md"), "w", encoding="utf-8", newline="\n").write("\n".join(R) + "\n")

# 把浏览器验收摘要写入 scan_summary
scan["browser_accept"] = {"passed": accept["passed"], "checks": len(accept["checks"]), "failed": accept["failed_checks"],
                          "public": 277, "web": 107, "matched_items": 5, "matched_customers": 5,
                          "artifact": os.path.join(M, "work", "20261224", "00", "accept_page_20261224.json")}
json.dump(scan, open(os.path.join(M, "work", "20261224", "00", "scan_summary_20261224.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print("written", "01_标讯台账_20261224.md", "商机更新_20261224.md", "晨间扫描_20261224.md")