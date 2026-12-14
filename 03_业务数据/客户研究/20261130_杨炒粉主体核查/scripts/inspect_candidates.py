# -*- coding: utf-8 -*-
"""03 寻找 K1=96 资源库名单来源：检查候选 csv/xlsx 的行数与编码列。"""
import sys, io, csv, os
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

cands = [
 r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战\数据底座\客户经营主表.csv",
 r"D:\makeleagreatagain\03_业务数据\经营分析\V3.2_首批10户客户精准经营突破战\分析成果\77家客户重排结果.csv",
 r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入\01_迁入数据表\dim_customer.csv",
 r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表\dim_customer.csv",
 r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\客户档案.csv",
]
for f in cands:
    if os.path.exists(f):
        try:
            df = pd.read_csv(f, dtype=str)
            print(os.path.basename(f), df.shape, list(df.columns)[:8])
        except Exception as e:
            print(f, "ERR", e)
    else:
        print(f, "MISSING")

# V3.1 raw xlsx sheets
x = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战\_原始数据\客户交易数据_20260401_20260920.xlsx"
xl = pd.ExcelFile(x)
print("\nV3.1 raw sheets:", xl.sheet_names)
for sh in xl.sheet_names:
    d = pd.read_excel(x, sheet_name=sh, header=None)
    print(sh, d.shape)
