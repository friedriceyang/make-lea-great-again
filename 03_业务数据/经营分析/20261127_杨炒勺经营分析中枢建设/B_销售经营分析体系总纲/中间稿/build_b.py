# -*- coding: utf-8 -*-
"""B 交付物：指标到模块映射 CSV（78 行）。禁止 pandas。"""
import csv
import os
import sys

sys.path.insert(0, r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\A_经营指标字典\中间稿")
from kpi_data import KPI  # noqa: E402

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\B_销售经营分析体系总纲"
CSV_PATH = os.path.join(ROOT, "B_指标到模块映射_20261127.csv")

# 模块编号 → 模块名（analysis-modules.md 十模块）
MODULE_NAME = {
    "1": "模块1 销售业绩分析",
    "2": "模块2 客户价值分析",
    "3": "模块3 客户增长与流失分析",
    "4": "模块4 商品与品类分析",
    "5": "模块5 渠道与平台分析",
    "6": "模块6 销售人员分析",
    "7": "模块7 销售漏斗分析",
    "8": "模块8 销售异常预警",
    "9": "模块9 销售增长机会",
    "10": "模块10 销售预测",
}

HEADERS = ["KPI编号", "中文名", "所属域", "对应十模块", "建议复盘频次", "当前可否计算", "说明"]

rows = []
for k in KPI:
    modules = k[12]
    mod_names = "；".join(MODULE_NAME[m] for m in modules.split(";"))
    rows.append([k[0], k[1], k[11], mod_names, k[13], k[14], k[15]])

with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADERS)
    w.writerows(rows)

print("CSV 写出：", CSV_PATH, "数据行：", len(rows))
# 统计可计算性
from collections import Counter
c = Counter(r[5] for r in rows)
print("可否计算分布：", dict(c))
