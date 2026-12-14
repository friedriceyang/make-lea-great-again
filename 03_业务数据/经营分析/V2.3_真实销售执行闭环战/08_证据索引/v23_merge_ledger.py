# -*- coding: utf-8 -*-
"""V2.3 台账合并：把客户试点(10) + 商品组合(1) + 供货核验(1) 并入 G 台账，回填 H 审批对象。
只读 V2.3 已交付 CSV；输出覆盖 G/H（V2.3 本轮目录，非冻结数据）。标准库。"""
import csv, io, os, collections

V23 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.3_真实销售执行闭环战"

def load(rel):
    with io.open(os.path.join(V23, rel), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save(rel, rows, fields):
    p = os.path.join(V23, rel)
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

A = load(r"01_客户试点\A_首轮试点客户名单及去重结果.csv")
sel = [a for a in A if a["入选/剔除"] == "入选"]
C = load(r"03_商品组合试点\C_JW商品组合行动卡.csv")
G = load(r"06_执行追踪台账\G_V23执行追踪台账.csv")
H = load(r"07_审批记录\H_审批清单.csv")

gfields = list(G[0].keys())
hfields = list(H[0].keys())

next_no = max(int(g["任务编号"].split("-")[-1]) for g in G)

new_rows = []
combo_skus = [c["sku_id"] for c in C]
anchor = [c["sku_id"] for c in C if c["锚点/共现角色"] == "锚点"]

for a in sel:
    next_no += 1
    line = a["入选线"]
    owner = "02杨炒粉" if line == "复购维护线" else "02杨炒粉;03杨炒饼"
    cat = "客户试点-复购维护" if line == "复购维护线" else "客户试点-高价值深耕"
    goal = ("近期复购基本盘维护：核验主体后准备耗材续单与关联推荐线索"
            if line == "复购维护线" else
            "高价值深耕：梳理历史采购品类与频次，形成一户一策深耕方案")
    new_rows.append({
        "任务编号": f"V23-TASK-{next_no:03d}",
        "原任务编号": a["D池 opp_id"],
        "客户编号": a["cust_id"],
        "客户名称": a["暂定名称"],
        "商机编号": a["D池 opp_id"],
        "商品编号": "",
        "任务来源": "V2.2 D 客户增长机会池",
        "任务类别": cat,
        "优先级": "P1",
        "任务目标": goal,
        "执行责任人": owner,
        "任务状态": "准备中",
        "客户主体状态": "未核验",
        "前置核验状态": "待核验",
        "审批状态": "待审批",
        "执行动作": "内部准备：行动卡与研究方案已出；外部触达/报价/承诺待审批",
        "执行日期": "",
        "执行证据": f"02_客户行动卡\\B_{a['cust_id']}_{a['暂定名称']}.md",
        "客户反馈": "",
        "任务结果": "",
        "回填状态": "待回填",
        "复盘结论": "",
        "下一步任务": "主体核验通过 + 供货核实完成后，报批首次触达；未授权不执行",
        "备注": "联系人级·候选；JW 无明细部分品类为下限；共现≠需求",
    })

# 组合试点任务
next_no += 1
combo_task = f"V23-TASK-{next_no:03d}"
new_rows.append({
    "任务编号": combo_task,
    "原任务编号": "V23-COMBO-001",
    "客户编号": "CUST-V2-0060;CUST-V2-0136;CUST-V2-0041",
    "客户名称": "春城热力/长热物业/亚泰热力（单位抬头线索，主体待核验）",
    "商机编号": "OPP22-C-044;OPP22-C-045;OPP22-C-046;OPP22-C-087;OPP22-C-088;OPP22-C-089",
    "商品编号": ";".join(anchor),
    "任务来源": "V2.2 G 商品增长机会池 / 策略四 4.1",
    "任务类别": "商品组合试点",
    "优先级": "P1",
    "任务目标": "复核 JW 工程耗材组合共现证据，形成内部组合准备方案；供货核实后再出配套线索",
    "执行责任人": "06杨炒勺;03杨炒饼",
    "任务状态": "准备中",
    "客户主体状态": "未核验",
    "前置核验状态": "待核验",
    "审批状态": "待审批",
    "执行动作": "内部准备：组合行动卡与共现订单证据已出；对外报价/搭售承诺待审批",
    "执行日期": "",
    "执行证据": r"03_商品组合试点\C_JW商品组合行动卡.md/.csv",
    "客户反馈": "",
    "任务结果": "",
    "回填状态": "待回填",
    "复盘结论": "",
    "下一步任务": "锚点及共现品库存/授权/资质核实 + 三户主体核验通过后报批配套方案",
    "备注": "JW 明细缺口内共现为下限；共现次数≠采购意向；行口径≠订单销售额",
})

# 供货核验任务（8 SKU，内部核验，无外部动作）
next_no += 1
supply_task = f"V23-TASK-{next_no:03d}"
new_rows.append({
    "任务编号": supply_task,
    "原任务编号": "V23-COMBO-001",
    "客户编号": "",
    "客户名称": "",
    "商机编号": "",
    "商品编号": ";".join(combo_skus),
    "任务来源": "V2.3 F 商品供货核验清单",
    "任务类别": "供货核验",
    "优先级": "P1",
    "任务目标": "核实组合 8 SKU 库存/供货渠道/授权/资质/履约能力；无证据保持待核验",
    "执行责任人": "04杨炒蛋",
    "任务状态": "待核验",
    "客户主体状态": "未核验",
    "前置核验状态": "待核验",
    "审批状态": "不适用",
    "执行动作": "内部核验登记；不填库存数、不承诺交期",
    "执行日期": "",
    "执行证据": r"04_供货核验\F_商品供货核验清单.csv",
    "客户反馈": "",
    "任务结果": "",
    "回填状态": "待回填",
    "复盘结论": "",
    "下一步任务": "取得库存/授权/资质证据后回填核验结论",
    "备注": "成本/供货价未授权，毛利空态",
})

G.extend(new_rows)
save(r"06_执行追踪台账\G_V23执行追踪台账.csv", G, gfields)

# 回填 H 审批清单
cust_ids = ";".join(a["cust_id"] for a in sel)
cust_names = ";".join(f"{a['cust_id']}({a['暂定名称']})" for a in sel)
sku_anchor = ";".join(anchor)
cust_tasks = [r["任务编号"] for r in new_rows if r["任务类别"].startswith("客户试点")]

hmap = {h["审批编号"]: h for h in H}
hmap["V23-APR-001"]["关联任务编号"] = ";".join(cust_tasks)
hmap["V23-APR-001"]["具体对象"] = cust_names
hmap["V23-APR-002"]["关联任务编号"] = ";".join(cust_tasks)
hmap["V23-APR-002"]["具体对象"] = cust_names
hmap["V23-APR-003"]["关联任务编号"] = combo_task
hmap["V23-APR-003"]["具体对象"] = "组合锚点 SKU：" + sku_anchor
hmap["V23-APR-004"]["关联任务编号"] = combo_task
hmap["V23-APR-004"]["具体对象"] = "试点客户 " + cust_ids + "；组合 SKU：" + ";".join(combo_skus)
hmap["V23-APR-005"]["关联任务编号"] = combo_task
hmap["V23-APR-005"]["具体对象"] = "组合 SKU：" + ";".join(combo_skus)
hmap["V23-APR-008"]["关联任务编号"] = "V23-TASK-001;V23-TASK-002"

save(r"07_审批记录\H_审批清单.csv", H, hfields)

print("G rows:", len(G), "new:", len(new_rows))
print("H rows:", len(H))
print("combo_task:", combo_task, "supply_task:", supply_task)
