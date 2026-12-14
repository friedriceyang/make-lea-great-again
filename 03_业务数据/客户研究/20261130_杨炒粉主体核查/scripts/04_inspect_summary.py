# -*- coding: utf-8 -*-
"""04 检查交易汇总尾部/合计行，确认真实客户户数与汇总口径。"""
import sys, io
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx
product, summary, detail = load_xlsx()
pd.set_option("display.max_rows", 200)
print(summary[["客户名称", "客户编码", "订单笔数", "交易金额(万)"]].tail(8).to_string())
print("\n行数:", len(summary))
# 找编码非 B 开头的行
mask = ~summary["客户编码"].astype(str).str.startswith("B")
print("\n非B编码行:")
print(summary[mask].to_string())
# 剔除合计/小计行后的客户行
cust = summary[~mask].copy()
print("\n剔除后客户户数:", len(cust))
print("剔除后 笔数合计:", cust["订单笔数"].sum(), " 金额合计(万):", round(cust["交易金额(万)"].sum(), 2))
print("明细 行数:", len(detail), " 金额合计(万):", round(detail["金额(元)"].sum()/10000, 2))
# 明细笔数按编码
dg = detail.groupby("客户编码").size()
cg = cust.set_index("客户编码")["订单笔数"]
j = cg.to_frame("汇总笔数").join(dg.rename("明细行数"), how="outer")
j["差"] = j["汇总笔数"] - j["明细行数"]
print("\n笔数对不上的户:")
print(j[j["差"].fillna(0) != 0].to_string())
