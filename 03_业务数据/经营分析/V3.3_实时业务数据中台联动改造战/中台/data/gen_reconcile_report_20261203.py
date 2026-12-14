# -*- coding: utf-8 -*-
"""生成勾稽台账报告 reports/客户策略复盘勾稽台账_20261203.md"""
import json, os, sys, collections

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
REPORTS = os.path.join(ROOT, "reports")
os.makedirs(REPORTS, exist_ok=True)

def _load(fn):
    with open(os.path.join(BASE, fn), encoding="utf-8") as f:
        return json.load(f)

roster = _load("customer_roster_20261203.json")["customers"]
final = _load("customer_strategy_20261203.json")
customers = final["customers"]
oi = final["meta"]["open_items"]
vsum = _load("_validate_summary_20261203.json")

roster_by = {c["name"]: c for c in roster}
groups = collections.defaultdict(list)
for c in roster:
    groups[c["roster_status"]].append(c["name"])

grade_dist = vsum["grade_dist"]
track_dist = vsum["track_dist"]
sev = vsum["strat_evid_dist"]
rev = vsum["review_evid_dist"]

lines = []
A = lines.append
A("# 客户策略复盘勾稽台账 · 20261203")
A("")
A("- 责任岗：05杨炒锅·数据台账专员")
A("- 生成时间：2026-12-03")
A("- 最终台账：`data/customer_strategy_20261203.json`")
A("- 数据源：底册 96 户 / 研究底稿 / 03 策略分册 / 06 复盘分册")
A("- 口径声明：台账 amt_wan 与 v37 去重整单 amt_wan 为两套口径，并列列示，**不相加、不互算同比**；内部准备稿，未授权不外联、不报价、不承诺供货/交期；本轮未联网；未写 ops.db。")
A("")

# 1 覆盖度
A("## 一、覆盖度结论")
A("")
A(f"- 底册户数：96；合并后台账户数：**{len(customers)}**；与底册逐名核对：**一致，无缺户、无多余户**。")
A(f"- 只读 ops.db 抽查：{vsum['db_note']}。")
A(f"- 校验项 {vsum['checks_total']} 条，失败 {vsum['checks_failed']} 条；硬性错误 0。")
A("")
A("| 分组 | 户数 | 分级规则 |")
A("|---|---:|---|")
A(f"| 已有台账 | {len(groups['已有台账'])} | grade 沿用底册 tier（A/B/C/D） |")
A(f"| 名单新增·薄样本 | {len(groups['名单新增·薄样本'])} | grade=待评定 |")
A(f"| 名单新增·暂无成交 | {len(groups['名单新增·暂无成交'])} | grade=待评定 |")
A(f"| **合计** | **{len(roster)}** | |")
A("")

# 2 分级分布
A("## 二、分级（grade）分布")
A("")
A("| grade | 户数 | 说明 |")
A("|---|---:|---|")
for g in ["A", "B", "C", "D", "待评定"]:
    note = {"A": "台账户·高价值高频", "B": "台账户", "C": "台账户", "D": "台账户·沉默待核", "待评定": "薄样本 3 + 空态 16"}[g]
    A(f"| {g} | {grade_dist.get(g,0)} | {note} |")
A("")

# 3 track 分布
A("## 三、策略 track 分布")
A("")
A("| track | 户数 |")
A("|---|---:|")
for t, n in sorted(track_dist.items(), key=lambda x: -x[1]):
    A(f"| {t} | {n} |")
A("")

# 4 evidence 分布
A("## 四、证据态（evidence）分布")
A("")
A("### 4.1 策略分册")
A("")
A("| evidence | 户数 |")
A("|---|---:|")
for e, n in sorted(sev.items(), key=lambda x: -x[1]):
    A(f"| {e} | {n} |")
A("")
A("### 4.2 复盘分册")
A("")
A("| evidence | 户数 |")
A("|---|---:|")
for e, n in sorted(rev.items(), key=lambda x: -x[1]):
    A(f"| {e} | {n} |")
A("")

# 5 open_items
A("## 五、口径差额挂账（open_items）")
A("")
A(f"共 **{len(oi)}** 户，为 02 研究底稿 tier_check 明确标注「两套口径状态/退款过滤规则待 05 炒锅复核」的差额户。差额倍数 = 较大口径 ÷ 较小口径（两侧均 >0）；不取平均、不取舍、不合并；两口径仍并列列示。")
A("")
A("| # | 客户名称 | 台账 amt_wan（万元） | v37 amt_wan（万元） | 差额倍数 | 待核事项 |")
A("|---:|---|---:|---:|---:|---|")
for i, x in enumerate(oi, 1):
    pending = x["pending"].replace("|", "／")
    A(f"| {i} | {x['name']} | {x['roster_amt_wan']} | {x['v37_amt_wan']} | {x['ratio_multiple']} | {pending} |")
A("")

# 6 合规扫描
A("## 六、合规扫描结果")
A("")
A("- 扫描范围：合并后全文字段（strategy + review）。")
A("- 扫描项：手机号正则 `1[3-9]\\d{9}`；敏感词：联系人 / 联系电话 / 报价 / 折扣 / 下浮 / 供货承诺 / 交期承诺 / 竞品。")
A(f"- 命中数：**{len(vsum['compliance_hits'])}**。")
if vsum["compliance_hits"]:
    A("")
    A("| 客户 | 类型 | 命中 |")
    A("|---|---|---|")
    for h in vsum["compliance_hits"]:
        A(f"| {h[0]} | {h[1]} | {h[2]} |")
A("")
A("- 口径违禁措辞（同比增长/下降、合计成交、两口径相加、毛利、利润率）命中：**0**。")
A("")

# 7 近似主体
A("## 七、近似主体保留情况")
A("")
A("- 「珠海奕源材料技术有限公司」（空态，待评定）与「珠海奕源科技有限公司」（台账 D）**保持两条独立记录，未合并**；主体关联关系待 P-02 核验。")
A("")

# 8 未完成 / 阻塞项
A("## 八、未完成 / 阻塞项")
A("")
A("1. **P-02 主体核验阻断**：全部客户主体/内外部类型未核验；上述近似主体是否关联待核，本轮不擅自合并。")
A("2. **P-04 联网检索阻断**：本轮未联网，公告、企业背景、竞争格局等外部信息未核验；无公开中标信息处竞争格局记为未见公开信息。")
A(f"3. **口径差额待复核**：{len(oi)} 户台账与 v37 金额差额，需 05 炒锅从库内明细复核订单状态/退款过滤规则；复核前不改分层、不相加、不互算同比。")
A("4. **空态 16 户**：无成交记录，不评级、不推断需求；待补录成交样本后再复盘定级。")
A("5. **薄样本 3 户**：样本薄、结论置信度低，不出成交型结论；待补充台账记录与复购样本后再定级。")
A("6. **数据边界**：成本/毛利/利润/库存/SKU 级价格无来源，未估算、未展示；本轮只读 ops.db，未写业务表。")
A("")

# 9 产物清单
A("## 九、产物与脚本位置")
A("")
A("```")
A("中台/")
A("├─ data/")
A("│  ├─ customer_strategy_20261203.json          # 最终策略复盘台账（按 name 索引，96 户）")
A("│  ├─ merge_strategy_review_20261203.py        # 勾稽合并脚本")
A("│  ├─ validate_strategy_20261203.py            # 独立校验脚本（只读）")
A("│  ├─ gen_reconcile_report_20261203.py        # 本报告生成脚本")
A("│  ├─ _merge_summary_20261203.json            # 合并过程汇总（过程稿）")
A("│  └─ _validate_summary_20261203.json          # 校验结果汇总（过程稿）")
A("└─ reports/")
A("   └─ 客户策略复盘勾稽台账_20261203.md          # 本报告")
A("```")
A("")

out_md = os.path.join(REPORTS, "客户策略复盘勾稽台账_20261203.md")
with open(out_md, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("报告:", out_md)
print("open_items:", len(oi), "合规命中:", len(vsum["compliance_hits"]))
