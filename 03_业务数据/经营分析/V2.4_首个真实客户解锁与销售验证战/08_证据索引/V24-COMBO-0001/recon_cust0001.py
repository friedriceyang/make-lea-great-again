# -*- coding: utf-8 -*-
"""V2.4 阶段1 内部优先对象 CUST-V2-0001 马先生 底座复算（只读，标准库）"""
import csv, json, os, io, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
V22 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.2_真实经营诊断与增长作战战役"
V23 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.3_真实销售执行闭环战"
CUST = "CUST-V2-0001"
OPP = "OPP22-C-016"
OUT = os.path.join(os.path.dirname(__file__), "recon_cust0001.json")

def read_csv(path):
    with io.open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

orders = read_csv(os.path.join(BASE, "fact_order.csv"))
lines = read_csv(os.path.join(BASE, "fact_order_line.csv"))
skus = read_csv(os.path.join(BASE, "dim_sku.csv"))
custs = read_csv(os.path.join(BASE, "dim_customer.csv"))

cust_orders = [o for o in orders if o["cust_id"] == CUST]
valid = [o for o in cust_orders if o["deliver_status"] != "已取消"]
cancel = [o for o in cust_orders if o["deliver_status"] == "已取消"]

def amt(o):
    try:
        return float(o["order_amt"] or 0)
    except ValueError:
        return 0.0

valid.sort(key=lambda o: o["order_date"])
valid_amt = round(sum(amt(o) for o in valid), 2)
status_break = {}
for o in valid:
    status_break[o["deliver_status"]] = status_break.get(o["deliver_status"], 0) + 1

# 明细归属
line_by_order = {}
for ln in lines:
    line_by_order.setdefault(ln["order_id"], []).append(ln)

detail_orders = [o for o in valid if o["order_id"] in line_by_order]
nodetail_orders = [o for o in valid if o["order_id"] not in line_by_order]

sku_map = {s["sku_id"]: s for s in skus}
sku_rows = {}
for o in detail_orders:
    for ln in line_by_order[o["order_id"]]:
        sid = ln["sku_id"]
        r = sku_rows.setdefault(sid, {"sku_id": sid, "qty": 0.0, "line_amt": 0.0,
                                     "orders": [], "orders_detail": []})
        try:
            r["qty"] += float(ln["qty"] or 0)
        except ValueError:
            pass
        try:
            r["line_amt"] += float(ln["line_amt"] or 0)
        except ValueError:
            pass
        r["orders"].append(o["order_id"])
        r["orders_detail"].append({"order_id": o["order_id"], "order_date": o["order_date"],
                                   "qty": ln["qty"], "unit_price": ln["unit_price"],
                                   "line_amt": ln["line_amt"], "unit": ln["unit"]})

# 间隔（相邻有效单）
dates = [o["order_date"] for o in valid]
intervals = []
for a, b in zip(dates, dates[1:]):
    da = datetime.date.fromisoformat(a)
    db = datetime.date.fromisoformat(b)
    intervals.append((db - da).days)

# dim_customer
cust_row = next((c for c in custs if c["cust_id"] == CUST), None)

# V2.2 C 表 / D 池
c22 = read_csv(os.path.join(V22, "02_客户经营分析", "C_客户分层候选表.csv"))
c22_row = next((c for c in c22 if c.get("cust_id") == CUST), None)
d22 = read_csv(os.path.join(V22, "03_客户增长机会", "D_客户增长机会池.csv"))
d22_row = next((c for c in d22 if c.get("opp_id") == OPP), None)

# V2.3 供货核验清单 / 审批 / 台账
f23 = read_csv(os.path.join(V23, "04_供货核验", "F_商品供货核验清单.csv"))
f23_hits = [r for r in f23 if r.get("cust_id") == CUST or r.get("opp_id") == OPP]
h23 = read_csv(os.path.join(V23, "07_审批记录", "H_审批清单.csv"))
h23_hits = [r for r in h23 if CUST in json.dumps(r, ensure_ascii=False) or OPP in json.dumps(r, ensure_ascii=False)]
g23 = read_csv(os.path.join(V23, "06_执行追踪台账", "G_V23执行追踪台账.csv"))
g23_hits = [r for r in g23 if CUST in json.dumps(r, ensure_ascii=False) or OPP in json.dumps(r, ensure_ascii=False)]

# SKU 明细 join dim_sku
sku_out = []
for sid, r in sorted(sku_rows.items(), key=lambda kv: kv[1]["line_amt"], reverse=True):
    s = sku_map.get(sid)
    hit = s is not None
    sku_out.append({
        "sku_id": sid,
        "in_dim_sku": hit,
        "sku_name": s["sku_name"] if hit else None,
        "brand": s["brand"] if hit else None,
        "cat_name": s["cat_name"] if hit else None,
        "spec": s["spec"] if hit else None,
        "unit_dim": s["unit"] if hit else None,
        "channel_scope": s["channel_scope"] if hit else None,
        "sku_status": s["sku_status"] if hit else None,
        "supply_price": s["supply_price"] if hit else None,
        "price_ceiling": s["price_ceiling"] if hit else None,
        "sku_code_jw": s["sku_code_jw"] if hit else None,
        "sku_code_jd": s["sku_code_jd"] if hit else None,
        "qty_sum": round(r["qty"], 2),
        "line_amt_sum": round(r["line_amt"], 2),
        "order_count": len(set(r["orders"])),
        "orders": sorted(set(r["orders"])),
        "orders_detail": r["orders_detail"],
    })

result = {
    "cust_id": CUST,
    "opp_id": OPP,
    "valid_order_count": len(valid),
    "cancel_order_count": len(cancel),
    "valid_amount": valid_amt,
    "repurchase_times": len(valid) - 1,
    "last_deal_date": dates[-1] if dates else None,
    "first_deal_date": dates[0] if dates else None,
    "status_breakdown_valid": status_break,
    "detail_order_count": len(detail_orders),
    "nodetail_order_count": len(nodetail_orders),
    "detail_order_ids": [o["order_id"] for o in detail_orders],
    "nodetail_order_ids": [o["order_id"] for o in nodetail_orders],
    "cancel_orders": [{"order_id": o["order_id"], "order_date": o["order_date"],
                       "order_amt": o["order_amt"], "cancel_reason": o["cancel_reason"]} for o in cancel],
    "intervals_days": intervals,
    "avg_interval_days": round(sum(intervals) / len(intervals), 2) if intervals else None,
    "valid_orders": [{"order_id": o["order_id"], "order_date": o["order_date"],
                       "order_amt": o["order_amt"], "deliver_status": o["deliver_status"],
                       "platform_channel": o["platform_channel"], "opp_id": o["opp_id"],
                       "sales_id": o["sales_id"], "data_source": o["data_source"],
                       "evidence_level": o["evidence_level"]} for o in valid],
    "distinct_sku_count": len(sku_out),
    "sku_rows": sku_out,
    "dim_customer": cust_row,
    "v22_C_row": c22_row,
    "v22_D_row": d22_row,
    "v23_F_hits": f23_hits,
    "v23_H_hits": h23_hits,
    "v23_G_hits": g23_hits,
}

with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

# 控制台摘要
print("valid:", len(valid), "amount:", valid_amt, "cancel:", len(cancel))
print("detail:", len(detail_orders), "nodetail:", len(nodetail_orders))
print("distinct SKU:", len(sku_out), "avg interval:", result["avg_interval_days"])
print("last:", dates[-1], "first:", dates[0])
missing = [r["sku_id"] for r in sku_out if not r["in_dim_sku"]]
print("missing in dim_sku:", missing)
for r in sku_out:
    print(r["sku_id"], r["brand"], r["sku_name"][:28], r["qty_sum"], r["line_amt_sum"],
          "supply=", repr(r["supply_price"]), "ceiling=", repr(r["price_ceiling"]),
          "scope=", r["channel_scope"], "status=", r["sku_status"])
