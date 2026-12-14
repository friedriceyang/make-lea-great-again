# -*- coding: utf-8 -*-
"""WP4 SKU-V26-001 背景指标复算（只读底座，标准库，禁 pandas）。"""
import csv, json, os
from collections import defaultdict

SKU = "SKU-JW-152888899"
BASES = {
    "P0": r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入\01_迁入数据表",
    "V2.1": r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表",
}

def read_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

result = {}
for tag, base in BASES.items():
    sku_p = os.path.join(base, "dim_sku.csv")
    line_p = os.path.join(base, "fact_order_line.csv")
    ord_p = os.path.join(base, "fact_order.csv")
    if not (os.path.exists(sku_p) and os.path.exists(line_p) and os.path.exists(ord_p)):
        result[tag] = {"exists": False}
        continue
    skus = read_csv(sku_p)
    orders = {r["order_id"]: r for r in read_csv(ord_p)}
    lines = read_csv(line_p)
    sku_rows = [r for r in skus if r["sku_id"] == SKU]
    hit_lines = [r for r in lines if r["sku_id"] == SKU]
    valid, cancelled = [], []
    for r in hit_lines:
        o = orders.get(r["order_id"], {})
        status = o.get("deliver_status", "")
        if status == "已取消":
            cancelled.append((r, o))
        else:
            valid.append((r, o))
    amts = [float(r["line_amt"] or 0) for r, _ in valid]
    qtys = [float(r["qty"] or 0) for r, _ in valid]
    custs = {o.get("cust_id", "") for _, o in valid}
    ords = {r["order_id"] for r, _ in valid}
    result[tag] = {
        "exists": True,
        "dim_sku_row": sku_rows[0] if sku_rows else None,
        "line_total": len(hit_lines),
        "valid_rows": len(valid),
        "cancelled_rows": len(cancelled),
        "amount": round(sum(amts), 2),
        "qty": round(sum(qtys), 2),
        "customers": len(custs - {""}),
        "orders": len(ords),
        "order_ids": sorted(ords),
        "cust_ids": sorted(c for c in custs if c),
    }

out = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.7_单通道业务能力验证与权限落地战\09_证据索引\wp4_recon.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False, indent=2))
