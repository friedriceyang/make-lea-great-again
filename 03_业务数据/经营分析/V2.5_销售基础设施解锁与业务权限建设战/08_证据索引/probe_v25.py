# -*- coding: utf-8 -*-
import csv, io, os, json, collections, re

V21 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
V22 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.2_真实经营诊断与增长作战战役"
V23 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.3_真实销售执行闭环战"

def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def dump(root):
    out={}
    for dp,_,fns in os.walk(root):
        for fn in sorted(fns):
            if fn.lower().endswith(".csv"):
                p=os.path.join(dp,fn); rows=read(p)
                out[os.path.relpath(p,root)]={"rows":len(rows),"header":list(rows[0].keys()) if rows else []}
    return out

print("=== V2.2 ==="); print(json.dumps(dump(V22), ensure_ascii=False, indent=1))
print("=== V2.3 ==="); print(json.dumps(dump(V23), ensure_ascii=False, indent=1))

cust = read(os.path.join(V21,"dim_customer.csv"))
sku = read(os.path.join(V21,"dim_sku.csv"))
order = read(os.path.join(V21,"fact_order.csv"))
line = read(os.path.join(V21,"fact_order_line.csv"))
dq = read(os.path.join(V21,"fact_data_quality.csv"))

def cnt(rows,k): return dict(collections.Counter(r[k] for r in rows))
print("\n=== dim_customer ===")
print("cust_type:", cnt(cust,"cust_type"))
print("evidence_level:", cnt(cust,"evidence_level"))
print("data_source:", cnt(cust,"data_source"))
print("merge_flag:", cnt(cust,"merge_flag"))
print("cust_status:", cnt(cust,"cust_status"))
print("parent empty:", sum(1 for r in cust if not r["parent_cust_id"].strip()))
phone=[r["cust_short_name"] for r in cust]
print("short_name mask/占位:", sum(1 for v in phone if ("*" in v or "掩码" in v or "占位" in v)), "empty:", sum(1 for v in phone if not v.strip()))
nm=collections.Counter(r["cust_name"] for r in cust)
dup={k:v for k,v in nm.items() if v>1}
print("dup name groups:", len(dup), "top:", nm.most_common(10))
print("name samples:", [r["cust_name"] for r in cust[:8]])

print("\n=== dim_sku ===")
print("brand empty:", sum(1 for r in sku if not r["brand"].strip()))
print("cat_name:", cnt(sku,"cat_name"))
print("unit empty:", sum(1 for r in sku if not r["unit"].strip()))
print("spec empty:", sum(1 for r in sku if not r["spec"].strip()))
print("supply_price empty:", sum(1 for r in sku if not r["supply_price"].strip()))
print("price_ceiling empty:", sum(1 for r in sku if not r["price_ceiling"].strip()))
print("channel_scope:", cnt(sku,"channel_scope"))
print("sku_status:", cnt(sku,"sku_status"))

print("\n=== fact_order ===")
print("channel:", cnt(order,"platform_channel"))
print("deliver_status:", cnt(order,"deliver_status"))
valid=[r for r in order if r["deliver_status"]!="已取消"]
print("valid:", len(valid), "cancel:", len(order)-len(valid))
vo={r["order_id"] for r in valid}; lo={r["order_id"] for r in line}
missing=vo-lo
print("valid missing line:", len(missing), "by channel:", dict(collections.Counter(r["platform_channel"] for r in order if r["order_id"] in missing)))
print("line rows:", len(line), "line unit empty:", sum(1 for r in line if not r["unit"].strip()))

print("\n=== DQ ===")
for r in dq: print(r["issue_id"], r["table_name"], r["field_name"], r["issue_type"], r["severity"], r["error_count"], r["issue_status"])
