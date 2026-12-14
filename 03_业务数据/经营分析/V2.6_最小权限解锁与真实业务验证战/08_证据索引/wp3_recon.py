# -*- coding: utf-8 -*-
"""WP3 选样复算（只读底座，不回写历史）。
口径：deliver_status != 已取消 为有效成交行；金额=line_amt 求和；销量=qty 求和；
行次=有效行数；客户数=distinct cust_id；订单数=distinct order_id；渠道=order.platform_channel。
仅标准库。"""
import csv, io, json, os, collections, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
DIM = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战", "02_迁入数据表", "dim_sku.csv")
LINE = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战", "02_迁入数据表", "fact_order_line.csv")
ORD = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战", "02_迁入数据表", "fact_order.csv")

CANDIDATES = [
    "SKU-JW-152888899",
    "SKU-JD-100382092840",
    "SKU-JD-100148659078",
    "SKU-JW-1070601060000000000",
    "SKU-JW-100000687",
]

def read_csv(p):
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

dim = {r["sku_id"]: r for r in read_csv(DIM)}
orders = {r["order_id"]: r for r in read_csv(ORD)}
lines = read_csv(LINE)

agg = {s: {"line_amt": 0.0, "qty": 0, "lines": 0,
           "cust": set(), "orders": set(), "channels": set()} for s in CANDIDATES}

for ln in lines:
    sid = ln["sku_id"]
    if sid not in agg:
        continue
    od = orders.get(ln["order_id"], {})
    if od.get("deliver_status") == "已取消":
        continue
    a = agg[sid]
    try:
        a["line_amt"] += float(ln.get("line_amt") or 0)
    except ValueError:
        pass
    try:
        a["qty"] += int(float(ln.get("qty") or 0))
    except ValueError:
        pass
    a["lines"] += 1
    a["cust"].add(od.get("cust_id", ""))
    a["orders"].add(ln["order_id"])
    if od.get("platform_channel"):
        a["channels"].add(od["platform_channel"])

result = {"recon_at": datetime.datetime.now().isoformat(timespec="seconds"),
          "caliber": "deliver_status!=已取消", "samples": []}
for sid in CANDIDATES:
    a = agg[sid]
    d = dim.get(sid, {})
    result["samples"].append({
        "sku_id": sid,
        "sku_name": d.get("sku_name", ""),
        "brand": d.get("brand", ""),
        "cat_name": d.get("cat_name", ""),
        "spec": d.get("spec", ""),
        "unit": d.get("unit", ""),
        "sku_code_jd": d.get("sku_code_jd", ""),
        "sku_code_jw": d.get("sku_code_jw", ""),
        "sku_status": d.get("sku_status", ""),
        "channel_scope": d.get("channel_scope", ""),
        "line_amt": round(a["line_amt"], 2),
        "qty": a["qty"],
        "line_count": a["lines"],
        "cust_count": len([c for c in a["cust"] if c]),
        "order_count": len(a["orders"]),
        "channels": sorted(a["channels"]),
        "orders": sorted(a["orders"]),
    })

out = os.path.join(BASE, "V2.6_最小权限解锁与真实业务验证战", "08_证据索引", "wp3_recon.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

for s in result["samples"]:
    print(s["sku_id"], s["channel_scope"], "行次", s["line_count"], "金额", s["line_amt"],
          "销量", s["qty"], "客户", s["cust_count"], "订单", s["order_count"], "渠道", s["channels"])
print("written:", out)
