# -*- coding: utf-8 -*-
"""09 建表前预检：K2/K3 名称编码对照、profile 地区、v37-only 地址样例。"""
import sys, io
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx, load_db

product, summary, detail = load_xlsx()
customers, profile, orders, v37 = load_db()

k2 = summary[~summary["客户编码"].astype(str).str.startswith("B") == False]  # B 开头
k2 = summary[summary["客户编码"].astype(str).str.startswith("B")]
print("K2 户数:", len(k2), " K3 户数:", len(customers))
m2 = dict(zip(k2["客户名称"], k2["客户编码"]))
m3 = dict(zip(customers["name"], customers["cust_id"]))
print("仅K2名称:", sorted(set(m2) - set(m3)))
print("仅K3名称:", sorted(set(m3) - set(m2)))
print("名称交集:", len(set(m2) & set(m3)))
diff = [n for n in set(m2) & set(m3) if m2[n] != m3[n]]
print("编码不一致:", diff)

print("\nprofile 地区空值:", profile["province"].isna().sum(), "/", len(profile))
print(profile[["cust_id", "province", "city", "verify_status"]].head(5).to_string())

# v37-only 12 主体地址/地区
v37["amount"] = pd.to_numeric(v37["amount"], errors="coerce").fillna(0)
noid = v37[(v37["customer_name"].notna()) & (v37["cust_id"].isna())]
for nm, grp in noid.groupby("customer_name"):
    addr = grp["address"].dropna().iloc[0] if grp["address"].notna().any() else ""
    print(f"{nm} | {len(grp)}行 | {addr[:50]}")

# detail 中出现但 summary 没有的编码
det_ids = set(detail["客户编码"].dropna())
sum_ids = set(k2["客户编码"].dropna())
print("\n明细有/汇总无编码:", sorted(det_ids - sum_ids))
print("汇总有/明细无编码:", sorted(sum_ids - det_ids))
