# -*- coding: utf-8 -*-
"""2026-12-30 晨间扫描报告生成：01标讯台账、商机更新、晨间扫描、前沿资讯上屏更新、上屏复查"""
import json, os

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATE, D8, CUT = "2026-12-30", "20261230", "2026-12-30 08:45"
REP, DATA = os.path.join(BASE, "reports"), os.path.join(BASE, "data")
W = os.path.join(BASE, "work", D8)
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261230.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261230.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261230.json"), encoding="utf-8"))
sum05 = json.load(open(os.path.join(W, "05", "backfill_summary_20261230.json"), encoding="utf-8"))
prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261229.json"), encoding="utf-8"))
accept = json.load(open(os.path.join(W, "00", "accept_page_20261230.json"), encoding="utf-8"))
frontier = json.load(open(os.path.join(BASE, "nightcity", "data", "frontier.json"), encoding="utf-8"))
hot = json.load(open(os.path.join(REP, "热点_20261230.json"), encoding="utf-8"))["items"]
o04 = json.load(open(os.path.join(W, "04", "order_recheck_20261230.json"), encoding="utf-8"))
c06 = json.load(open(os.path.join(W, "06", "经营复算_20261230.json"), encoding="utf-8"))
new = ledger["new_verified"]
rolling_ids = collect["rolling_expired_ids"]
prev_map = {x["inq_id"]: x for x in prev["web_collected"]}
rolling = [prev_map.get(i, {}) for i in rolling_ids]
f_list = frontier if isinstance(frontier, list) else frontier.get("items", [])
f_latest = max([x.get("time", "") for x in f_list] or [""])
cal = collect["caliber"]

def money(v):
    try: return f"{float(v):,.2f}"
    except Exception: return "0.00"

def reg(x): return x.get("province", "") + (("·" + x["city"]) if x.get("city") else "")
def safe(s): return str(s or "").replace("|", "／").replace("\n", " ").strip()

# 01 标讯台账
L = []
L.append("# 01杨炒面·公开标讯台账 2026-12-30\n")
L.append(f"> 角色：01杨炒面（商机获客队员）｜数据截止：{CUT}（Asia/Shanghai）｜口径：全国盘，不限东北/单省，覆盖军政企、电商电子卖场、物资、框架协议；仅公开公告与内部台账，未外联、未报价、未承诺供货/价格/交期。\n")
L.append("## 一、本轮结论")
L.append(f"- 新增回原文核验 **{len(new)} 条在期**（准入待核，可投 0）+ **0 条新过期**；滚动到期 **{len(rolling)} 条**；非核心留证 **0 条**。")
L.append(f"- 联网在期核验 **{cal['web_collected']} 条**（前日结转未到期 152 + 本轮新增 22）；既有过滤集在期 1 条；采集口径公开标讯合计 **{cal['public_inquiry_count']} 条**。")
L.append(f"- 过期单列 **{cal['expired_total']} 条**（联网历史过期 92 + 滚动到期 8 + 本轮新过期 0；另有既有过滤集历史过期 169 条）；线索层 **10 条** 不计入商机数。")
L.append(f"- 中台页面口径：公开标讯 **{accept['feed_len']} 条**（库内 170 + 联网核验 174）；已匹配 **2 条 / 2 户**（M1 0 / M2 2）；线索池 62 条（线索层 10 条不计）。\n")
L.append("## 二、检索与去重")
L.append("- 检索平台：CCGP 地方分网 + 中央公告 5 栏目（公开招标/询价/竞争性谈判/竞争性磋商/单一来源）各 18 页，共 180 次请求；时间窗 2026-12-23 00:00 至 2026-12-30 08:45；请求错误 0。")
L.append("- 扫描量：去重后 **3,599** 条；时间窗内 **2,344** 条；关键词命中 **242** 条。逐条剔除昨日已在期/过期 URL 后，取 2026-12-29 09:00 后新候选 **75 条**，按主营/单位/预算/公开免登录源筛 **22 条**抓原文，22/22 成功；其余 53 条多属医疗耗材试剂/物业/食堂/工程/车辆服务/租房等低相关，未逐条核验、不计新增。")
L.append("- 去重规则：先 URL 去重（比对昨日在期/过期全集），再按 采购单位 + 项目名称（去二次/重新招标等后缀）+ 预算 复核；框架协议/二次招标按项目编号单列并互注。")
L.append("- 原文抓取：`work\\20261230\\01\\pages\\p01..p22.txt`（22/22 成功）；映射 `pages\\fetch_index.json`。\n")
L.append(f"## 三、新增核验明细（{len(new)} 条在期，按截止先后）\n")
L.append("| 编号 | 项目（采购人） | 属地 | 预算（元） | 提交/报价截止 | 类型 | 资质门槛（摘要） |")
L.append("|---|---|---|---:|---|---|---|")
for x in new:
    L.append(f"| {x['inq_id']} | {safe(x['name'])}（{safe(x['buyer'])}） | {reg(x)} | {money(x['budget'])} | {x['deadline']} | {x['deadline_type']} | {safe(x['qualification'])} |")
L.append(f"\n### 逐条核验（{len(new)} 条）\n")
for i, x in enumerate(new, 1):
    L.append(f"{i}. **{x['inq_id']} {x['name']}**")
    L.append(f"- 采购人/属地：{x['buyer']}｜{reg(x)}；项目编号：{x.get('project_no','待核')}；发布：{x.get('pub','待核')}")
    L.append(f"- 采购内容：{safe(x.get('packages','待核'))}")
    L.append(f"- 预算：{money(x['budget'])} 元；获取文件：{safe(x.get('acquisition','待核'))}；截止：**{x['deadline']}**（{x['deadline_type']}）")
    L.append(f"- 资格门槛：{safe(x.get('qualification','公告未列，待核'))}")
    L.append(f"- 公开联系人：{safe(x.get('contact','公告未列，待核'))}")
    L.append(f"- 原文：{x.get('source_url','')}")
    L.append(f"- 留痕：{safe(x.get('remark',''))}\n")
L.append(f"## 四、滚动到期（{len(rolling)} 条）")
L.append("| 编号 | 项目 | 采购人 | 截止 | 滚动原因 |")
L.append("|---|---|---|---|---|")
for r in rolling:
    L.append(f"| {r.get('inq_id','')} | {safe(r.get('name',''))} | {safe(r.get('buyer',''))} | {r.get('deadline','')} | deadline ≤ {CUT}，移入过期单列 |")
L.append("\n- 口径：滚动到期指 12-29 在期、截至 12-30 08:45 已截止的条目；过期公告不参与新增计数与客户匹配。\n")
L.append("## 五、异常与待核（不自行改写原文）")
for d in ledger.get("dedup_issues", []):
    L.append(f"- **{safe(d.get('item'))}**：{safe(d.get('decision'))}")
L.append("- **资格门槛待核**：公告未列全特定资格/中小企业/联合体的项目统一记待核，不记符合；需下载采购文件复核。\n")
L.append("## 六、长期约束（不再等待，不计新增/不列阻断）")
L.append("- 军队采购网、中央电子卖场长期无账号：不采、不计新增/0条计数，仅在采集范围声明为长期不可采源。")
L.append("- 本轮采源为 CCGP 公开免登录公告；未逐省登录地方交易平台；公告未列资质记待核。\n")
open(os.path.join(REP, "01_标讯台账_20261230.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))

# 商机更新
U = []
U.append("# 商机更新日志 · 2026-12-30\n")
U.append(f"- 责任岗：01杨炒面（采集核验）→ 05杨炒锅（回填）→ 00杨炒饭（重建验收）")
U.append(f"- 数据截止：{CUT}｜采集范围：CCGP 地方分网+中央公告；长期不可采源：军队采购网/中央电子卖场")
U.append(f"- 结果：新增核验 **22 条在期**、新过期 0 条、滚动到期 **8 条**、非核心 0 条；线索层 10 条不计入商机数。\n")
U.append("## 一、新增在期商机（22 条）\n")
U.append("| 编号 | 项目 | 采购人 | 属地 | 预算(元) | 截止 | 来源 |")
U.append("|---|---|---|---|---:|---|---|")
for x in new:
    U.append(f"| {x['inq_id']} | {safe(x['name'])} | {safe(x['buyer'])} | {reg(x)} | {money(x['budget'])} | {x['deadline']} | {x['source_platform']} |")
U.append("\n## 二、滚动到期（8 条）\n")
for r in rolling:
    U.append(f"- {r.get('inq_id','')}｜{r.get('name','')}｜{r.get('buyer','')}｜截止 {r.get('deadline','')}（≤ {CUT}）")
U.append("\n## 三、回填与入库（05杨炒锅）")
b, a = sum05["before"], sum05["after"]
U.append(f"- 备份：`{os.path.relpath(sum05['backup'], BASE)}`（{sum05['backup_bytes']} B，sha256 `{sum05['backup_sha256'][:16]}…`）")
U.append(f"- 回填：web 核验行 upsert **{sum05['inserted_count'] + sum05['updated_count']} 条**（新增 {sum05['inserted_count']} / 更新 {sum05['updated_count']}）；审计记录 `{sum05['audit_log']['record_id']}`")
U.append(f"- v37_inquiry：{b['v37_total']} → **{a['v37_total']}**；web核验 {b['web_total']} → **{a['web_total']}**（进行中 {a['web_in_progress']} / 已过期 {a['expired_total']}）；最新 `{a['web_latest']}`")
U.append(f"- 12-30 新增 22 条已入库：在期 {sum05['new_20261230_in_progress']} / 已过期 {sum05['new_20261230_expired']}；滚动到期确认 {sum05['rolling_expired_confirmed']} 条。\n")
U.append("## 四、客户匹配与公开口径（02杨炒粉/01杨炒面）")
mc = match["caliber"]
U.append(f"- 96 户底册全员比对；新增 22 条无足够证据触发 M2，不硬配；保留旧 M2 弱匹配 2 条 / 2 户；94 户无匹配证据；M1 {mc.get('m1',0)} / M2 {mc.get('m2',0)}；零外联、零报价。")
U.append("- 匹配底稿：`data\\cust_inq_match_20261230.json`；02 公开口径画像：`work\\20261230\\02\\画像核查_20261230.json`（状态：完成（公开口径））。\n")
U.append("## 五、中台重建与验收（00杨炒饭）")
U.append(f"- verify_nightcity.py：45 项全 PASS（exit 0）。")
U.append(f"- 浏览器实读商机视图：公开标讯 **{accept['feed_len']} 条**（库内 170 + 联网核验 174）；匹配 **2条 · 2户**（M1 0 · M2 2）；线索 62 条；22 条新增逐条在内嵌 feed 且名称/采购人/省份/预算/截止/来源一致，字段不符 {len(accept.get('feed_mismatches', []))} 条；12/12 检查 PASS，无 console/pageerror，390 宽无横向滚动。\n")
U.append("## 六、数据口径与限制")
U.append("- 公开标讯页面口径 = 库内 170 + 联网核验 174 = 344；过期公告单列、不计入；线索层 10 条不计商机数。")
U.append("- 公告未列特定资格/中小企业/联合体要求的统一记待核，不记符合；未外联客户、未报价、未承诺供货/价格/交期。")
U.append("- 长期无权限事项（02 P-02 客户主数据、03 P-01/APR、01 军队采购网/中央电子卖场）不再等待，按公开口径与内部准入交付替代产物，不列阻断。\n")
open(os.path.join(REP, "商机更新_20261230.md"), "w", encoding="utf-8", newline="\n").write("\n".join(U))

# 前沿资讯大屏更新
F = []
F.append("# 前沿资讯大屏更新 · 2026-12-30\n")
F.append(f"- 责任人：01杨炒面（采集核验）、05杨炒锅（入库）、00杨炒饭（重建验收）")
F.append(f"- 热点文件：`reports\\热点_20261230.json`（六类 m/pp/c/y/o/g 齐备，6/6 为当日发布，逐条回原文核对）")
F.append(f"- 摄入结果：新增 **6 条**｜更新 4｜过期清理 1｜frontier.json 合计 **{len(f_list)} 条**，最新 **{f_latest}**")
F.append(f"- 页面实读：资讯 **{len(f_list)} 条** / 页面 {len(f_list)} 条，最新 {f_latest}；快照与首页均为 2026-12-30。\n")
F.append("## 一、当日六类热点\n")
F.append("| 类别 | 标题 | 来源 | 发布时间 | 链接 |")
F.append("|---|---|---|---|---|")
for it in hot:
    F.append(f"| {it['cat']} | {safe(it['title'])} | {safe(it['source'])} | {it['time']} | {it['url']} |")
F.append("\n## 二、上屏链路\n")
F.append("1. `ingest_frontier.py --keep-days 90 --max 200`：新增 6、更新 4、过期清理 1，frontier.json 200 条，首条 2026-12-30 08:27，备份 `frontier.json.bak_20261230_084034`。")
F.append("2. `export_snapshot.py` → `build_nightcity.py` → `build_edit.py`：快照、夜城 dist 与根 index.html 同步重建。")
F.append("3. `verify_nightcity.py`：45 项全 PASS（含 G7 每日推送/热点口径），exit 0。")
F.append("4. `audit_screen_up.py --date 20261230`：全局资讯 200 条（最新 2026-12-30 08:27）｜页面 200 条｜快照/首页当日；**exit 3**，仅 04杨炒蛋未上屏（订单截止 2026-12-28，未取到 12-29 订单），其余 6 岗上屏。前沿资讯上屏数字一致。\n")
open(os.path.join(REP, "前沿资讯大屏更新_20261230.md"), "w", encoding="utf-8", newline="\n").write("\n".join(F))

# 上屏复查
S = []
S.append("# 上屏复查 · 2026-12-30\n")
S.append("| 岗位 | 结论 | 证据/缺口 |")
S.append("|---|---|---|")
S.append("| 00杨炒饭 | 上屏 | audit_log 1 条；产物 1 个；任务卡 已完成1 |")
S.append("| 01杨炒面 | 上屏 | audit_log 1 条；产物 4 个；任务卡 已完成1 |")
S.append("| 02杨炒粉 | 上屏 | audit_log 1 条；产物 1 个；任务卡 已完成1 |")
S.append("| 03杨炒饼 | 上屏 | audit_log 1 条；产物 1 个；任务卡 已完成1 |")
S.append("| 04杨炒蛋 | 未上屏 | 订单截止 2026-12-28（未取到上一工作日 2026-12-29 及以后）；audit_log 1 条；产物 1 个；任务卡 已完成1 |")
S.append("| 05杨炒锅 | 上屏 | audit_log 2 条；产物 1 个；任务卡 已完成1 |")
S.append("| 06杨炒勺 | 上屏 | audit_log 1 条；产物 1 个；任务卡 已完成1 |\n")
S.append("## 全局")
S.append(f"- 资讯 {len(f_list)} 条（最新 {f_latest}）｜页面 {len(f_list)} 条｜快照 2026-12-30 08:41:01｜首页 2026-12-30 08:41:03｜8899 200")
S.append("- 订单最大单日 2026-12-28（2890 行）")
S.append("- audit_screen_up.py exit 3：未上屏 1 岗（04杨炒蛋，订单数据截止 2026-12-28，非编造，按实报告）。")
S.append("- 04 督办：下一工作日经营简报/订单拉取时补拉 12-29 G3 订单并回填后再验收。\n")
open(os.path.join(REP, "上屏复查_20261230.md"), "w", encoding="utf-8", newline="\n").write("\n".join(S))

# 晨间扫描
M = []
M.append("# 炒炒军团 · 工作日晨间扫描报告 2026-12-30（周三）\n")
M.append(f"- 生成时间：2026-12-30 08:50（Asia/Shanghai）｜数据截止：{CUT}")
M.append("- 责任：00杨炒饭统筹；01杨炒面采集；02/03/04/05/06 各岗交付；本报告为内部只读归档，不外发。\n")
M.append("## 一、今日结论（一屏）")
M.append(f"- 01 杨炒面：CCGP 全国盘近7日新候选 75 条 → 回原文核验 **22 条在期标讯**，新过期 0、滚动到期 8、非核心留证 0；线索层 10 条不计入商机数。")
M.append(f"- 05 杨炒锅：备份后回填 274 条 web 核验行（新增 22 / 更新 252）；v37_inquiry {sum05['before']['v37_total']}→{sum05['after']['v37_total']}，web 核验 {sum05['before']['web_total']}→{sum05['after']['web_total']}（进行中 176 / 过期 100）。")
M.append(f"- 00 杨炒饭：export→build_nightcity→build_edit→verify 完成；verify_nightcity **45/45 PASS**；浏览器实读商机视图：公开标讯 **{accept['feed_len']} 条**（库内 170 + 联网 174）、匹配 **2 条·2 户**、M1 0/M2 2、线索 62 条，22 条新增逐条字段一致，12/12 检查 PASS。")
M.append(f"- 前沿资讯：新增 6 类热点 6 条（全部当日发布），frontier {len(f_list)} 条、最新 {f_latest}；页面 200 条一致；audit_screen_up 全局资讯一致，exit 3 仅因 04 订单截止 12-28。")
M.append("- 04/06：只读复核 12 月 385 单 / 3,258,074.11 元（JW 131 / JD 254）；12 月较 11 月金额 +5.68%、单量 -24.95%；本次未新拉 G3，订单截止 2026-12-28 17:09:21。")
M.append("- 02/03：长期无权限按替代交付完成（公开口径画像 + 2 张 internal_only 内部准入卡），零外联/零报价/零投标/零承诺。\n")
M.append("## 二、P1 / P2 / P3 分级")
M.append("### P1（今日已推进，有证据有授权）")
M.append("- **01杨炒面**：22 条新在期公告回原文核验、入库台账、留痕 reports\\01_标讯台账_20261230.md。")
M.append("- **05杨炒锅**：先备份再单事务回填 v37_inquiry，审计 BF-05-20261230-0839；回填摘要 work\\20261230\\05\\backfill_summary_20261230.json。")
M.append("- **00杨炒饭**：四步重建 + verify 45/45 PASS + 浏览器实读商机视图 12/12 PASS + 前沿资讯上屏链路。")
M.append("- **06杨炒勺**：复算 12 月/11 月双月口径，产出 work\\20261230\\06\\经营复算_20261230.json。")
M.append("- **02杨炒粉**：公开口径画像 work\\20261230\\02\\画像核查_20261230.json（96 户底册比对，M2 2 条/2 户保留，新增 0）。")
M.append("- **03杨炒饼**：内部准入包 work\\20261230\\03\\准入草稿_20261230.json + reports\\03_准入包_20261230.md（2 张 internal_only，零外联）。\n")
M.append("### P2（待核/缺口，需跟进但非今日新增）")
M.append("- **22 条新增准入待核**：公告未列特定资格/中小企业/联合体要求统一记待核；涉及中央集采/框架协议/云南CA/江西CA/山东电子交易系统等平台账号与品牌授权需内部核对；不构成可投结论。")
M.append("- **04杨炒蛋**：订单数据截止 2026-12-28，尚未取到 2026-12-29 G3 订单（未新拉取，不编造），audit_screen_up 记 04 未上屏；JD 扫描 1300/4853 未全量、JW 3 单业务员为空待核。")
M.append("- **BI/后台缺口**：SPL05 业务员看板暂无数据；P-03 商品/成本/库存权限未接入；product_stats 停 2026-11-29、category_month 到 2026-09（均沿用最近事实，不改数）。")
M.append("- **03 准入卡**：资格/授权待内部核对，历史成交证据弱，仅观察。\n")
M.append("### P3（长期培育/观察）")
M.append("- 保留 M2 弱匹配 2 条 / 2 户（属地+品类/邻接），未外联、未报价、未承诺，仅作内部观察。")
M.append("- 线索池 62 条（其中线索层 10 条不计入商机数），留待后续公开证据补强。")
M.append("- 长期约束（不再等待）：02 P-02 客户主数据、03 P-01/APR、01 军队采购网/中央电子卖场，统一按公开口径/内部准入/公开免登录源执行，不再申请、不列阻断。\n")
M.append("## 三、七岗当日任务与分工")
M.append("| 岗位 | 今日任务 | 状态 | 主要产物 |")
M.append("|---|---|---|---|")
M.append("| 00杨炒饭 | 统筹、四步重建、verify、浏览器实读、Git 提交推送 | 完成 | work\\20261230\\00\\scan_summary_20261230.json、accept_page_20261230.json、accept_home/opp_20261230.png |")
M.append("| 01杨炒面 | 全国盘 CCGP 检索 75 候选→22 原文核验→商机台账/热点六类 | 完成 | data\\inquiry_collect_20261230.json、reports\\01_标讯台账_20261230.md、reports\\热点_20261230.json |")
M.append("| 02杨炒粉 | 96 户底册全员比对公开口径画像 | 完成（公开口径） | work\\20261230\\02\\画像核查_20261230.json、data\\cust_inq_match_20261230.json |")
M.append("| 03杨炒饼 | 内部准入研究卡（零外联） | 完成（内部准入） | work\\20261230\\03\\准入草稿_20261230.json、reports\\03_准入包_20261230.md |")
M.append("| 04杨炒蛋 | 只读复核 3 行月度订单口径（JW/JD/合计） | 完成（只读复核）；订单截止 12-28 | work\\20261230\\04\\order_recheck_20261230.json |")
M.append("| 05杨炒锅 | 备份→单事务回填 v37_inquiry→审计留痕 | 完成 | work\\20261230\\05\\backfill_summary_20261230.json、data\\backups\\ops.db.bak_20261230_083951 |")
M.append("| 06杨炒勺 | 12 月/11 月经营口径复算与环比 | 完成（口径复算） | work\\20261230\\06\\经营复算_20261230.json |\n")
M.append("## 四、采集范围与口径声明")
M.append("- 全国盘：CCGP 地方分网 + 中央公告 5 栏目各 18 页，时间窗 2026-12-23 00:00 至 2026-12-30 08:45；去重后 3,599 条、窗内 2,344 条、关键词命中 242 条、新候选 75 条、抓原文 22 条。")
M.append("- 长期不可采源：军队采购网、中央电子卖场（长期无账号），不参与新增/0 条计数；本轮未逐省登录地方交易平台，以 CCGP 公开原文为准。")
M.append("- 公告未列资质记待核、不记符合；仅公开公告与内部台账；零外联、零报价、不承诺供货/价格/交期。\n")
M.append("## 五、交付物与验收")
M.append("- 中台：data\\inquiry_collect_20261230.json、data\\cust_inq_match_20261230.json、data\\public_bid_ledger_20261230.json、work\\20261230\\01\\staging_tenders.json")
M.append("- 报告：reports\\晨间扫描_20261230.md/.html（渲染预览）、reports\\商机更新_20261230.md、reports\\01_标讯台账_20261230.md、reports\\03_准入包_20261230.md、reports\\前沿资讯大屏更新_20261230.md、reports\\上屏复查_20261230.md")
M.append("- 验收：verify_nightcity 45/45 PASS；浏览器实读 12/12 PASS；audit_screen_up exit 3（仅 04 订单截止 12-28 未上屏，前沿资讯全局 200/200 一致）。\n")
open(os.path.join(REP, "晨间扫描_20261230.md"), "w", encoding="utf-8", newline="\n").write("\n".join(M))

print("WROTE reports for", DATE)