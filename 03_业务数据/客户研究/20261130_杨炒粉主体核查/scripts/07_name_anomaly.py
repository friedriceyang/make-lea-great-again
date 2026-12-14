# -*- coding: utf-8 -*-
"""07 名称规范性异常扫描 + 主体类型判定规则探查。"""
import sys, io, re
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx, load_db

product, summary, detail = load_xlsx()
customers, profile, orders, v37 = load_db()

names = sorted(set(summary["客户名称"]) | set(customers["name"]) | set(v37["customer_name"].dropna()))
print("总主体名:", len(names))
print("\n=== 括号混用 / 分公司 / 缺公司后缀 / 近似字号 ===")
for n in names:
    flags = []
    if "(" in n or ")" in n: flags.append("半角括号")
    if "（" in n or "）" in n: flags.append("全角括号")
    if "分公司" in n: flags.append("分公司")
    if not re.search(r"(公司|中心|厂|部|社|店|行|院|校|站|队)", n): flags.append("缺法人后缀")
    if "领先未来" in n: flags.append("领先未来系")
    if "天章" in n or "乐活" in n: flags.append("天章/乐活系")
    if flags:
        print(f"  {n}  -> {flags}")

print("\n=== 领先未来系全部 ===")
for n in names:
    if "领先" in n:
        print(" ", n)

print("\n=== 旅行社/服务类 ===")
for n in names:
    if any(k in n for k in ["旅行社", "服务", "供应链", "撮合", "运营"]):
        print(" ", n)

# 编码区域码分布
print("\n=== K2 编码 vs K3 编码一致性 ===")
k2 = summary.set_index("客户名称")["客户编码"].to_dict()
k3 = customers.set_index("name")["cust_id"].to_dict()
for n in sorted(set(k2) & set(k3)):
    if k2[n] != k3[n]:
        print("  编码不一致:", n, k2[n], k3[n])
print("done")

# 检查 detail 日期范围
detail["业务日期"] = pd.to_datetime(detail["业务日期"], errors="coerce")
print("\n明细日期范围:", detail["业务日期"].min(), "~", detail["业务日期"].max())
print("明细销售员:", detail["销售员"].unique())
