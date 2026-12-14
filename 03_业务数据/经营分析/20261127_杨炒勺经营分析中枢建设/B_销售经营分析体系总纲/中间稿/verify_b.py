# -*- coding: utf-8 -*-
"""B 自检：映射 CSV 78 行、编号与 A 字典一致、模块 1-10 覆盖、可否计算取值合法。"""
import csv
import os
import re
import sys
from collections import Counter

sys.path.insert(0, r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\A_经营指标字典\中间稿")
from kpi_data import KPI  # noqa: E402

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\B_销售经营分析体系总纲"
CSV_PATH = os.path.join(ROOT, "B_指标到模块映射_20261127.csv")
MD_PATH = os.path.join(ROOT, "B_销售经营分析体系总纲_V1.0_20261127.md")

with open(CSV_PATH, encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

errors = []
if len(rows) != 78:
    errors.append(f"映射行数={len(rows)}，应为 78")

a_ids = [k[0] for k in KPI]
b_ids = [r["KPI编号"] for r in rows]
if sorted(a_ids) != sorted(b_ids):
    errors.append("映射编号与 A 字典不一致")

valid_calc = {"可算", "数据未接入", "字段未建"}
mod_pat = re.compile(r"模块(\d+)")
covered_mods = set()
calc_dist = Counter()
for r in rows:
    if r["当前可否计算"] not in valid_calc:
        errors.append(f"{r['KPI编号']} 可否计算取值非法：{r['当前可否计算']}")
    calc_dist[r["当前可否计算"]] += 1
    mods = mod_pat.findall(r["对应十模块"])
    if not mods:
        errors.append(f"{r['KPI编号']} 未映射模块")
    for m in mods:
        covered_mods.add(m)
    for col in ["中文名", "所属域", "建议复盘频次", "说明"]:
        if not r[col].strip():
            errors.append(f"{r['KPI编号']} 列 {col} 为空")

if covered_mods != {str(i) for i in range(1, 11)}:
    errors.append(f"模块覆盖不全：{sorted(covered_mods)}")

# 总纲中出现的 KPI 编号须在 78 内
with open(MD_PATH, encoding="utf-8") as f:
    md = f.read()
md_ids = set(re.findall(r"KPI-[A-Z]+-\d+", md))
unknown = md_ids - set(a_ids)
if unknown:
    errors.append(f"总纲出现未知编号：{unknown}")

print("映射行数：", len(rows))
print("可否计算分布：", dict(calc_dist))
print("覆盖模块：", sorted(covered_mods, key=int))
print("总纲引用编号数：", len(md_ids))
if errors:
    print("=== 问题 ===")
    for e in errors:
        print(e)
    sys.exit(1)
print("✅ B 自检通过：78 行全覆盖、模块 1-10 齐、编号合法、可否计算取值规范。")
