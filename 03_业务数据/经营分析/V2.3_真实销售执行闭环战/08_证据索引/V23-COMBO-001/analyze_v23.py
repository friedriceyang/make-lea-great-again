# -*- coding: utf-8 -*-
"""V2.3 JW 工程耗材组合证据复核（06杨炒勺），只读 V2.1/V2.2 底座，标准库。"""
import csv, os, io, json, collections
from itertools import combinations

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表")
V22 = os.path.join(BASE, "V2.2_真实经营诊断与增长作战战役")

ANCHORS = [
    ("SKU-JW-1070601060000000000", "空调软管"),
    ("SKU-JW-1080414050000000000", "全孔铝扣板"),
    ("SKU-JW-1070508010000000000", "防水胶带"),
    ("SKU-JW-1090409990000000000", "防水电线"),
]
COOC = [
    ("SKU-JW-1090602010000000000", "氧气表"),
    ("SKU-JW-1090424080000000000", "LED灯泡"),
    ("SKU-JW-1090407030000000000", "插排"),
    ("SKU-JW-1040103020000000000", "麻"),
]
TARGET = ANCHORS + COOC
TNAME = dict(TARGET)
TARGET_IDS = {sid for sid, _ in TARGET}
ANCHOR_IDS = {a for a, _ in ANCHORS}
COOC_IDS = {c for c, _ in COOC}
LEADS = ["CUST-V2-0060", "CUST-V2-0136", "CUST-V2-0041"]


def fnum(x):
    x = (x or "").strip().replace(",", "")
    if x == "":
        return 0.0
    try:
        return float(x)
    except ValueError:
        return 0.0


def inum(x):
    x = (x or "").strip().replace(",", "")
    try:
        return int(float(x))
    except ValueError:
        return 0


def read_csv(path):
    with io.open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


orders = {r["order_id"]: r for r in read_csv(os.path.join(V21, "fact_order.csv"))}
valid_ids = {oid for oid, o in orders.items() if o["deliver_status"] != "已取消"}
all_lines = read_csv(os.path.join(V21, "fact_order_line.csv"))
sku_dim = {r["sku_id"]: r for r in read_csv(os.path.join(V21, "dim_sku.csv"))}
cust_dim = {r["cust_id"]: r for r in read_csv(os.path.join(V21, "dim_customer.csv"))}

valid_lines = [l for l in all_lines if l["order_id"] in valid_ids]
cancel_lines = [l for l in all_lines if l["order_id"] not in valid_ids]

print("== 底座口径 ==")
print("fact_order 行:", len(orders), "| 有效订单(剔已取消):", len(valid_ids),
      "| 已取消:", len(orders) - len(valid_ids))
print("fact_order_line 行:", len(all_lines), "| 挂有效单:", len(valid_lines),
      "| 挂已取消单:", len(cancel_lines))
print("行内单位空:", sum(1 for l in all_lines if not l["unit"].strip()))

# ---------- 单 SKU 复算 ----------
per_sku = {}
for sid, name in TARGET:
    vlines = [l for l in valid_lines if l["sku_id"] == sid]
    clines = [l for l in cancel_lines if l["sku_id"] == sid]
    vorders = sorted({l["order_id"] for l in vlines})
    vcusts = sorted({orders[o]["cust_id"] for o in vorders})
    dup_pair = collections.Counter((l["order_id"]) for l in vlines)
    dup_extra = sum(c - 1 for c in dup_pair.values() if c > 1)
    amt = round(sum(fnum(l["line_amt"]) for l in vlines), 2)
    qty = sum(inum(l["qty"]) for l in vlines)
    dates = sorted({orders[o]["order_date"] for o in vorders if orders[o]["order_date"]})
    per_sku[sid] = {
        "sku_name": name,
        "role": "锚点" if sid in ANCHOR_IDS else "共现",
        "valid_lines": len(vlines),
        "cancel_lines": len(clines),
        "valid_order_cnt": len(vorders),
        "valid_cust_cnt": len(vcusts),
        "cust_ids": vcusts,
        "line_amt": amt,
        "qty": qty,
        "dup_extra_lines": dup_extra,
        "unit_empty_lines": sum(1 for l in vlines if not l["unit"].strip()),
        "first_date": dates[0] if dates else "",
        "last_date": dates[-1] if dates else "",
        "order_ids": vorders,
        "line_detail": [
            {"line_id": l["line_id"], "order_id": l["order_id"],
             "qty": l["qty"], "unit": l["unit"], "unit_price": l["unit_price"],
             "line_amt": l["line_amt"], "date": orders[l["order_id"]]["order_date"],
             "cust_id": orders[l["order_id"]]["cust_id"]}
            for l in sorted(vlines, key=lambda x: (x["order_id"], x["line_id"]))
        ],
    }

# ---------- 同单共现 ----------
order_targets = collections.defaultdict(set)
order_all = collections.defaultdict(set)
for l in valid_lines:
    order_all[l["order_id"]].add(l["sku_id"])
    if l["sku_id"] in TARGET_IDS:
        order_targets[l["order_id"]].add(l["sku_id"])

t_orders = sorted(o for o, s in order_targets.items() if s)

pair_orders = collections.defaultdict(list)
for o in t_orders:
    for a, b in combinations(sorted(order_targets[o]), 2):
        pair_orders[(a, b)].append(o)

# 锚点 × 共现 同单证据
anchor_cooc_evidence = []
for o in t_orders:
    ts = order_targets[o]
    if ts & ANCHOR_IDS and ts & COOC_IDS:
        od = orders[o]
        anchor_cooc_evidence.append({
            "order_id": o, "date": od["order_date"], "cust_id": od["cust_id"],
            "channel": od["platform_channel"], "status": od["deliver_status"],
            "targets": sorted(ts),
            "target_names": [TNAME[x] for x in sorted(ts)],
            "all_sku_cnt": len(order_all[o]),
        })

# 仅锚点之间同单
anchor_only_orders = [o for o in t_orders if order_targets[o] <= ANCHOR_IDS]

# ---------- 关联客户 ----------
cust_orders = collections.defaultdict(list)
for o in t_orders:
    cust_orders[orders[o]["cust_id"]].append(o)
cust_rows = []
for cid, olist in sorted(cust_orders.items(), key=lambda kv: -len(kv[1])):
    c = cust_dim.get(cid, {})
    cust_rows.append({
        "cust_id": cid,
        "cust_name": c.get("cust_name", "（C表缺失）"),
        "cust_short_name": c.get("cust_short_name", ""),
        "cust_type": c.get("cust_type", ""),
        "province": c.get("province", ""),
        "city": c.get("city", ""),
        "cust_tier": c.get("cust_tier", ""),
        "cust_status": c.get("cust_status", ""),
        "evidence_level": c.get("evidence_level", ""),
        "target_order_cnt": len(olist),
        "order_ids": sorted(olist),
        "is_lead": cid in LEADS,
    })

# ---------- 与 V2.2 snapshot / G 池对账 ----------
snap_rows = read_csv(os.path.join(V22, r"07_数据补缺及质检\v22_sku_snapshot.csv"))
snap = {r["sku_id"]: r for r in snap_rows}
g_rows = read_csv(os.path.join(V22, r"05_商品增长机会\G_商品增长机会池.csv"))
gpool = {r["sku_id"]: r for r in g_rows}

recon = []
for sid, name in TARGET:
    s = snap.get(sid)
    g = gpool.get(sid)
    p = per_sku[sid]
    recon.append({
        "sku_id": sid, "sku_name": name,
        "v23_lines": p["valid_lines"], "v23_orders": p["valid_order_cnt"],
        "v23_cust": p["valid_cust_cnt"], "v23_amt": p["line_amt"], "v23_qty": p["qty"],
        "snap_lines": int(s["订单行次"]) if s and s["订单行次"] else None,
        "snap_cust": int(s["成交客户数"]) if s and s["成交客户数"] else None,
        "snap_amt": fnum(s["行金额"]) if s else None,
        "snap_qty": int(s["销量"]) if s and s["销量"] else None,
        "snap_cooc": s["Top共现SKU"] if s else "",
        "g_cooc": g["关联共现"] if g else "",
        "in_gpool": g is not None,
    })

out = {
    "meta": {
        "基准日": "2026-11-28",
        "口径": "有效订单 deliver_status≠已取消；行口径金额≠订单销售额；共现≠采购意向；JW 2,044 有效单无明细，结论为下限",
        "valid_orders": len(valid_ids),
        "valid_lines": len(valid_lines),
        "target_order_cnt": len(t_orders),
        "anchor_cooc_evidence_cnt": len(anchor_cooc_evidence),
        "anchor_only_order_cnt": len(anchor_only_orders),
        "target_cust_cnt": len(cust_rows),
    },
    "per_sku": per_sku,
    "pairs": {f"{a}|{b}": {"orders": olist, "cnt": len(olist),
                          "names": [TNAME[a], TNAME[b]]}
              for (a, b), olist in sorted(pair_orders.items())},
    "anchor_cooc_evidence": anchor_cooc_evidence,
    "customers": cust_rows,
    "leads": [{**{"cust_id": cid},
               **({k: cust_dim[cid].get(k, "") for k in ["cust_name", "cust_short_name",
                  "cust_type", "province", "city", "cust_tier", "cust_status", "evidence_level"]}
                  if cid in cust_dim else {"note": "C表缺失"})} for cid in LEADS],
    "recon": recon,
}

outpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v23_combo_result.json")
with io.open(outpath, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n== 单 SKU 复算（有效口径） ==")
for sid, p in per_sku.items():
    print(f"{p['role']} {p['sku_name']} {sid}")
    print(f"   行次={p['valid_lines']} 订单={p['valid_order_cnt']} 客户={p['valid_cust_cnt']} "
          f"行金额={p['line_amt']:.2f} 销量={p['qty']} 重复行={p['dup_extra_lines']} "
          f"单位空={p['unit_empty_lines']} 首单={p['first_date']} 最近={p['last_date']}")
    print("   cust:", p["cust_ids"])

print("\n== 锚点×共现 同单证据 ==")
for e in anchor_cooc_evidence:
    print(e["order_id"], e["date"], e["cust_id"], e["channel"], e["status"],
          e["target_names"], "订单内SKU数:", e["all_sku_cnt"])

print("\n== 组合涉及客户 ==")
for c in cust_rows:
    print(c["cust_id"], c["cust_name"], c["province"], c["city"], c["cust_type"],
          "订单数:", c["target_order_cnt"], "线索:" if c["is_lead"] else "", c["order_ids"])

print("\n== 对账 ==")
for r in recon:
    print(r["sku_name"], "V23 行/单/客/额/量:", r["v23_lines"], r["v23_orders"], r["v23_cust"],
          r["v23_amt"], r["v23_qty"], "| Snapshot:", r["snap_lines"], r["snap_cust"],
          r["snap_amt"], r["snap_qty"], "| G池:", r["in_gpool"])

print("\n== 共现对（组合内 8 SKU） ==")
for k, v in out["pairs"].items():
    print(v["names"], v["cnt"], v["orders"])

print("\nJSON ->", outpath)
