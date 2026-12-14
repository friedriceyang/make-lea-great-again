# -*- coding: utf-8 -*-
"""02 探查 v37 空主体/无 cust_id 主体的地址、电话、来源样例。"""
import sys, io
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_db

c, pf, o, v = load_db()
v["amount"] = pd.to_numeric(v["amount"], errors="coerce").fillna(0)

empty_name = v[v["customer_name"].isna()]
print("空名称行数:", len(empty_name), " 来源:", empty_name["source"].unique().tolist())
print("空名称金额(元):", round(empty_name["amount"].sum(), 2),
      " 占v37金额比例:", round(empty_name["amount"].sum() / v["amount"].sum() * 100, 2), "%")
print("v37 总金额(元):", round(v["amount"].sum(), 2), " =", round(v["amount"].sum()/10000, 2), "万")

empty_id = v[v["cust_id"].isna()]
print("\n空 cust_id 行数:", len(empty_id), " 来源:", empty_id["source"].value_counts().to_dict())
print("空 cust_id 金额(元):", round(empty_id["amount"].sum(), 2),
      " 占比:", round(empty_id["amount"].sum() / v["amount"].sum() * 100, 2), "%")

named_no_id = v[v["customer_name"].notna() & v["cust_id"].isna()]
print("\n有名称无 cust_id 行数:", len(named_no_id), " 主体数:", named_no_id["customer_name"].nunique())
g = named_no_id.groupby("customer_name").agg(rows=("order_code", "count"), amt=("amount", "sum")).sort_values("amt", ascending=False)
g["amt_wan"] = (g["amt"] / 10000).round(2)
print(g.to_string())

print("\n空名称样例地址:")
for a in empty_name["address"].dropna().head(15):
    print(" -", a)
print("\n空名称 地址非空:", empty_name["address"].notna().sum(),
      " 电话非空:", empty_name["phone"].notna().sum(),
      " 联系人非空:", empty_name["contact"].notna().sum())

# 名称非空但 cust_id 非空 的主体
named_id = v[v["customer_name"].notna() & v["cust_id"].notna()]
print("\n有名称有 cust_id 行数:", len(named_id), " 主体数(按cust_id):", named_id["cust_id"].nunique(),
      " 主体数(按名称):", named_id["customer_name"].nunique())

# 电话样例
print("\n电话样例:", v["phone"].dropna().head(5).tolist())
