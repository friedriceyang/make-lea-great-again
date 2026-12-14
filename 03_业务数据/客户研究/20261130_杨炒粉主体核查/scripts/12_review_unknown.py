# -*- coding: utf-8 -*-
"""12 复核无法判定主体名单与地址线索。"""
import sys, io
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx, load_db

product, summary, detail = load_xlsx()
customers, profile, orders, v37 = load_db()
summary = summary[summary["客户编码"].astype(str).str.startswith("B")]
v37["amount"] = pd.to_numeric(v37["amount"], errors="coerce").fillna(0)

ent = pd.read_pickle(r"D:\makeleagreatagain\03_业务数据\客户研究\20261130_杨炒粉主体核查\evidence\_ent.pkl")
unk = ent[ent["主体类型"] == "无法判定"]
print("无法判定:", len(unk))
for _, r in unk.iterrows():
    addr = r["收货地址特征"]
    print(f"{r['客户编码']} | {r['现名称']} | {r['行政区域']} | {addr}")
