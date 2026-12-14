# -*- coding: utf-8 -*-
"""V2.5 WP2 真实业务数据复算（只读底座，标准库）。"""
import csv, io, os, json, collections, re, datetime

V21 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
TBL = os.path.join(V21, "02_迁入数据表")
RAW = os.path.join(V21, "01_原始数据")

def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

order = read(os.path.join(TBL, "fact_order.csv"))
line = read(os.path.join(TBL, "fact_order_line.csv"))
sku = read(os.path.join(TBL, "dim_sku.csv"))
dq = read(os.path.join(TBL, "fact_data_quality.csv"))

R = {}

# ---- fact_order ----
R["order_total"] = len(order)
R["order_channel"] = dict(collections.Counter(r["platform_channel"] for r in order))
R["deliver_status"] = dict(collections.Counter(r["deliver_status"] for r in order))

valid = [r for r in order if r["deliver_status"] != "已取消"]
cancel = [r for r in order if r["deliver_status"] == "已取消"]
R["valid_total"] = len(valid)
R["cancel_total"] = len(cancel)
R["valid_amt"] = round(sum(float(r["order_amt"] or 0) for r in valid), 2)

# ISS-001 order_date empty
R["order_date_empty"] = [r["order_id"] for r in order if not r["order_date"].strip()]
# ISS-003 cancel_reason empty among cancelled
R["cancel_reason_empty"] = len([r for r in cancel if not r["cancel_reason"].strip()])
R["cancel_amt"] = round(sum(float(r["order_amt"] or 0) for r in cancel), 2)

# ISS-004 sign_date earlier than order_date
def pd(s):
    s = (s or "").strip()
    try:
        return datetime.date.fromisoformat(s[:10])
    except Exception:
        return None
anom = []
for r in order:
    d1, d2 = pd(r["order_date"]), pd(r["sign_date"])
    if d1 and d2 and d2 < d1:
        anom.append((r["order_id"], r["order_date"], r["sign_date"], r["platform_channel"]))
R["sign_anomaly"] = anom

# ISS-006 duplicate platform order_no
nop = collections.Counter(r["order_no_platform"] for r in order if r["order_no_platform"].strip())
dup = {k: v for k, v in nop.items() if v > 1}
R["dup_platform_no_groups"] = len(dup)
R["dup_platform_no_rows"] = sum(v for v in dup.values())

# ISS-007 state=60 / 待核实
R["pending_verify"] = [r["order_id"] for r in order if r["deliver_status"] == "待核实"]
R["pending_verify_channel"] = dict(collections.Counter(r["platform_channel"] for r in order if r["deliver_status"] == "待核实"))

# ---- fact_order_line ----
R["line_total"] = len(line)
R["line_unit_empty"] = sum(1 for r in line if not r["unit"].strip())
R["line_unit_values"] = dict(collections.Counter(r["unit"].strip() for r in line if r["unit"].strip()))

order_chan = {r["order_id"]: r["platform_channel"] for r in order}
R["line_by_channel"] = dict(collections.Counter(order_chan.get(r["order_id"], "?") for r in line))

line_orders = {r["order_id"] for r in line}
all_missing = [r for r in order if r["order_id"] not in line_orders]
valid_missing = [r for r in valid if r["order_id"] not in line_orders]
R["missing_all"] = len(all_missing)
R["missing_all_channel"] = dict(collections.Counter(r["platform_channel"] for r in all_missing))
R["missing_valid"] = len(valid_missing)
R["missing_valid_channel"] = dict(collections.Counter(r["platform_channel"] for r in valid_missing))

# JW / JD line counts and valid line counts
jw_line = [r for r in line if order_chan.get(r["order_id"]) == "JW"]
jd_line = [r for r in line if order_chan.get(r["order_id"]) == "JD"]
R["line_jw"] = len(jw_line); R["line_jd"] = len(jd_line)
valid_ids = {r["order_id"] for r in valid}
R["line_jw_valid"] = sum(1 for r in jw_line if r["order_id"] in valid_ids)
R["line_jd_valid"] = sum(1 for r in jd_line if r["order_id"] in valid_ids)

# ---- dim_sku ----
R["sku_total"] = len(sku)
R["sku_unit_empty"] = sum(1 for r in sku if not r["unit"].strip())
R["sku_unit_values"] = dict(collections.Counter(r["unit"].strip() for r in sku if r["unit"].strip()))
R["sku_cat_name"] = dict(collections.Counter(r["cat_name"] for r in sku))
R["sku_cat_id"] = dict(collections.Counter(r["cat_id"] for r in sku))
R["sku_brand"] = dict(collections.Counter(r["brand"] for r in sku))
R["sku_spec_empty"] = sum(1 for r in sku if not r["spec"].strip())
R["sku_supply_price_empty"] = sum(1 for r in sku if not r["supply_price"].strip())
R["sku_price_ceiling_empty"] = sum(1 for r in sku if not r["price_ceiling"].strip())
R["sku_channel"] = dict(collections.Counter(r["channel_scope"] for r in sku))
R["sku_status"] = dict(collections.Counter(r["sku_status"] for r in sku))

# unit union
line_u = {r["unit"].strip() for r in line if r["unit"].strip()}
sku_u = {r["unit"].strip() for r in sku if r["unit"].strip()}
R["unit_union"] = sorted(line_u | sku_u)
R["unit_line_only"] = sorted(line_u - sku_u)
R["unit_sku_only"] = sorted(sku_u - line_u)

# ---- finishFlag from raw json ----
def scan_raw():
    res = {"finish_total": 0, "finish_by_channel": {"JW": 0, "JD": 0}, "files": {}}
    for fn in os.listdir(RAW):
        p = os.path.join(RAW, fn)
        if not fn.lower().endswith((".json", ".jsonl")):
            continue
        cnt = 0
        try:
            with io.open(p, encoding="utf-8") as f:
                txt = f.read()
            # count occurrences of finish flag =1
            cnt = len(re.findall(r'"salesReturnFinishFlag"\s*:\s*1\b', txt))
            if cnt == 0:
                cnt = len(re.findall(r'"finishFlag"\s*:\s*1\b', txt))
        except Exception as e:
            cnt = -1
        res["files"][fn] = cnt
    return res
R["raw_finishflag"] = scan_raw()

# ---- JW missing-detail distribution (lower bound, head only) ----
def amt(r):
    try: return float(r["order_amt"] or 0)
    except: return 0.0

R["missing_all_amt"] = round(sum(amt(r) for r in all_missing), 2)
R["missing_valid_amt"] = round(sum(amt(r) for r in valid_missing), 2)
R["missing_all_cancel"] = len([r for r in all_missing if r["deliver_status"] == "已取消"])
R["missing_valid_top_cust"] = collections.Counter(r["cust_id"] for r in valid_missing).most_common(15)
R["missing_valid_by_month"] = dict(sorted(collections.Counter((r["order_date"][:7] or "日期空") for r in valid_missing).items()))
R["missing_all_top_cust"] = collections.Counter(r["cust_id"] for r in all_missing).most_common(15)
# amount bands for valid missing
bands = {"0-1000": 0, "1000-5000": 0, "5000-10000": 0, "10000-50000": 0, "50000+": 0}
for r in valid_missing:
    a = amt(r)
    if a < 1000: bands["0-1000"] += 1
    elif a < 5000: bands["1000-5000"] += 1
    elif a < 10000: bands["5000-10000"] += 1
    elif a < 50000: bands["10000-50000"] += 1
    else: bands["50000+"] += 1
R["missing_valid_amt_band"] = bands
# JD in-base reconciliation
jd_orders = [r for r in order if r["platform_channel"] == "JD"]
jd_line = [r for r in line if order_chan.get(r["order_id"]) == "JD"]
R["jd_order_total"] = len(jd_orders)
R["jd_line_total"] = len(jd_line)
R["jd_order_amt"] = round(sum(amt(r) for r in jd_orders), 2)
R["jd_line_amt"] = round(sum(float(r["line_amt"] or 0) for r in jd_line), 2)

# DQ registered counts
R["dq"] = [{k: r[k] for k in ("issue_id", "table_name", "field_name", "rule_id", "issue_type", "severity", "error_count", "issue_status")} for r in dq]

out = os.path.join(os.path.dirname(__file__), "wp2_recon.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=1)

for k, v in R.items():
    print(k, "=", v)
