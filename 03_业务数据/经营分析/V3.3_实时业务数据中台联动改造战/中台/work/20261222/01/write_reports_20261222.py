# -*- coding: utf-8 -*-
import json, os
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA, REP = os.path.join(BASE, "data"), os.path.join(BASE, "reports")
DATE = "20261222"
led = json.load(open(os.path.join(DATA, f"public_bid_ledger_{DATE}.json"), encoding="utf-8"))
col = json.load(open(os.path.join(DATA, f"inquiry_collect_{DATE}.json"), encoding="utf-8"))
mat = json.load(open(os.path.join(DATA, f"cust_inq_match_{DATE}.json"), encoding="utf-8"))

def esc(s):
    return str(s).replace("|", "｜").replace("\n", " ")

def money(v):
    v = float(v or 0)
    if v <= 0:
        return "0（框架无总预算）"
    return f"{v:,.0f}"

lines = []
lines.append("# 01杨炒面·公开标讯台账 2026-12-22")
lines.append("")
lines.append("> 角色：01杨炒面（商机获客队员）｜数据截止：2026-12-22 08:41（Asia/Shanghai）｜口径：全国盘，不限东北/单省，覆盖军政企、电商电子卖场、物资、框架协议；仅公开公告与内部台账，未外联、未报价、未承诺供货/价格/交期。")
lines.append("")
lines.append("## 一、本轮结论")
lines.append(f"- 新增回原文核验 **{len(led['new_verified'])} 条**（全部在期、准入待核，可投 0）。")
lines.append(f"- 联网在期核验 **{len(col['web_collected'])} 条**（前日结转未到期 45 条 + 本轮新增 {len(led['new_verified'])} 条）；既有过滤集在期 1 条，公开标讯合计 **{col['caliber']['public_inquiry_count']} 条**。")
lines.append(f"- 过期单列 **{len(col['web_expired'])} 条**（历史 16 + 本轮滚动到期 3）；线索层 **{len(col['web_leads'])} 条** 不计入商机数。")
lines.append("- 本轮可投 0：所有新增项目均仅完成原文核对，采购准入、CA/平台注册、在售/授权、中小微声明等门槛均待核，不记符合。")
lines.append("- 中台页面口径：按 `inquiry_excluded_20261214.json` 排除 3 条历史不可核验公告后，页面公开标讯 233 条（库内 170 + 联网核验 63）、有效 64 条；采集台账 67 与页面 233 的差额见《商机更新_20261222.md》第六节，有据可查。")
lines.append("")
lines.append("## 二、新增核验明细（21 条）")
lines.append("")
lines.append("| 编号 | 项目（采购人） | 属地 | 预算（元） | 提交/报价截止 | 获取文件窗口 |")
lines.append("|---|---|---|---:|---|---|")
for x in led["new_verified"]:
    lines.append(f"| {esc(x['key'])} | {esc(x['project_name'])}（{esc(x['buyer'])}） | {esc(x['province'])}·{esc(x['city'])} | {esc(x['budget_cny'].replace(' 元',''))} | {esc(x['bid_deadline'])} | {esc(x['file_acquisition_window'])} |")
lines.append("")
lines.append("### 逐条核验")
lines.append("")
for i, x in enumerate(led["new_verified"], 1):
    url = x["url"]
    lines.append(f"{i}. **{x['key']} {x['project_name']}**")
    lines.append(f"   - 采购人/属地：{x['buyer']}｜{x['province']}·{x['city']}；项目编号：`{x['project_no']}`；发布：{x['published_at']}")
    lines.append(f"   - 采购内容：{x['packages']}；预算：{x['budget_cny']}")
    lines.append(f"   - 获取文件：{x['file_acquisition_window']}；截止：**{x['bid_deadline']}**")
    lines.append(f"   - 资格门槛：{x['qualification']}；公开联系人：{x['contact']}")
    lines.append(f"   - 原文：{url}")
    lines.append(f"   - 留痕：{x['remark']}")
lines.append("")
lines.append("## 三、本轮滚动到期（3 条，单列不计在期）")
lines.append("")
lines.append("| 编号 | 项目 | 采购人 | 截止 | 处理 |")
lines.append("|---|---|---|---|---|")
for x in col["web_expired"]:
    if x["inq_id"] in col["caliber"]["rolling_expired_ids"]:
        lines.append(f"| {esc(x['inq_id'])} | {esc(x['name'])} | {esc(x['buyer'])} | {esc(x['deadline'])} | 2026-12-22 08:41 滚动到期，移入过期单列 |")
lines.append("")
lines.append("## 四、线索层（10 条，不计入商机数）")
lines.append("")
lines.append("| 编号 | 名称 | 采购人 | 截止 | 层级/说明 |")
lines.append("|---|---|---|---|---|")
for x in col["web_leads"]:
    lines.append(f"| {esc(x.get('inq_id',''))} | {esc(x.get('name',''))} | {esc(x.get('buyer',''))} | {esc(x.get('deadline','未列'))} | {esc(x.get('verify_state','线索'))}｜{esc(x.get('remark',''))[:80]} |")
lines.append("")
lines.append("## 五、筛选、去重与排除留痕")
lines.append("")
for s in led["dedup_issues"]:
    lines.append(f"- {s}")
lines.append("")
lines.append("## 六、待核与阻断")
lines.append("")
for s in led["blocked"]:
    lines.append(f"- {s}")
lines.append("")
lines.append("## 七、检索轮次")
lines.append("")
for s in led["search_rounds"]:
    lines.append(f"- {s}")
lines.append("")
open(os.path.join(REP, f"01_标讯台账_{DATE}.md"), "w", encoding="utf-8").write("\n".join(lines))

# 商机更新日志
u = []
u.append("# 商机更新日志 2026-12-22")
u.append("")
u.append("> 角色：01杨炒面（商机获客队员）｜数据截止：2026-12-22 08:41｜范围：全国盘公开采购公告、询比、框架协议/集采通知｜仅公开公告与内部台账，未外联、未报价、未承诺。")
u.append("")
u.append("## 一、数量变化")
u.append("")
u.append("| 指标 | 12-21 | 12-22 | 变化 |")
u.append("|---|---:|---:|---:|")
u.append(f"| 公开标讯（既有在期 1 + 联网在期） | 49 | {col['caliber']['public_inquiry_count']} | +{col['caliber']['public_inquiry_count']-49} |")
u.append(f"| 联网在期核验 | 48 | {len(col['web_collected'])} | +{len(col['web_collected'])-48} |")
u.append(f"| 本轮新增核验 | 9 | {len(led['new_verified'])} | +{len(led['new_verified'])-9} |")
u.append(f"| 过期单列（联网） | 16 | {len(col['web_expired'])} | +{len(col['web_expired'])-16} |")
u.append(f"| 线索层（不计） | 10 | {len(col['web_leads'])} | 0 |")
u.append("")
u.append(f"- 对账：联网在期 48 − 滚动到期 3 + 本轮新增 {len(led['new_verified'])} = **{len(col['web_collected'])} 条**；公开标讯 = 既有在期 1 + 联网在期 {len(col['web_collected'])} = **{col['caliber']['public_inquiry_count']} 条**。")
u.append("- 对账：过期单列 16 + 滚动到期 3 = **19 条**；线索 10 条单独存放，不计入商机数。")
u.append("")
u.append("## 二、新增核验清单（21 条，按截止先后）")
u.append("")
u.append("| 编号 | 项目 | 采购人 | 属地 | 预算（元） | 截止 | 资质门槛（摘要） |")
u.append("|---|---|---|---|---:|---|---|")
rows = sorted(led["new_verified"], key=lambda x: x["bid_deadline"])
for x in rows:
    q = x["qualification"]
    if len(q) > 65:
        q = q[:64] + "…"
    btxt = x["budget_cny"].replace(" 元", "")
    u.append(f"| {x['key']} | {esc(x['project_name'])} | {esc(x['buyer'])} | {esc(x['province'])}·{esc(x['city'])} | {esc(btxt)} | {esc(x['bid_deadline'])} | {esc(q)} |")
u.append("")
u.append("## 三、滚动到期（3 条）")
u.append("")
u.append("| 编号 | 项目 | 采购人 | 截止 |")
u.append("|---|---|---|---|")
for x in col["web_expired"]:
    if x["inq_id"] in col["caliber"]["rolling_expired_ids"]:
        u.append(f"| {x['inq_id']} | {esc(x['name'])} | {esc(x['buyer'])} | {esc(x['deadline'])} |")
u.append("")
u.append("## 四、客户匹配变化")
u.append("")
u.append(f"- 新增/恢复 M2 弱匹配 **{mat['caliber']['matched_items_20261222']} 条 / {mat['caliber']['matched_customers_20261222']} 户**：哈尔滨合智创达科技发展有限公司 → 黑龙江高院信息化耗材（三次）（恢复观察）；沧州博畅商贸有限公司 → 沧州市中心医院复印纸（新增弱观察）。")
u.append("- 保留北京铭邦科技有限公司 2 条 M2（税务系统复印纸集采、外交部复印纸反拍）。")
u.append(f"- 合计 M2 弱匹配 **{mat['caliber']['matched_items']} 条 / {mat['caliber']['matched_customers']} 户**；M1 强匹配 0；可投 0。其余 {len(led['new_verified'])-2} 条新增逐条比对 96 户底册后无匹配证据，不硬配。")
u.append("- 匹配仅代表属地/品类标签相邻的观察线索，不代表客户具备资质、授权或供货能力，不构成可投、不对外联系。")
u.append("")
u.append("## 五、当日内部推进建议（P1/P2/P3）")
u.append("")
u.append("- **P1（时效最紧，仅内部核验）**：WEB-20261222-020 人行福建省分行多功能一体机（12-22 17:00）与 WEB-20261222-021 吉林大学打印设备（12-22 17:00）今日截止；WEB-20261222-017/018 外交部打印设备（12-24 17:00）、WEB-20261222-006 漳州一体机与 007 福州铁路一体机（12-25 09:30/10:00）、008 黑龙江高院三次（12-25 09:00）与 009 万源医院二次（12-25 11:00）、014 伊美二中（12-25 08:30）需在获取文件截止前核对 CA/授权/在售门槛。")
u.append("- **P1（大额/框架）**：WEB-20261222-003 昆明一院打印全包运维 200 万（2027-01-12）、004 沧州中心医院复印纸 110 万（2027-01-13）、005 福清公安打印耗材+日杂 245 万（2027-01-13）、016 陕西办公家具框架（2027-01-18）、019 肿瘤医院硒鼓 235 万/年（2027-01-08）先核资质与厂家授权，不报价、不承诺。")
u.append("- **P2（补证据）**：哈尔滨合智创达、沧州博畅补历史 SKU/授权/CA 证据；北京铭邦补纸品历史及在售证据。")
u.append("- **P3（观察培育）**：其余无匹配证据公告仅留档，待补属地客户或品类历史后再复核。")
u.append("")
u.append("## 六、回填与验收状态（已完成）")
u.append("")
u.append("- 01 产物：`data\\inquiry_collect_20261222.json`、`data\\public_bid_ledger_20261222.json`、`data\\cust_inq_match_20261222.json`。")
u.append("- 05 回填：2026-12-22 08:43:37 备份 `data\\backups\\ops.db.bak_20261222_084337`（2,654,208 字节，SHA256 4196c990…c656b），单事务 upsert `v37_inquiry` 85 条（新增 21 / 更新 64）；v37_inquiry 总数 **807→828**，web核验 **66→87**（进行中 68 / 已过期 19），新增 21 条全部在期；audit_log `BF-05-20261222-0843`。")
u.append("- 00 重建与验收：`export_snapshot.py` → `build_nightcity.py` → `build_edit.py` → `verify_nightcity.py` 三连通过 **39 项全 PASS**；snapshot `V3.4-2026-12-22`、生成时间 `2026-12-22 08:45:12`；浏览器 200、标题「夜之城数据中台」、16 项实读检查全 PASS。")
u.append("- 页面商机口径：公开标讯 **233 条**（库内过滤集 170 + 联网核验 63）、有效 64（既有在期 1 + 联网 63）、过期单列 19、线索 10（不计）、已匹配 **4 条 / 3 户**（M1 0 / M2 4）。")
u.append("- **台账与页面差额对账**：01 采集口径公开标讯 **67**（既有在期 1 + 联网在期 66）；中台 `build_nightcity.py` 按 `data\\inquiry_excluded_20261214.json` 排除 3 条与 `web_collected` 交集的历史无法核验公告 `WEB-20261210-001`、`WEB-20261213-004`、`WEB-20261213-005`，故页面联网核验 66−3=**63**、公开 170+63=**233**；差额 3 条有据可查，不是丢数；匹配 4 条/3 户不受影响。")
u.append("- 收工上屏审计 `audit_screen_up.py`：00/02/03/04/05/06 上屏；01 仅因 `frontier.json` 资讯区未回写（最近 12-18）被标「未上屏」，与本轮标讯视图无关，标讯 21 条已实读上屏；列为已知缺口。")
u.append("")
open(os.path.join(REP, f"商机更新_{DATE}.md"), "w", encoding="utf-8").write("\n".join(u))
print("written", len(lines), len(u))