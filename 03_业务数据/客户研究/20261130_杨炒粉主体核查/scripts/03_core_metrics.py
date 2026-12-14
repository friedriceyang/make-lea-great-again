# -*- coding: utf-8 -*-
"""03 核心复算：五套口径、闭合校验、RDC 口径、金额冲突 TOP、真实可经营主体数。
输出 metrics.json 到 OUT_DIR，供台账生成脚本与报告引用。"""
import sys, io, json, re, os
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx, load_db, RDC_IDS, RDC_CUTOFF, OUT_DIR, wan

product, summary, detail = load_xlsx()
customers, profile, orders, v37 = load_db()

# 剔除合计行（客户编码列写「77家有交易」，非 B####-XXX### 编码）
summary = summary[summary["客户编码"].astype(str).str.startswith("B")].copy()

metrics = {}

# ---------- 1. xlsx 闭合 ----------
summary["交易金额(万)"] = pd.to_numeric(summary["交易金额(万)"], errors="coerce").fillna(0)
summary["订单笔数"] = pd.to_numeric(summary["订单笔数"], errors="coerce").fillna(0)
detail["金额(元)"] = pd.to_numeric(detail["金额(元)"], errors="coerce").fillna(0)

k2_n = len(summary)
k2_amt_wan = round(summary["交易金额(万)"].sum(), 2)
k2_orders = int(summary["订单笔数"].sum())
det_rows = len(detail)
det_amt_yuan = round(detail["金额(元)"].sum(), 2)
det_amt_wan = wan(det_amt_yuan)
closure_diff_yuan = round(det_amt_yuan - k2_amt_wan * 10000, 2)
metrics["xlsx_closure"] = {
    "K2_户数": k2_n,
    "汇总_订单笔数合计": k2_orders,
    "汇总_金额合计_万元": k2_amt_wan,
    "明细_行数": det_rows,
    "明细_金额合计_元": det_amt_yuan,
    "明细_金额合计_万元": det_amt_wan,
    "闭合差额_元(明细-汇总折元)": closure_diff_yuan,
    "闭合差额_万元": wan(closure_diff_yuan),
}
print("=== xlsx 闭合 ===")
print(json.dumps(metrics["xlsx_closure"], ensure_ascii=False, indent=2))

# 明细按编码聚合 vs 汇总按编码聚合，逐户差额
det_g = detail.groupby("客户编码")["金额(元)"].sum().rename("明细元")
sum_g = summary.set_index("客户编码")["交易金额(万)"].rename("汇总万")
cmp = sum_g.to_frame().join(det_g, how="outer")
cmp["明细万"] = (cmp["明细元"] / 10000).round(2)
cmp["差额万"] = (cmp["汇总万"] - cmp["明细万"]).round(2)
cmp = cmp[cmp["差额万"].abs() > 0.01]
print("\n汇总 vs 明细 逐户差额(>0.01万) 户数:", len(cmp))
print(cmp.sort_values("差额万").to_string())

# ---------- 2. 五套口径 ----------
k3_n = customers["cust_id"].nunique()
v37["amount"] = pd.to_numeric(v37["amount"], errors="coerce").fillna(0)
k4_n = v37.loc[v37["cust_id"].notna(), "cust_id"].nunique()
k5_n = v37.loc[v37["customer_name"].notna(), "customer_name"].nunique()
metrics["five_scopes"] = {
    "K1_资源库名单": {"主体数": None, "说明": "2.0表客户经理=杨帆全量(含有交易/零交易)；本次输入未提供2.0原始名单，无法在本子任务复算；契约预期96"},
    "K2_xlsx有交易": {"主体数": k2_n, "金额合计_万元": k2_amt_wan, "区间": "2026-04-01~2026-09-20", "来源": "xlsx 交易汇总"},
    "K3_opsdb_customers": {"主体数": k3_n, "区间": "2026-04-01~2026-09-20(同xlsx口径迁入)", "来源": "ops.db customers"},
    "K4_v37有cust_id": {"主体数": k4_n, "区间": "2026-04-01~2026-11-27", "来源": "ops.db v37_orders"},
    "K5_v37有名称": {"主体数": k5_n, "区间": "2026-04-01~2026-11-27", "来源": "ops.db v37_orders"},
}
print("\n=== 五套口径 ===")
print(json.dumps(metrics["five_scopes"], ensure_ascii=False, indent=2))

# 集合对照：编码集合 K2 vs K3
k2_ids = set(summary["客户编码"].dropna())
k3_ids = set(customers["cust_id"].dropna())
metrics["set_diff"] = {
    "仅K2有编码": sorted(k2_ids - k3_ids),
    "仅K3有编码": sorted(k3_ids - k2_ids),
    "K2∩K3编码数": len(k2_ids & k3_ids),
}
# 名称集合
k2_names = set(summary["客户名称"].dropna())
k3_names = set(customers["name"].dropna())
k5_names = set(v37.loc[v37["customer_name"].notna(), "customer_name"])
metrics["set_diff"]["仅K2有名称"] = sorted(k2_names - k3_names)
metrics["set_diff"]["仅K3有名称"] = sorted(k3_names - k2_names)
metrics["set_diff"]["仅K5有名称(不在K2/K3)"] = sorted(k5_names - k2_names - k3_names)
print("\n=== 集合对照 ===")
print(json.dumps(metrics["set_diff"], ensure_ascii=False, indent=2))

# ---------- 3. v37 空主体 ----------
en = v37[v37["customer_name"].isna()]
eid = v37[v37["cust_id"].isna()]
metrics["v37_empty"] = {
    "空名称_行数": len(en),
    "空名称_来源分布": en["source"].value_counts().to_dict(),
    "空名称_金额_元": round(en["amount"].sum(), 2),
    "空名称_金额_万元": wan(en["amount"].sum()),
    "空名称_占v37金额比例_%": round(en["amount"].sum() / v37["amount"].sum() * 100, 2),
    "空cust_id_行数": len(eid),
    "空cust_id_来源分布": eid["source"].value_counts().to_dict(),
    "空cust_id_金额_元": round(eid["amount"].sum(), 2),
    "空cust_id_金额_万元": wan(eid["amount"].sum()),
    "空cust_id_占v37金额比例_%": round(eid["amount"].sum() / v37["amount"].sum() * 100, 2),
    "v37总金额_元": round(v37["amount"].sum(), 2),
    "v37总金额_万元": wan(v37["amount"].sum()),
}
print("\n=== v37 空主体 ===")
print(json.dumps(metrics["v37_empty"], ensure_ascii=False, indent=2))

# 有名称无 cust_id 主体
noid = v37[v["customer_name"].notna() & v["cust_id"].isna()] if False else v37[(v37["customer_name"].notna()) & (v37["cust_id"].isna())]
ng = noid.groupby("customer_name").agg(rows=("order_code", "count"), amt=("amount", "sum")).sort_values("amt", ascending=False)
ng["amt_wan"] = (ng["amt"] / 10000).round(2)
metrics["v37_named_no_id"] = [
    {"名称": idx, "行数": int(r.rows), "金额_元": round(r.amt, 2), "金额_万元": r.amt_wan}
    for idx, r in ng.iterrows()
]
print("\n=== 有名称无 cust_id 主体 ===")
print(ng.to_string())

# ---------- 5. RDC 三条线 ----------
rdc = {}
for cid, nm in RDC_IDS.items():
    # xlsx 汇总
    sx = summary[summary["客户编码"] == cid]
    x_rows = int(sx["订单笔数"].sum()) if len(sx) else 0
    x_amt = round(float(sx["交易金额(万)"].iloc[0]), 2) if len(sx) else 0.0
    # xlsx 明细
    xd = detail[detail["客户编码"] == cid]
    xd_amt_yuan = round(xd["金额(元)"].sum(), 2)
    # ops.db orders
    od = orders[orders["cust_id"] == cid].copy()
    od["amt"] = pd.to_numeric(od["amt"], errors="coerce").fillna(0)
    od["period_dt"] = pd.to_datetime(od["period"], errors="coerce")
    od_post = od[od["period_dt"] >= pd.Timestamp(RDC_CUTOFF)]
    od_pre = od[od["period_dt"] < pd.Timestamp(RDC_CUTOFF)]
    # v37
    vd = v37[v37["cust_id"] == cid].copy()
    rdc[nm] = {
        "编码": cid,
        "xlsx汇总_笔数": x_rows, "xlsx汇总_金额_万元": x_amt,
        "xlsx明细_行数": len(xd), "xlsx明细_金额_元": xd_amt_yuan, "xlsx明细_金额_万元": wan(xd_amt_yuan),
        "orders_全量_笔数": len(od), "orders_全量_金额_万元": wan(od["amt"].sum()),
        "orders_9月以来_笔数": len(od_post), "orders_9月以来_金额_万元": wan(od_post["amt"].sum()),
        "orders_9月前_笔数": len(od_pre), "orders_9月前_金额_万元": wan(od_pre["amt"].sum()),
        "v37_行数": len(vd), "v37_金额_万元": wan(vd["amount"].sum()),
    }
metrics["rdc"] = rdc
print("\n=== RDC 三条线 ===")
print(json.dumps(rdc, ensure_ascii=False, indent=2))

# ---------- 9. 金额口径冲突 TOP10 ----------
# v37 按 cust_id 累计(元→万) vs customers.amt_wan；xlsx 汇总万
v37g = v37[v37["cust_id"].notna()].groupby("cust_id").agg(v37_amt=("amount", "sum"), v37_rows=("order_code", "count"))
v37g["v37_wan"] = (v37g["v37_amt"] / 10000).round(2)
cust = customers.set_index("cust_id")
xsum = summary.set_index("客户编码")
conf = v37g.join(cust[["name", "amt_wan"]], how="outer")
conf = conf.join(xsum["交易金额(万)"].rename("xlsx_wan"), how="left")
conf["diff_v37_vs_customers"] = (conf["v37_wan"] - conf["amt_wan"]).round(2)
conf["abs_diff"] = conf["diff_v37_vs_customers"].abs()
conf_top = conf.sort_values("abs_diff", ascending=False).head(10)
metrics["amount_conflict_top10"] = [
    {"cust_id": idx, "名称": r["name"], "v37_万元": None if pd.isna(r["v37_wan"]) else r["v37_wan"],
     "customers_amt_wan": None if pd.isna(r["amt_wan"]) else round(float(r["amt_wan"]), 2),
     "xlsx_万元": None if pd.isna(r["xlsx_wan"]) else round(float(r["xlsx_wan"]), 2),
     "差额_v37减customers_万元": None if pd.isna(r["diff_v37_vs_customers"]) else round(float(r["diff_v37_vs_customers"]), 2)}
    for idx, r in conf_top.iterrows()
]
print("\n=== 金额冲突 TOP10 (v37 vs customers) ===")
print(conf_top[["name", "v37_wan", "amt_wan", "xlsx_wan", "diff_v37_vs_customers"]].to_string())

os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "metrics.json"), "w", encoding="utf-8") as f:
    json.dump(metrics, f, ensure_ascii=False, indent=2, default=str)
print("\nmetrics.json 已写出")
