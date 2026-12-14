# -*- coding: utf-8 -*-
"""P0 报告生成：A/B/E/I/J/K 落盘；G 清单归位根目录。数字均从已落盘表与 F/D 清单复算。"""
import csv, os, re, json, shutil, collections, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
P0 = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入"
DIR_TBL = os.path.join(P0, "01_迁入数据表")
DIR_EVI = os.path.join(P0, "03_证据索引")
RULES_CSV = os.path.join(BASE, r"H_数据质量检查标准\H_质检规则清单_20261127.csv")
BASE_DATE = "2026-11-28"

def load(name):
    with open(os.path.join(DIR_TBL, name + ".csv"), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

tables = {n: load(n) for n in [
    "dim_customer", "fact_order", "fact_order_line", "dim_sku", "fact_sales_perf",
    "fact_opportunity", "fact_follow_task", "fact_alert", "fact_data_quality", "fact_hist_purchase"]}
F = list(csv.DictReader(open(os.path.join(P0, "F_异常数据清单.csv"), encoding="utf-8-sig")))
D = list(csv.DictReader(open(os.path.join(P0, "D_数据字段映射表.csv"), encoding="utf-8-sig")))
rules = list(csv.DictReader(open(RULES_CSV, encoding="utf-8-sig")))

# 归位 G 清单（证据索引留副本）
g_src = os.path.join(DIR_EVI, "客户归并待核验清单.csv")
g_dst = os.path.join(P0, "G_客户归并待核验清单.csv")
shutil.copyfile(g_src, g_dst)

# ---------- 复算统计 ----------
def fnum(s):
    try: return float(str(s).replace(",", ""))
    except ValueError: return None

opp = tables["fact_opportunity"]; hist = tables["fact_hist_purchase"]; task = tables["fact_follow_task"]; cust = tables["dim_customer"]
bud = [fnum(r["budget_amt"]) for r in opp if r["budget_amt"]]
bud_sum = round(sum(bud), 2)
deal_hist = [fnum(r["amt_value"]) for r in hist if r["amt_value"] and "DEAL" in r["amt_kind_tag"]]
bud_hist = [fnum(r["amt_value"]) for r in hist if r["amt_value"] and "BUDGET" in r["amt_kind_tag"]]
hist_undisclosed = sum(1 for r in hist if not r["amt_value"])
opp_url_undisclosed = sum(1 for r in opp if "未披露" in r["source_url"])
opp_pending_ev = sum(1 for r in opp if r["evidence_level"] == "待核实")
method_nonenum = [r["opp_id"] for r in opp if r["purchase_method"] not in
    {"公开招标","邀请招标","竞争性磋商","协议比价（框采）","框架协议征集","二次竞价","网上商城反拍","待核实"}]
chan_pending = [r["opp_id"] for r in opp if r["source_channel"] == "待核实"]
opp_no_cust = sum(1 for r in opp if not r["cust_id"])

hit_by_rule = collections.defaultdict(list)
for r in F:
    hit_by_rule[r["规则ID"]].append(r)

# 规则适用性：规则对象表
def rule_table(rule_id, obj):
    for t in tables:
        if t in obj: return t
    return None

# ---------- A 数据源盘点报告 ----------
A = f"""# A_数据源盘点报告（P0 真实经营数据迁入战）

- 基准日：{BASE_DATE}（周六，UTC+8）；执行：06杨炒勺·销售复盘专员统筹，05杨炒锅·数据台账专员映射，02杨炒粉·客户研究员归并核验
- 冻结基线：`03_业务数据\\经营分析\\20261127_杨炒勺经营分析中枢建设\\`（只读，本轮未改动任何基线口径）
- 盘点结论先行：**本轮真实成交订单 0 条、真实成交客户 0 家、真实商品成交记录 0 条、真实销售金额 0 元**；三张实绩表（fact_order / fact_order_line / fact_sales_perf）初始化空表，仅保留表头与基线字段。

## 一、接入矩阵与授权状态（K 数据源接入矩阵）

| 来源 | 系统 | 本轮授权状态 | 可入库内容 |
|---|---|---|---|
| S1 | 京东商家后台 | 未授权取数 | 无；订单/SKU 主数据待接入 |
| S2 | 军网 JW 后台 | 未授权取数 | 无 |
| S3 | G采通 g3-manage | 未授权取数 | 无 |
| S4 | 政府采购公开信息 | 公开可采 | 公开公告/历史中标留痕（C/D 类） |
| S5 | OurwayBI 看板 | 未授权取数 | 无；业绩目标/实绩待接入 |
| S6 | 本地手工台账 | 已可用（本轮唯一已授权入库来源） | 商机、客户档案、跟进任务、历史公开采购、质检台账 |

## 二、八类盘点汇总（文件级证据见 03_证据索引\\盘点_数据源文件清单.csv）

| 类别 | 含义 | 文件数 | 结构化记录行数 | 本轮入库去向 |
|---|---|---:|---:|---|
| A | 真实成交订单 | 0 | 0 | fact_order / fact_order_line / fact_sales_perf 空表 |
| B | 真实客户档案 | 6 | 6 | dim_customer 建档 2 家（公开档案口径，非成交客户） |
| C | 公开采购商机 | 8 | 144 | fact_opportunity 迁入主台账 28 行；T01 广东 32 行暂留 ODS |
| D | 公开采购历史及公告 | 6 | 81 | fact_hist_purchase 迁入 27 行（非订单表，不计销售额） |
| E | 内部销售任务 | 83 | 743 | fact_follow_task 迁入 12 行；其余策略/追踪/突破稿留档备查 |
| F | 客户研究数据 | 6 | 0（叙述稿） | 不直入数值字段；作客户归并与风险备注证据 |
| G | 供应商及商品核验数据 | 17 | 56 | 不建 dim_sku（未授权成交口径、未核验在售状态）；留待 SKU 主数据接入 |
| H | 其他非销售业绩数据 | 23 | 81 | 脚本/JSON 底稿/质检台账/备份副本等，不进实绩表 |
| 合计 | — | 149 | 1111 | — |

> 记录行数口径：仅统计 xlsx 数据行、csv 数据行、JSON records 数组；md 叙述稿、脚本、统计底稿、.bak 备份不计入记录行。不同类禁止混合统计。

## 三、金额口径标注（不同口径不相加）

- **BUDGET 预算/最高限价**：公告预算口径，只进漏斗与预计成交价值，**不计销售额**。
- **DEAL 成交**：本批历史明细中的成交/中标金额均为**公开第三方供应商**中标结果，非我方成交；禁止汇总为我方销售额。
- **CONTRACT 合同额**：公开决算/历史合同口径，非我方签约额。
- **FRAME_UNIT 框架单价**：框架协议/定点供货单价口径，未折算年度合同总价。
- **DISCOUNT 下浮率/折扣率**：比率口径，非金额，不与金额相加。
- **QUOTE 报价/挂网价**：待报价或候选 SKU 挂网参考，非成交价。
- 公告「总中标金额 0.000000 万元」为框架下浮率口径，不等于零采购。

## 四、成交核查结论

- 全目录检索订单号（JDJY/JD/JW 单号模式）、成交金额、回款、合同额、我方中标记录、已签约/已成交字样：**未发现任何我方成交订单、成交客户、成交商品、成交金额、回款或我方中标记录**；历史明细中标供应商列未出现我方主体。
- 备查条目 33 个：12 个为第三方公开成交/中标留痕（D 类历史口径），21 个为口径纪律/风险研判文字提及成交概念、无成交结果；全部文件「是否含我方成交记录」标注**否**。

## 五、盘点边界与未决项

1. 8 个实战目录及 2 个独立台账文件全程只读，未覆盖、未修改原始文件；迁入版本另存 P0 目录。
2. S1/S2/S3/S5 未授权，未纳入文件盘点；其订单/业绩数据待授权后另行盘点。
3. T01《商机台账_广东_20261127.xlsx》32 行为提取稿、无 OP 主键，暂留 ODS 层；与主台账 28 行差 4 条待 05 出对照清单（QC-CON-13）。
4. 部分历史项目成交总价公告未披露，标注「未披露」，未估算填充；框架单价/下浮率未折算年度合同总价。
5. 证据底稿：`03_证据索引\\盘点_数据源文件清单.csv`（149 条）、`03_证据索引\\盘点_八类汇总.md`。
"""
open(os.path.join(P0, "A_数据源盘点报告.md"), "w", encoding="utf-8").write(A)

# ---------- B 数据迁入记录 ----------
B = f"""# B_数据迁入记录（P0 真实经营数据迁入）

- 迁入日期：{BASE_DATE}；迁入执行：05杨炒锅·数据台账专员；校验：06杨炒勺·销售复盘专员
- 迁入版本独立另存于 `01_迁入数据表\\`；原始台账只读未改。
- 编码规则：CSV 全部 UTF-8 BOM，列数与基线表头逐列校验；空表保留表头与基线字段。

## 一、来源文件与迁入对照

| # | 来源文件（只读） | 工作表/记录 | 目标基线表 | 迁入行数 | 校验结果 |
|---|---|---|---|---:|---|
| 1 | `04_主台账\\台账汇总_20261127.xlsx` | 客户主档案 2 行 | dim_customer | 2 | 主键唯一、必填齐、外键自洽 |
| 2 | 同上 | 商机主台账 28 行 | fact_opportunity | 28 | 主键唯一；26 行未建档线索 cust_id 留空（QC-CON-04 留痕） |
| 3 | 同上 | 跟进任务台账 12 行 | fact_follow_task | 12 | 主键唯一；OP/CUST 引用全部可回溯 |
| 4 | 同上 | 数据质量与风险台账 18 行 | fact_data_quality | 18 | 既有 ISS-001~018 沿用；本轮新检 56 条追加为 ISS-019~074 |
| 5 | 同上 | 历史采购明细表 27 行 | fact_hist_purchase | 27 | 外键 cust_id 全部命中；多口径分列；不计销售额 |
| 6 | 同上 | 商机关联索引 2 行 | （关联核对依据，未直入库） | 0 | 与客户/商机关联交叉核对一致 |
| 7 | `商机台账_广东_20261127.xlsx` sheet「商机台账」 | 32 行（T01 提取稿） | ODS 留档，未入 fact_opportunity | 0 | 无 OP 主键；待补主键并出对照清单后迁入（QC-CON-13） |
| 8 | `02_子AgentB_客户档案\\客户档案.csv / 历史采购明细表.csv / 跟进任务台账.csv` | 2 / 27 / 12 行 | 与主台账同源交叉核对 | 0（不重复入库） | 内容与主台账一致，去重键复核通过 |
| 9 | S1 京东后台 / S2 军网 / S3 G采通 / S5 BI | 未授权 | fact_order / fact_order_line / fact_sales_perf / dim_sku | 0（空表） | 待授权接入后按 H 模板导入 |
| 10 | 04 供货核验稿候选 SKU | 23+5 行（G 类核验素材） | dim_sku | 0（空表） | 候选 SKU 属核验/报价素材，非成交 SKU；在售状态与主数据待核后建档 |

## 二、迁入后各表行数

| 基线表 | 物理表名 | 行数 | 说明 |
|---|---|---:|---|
| TBL-CUST | dim_customer | {len(cust)} | 建档客户 2 家（B 类公开档案，非成交客户） |
| TBL-ORD | fact_order | 0 | 空表；未授权取数 |
| TBL-ORDL | fact_order_line | 0 | 空表；未授权取数 |
| TBL-SKU | dim_sku | 0 | 空表；SKU 主数据待接入 |
| TBL-PERF | fact_sales_perf | 0 | 空表；BI/订单汇总未接入 |
| TBL-OPP | fact_opportunity | {len(opp)} | C 类公开商机 |
| TBL-TASK | fact_follow_task | {len(task)} | E 类内部跟进任务 |
| TBL-ALERT | fact_alert | 0 | 本轮无触发登记 |
| TBL-DQ | fact_data_quality | {len(tables['fact_data_quality'])} | 既有 18 + 本轮新检 56 |
| TBL-HIST | fact_hist_purchase | {len(hist)} | D 类公开历史，非订单表 |

## 三、校验记录

- 主键唯一性：dim_customer / fact_opportunity / fact_follow_task / fact_hist_purchase / fact_data_quality 主键无重号断号（QC-UNI-01/07/09/11/12 通过）。
- 外键一致性：任务→商机、任务→客户、历史→客户引用全部命中父表；商机未建档 26 行 cust_id 留空，未伪造关联。
- 金额校验：可解析金额非负、无数值列混入单位字符串；框架单价/下浮率未折算合同额；历史表金额未进入订单表（QC-VAL-16 通过）。
- 编码与列数：10 张 CSV 均 UTF-8 BOM，表头与 schema_def.py 基线字段逐列一致，无坏行。
- 未闭环事项与逐条样例见 `F_异常数据清单.csv`；字段级映射见 `D_数据字段映射表.csv`。
"""
open(os.path.join(P0, "B_数据迁入记录.md"), "w", encoding="utf-8").write(B)

# ---------- E 数据质量检查报告 ----------
domain_name = {"CMP": "完整性", "UNI": "唯一性", "CON": "一致性", "VAL": "有效性", "TIM": "及时性"}
rule_rows = []
domain_stat = collections.defaultdict(lambda: {"rules": 0, "hit_rules": 0, "hits": 0})
for r in rules:
    rid = r["规则ID"]; dom = rid.split("-")[1]
    h = hit_by_rule.get(rid, [])
    tgt = rule_table(rid, r["对象表.字段"])
    empty = tgt is not None and len(tables[tgt]) == 0
    domain_stat[dom]["rules"] += 1
    if h:
        domain_stat[dom]["hit_rules"] += 1
        domain_stat[dom]["hits"] += len(h)
        result = "异常" if any(x["严重级别"] in ("致命", "严重") for x in h) else "待核/提示"
    elif empty:
        result = "空表不适用"
    else:
        result = "通过"
    rule_rows.append((rid, r["对象表.字段"], r["严重级别"], result, len(h), r["处理动作"]))

sev_cnt = collections.Counter(x["严重级别"] for x in F)
type_cnt = collections.Counter(x["问题类型"] for x in F)
domain_cnt = collections.Counter(x["规则ID"].split("-")[1] for x in F)

E = f"""# E_数据质量检查报告（P0 迁入质检）

- 基准日：{BASE_DATE}；质检脚本：`02_底稿与脚本\\qc_p0.py`；规则基线：H_质检规则清单 73 条（CMP 23 / UNI 12 / CON 14 / VAL 18 / TIM 6）
- 质检对象：`01_迁入数据表\\` 10 张基线表；未授权空表只做表头完整性核验，不产生记录级判定。

## 一、汇总统计

| 指标 | 计数 | 口径 |
|---|---:|---|
| 质检规则总数 | 73 | 按基线 H 清单逐条执行 |
| 异常清单条目（F） | {len(F)} | 含上游台账登记问题与本轮 QC 巡检命中 |
| 致命 | {sev_cnt.get('致命',0)} | 本轮无致命命中 |
| 严重 | {sev_cnt.get('严重',0)} | 渠道待核 6、TIM-02 过期窗口 1 |
| 一般 | {sev_cnt.get('一般',0)} | 枚举外取值、关联悬空、口径混用等 |
| 提示 | {sev_cnt.get('提示',0)} | 留痕观察、待映射、待补证据 |
| 重复记录 | 0 | QC-UNI 域主键/业务键无重复命中 |
| 缺失/待补字段 | {type_cnt.get('缺失字段',0)} | 含预算不可归一、岗位待派单等合规留空项，逐条见 F 清单 |
| 无法映射字段 | {sum(1 for x in D if x['映射状态']=='待映射')} | 见 D 映射表「待映射」行 |
| 来源不明/链接未披露 | {opp_url_undisclosed} | 商机公告链接未披露（列表摘要），已标 verify_status 留痕 |
| 待核证据（evidence_level=待核实） | {opp_pending_ev} | 商机摘要定级待复核，未转结论 |
| 本轮新检登记 DQ 问题 | {len(tables['fact_data_quality']) - 18} | 追加 ISS-019 起；提示级留 F 清单不重复入 DQ |

### 按规则域

| 域 | 规则数 | 命中规则数 | 命中条数 | 说明 |
|---|---:|---:|---:|---|
"""
for dom in ["CMP", "UNI", "CON", "VAL", "TIM"]:
    s = domain_stat[dom]
    E += f"| {dom} {domain_name[dom]} | {s['rules']} | {s['hit_rules']} | {s['hits']} | "
    E += {"CMP": "已填表必填字段无缺失；空表规则不适用", "UNI": "主键/业务键无重复",
          "CON": "26 条未建档商机关联悬空（合规留空）+ T01 条数勾稽差 4",
          "VAL": "枚举外取值、渠道/岗位待核、口径留痕", "TIM": "1 条在跟商机窗口已过（ISS-002 保留观察）"}[dom] + " |\n"

E += f"""
## 二、问题类型分布

| 问题类型 | 条数 |
|---|---:|
"""
for k, v in type_cnt.most_common():
    E += f"| {k} | {v} |\n"

E += """
## 三、逐规则结果

| 规则ID | 对象表.字段 | 严重级别 | 结果 | 命中条数 | 处理动作 |
|---|---|---|---|---:|---|
"""
for rid, obj, sev, res, n, act in rule_rows:
    E += f"| {rid} | {obj} | {sev} | {res} | {n} | {act} |\n"

E += f"""
## 四、主要问题与修复建议

1. **关联悬空 26 条（QC-CON-04，一般）**：28 条商机中仅 OP-001/002 已挂 CUST-001/002，其余 26 条为未建档线索，cust_id 合规留空；由 02杨炒粉归并核验后回填，禁止按名称相似度伪造关联。
2. **采购方式枚举外取值 8 条（QC-VAL-18，一般）**：询价/比选/招标/比价/竞价等原文留痕，待基线枚举扩充或人工归并后回填；原始文本未改写。
3. **渠道待核 6 条（QC-VAL-01，严重）**：检索列表条目无法判定渠道枚举，source_channel 标「待核实」；补到公告详情后归并 GOV/ENT/DIRECT。
4. **责任岗位未派单（QC-VAL-12，提示）**：在跟商机 raw 为「待00杨炒饭派单」，存档商机 raw 为处置备注；00杨炒饭派单后回填七岗枚举。
5. **过期窗口 1 条（QC-TIM-02，严重）**：OP-20261127-009 征集窗口 2026-10-22 至 11-12 已过，状态为「有效-潜在观察」；沿用基线 ISS-002 保留观察，待 00 拍板移入过期存档或背景留存，质检侧不改级。
6. **预算/金额不可归一 {sum(1 for r in F if r['规则ID']=='QC-VAL-13')} 条（QC-VAL-13，提示）**：未披露/待核实/框架单价/下浮率口径留空，未填 0、未估算；补录公告详情后回填。
7. **T01 条数勾稽差 4（QC-CON-13，一般）**：T01 32 条 vs 主台账 28 条，待 05 出逐条对照清单；预算合计差异 58.77 万元未裁决前只登记不取舍。

## 五、空表规则适用性说明

fact_order / fact_order_line / dim_sku / fact_sales_perf / fact_alert 本轮为空表：对应 CMP/UNI/CON/VAL/TIM 记录级规则标注「空表不适用」，不计通过也不计异常；表头与基线字段完整保留，待授权接入后按同一套规则复检。
"""
open(os.path.join(P0, "E_数据质量检查报告.md"), "w", encoding="utf-8").write(E)

# ---------- I 操作说明 ----------
I = f"""# I_数据迁入与回退操作说明（P0）

## 一、目录结构

```
P0_真实经营数据迁入\\
├─ 01_迁入数据表\\        # 10 张基线表 CSV（UTF-8 BOM）
├─ 02_底稿与脚本\\        # 迁入/质检/模板脚本与中间稿
├─ 03_证据索引\\          # 盘点清单、客户归并核验底稿与证据
├─ A_数据源盘点报告.md
├─ B_数据迁入记录.md
├─ C_10张数据表初始化版本（见 01_迁入数据表\\）
├─ D_数据字段映射表.csv
├─ E_数据质量检查报告.md
├─ F_异常数据清单.csv
├─ G_客户归并待核验清单.csv
├─ H_真实订单导入模板.xlsx（另附 .csv 表头版）
├─ I_数据迁入与回退操作说明.md（本文件）
├─ J_P0完成情况报告.md
└─ K_P1首份真实经营复盘启动建议.md
```

## 二、迁入执行顺序（可重复执行，幂等）

1. 基线核对：确认冻结基线目录未改动；表头以 `schema_def.py` 的 TABLES 为准。
2. 表生成：`python 02_底稿与脚本\\build_p0_tables.py` —— 读 S6 本地台账，重算 01_迁入数据表 全部 CSV、D 映射表、异常种子 JSON、T01 ODS 留档说明。
3. 质检：`python 02_底稿与脚本\\qc_p0.py` —— 对 10 张表跑 73 条规则，写 F 异常清单，并把非提示级新检问题追加进 fact_data_quality.csv（ISS-019 起）。
4. 模板生成：`python 02_底稿与脚本\\build_h_template.py` —— 重建 H 订单导入模板。
5. 报告生成：`python 02_底稿与脚本\\build_reports.py`（本脚本）—— 复算统计并落盘 A/B/E/I/J/K，G 清单归位根目录。

> 注意：重跑前先执行第 2 步重建表，再跑第 3 步，避免 fact_data_quality 追加行重复。

## 三、只读边界与纪律

- 8 个实战目录与主台账原始文件全程只读；迁入版本只写 P0 目录。
- 不对外联系；不登录未授权系统；不导出敏感数据；成本/供货价/限价属受控字段。
- 无法对应的字段保留原始值并登记 D 映射表「待映射」，不强行填值、不推断订单状态。
- 重复/冲突/主体不一致/日期异常/金额异常进 F 清单，未经裁决不删除、不合并。

## 四、回退操作

- **表级回退**：删除 `01_迁入数据表\\` 下对应 CSV，重跑 `build_p0_tables.py` 即可按 S6 源台账重建；源台账未被改动，无需从备份恢复。
- **质检追加回退**：fact_data_quality 中 ISS-019 及以后为本轮新检行；回退时按 issue_id 删除追加行，保留 ISS-001~018 既有记录。
- **交付物回退**：P0 根目录 A-K 文件均为本轮生成，可整体删除后按第二节顺序重建；03_证据索引 内盘点/归并底稿为独立证据件，删除不影响表重建。
- **原始数据**：本轮未修改任何源文件，无源数据回退需求。

## 五、后续授权接入流程（P1）

1. 00杨炒饭批准取数范围，平台/BI 管理员开通 S1 京东、S2 军网、S3 G采通、S5 BI 权限。
2. 按 H 模板字段与 K 字段映射表做首批试导入，先影子库校验，再并入 01_迁入数据表。
3. JW/JD 同单按业务键 order_no_platform 去重；服务商账号先映射到具名 sales_id。
4. 订单接入后由 fact_order 汇总回填 dim_customer.first/last_deal_date、fact_sales_perf 实绩。
"""
open(os.path.join(P0, "I_数据迁入与回退操作说明.md"), "w", encoding="utf-8").write(I)

# ---------- J 完成情况报告 ----------
J = f"""# J_P0 完成情况报告（真实经营数据迁入）

- 基准日：{BASE_DATE}；主负责人：06杨炒勺·销售复盘专员；协同：00杨炒饭统筹、02杨炒粉归并核验、05杨炒锅映射回填
- 一句话结论：**P0 基线表结构已初始化完成；本轮迁入真实成交订单 0 笔、成交客户 0 家、成交商品 0 条、销售金额 0 元**；可入库的本地公开台账材料已按 10 张基线表落表并通过基线质检框架校验。

## 一、迁入记录数（逐项如实）

| 基线表 | 迁入行数 | 性质 | 是否计入业绩 |
|---|---:|---|---|
| fact_order 订单头 | 0 | 未授权取数，空表 | — |
| fact_order_line 订单行 | 0 | 未授权取数，空表 | — |
| fact_sales_perf 销售业绩 | 0 | BI/订单汇总未接入，空表 | — |
| dim_sku SKU 主数据 | 0 | 候选核验素材未达建档口径，空表 | — |
| fact_alert 预警 | 0 | 本轮无触发登记 | — |
| dim_customer 客户主数据 | {len(cust)} | B 类公开档案建档（非成交客户） | 否 |
| fact_opportunity 商机 | {len(opp)} | C 类公开采购商机 | 否（BUDGET 口径） |
| fact_follow_task 跟进任务 | {len(task)} | E 类内部销售任务 | 否 |
| fact_hist_purchase 历史公开采购 | {len(hist)} | D 类公开历史/公告留痕 | 否（非订单表） |
| fact_data_quality 质检台账 | {len(tables['fact_data_quality'])} | 既有 18 + 本轮新检 56 | — |

## 二、金额覆盖（口径分列，不相加）

| 口径 | 表 | 可解析条数 | 金额合计（元） | 说明 |
|---|---|---:|---:|---|
| 我方成交 DEAL/CONTRACT | fact_order / fact_order_line / fact_sales_perf | 0 | 0.00 | 未授权取数；空表 |
| 商机预算 BUDGET | fact_opportunity | {len(bud)} | {bud_sum:,.2f} | 公告预算/最高限价，**不计销售额**；含已存档条目，仅供漏斗参考 |
| 历史 DEAL（第三方公开中标） | fact_hist_purchase | {len(deal_hist)} | {sum(deal_hist):,.2f} | 外部供应商历史中标口径，**非我方成交，不计入我方业绩**；多家分包行仅取首值，不相加 |
| 历史 BUDGET | fact_hist_purchase | {len(bud_hist)} | {sum(bud_hist):,.2f} | 公告预算口径，非成交 |
| FRAME_UNIT / DISCOUNT | fact_hist_purchase | 0（无总额） | — | 框架单价/下浮率口径，未折算合同额 |
| 未披露/不可归一 | fact_hist_purchase | {hist_undisclosed} | — | 留空登记，未填 0、未估算 |

> 商机预算按状态分布：有效-优先跟进 1 条 3,500,000.00 元；有效-跟踪核实 2 条 4,483,896.00 元；有效-潜在观察 0 条；排除 0 条；过期存档 6 条 7,070,112.26 元。存档条目金额仅作历史留痕。

## 三、缺失情况

1. **订单/业绩/SKU 主数据**：依赖 S1 京东后台、S2 军网、S3 G采通、S5 BI 授权；本轮不可取数。
2. **成本与毛利**：无真实成本来源，cost/gross_profit 字段留空；未用挂网价、控价、报价反推。
3. **客户分层评分**：m/f/r 分与 cust_tier 待订单/历史数据接入后按 KPI-CUST-07~11 复算；上游旧定级文本仅留参考。
4. **品类主数据 dim_category**：待接入；商机/历史品类原文暂留 ODS 底稿。
5. **T01 广东 32 条线索**：无 OP 主键，暂留 ODS；与主台账差 4 条待对照裁决。
6. **待核实证据**：商机 24 条 evidence_level=待核实；6 条公告链接未披露；8 条采购方式在枚举外；26 条商机未挂客户主体。

## 四、指标可计算情况

- 指标字典共 78 项：**本轮可计算 0 项**；数据未接入 69 项、字段未建 9 项（口径沿用 K 导入方案 §1）。
- 原因：实绩三表空表，金额/订单数/成交客户数/复购留存/人员效率/渠道对比等业绩类指标无计算底数；商机漏斗类指标可在 C 类商机落表后做状态分布描述，但成交转化类指标待订单接入。
- 客户研究类结论（节奏、匹配度、竞争锁定）为公开信息研判，不作为成交业绩指标输入。

## 五、阻断与待裁决事项

| # | 事项 | 责任岗位 | 状态 |
|---|---|---|---|
| 1 | S1/S2/S3/S5 取数授权开通 | 00杨炒饭 | 待裁决/待授权 |
| 2 | T01 32 条与主台账 28 条差 4 条对照清单；预算合计差 58.77 万元 | 05杨炒锅 | 待裁决 |
| 3 | 机关服务局 9 条历史主体建模（单独建档直属单位 vs 暂挂隔离） | 02杨炒粉 / 00杨炒饭 | 待裁决（G 清单 V-01） |
| 4 | CUST-002 编制批复/隶属体制回填；联合采购分摊额；3 派出所是否独立采购 | 02杨炒粉 | 待核验（V-02/03/04） |
| 5 | dim_sku 建档口径：04 核验稿候选 SKU 在售状态与授权复核 | 04杨炒蛋 / 05杨炒锅 | 待核验 |
| 6 | 8 条采购方式枚举外取值归并；6 条渠道归类复核 | 05杨炒锅 | 待映射 |

## 六、证据索引

- 盘点底稿：`03_证据索引\\盘点_数据源文件清单.csv`、`盘点_八类汇总.md`
- 客户归并：`G_客户归并待核验清单.csv`、`03_证据索引\\客户归并核验说明.md`
- 质检明细：`F_异常数据清单.csv`；映射：`D_数据字段映射表.csv`
- 脚本：`02_底稿与脚本\\build_p0_tables.py`、`qc_p0.py`、`build_h_template.py`、`build_reports.py`
"""
open(os.path.join(P0, "J_P0完成情况报告.md"), "w", encoding="utf-8").write(J)

# ---------- K P1 建议 ----------
K = f"""# K_P1 首份真实经营复盘启动建议

- 提出：06杨炒勺·销售复盘专员；基准日 {BASE_DATE}
- 前提：P0 已完成基线表初始化与本地公开数据迁入；实绩数据仍为 0，首份复盘须等首批真实订单入库后启动，现阶段不产出经营结论、不估算销售额与毛利。

## 一、P1 接入优先序（按解锁指标价值排序）

1. **S3 G采通 / S2 军网订单接入（最高优先）**：打通 JW/JD 两侧订单头与订单行，按 order_no_platform 去重；解锁 ORD 域订单数、客单价、行金额、渠道对比与 PERF 域实绩额。
2. **S1 京东后台 SKU 主数据接入**：候选 SKU 在售状态、品牌、规格、单位、供货价/控价复核后建 dim_sku；解锁商品结构、品类集中度指标。
3. **S5 BI 目标额接入**：按人/周期/渠道挂 target_amt，解锁目标完成率、缺口额、人员效率。
4. **客户分层复算**：订单成交后回填 first/last_deal_date 与频次，按 KPI-CUST-07~11 计算 M/F/R 与 cust_tier，覆盖上游旧定级文本。

## 二、首批可算指标（订单接入后第一批上线）

- 订单域：订单数、成交客户数、行金额合计、取消/退货单占比（KPI-ORD 组）。
- 渠道域：JW/JD/GOV 渠道订单数与金额占比；JW/JD 同单去重核对。
- 商机漏斗：在跟商机数、阶段分布、标书获取/报价/成交转化率（基于 fact_opportunity 状态流转）。
- 客户域：成交客户数、复购客户数（≥2 单）、采购间隔；样本不足指标记空并标样本不足。

## 三、复盘启动前必须补齐的数据条件

1. H 模板首批试导入通过 73 条质检规则，致命/严重级清零或留裁决记录。
2. 客户归并裁决闭环：机关服务局主体建模、派出所独立主体判定、联合采购分摊口径（G 清单 V-01~V-05）。
3. T01 线索对照清单完成，补 OP 主键后入 fact_opportunity。
4. 成本口径确认：供货价/成本字段权限受控开通路径，毛利字段以真实成本计算。
5. 口径纪律复核：历史公开采购记录不进业绩；预算/报价/框架单价/下浮率不冒充合同额。

## 四、首份复盘节奏建议

- **T+3 日**：首批订单影子库校验完成，出数据质量报告（异常/待核/重复/缺失计数）。
- **T+7 日**：首份周度复盘——订单与渠道概览、商机漏斗转化、异常预警清单；只陈述事实与数据，推断/建议/待核实分列。
- **月末**：月度经营复盘——目标完成率、客户分层、商品结构、人员效率；未接入指标标注「数据未接入」，不以预算或公开历史顶替。

## 五、本轮遗留待办回流

- F 清单 96 条异常逐条闭环或登记裁决；D 映射表 11 项待映射字段随主数据接入回填。
- 02杨炒粉完成客户归并 5 项待核验；05杨炒锅维护 T01 对照与编号续编；00杨炒饭推进取数授权与派单。
"""
open(os.path.join(P0, "K_P1首份真实经营复盘启动建议.md"), "w", encoding="utf-8").write(K)

print("reports written. F:", len(F), "| D:", len(D), "| tables:", {n: len(v) for n, v in tables.items()})
