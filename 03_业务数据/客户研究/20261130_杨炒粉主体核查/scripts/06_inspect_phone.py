# -*- coding: utf-8 -*-
"""06 复核同电话多主体组：看联系人/地址/来源，判断是否平台派单号。"""
import sys, io, re
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_db

PROV = ["黑龙江", "吉林", "辽宁", "内蒙古", "北京", "天津", "河北", "山西", "山东", "河南", "湖北", "湖南",
        "广东", "广西", "海南", "四川", "贵州", "云南", "陕西", "甘肃", "青海", "宁夏", "新疆", "西藏",
        "江苏", "浙江", "安徽", "福建", "江西", "上海", "重庆"]

def norm_address(a):
    if pd.isna(a):
        return ""
    s = re.sub(r"[（(][^（）()]*[）)]", "", str(a))
    s = re.sub(r"[\s·，。、'\"“”‘’\-\_/\\]", "", s)
    for p in PROV:
        if s.count(p) >= 2:
            idx = s.find(p, s.find(p) + 1)
            if idx > 0:
                s = s[:idx] + s[idx + len(p):]
    return s

def norm_phone(p):
    if pd.isna(p):
        return ""
    return str(p).strip().split("-")[0]

customers, profile, orders, v37 = load_db()
v37["amount"] = pd.to_numeric(v37["amount"], errors="coerce").fillna(0)
v37["phone_base"] = v37["phone"].map(norm_phone)
named = v37[v37["customer_name"].notna()].copy()

for ph, grp in named[named["phone_base"] != ""].groupby("phone_base"):
    if grp["customer_name"].nunique() >= 2:
        print("=" * 80)
        print("电话:", ph, " 主体:", sorted(grp["customer_name"].unique()))
        print(grp[["customer_name", "source", "contact", "phone", "address", "amount"]].to_string())
