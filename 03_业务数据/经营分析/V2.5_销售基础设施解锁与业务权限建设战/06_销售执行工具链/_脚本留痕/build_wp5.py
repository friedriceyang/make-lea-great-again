# -*- coding: utf-8 -*-
# WP5 构建脚本：V2.3 G 16 + V2.4 H 8 -> K_销售执行任务台账.csv（规格 4.11，26 字段）
# 仅标准库；utf-8-sig BOM；只读底座，只写 V2.5 06 目录。
import csv, io, os, re

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
G23 = os.path.join(BASE, r"V2.3_真实销售执行闭环战\06_执行追踪台账\G_V23执行追踪台账.csv")
H24 = os.path.join(BASE, r"V2.4_首个真实客户解锁与销售验证战\07_数据回填\H_V24回填台账.csv")
OUTDIR = os.path.join(BASE, r"V2.5_销售基础设施解锁与业务权限建设战\06_销售执行工具链")
OUT_K = os.path.join(OUTDIR, "K_销售执行任务台账.csv")

K_HEADER = ["任务编号","客户编号","主体编号","联系人编号","商机编号","商品编号","任务来源",
            "任务类别","任务目标","责任人","优先级","前置条件","主体核验状态","供货核验状态",
            "审批状态","任务状态","执行动作","执行时间","执行人员","执行证据","客户反馈",
            "业务结果","回填状态","复盘结论","下一步任务","备注"]

def read_csv(path):
    with io.open(path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows

def norm_subject(s):
    # 未核验 与 待核验 同义归并（不升级）；不适用保留
    if s == "未核验":
        return "待核验"
    return s

def norm_supply(s):
    # 去掉括号内计数口径，状态归一到枚举；计数在备注保留
    return re.sub(r"（.*?）", "", s).strip()

# V2.4 销售阶段 -> 任务状态枚举（同档映射，不升级）
V24_STATUS = {
    "内部准备-未解锁": "准备中",
    "主体核验-待核验": "待核验",
    "策略准备-内部": "准备中",
    "供货核验-待核验": "待核验",
    "待审批": "待审批",
}
# V2.4 任务类别（按动作阶段派生，标注于来源）
V24_CAT = {
    "V24-TASK-001": "候选评估",
    "V24-TASK-002": "主体核验",
    "V24-TASK-003": "策略底稿",
    "V24-TASK-004": "供货核验",
    "V24-TASK-005": "首次触达",
    "V24-TASK-006": "外呼回访",
    "V24-TASK-007": "报价",
    "V24-TASK-008": "供货/交期承诺",
}
V24_INTERNAL = {"V24-TASK-001","V24-TASK-002","V24-TASK-003","V24-TASK-004"}

records = []
seq = 0

# ---- V2.3 16 条 ----
for r in read_csv(G23):
    seq += 1
    rid = f"V25-TASK-{seq:03d}"
    note = f"原任务编号：{r['任务编号']}（溯源 {r['原任务编号']}）；{r['备注']}".rstrip("；")
    records.append({
        "任务编号": rid,
        "客户编号": r["客户编号"],
        "主体编号": "",
        "联系人编号": "",
        "商机编号": r["商机编号"],
        "商品编号": r["商品编号"],
        "任务来源": r["任务来源"],
        "任务类别": r["任务类别"],
        "任务目标": r["任务目标"],
        "责任人": r["执行责任人"],
        "优先级": r["优先级"],
        "前置条件": "",
        "主体核验状态": norm_subject(r["客户主体状态"]),
        "供货核验状态": r["前置核验状态"],
        "审批状态": r["审批状态"],
        "任务状态": r["任务状态"],
        "执行动作": r["执行动作"],
        "执行时间": r["执行日期"],
        "执行人员": "",
        "执行证据": r["执行证据"],
        "客户反馈": "",
        "业务结果": "",
        "回填状态": r["回填状态"],
        "复盘结论": r["复盘结论"],
        "下一步任务": r["下一步任务"],
        "备注": note,
    })

# ---- V2.4 8 条 ----
for r in read_csv(H24):
    seq += 1
    rid = f"V25-TASK-{seq:03d}"
    vid = r["V24任务编号"]
    internal = vid in V24_INTERNAL
    supply_raw = r["供货状态"]
    note_bits = [f"原任务编号：{vid}（溯源 {r['原任务编号']}）", f"反馈性质：{r['反馈内容']}"]
    if "（" in supply_raw:
        note_bits.append(f"供货口径：{supply_raw}")
    note_bits.append(r["备注"])
    note = "；".join(x for x in note_bits if x).rstrip("；")
    records.append({
        "任务编号": rid,
        "客户编号": r["客户编号"],
        "主体编号": "",
        "联系人编号": "",
        "商机编号": r["商机编号"],
        "商品编号": r["商品编号"],
        "任务来源": f"V2.4 H 回填台账；溯源 {r['原任务编号']}",
        "任务类别": V24_CAT[vid],
        "任务目标": r["客户需求"],
        "责任人": r["责任人"],
        "优先级": "",
        "前置条件": "",
        "主体核验状态": r["客户主体状态"],
        "供货核验状态": norm_supply(supply_raw),
        "审批状态": "不适用" if internal else "待审批",
        "任务状态": V24_STATUS[r["销售阶段"]],
        "执行动作": r["销售动作"],
        "执行时间": r["执行日期"],
        "执行人员": r["责任人"] if r["执行日期"] else "",
        "执行证据": r["证据索引"],
        "客户反馈": "",
        "业务结果": "",
        "回填状态": "",
        "复盘结论": r["复盘结果"],
        "下一步任务": r["后续行动"],
        "备注": note,
    })

os.makedirs(OUTDIR, exist_ok=True)
with io.open(OUT_K, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=K_HEADER, lineterminator="\r\n")
    w.writeheader()
    for rec in records:
        w.writerow(rec)

print("K 台账写入：", OUT_K)
print("记录条数：", len(records))
