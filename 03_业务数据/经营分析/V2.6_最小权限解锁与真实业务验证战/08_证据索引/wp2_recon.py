# -*- coding: utf-8 -*-
"""
WP2 小范围客户主体核验 · 底座复算（只读 V2.1–V2.5 历史产物，不回写）。
从 fact_order / fact_order_line / dim_customer 实读复算 V2.3/V2.4 既有 10 户试点的
订单数、金额、在途/签收、明细覆盖、SKU 数、城市、同名/同号线索，并交叉归并裁决清单。
输出 wp2_recon.json 供候选排序与交付物生成使用。
"""
import csv, io, os, json, re, collections, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表")
V22 = os.path.join(BASE, r"V2.2_真实经营诊断与增长作战战役\03_客户增长机会")
V23 = os.path.join(BASE, r"V2.3_真实销售执行闭环战\01_客户试点")
V24 = os.path.join(BASE, r"V2.4_首个真实客户解锁与销售验证战\01_客户筛选")
V25 = os.path.join(BASE, r"V2.5_销售基础设施解锁与业务权限建设战\01_客户主体主数据")
OUT = os.path.join(BASE, r"V2.6_最小权限解锁与真实业务验证战\08_证据索引\wp2_recon.json")

def read_csv(p):
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def money(s):
    try:
        return round(float(s or 0), 2)
    except ValueError:
        return 0.0

# 1) V2.5 C 清单：既有试点 contact_id 集合（只读基线，不重算其核验结论）
c_rows = read_csv(os.path.join(V25, "C_客户主体核验清单.csv"))
cand = collections.OrderedDict()
for r in c_rows:
    cid = r["contact_id"].strip()
    if cid and cid not in cand:
        cand[cid] = {"暂定名称": r["暂定名称"].strip(), "渠道": r["渠道"].strip()}

# 2) 底座 dim_customer
dim = {r["cust_id"].strip(): r for r in read_csv(os.path.join(V21, "dim_customer.csv"))}
# 同名 / 同号索引
name_index = collections.defaultdict(list)
phone_index = collections.defaultdict(list)
for cid, r in dim.items():
    name_index[r["cust_name"].strip()].append(cid)
    ph = r["cust_short_name"].strip()
    if ph:
        phone_index[ph].append(cid)

# 3) fact_order / fact_order_line
orders = read_csv(os.path.join(V21, "fact_order.csv"))
lines = read_csv(os.path.join(V21, "fact_order_line.csv"))
line_orders = collections.defaultdict(set)
sku_by_cust = collections.defaultdict(set)
for ln in lines:
    line_orders[ln["order_id"].strip()].add(ln["sku_id"].strip())

orders_by_cust = collections.defaultdict(list)
for o in orders:
    orders_by_cust[o["cust_id"].strip()].append(o)

# 4) 归并裁决清单
mg = read_csv(os.path.join(V25, "归并裁决清单.csv"))
mg_by_cust = {}
for g in mg:
    ids = [x.strip() for x in g["涉及contact_id清单"].split("；") if x.strip()]
    for cid in ids:
        mg_by_cust[cid] = {
            "组编号": g["组编号"].strip(),
            "疑似类型": g["疑似类型"].strip(),
            "裁决结论": g["裁决结论"].strip(),
            "区分证据现状": g["区分证据现状"].strip(),
        }

# 5) V2.2 D 池商机映射
opp = {}
for r in read_csv(os.path.join(V22, "D_客户增长机会池.csv")):
    opp[r["cust_id"].strip()] = r["opp_id"].strip()

# 6) V2.4 A 评估档位/总分
v24 = {}
for r in read_csv(os.path.join(V24, "A_首选客户评估报告.csv")):
    v24[r["cust_id"].strip()] = {"加权总分": r["加权总分"].strip(), "档位": r["档位"].strip()}

# 7) 数据质量清单中与姓名相关的问题
dq = read_csv(os.path.join(V21, "fact_data_quality.csv"))
dq_by_name = collections.defaultdict(list)
for d in dq:
    dq_by_name[d["sample_desc"]].append(d["issue_id"].strip())

BASELINE_DATE = datetime.date(2026, 11, 28)
result = {"基准日": BASELINE_DATE.isoformat(), "候选户": {}, "全表统计": {}}

name_dup = {n: ids for n, ids in name_index.items() if len(ids) > 1}
result["全表统计"]["dim_customer 行数"] = len(dim)
result["全表统计"]["fact_order 行数"] = len(orders)
result["全表统计"]["fact_order_line 行数"] = len(lines)
result["全表统计"]["同名组数量"] = len(name_dup)

for cid, meta in cand.items():
    d = dim.get(cid)
    if not d:
        result["候选户"][cid] = {"存在于底座": False, "暂定名称": meta["暂定名称"]}
        continue
    cos = orders_by_cust.get(cid, [])
    valid = [o for o in cos if o["deliver_status"].strip() != "已取消"]
    cancelled = [o for o in cos if o["deliver_status"].strip() == "已取消"]
    valid_amt = round(sum(money(o["order_amt"]) for o in valid), 2)
    cancel_amt = round(sum(money(o["order_amt"]) for o in cancelled), 2)
    status_cnt = collections.Counter(o["deliver_status"].strip() for o in valid)
    with_line = [o for o in valid if o["order_id"].strip() in line_orders]
    without_line = [o for o in valid if o["order_id"].strip() not in line_orders]
    skus = set()
    for o in with_line:
        skus |= line_orders[o["order_id"].strip()]
    dates = sorted(o["order_date"].strip() for o in valid if o["order_date"].strip())
    ph = d["cust_short_name"].strip()
    masked = bool(re.search(r"[*#xX×]", ph)) or (ph and not re.fullmatch(r"\d{11}", ph))
    same_name = [x for x in name_index[d["cust_name"].strip()] if x != cid]
    same_phone = [x for x in phone_index.get(ph, []) if x != cid]
    city = d["city"].strip()
    city_prefix_residual = city.startswith("省")
    gap_days = None
    if dates:
        last = datetime.date.fromisoformat(dates[-1])
        gap_days = (BASELINE_DATE - last).days
    rec = {
        "存在于底座": True,
        "暂定名称": d["cust_name"].strip(),
        "渠道": meta["渠道"],
        "省份": d["province"].strip(),
        "城市": city,
        "城市前缀残留": city_prefix_residual,
        "主体性质字段cust_type": d["cust_type"].strip(),
        "联系方式字段cust_short_name": ph,
        "号码掩码或非11位": masked,
        "同号其他contact_id": same_phone,
        "同名其他contact_id": same_name,
        "同名条数(含本户)": len(name_index[d["cust_name"].strip()]),
        "parent_cust_id": d["parent_cust_id"].strip(),
        "merge_flag": d["merge_flag"].strip(),
        "evidence_level": d["evidence_level"].strip(),
        "data_source": d["data_source"].strip(),
        "owner_sales_id": d["owner_sales_id"].strip(),
        "有效订单数": len(valid),
        "有效金额": valid_amt,
        "已取消订单数": len(cancelled),
        "已取消金额": cancel_amt,
        "有效单状态拆分": dict(status_cnt),
        "在途数": status_cnt.get("在途", 0),
        "已签收数": status_cnt.get("已签收", 0),
        "其他状态数": sum(v for k, v in status_cnt.items() if k not in ("在途", "已签收")),
        "有明细订单数": len(with_line),
        "无明细订单数": len(without_line),
        "明细覆盖率": round(len(with_line) / len(valid), 4) if valid else None,
        "可追溯SKU数": len(skus),
        "最早成交": dates[0] if dates else "",
        "最近成交": dates[-1] if dates else "",
        "距基准日天数": gap_days,
        "有效订单号": [o["order_id"].strip() for o in sorted(valid, key=lambda x: x["order_date"])],
        "无明细订单号": [o["order_id"].strip() for o in without_line],
        "商机opp_id": opp.get(cid, ""),
        "归并裁决": mg_by_cust.get(cid, {"组编号": "", "疑似类型": "", "裁决结论": "不在归并裁决清单", "区分证据现状": ""}),
        "V24档位": v24.get(cid, {}).get("档位", ""),
        "V24加权总分": v24.get(cid, {}).get("加权总分", ""),
    }
    result["候选户"][cid] = rec

with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

print("候选户:", len(result["候选户"]))
for cid, r in result["候选户"].items():
    if r.get("存在于底座"):
        print(cid, r["暂定名称"], "有效单", r["有效订单数"], "金额", r["有效金额"],
              "明细", r["有明细订单数"], "/", r["有效订单数"], "SKU", r["可追溯SKU数"],
              "最近", r["最近成交"], "同名", r["同名条数(含本户)"], "裁决", r["归并裁决"]["裁决结论"])
print("saved:", OUT)
