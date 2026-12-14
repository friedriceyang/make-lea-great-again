# -*- coding: utf-8 -*-
"""共享加载层：实读 xlsx 三 sheet 与 ops.db 四表，统一口径常量。
口径契约 V1：金额万元两位；明细保留元值；四套口径严禁相加。"""
import sqlite3, os
import pandas as pd

XLSX = r"C:\Users\LEA\Desktop\杨帆客户_FY26交易数据_剔平台链融_按2.0表_20261126.xlsx"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
OUT_DIR = r"D:\makeleagreatagain\03_业务数据\客户研究\20261130_杨炒粉主体核查"
SCRIPT_DIR = os.path.join(OUT_DIR, "scripts")

RDC_IDS = {
    "B0027-JLA001": "长春RDC",
    "B0037-HLA001": "哈市RDC",
    "B0021-LNA001": "沈阳RDC",
}
# 9 月以来口径分界（复盘报告附：RDC 仅保留 2026-09-01 以来业绩）
RDC_CUTOFF = "2026-09-01"


def load_xlsx():
    summary = pd.read_excel(XLSX, sheet_name="交易汇总", header=4)
    detail = pd.read_excel(XLSX, sheet_name="交易明细", header=4)
    product = pd.read_excel(XLSX, sheet_name="分产品汇总", header=4)
    # 去全空行
    summary = summary.dropna(how="all").reset_index(drop=True)
    detail = detail.dropna(how="all").reset_index(drop=True)
    return product, summary, detail


def load_db():
    con = sqlite3.connect(DB)
    customers = pd.read_sql("SELECT * FROM customers", con)
    profile = pd.read_sql("SELECT * FROM customer_profile", con)
    orders = pd.read_sql("SELECT * FROM orders", con)
    v37 = pd.read_sql("SELECT * FROM v37_orders", con)
    con.close()
    return customers, profile, orders, v37


def wan(yuan: float) -> float:
    """元 → 万元，两位小数。"""
    return round(float(yuan) / 10000.0, 2)


if __name__ == "__main__":
    p, s, d = load_xlsx()
    c, pf, o, v = load_db()
    print("xlsx 汇总", s.shape, "明细", d.shape, "分产品", p.shape)
    print("db customers", c.shape, "profile", pf.shape, "orders", o.shape, "v37", v.shape)
    print("\n交易汇总 空名称行数:", s["客户名称"].isna().sum())
    print("交易汇总 客户编码 空:", s["客户编码"].isna().sum())
    print("\nv37 source 分布:")
    print(v["source"].value_counts(dropna=False).to_string())
    print("\nv37 customer_name 空:", v["customer_name"].isna().sum(),
          " cust_id 空:", v["cust_id"].isna().sum())
    print("\nxlsx 明细 单据来源:")
    print(d["单据来源"].value_counts(dropna=False).to_string())
