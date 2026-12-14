# -*- coding: utf-8 -*-
"""11 定位交易明细中订单编号重复行（双线挂账只计一次口径）。"""
import sys, io
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import XLSX

raw = pd.read_excel(XLSX, sheet_name="交易明细", header=None)
data = raw.iloc[5:].copy()
data.columns = list(raw.iloc[4])
data = data.dropna(how="all").reset_index(drop=True)
print("数据行数:", len(data))
data["金额(元)"] = pd.to_numeric(data["金额(元)"], errors="coerce").fillna(0)
dup_codes = data["订单编号"].value_counts()
dup_codes = dup_codes[dup_codes > 1]
print("重复订单编号个数:", len(dup_codes))
print(dup_codes.to_string())
for code in dup_codes.index:
    sub = data[data["订单编号"] == code]
    print("\n---", code, "行数:", len(sub), "金额合计:", round(sub["金额(元)"].sum(), 2))
    print(sub[["客户名称", "客户编码", "业务日期", "产品一级", "产品二级", "单据来源", "销售员", "金额(元)"]].to_string())

# 汇总笔数 vs 明细行数
print("\n明细行数:", len(data), " 汇总合计行笔数: 2221")
