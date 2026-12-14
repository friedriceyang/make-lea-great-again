# -*- coding: utf-8 -*-
"""08 RDC 两条线 9 月以来口径重算：ops.db orders 线 + xlsx 明细线。"""
import sys, io, json, os
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx, load_db, RDC_IDS, RDC_CUTOFF, OUT_DIR, wan

product, summary, detail = load_xlsx()
customers, profile, orders, v37 = load_db()
detail["金额(元)"] = pd.to_numeric(detail["金额(元)"], errors="coerce").fillna(0)
detail["业务日期"] = pd.to_datetime(detail["业务日期"], errors="coerce")
orders["amt"] = pd.to_numeric(orders["amt"], errors="coerce").fillna(0)

res = {}
for cid, nm in RDC_IDS.items():
    # xlsx 明细线
    xd = detail[detail["客户编码"] == cid]
    xd_post = xd[xd["业务日期"] >= pd.Timestamp(RDC_CUTOFF)]
    xd_pre = xd[xd["业务日期"] < pd.Timestamp(RDC_CUTOFF)]
    # orders 线（period 月度）
    od = orders[orders["cust_id"] == cid].copy()
    od["period_dt"] = pd.to_datetime(od["period"], errors="coerce")
    od_post = od[od["period_dt"] >= pd.Timestamp(RDC_CUTOFF)]
    od_pre = od[od["period_dt"] < pd.Timestamp(RDC_CUTOFF)]
    res[nm] = {
        "编码": cid,
        "xlsx明细_全量_笔数": len(xd), "xlsx明细_全量_万元": wan(xd["金额(元)"].sum()),
        "xlsx明细_9月以来_笔数": len(xd_post), "xlsx明细_9月以来_万元": wan(xd_post["金额(元)"].sum()),
        "xlsx明细_9月前_笔数": len(xd_pre), "xlsx明细_9月前_万元": wan(xd_pre["金额(元)"].sum()),
        "orders_全量_笔数": len(od), "orders_全量_万元": wan(od["amt"].sum()),
        "orders_9月以来_笔数": len(od_post), "orders_9月以来_万元": wan(od_post["amt"].sum()),
        "orders_9月前_笔数": len(od_pre), "orders_9月前_万元": wan(od_pre["amt"].sum()),
    }
print(json.dumps(res, ensure_ascii=False, indent=2))
tot = {k: sum(res[r][k] for r in res) for k in
       ["xlsx明细_全量_笔数", "xlsx明细_9月以来_笔数", "xlsx明细_9月前_笔数", "orders_全量_笔数", "orders_9月以来_笔数", "orders_9月前_笔数"]}
print("\n合计笔数:", tot)
print("xlsx 9月前剔除金额(万):", round(sum(res[r]["xlsx明细_9月前_万元"] for r in res), 2))
print("orders 9月前剔除金额(万):", round(sum(res[r]["orders_9月前_万元"] for r in res), 2))
