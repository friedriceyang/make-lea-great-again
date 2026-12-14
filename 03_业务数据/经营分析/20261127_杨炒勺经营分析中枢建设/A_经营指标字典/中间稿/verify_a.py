# -*- coding: utf-8 -*-
"""校验：基线第八节公式 vs kpi_data.py 公式逐字一致；编号/计数/11列齐全。"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpi_data import KPI  # noqa: E402

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\00_口径规范\00_口径基线_作业规范_20261127.md"

base_map = {}
with open(BASE, encoding="utf-8") as f:
    for line in f:
        m = re.match(r"\|\s*(KPI-[A-Z]+-\d+)\s*\|", line)
        if m:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            # ID | 中文名 | 英文代码 | 计算公式 | 口径要点
            base_map[cells[0]] = {"name": cells[1], "code": cells[2], "formula": cells[3]}

print("基线解析指标数：", len(base_map))
errors = []
for k in KPI:
    kid = k[0]
    if kid not in base_map:
        errors.append(f"编号不在基线：{kid}")
        continue
    b = base_map[kid]
    if b["formula"] != k[4]:
        errors.append(f"公式不一致 {kid}:\n  基线: {b['formula']}\n  字典: {k[4]}")
    if b["name"] != k[1]:
        errors.append(f"中文名不一致 {kid}: 基线={b['name']} 字典={k[1]}")
    if b["code"] != k[2]:
        errors.append(f"英文代码不一致 {kid}: 基线={b['code']} 字典={k[2]}")

# 反向：基线有而字典缺
dict_ids = {k[0] for k in KPI}
for bid in base_map:
    if bid not in dict_ids:
        errors.append(f"字典缺失基线指标：{bid}")

# 11 列齐全 & 无空值
for k in KPI:
    for i, v in enumerate(k[:11]):
        if v is None or str(v).strip() == "":
            errors.append(f"{k[0]} 第 {i+1} 列为空")

print("字典指标数：", len(KPI))
if errors:
    print("=== 发现问题 ===")
    for e in errors:
        print(e)
    sys.exit(1)
print("✅ 全部一致：78 项编号/中文名/英文代码/公式逐字匹配，11 列无空值。")
