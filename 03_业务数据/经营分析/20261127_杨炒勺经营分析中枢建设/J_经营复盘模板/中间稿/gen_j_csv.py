# -*- coding: utf-8 -*-
"""生成 J_复盘模板_必填指标清单_20261127.csv；编号必须命中基线第八节 78 项。"""
import csv, os, sys
I_MID = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\I_销售经营驾驶舱规划\中间稿"
sys.path.insert(0, I_MID)
from kpi_master import KPI_MASTER

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\J_经营复盘模板"
OUT = os.path.join(BASE, "J_复盘模板_必填指标清单_20261127.csv")

HEADER = ["频次", "段落", "KPI编号", "中文名", "责任人", "提交时限", "归档位置", "是否允许写「缺失」"]

ARCH = {
    "日": r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\J_经营复盘模板\归档\日复盘\YYYY\YYYYMM\J_日复盘_YYYYMMDD.md",
    "周": r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\J_经营复盘模板\归档\周复盘\YYYY\J_周复盘_YYYYWww.md",
    "月": r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\J_经营复盘模板\归档\月复盘\YYYY\J_月复盘_YYYYMM.md",
    "季": r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\J_经营复盘模板\归档\季度复盘\YYYY\J_季度复盘_YYYYQn.md",
    "年": r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\J_经营复盘模板\归档\年度复盘\J_年度复盘_YYYY.md",
}
DUE = {
    "日": "次日 10:00 前",
    "周": "每周一 12:00 前（覆盖上周一至周日）",
    "月": "次月第 3 个工作日 17:00 前",
    "季": "季度结束后第 5 个工作日 17:00 前",
    "年": "年度结束后第 10 个工作日 17:00 前",
}
OWNER = {
    "日": "填表人 06杨炒勺；复核人 00杨炒饭；审批人 00杨炒饭",
    "周": "填表人 06杨炒勺；复核人 03杨炒饼；审批人 00杨炒饭",
    "月": "填表人 06杨炒勺；复核人 02杨炒粉、05杨炒锅；审批人 00杨炒饭",
    "季": "填表人 06杨炒勺；复核人 05杨炒锅；审批人 00杨炒饭",
    "年": "填表人 06杨炒勺；复核人 00杨炒饭；审批人 00杨炒饭",
}
MISS = "允许（须注明待接入数据源；段落标题不得删改）"

# 频次 -> 段落 -> [KPI 编号]
PLAN = {
    "日": [
        ("二、当日经营概览", ["KPI-PERF-01", "KPI-PERF-02", "KPI-CUST-01"]),
        ("三、客户与商机动态", ["KPI-FUNNEL-02", "KPI-FUNNEL-03", "KPI-FUNNEL-06", "KPI-FUNNEL-10"]),
        ("四、跟进任务过堂", ["KPI-ALERT-09"]),
        ("五、风险预警过堂", ["KPI-ALERT-01"]),
        ("八、数据质量备注", ["KPI-ALERT-06"]),
    ],
    "周": [
        ("二、本周经营总览", ["KPI-PERF-01", "KPI-PERF-02", "KPI-PERF-09"]),
        ("三、客户动态", ["KPI-CUST-01", "KPI-CUST-02"]),
        ("四、商机漏斗", ["KPI-FUNNEL-02", "KPI-FUNNEL-03", "KPI-FUNNEL-04", "KPI-FUNNEL-06"]),
        ("六、风险预警闭环", ["KPI-ALERT-01", "KPI-ALERT-03", "KPI-ALERT-04", "KPI-ALERT-09"]),
    ],
    "月": [
        ("一、经营总览", ["KPI-PERF-01", "KPI-PERF-02", "KPI-PERF-03", "KPI-PERF-04",
                          "KPI-PERF-06", "KPI-PERF-07", "KPI-PERF-09", "KPI-PERF-12"]),
        ("三、客户分析", ["KPI-CUST-01", "KPI-CUST-02", "KPI-CUST-04", "KPI-GROW-02", "KPI-GROW-04"]),
        ("四、商品分析", ["KPI-SKU-04", "KPI-ORD-08"]),
        ("五、商机分析", ["KPI-FUNNEL-02", "KPI-FUNNEL-05"]),
        ("六、风险预警", ["KPI-ALERT-01", "KPI-ALERT-04"]),
    ],
    "季": [
        ("一、经营总览", ["KPI-PERF-01", "KPI-PERF-06", "KPI-PERF-07", "KPI-PERF-08",
                          "KPI-PERF-10", "KPI-PERF-11"]),
        ("三、客户分析", ["KPI-CUST-01", "KPI-CUST-04", "KPI-CUST-10", "KPI-CUST-11", "KPI-CUST-12",
                          "KPI-GROW-02", "KPI-GROW-03", "KPI-GROW-06", "KPI-GROW-10"]),
        ("四、商品分析", ["KPI-SKU-04", "KPI-SKU-10", "KPI-ORD-08"]),
        ("五、商机分析", ["KPI-FUNNEL-05", "KPI-FUNNEL-08", "KPI-FUNNEL-09"]),
        ("六、风险预警", ["KPI-ALERT-01", "KPI-ALERT-04", "KPI-ALERT-10"]),
        ("七、增长机会", ["KPI-GROW-11"]),
    ],
    "年": [
        ("一、经营总览", ["KPI-PERF-01", "KPI-PERF-02", "KPI-PERF-06", "KPI-PERF-08",
                          "KPI-PERF-10", "KPI-PERF-11", "KPI-PERF-12"]),
        ("三、客户分析", ["KPI-CUST-01", "KPI-CUST-02", "KPI-CUST-04", "KPI-CUST-11", "KPI-CUST-12",
                          "KPI-GROW-01", "KPI-GROW-02", "KPI-GROW-03", "KPI-GROW-05", "KPI-GROW-06",
                          "KPI-GROW-09", "KPI-GROW-10"]),
        ("四、商品分析", ["KPI-SKU-03", "KPI-SKU-04", "KPI-SKU-09", "KPI-SKU-10", "KPI-SKU-11",
                          "KPI-ORD-08", "KPI-ORD-10"]),
        ("五、商机分析", ["KPI-FUNNEL-05", "KPI-FUNNEL-08", "KPI-FUNNEL-11"]),
        ("六、风险预警", ["KPI-ALERT-01", "KPI-ALERT-04", "KPI-ALERT-05"]),
        ("七、增长机会", ["KPI-GROW-11"]),
    ],
}

def main():
    rows = []
    for freq, sections in PLAN.items():
        for section, kpis in sections:
            for kpi in kpis:
                name = KPI_MASTER[kpi]  # 越界直接 KeyError
                rows.append([freq, section, kpi, name, OWNER[freq], DUE[freq], ARCH[freq], MISS])

    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)

    from collections import Counter
    cnt = Counter(r[0] for r in rows)
    print(f"写入 {OUT}")
    print(f"总行数：{len(rows)}；各档：{dict(cnt)}")
    for freq in PLAN:
        assert cnt[freq] >= 8, f"{freq} 档指标不足 8 个"

if __name__ == "__main__":
    main()
