# -*- coding: utf-8 -*-
"""V3.7A 终验回填：七岗任务卡状态更新。
001-006 实测通过置「已完成」；007 商品供货真实性未授权核验，保持「待核验」，不计毛利、不标可供货。
回填后需重跑 v37a_stage2_dash.py 刷新快照任务环。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "V3.3_实时业务数据中台联动改造战", "中台", "lib"))
from store import Store

SOURCE = "V3.7A指挥舱UI改造战"

# tid, role, status, 回填结论
DONE = [
    ("TASK-V37A-001", "00杨炒饭", "已完成",
     "指挥舱设计规范统一（深空黑/深蓝底、青蓝主色、紫辅助、发光半透明面板）；六指标与图表口径审定通过；终验订单指纹与改造前备份库一致，V3.3/V3.6 数据底座未回归。"),
    ("TASK-V37A-002", "05杨炒锅", "已完成",
     "月度/渠道/品类/TOP客户/复购聚合完成；库内复算有效金额 7,028,251.08 元、有效订单 2207、客户 77，与快照 dash 及前端展示一致；缺失月份标缺失、不填零。"),
    ("TASK-V37A-003", "06杨炒勺", "已完成",
     "业绩趋势解读落地 AI 经营解读卡：金额/订单量/客户数背离、复购占比 87%、TOP3 集中度、数据缺口与待核实事项；事实/推断/待核实分层标注。"),
    ("TASK-V37A-004", "02杨炒粉", "已完成",
     "客户分层环形、复购区间柱、TOP15 贡献横向柱上线；数据不足处显空态，未使用虚拟客户。"),
    ("TASK-V37A-005", "03杨炒饼", "已完成",
     "行动池/商机机会视图分级与优先级展示；AI 解读卡按证据-假设-风险-下一步结构落地；未授权不升级外部行动。"),
    ("TASK-V37A-006", "01杨炒面", "已完成",
     "商机阶段漏斗（单阶段空态）、核验状态环上线；标讯 M1/M2/M3 分布与数量柱上线；真实/测试/内部研究候选严格区分，隔离测试数据保留标记并醒目标注；未检索真实标讯。"),
]
PENDING = [
    ("TASK-V37A-007", "04杨炒蛋", "待核验",
     "品类金额/占比/排行榜图表已上线；订单表无 SKU/成本/库存字段，保持空态、不计毛利、不虚构库存；SKU 与供货状态待授权核验，未核验不标可供货。"),
]


def main():
    s = Store()
    titles = {r[0]: r[1] for r in s.conn.execute(
        "SELECT task_id,title FROM agent_tasks WHERE source=?", (SOURCE,))}
    for tid, role, status, result in DONE + PENDING:
        s.upsert_task({
            "task_id": tid, "role": role, "title": titles.get(tid, ""), "status": status,
            "result": result, "related_cust": "中台 UI", "related_card": "", "source": SOURCE,
        }, role, "V3.7A 终验回填", "实测验收后任务状态回填")
    n = s.conn.execute("SELECT COUNT(*) FROM agent_tasks WHERE source=?", (SOURCE,)).fetchone()[0]
    print(f"V3.7A 任务卡回填完成，共 {n} 张")
    for r in s.conn.execute("SELECT task_id,role,status FROM agent_tasks WHERE source=? ORDER BY task_id", (SOURCE,)):
        print(" ", r[0], r[1], r[2])
    s.conn.close()


if __name__ == "__main__":
    main()
