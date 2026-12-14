# -*- coding: utf-8 -*-
"""
WP2 最小客户主体核验突破 · 0001 底座复算（只读 V2.1–V2.6 历史产物，不回写）。
仅围绕 CUST-V2-0001 马先生，从 fact_order / fact_order_line / dim_customer 实读复算
订单数、金额、在途/签收、明细覆盖、SKU 数、城市、同名组、商机、审批状态与空表口径，
交叉 V2.5 主数据/归并裁决、V2.6 候选与证据清单。输出 wp2_recon.json 供交付物生成使用。
"""
import csv, io, os, json, re, collections, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表")
V22 = os.path.join(BASE, r"V2.2_真实经营诊断与增长作战战役\03_客户增长机会")
V24 = os.path.join(BASE, r"V2.4_首个真实客户解锁与销售验证战\01_客户筛选")
V25 = os.path.join(BASE, r"V2.5_销售基础设施解锁与业务权限建设战\01_客户主体主数据")
V25_APR = os.path.join(BASE, r"V2.5_销售基础设施解锁与业务权限建设战\05_业务授权体系")
V26 = os.path.join(BASE, r"V2.6_最小权限解锁与真实业务验证战\02_客户主体核验")
OUT = os.path.join(BASE, r"V2.7_单通道业务能力验证与权限落地战\09_证据索引\wp2_recon.json")

TARGET = "CUST-V2-0001"
BASELINE_DATE = datetime.date(2026, 11, 28)


def read_csv(p):
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def money(s):
    try:
        return round(float(s or 0), 2)
    except ValueError:
        return 0.0


# 1) 底座 dim_customer
dim = {r["cust_id"].strip(): r for r in read_csv(os.path.join(V21, "dim_customer.csv"))}
d = dim[TARGET]

name_index = collections.defaultdict(list)
phone_index = collections.defaultdict(list)
for cid, r in dim.items():
    name_index[r["cust_name"].strip()].append(cid)
    ph = r["cust_short_name"].strip()
    if ph:
        phone_index[ph].append(cid)

# 2) fact_order / fact_order_line
orders = read_csv(os.path.join(V21, "fact_order.csv"))
lines = read_csv(os.path.join(V21, "fact_order_line.csv"))
line_orders = collections.defaultdict(set)
for ln in lines:
    line_orders[ln["order_id"].strip()].add(ln["sku_id"].strip())

cos = [o for o in orders if o["cust_id"].strip() == TARGET]
valid = [o for o in cos if o["deliver_status"].strip() != "已取消"]
cancelled = [o for o in cos if o["deliver_status"].strip() == "已取消"]
valid_amt = round(sum(money(o["order_amt"]) for o in valid), 2)
status_cnt = collections.Counter(o["deliver_status"].strip() for o in valid)
with_line = [o for o in valid if o["order_id"].strip() in line_orders]
without_line = [o for o in valid if o["order_id"].strip() not in line_orders]
skus = set()
for o in with_line:
    skus |= line_orders[o["order_id"].strip()]
dates = sorted(o["order_date"].strip() for o in valid if o["order_date"].strip())
ph = d["cust_short_name"].strip()
same_name = [x for x in name_index[d["cust_name"].strip()] if x != TARGET]
same_phone = [x for x in phone_index.get(ph, []) if x != TARGET]

# 3) V2.2 D 池商机
opp = {}
for r in read_csv(os.path.join(V22, "D_客户增长机会池.csv")):
    opp[r["cust_id"].strip()] = r["opp_id"].strip()

# 4) V2.5 归并裁决
mg_by_cust = {}
for g in read_csv(os.path.join(V25, "归并裁决清单.csv")):
    for cid in [x.strip() for x in g["涉及contact_id清单"].split("；") if x.strip()]:
        mg_by_cust[cid] = {
            "组编号": g["组编号"].strip(),
            "疑似类型": g["疑似类型"].strip(),
            "记录数": g["记录数"].strip(),
            "涉及contact_id清单": g["涉及contact_id清单"].strip(),
            "裁决结论": g["裁决结论"].strip(),
            "区分证据现状": g["区分证据现状"].strip(),
            "待补证据": g["待补证据"].strip(),
        }

# 5) V2.5 主数据 / 关系
entity = next((r for r in read_csv(os.path.join(V25, "customer_entity.csv"))
                if r["关联联系人"].strip() == TARGET), None)
relation = next((r for r in read_csv(os.path.join(V25, "customer_contact_relation.csv"))
                 if r["contact_id"].strip() == TARGET), None)

# 6) 审批台账：引用 0001 的审批单及状态
apr = []
for r in read_csv(os.path.join(V25_APR, "J_审批台账.csv")):
    if TARGET in " ".join(r.values()):
        apr.append({"审批编号": r["审批编号"].strip(), "动作类别": r["动作类别"].strip(),
                    "审批状态": r["审批状态"].strip(), "审批人": r["审批人"].strip()})
apr_status = collections.Counter(a["审批状态"] for a in apr)

# 7) 空表口径
empty_facts = {}
for fn in ["fact_follow_task.csv", "fact_opportunity.csv", "fact_hist_purchase.csv", "fact_alert.csv"]:
    empty_facts[fn] = len(read_csv(os.path.join(V21, fn)))

# 8) V2.4 档位/总分
v24 = next((r for r in read_csv(os.path.join(V24, "A_首选客户评估报告.csv"))
            if r["cust_id"].strip() == TARGET), None)

result = {
    "基准日": BASELINE_DATE.isoformat(),
    "目标contact_id": TARGET,
    "范围说明": "仅 CUST-V2-0001 一户，不扩客户；历史目录只读，未登录后台、未触达、未导出。",
    "dim_customer": {
        "cust_name": d["cust_name"].strip(),
        "cust_short_name": ph,
        "cust_type": d["cust_type"].strip(),
        "province": d["province"].strip(),
        "city": d["city"].strip(),
        "parent_cust_id": d["parent_cust_id"].strip(),
        "merge_flag": d["merge_flag"].strip(),
        "data_source": d["data_source"].strip(),
        "evidence_level": d["evidence_level"].strip(),
        "owner_sales_id": d["owner_sales_id"].strip(),
        "first_deal_date": d["first_deal_date"].strip(),
        "last_deal_date": d["last_deal_date"].strip(),
    },
    "订单复算": {
        "底座订单总数(含取消)": len(cos),
        "有效订单数": len(valid),
        "有效金额": valid_amt,
        "已取消订单数": len(cancelled),
        "有效单状态拆分": dict(status_cnt),
        "在途数": status_cnt.get("在途", 0),
        "已签收数": status_cnt.get("已签收", 0),
        "有明细订单数": len(with_line),
        "无明细订单数": len(without_line),
        "无明细订单号": [o["order_id"].strip() for o in without_line],
        "可追溯SKU数": len(skus),
        "最早成交": dates[0] if dates else "",
        "最近成交": dates[-1] if dates else "",
        "有效订单号": [o["order_id"].strip() for o in sorted(valid, key=lambda x: x["order_date"])],
        "渠道": valid[0]["platform_channel"].strip() if valid else "",
        "订单data_source": sorted({o["data_source"].strip() for o in valid}),
        "订单evidence_level": sorted({o["evidence_level"].strip() for o in valid}),
        "sales_id": sorted({o["sales_id"].strip() for o in valid}),
    },
    "归并裁决": mg_by_cust.get(TARGET, {}),
    "同名": {"同名条数(含本户)": len(name_index[d["cust_name"].strip()]), "其他contact_id": same_name},
    "同号": {"其他contact_id": same_phone},
    "商机opp_id": opp.get(TARGET, ""),
    "V25实体": entity,
    "V25关系": relation,
    "审批台账": {"引用0001审批单数": len(apr), "状态分布": dict(apr_status), "明细": apr},
    "空表口径": empty_facts,
    "V24评估": None if not v24 else {"加权总分": v24["加权总分"].strip(), "档位": v24["档位"].strip(),
                                    "推荐结论": v24["推荐结论"].strip()},
}

with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

print("有效单", result["订单复算"]["有效订单数"], "金额", result["订单复算"]["有效金额"],
      "在途", result["订单复算"]["在途数"], "签收", result["订单复算"]["已签收数"],
      "有明细", result["订单复算"]["有明细订单数"], "无明细", result["订单复算"]["无明细订单数"],
      "SKU", result["订单复算"]["可追溯SKU数"], "城市", result["dim_customer"]["city"],
      "商机", result["商机opp_id"], "同名", result["同名"]["同名条数(含本户)"],
      "裁决", result["归并裁决"].get("裁决结论"), "审批", result["审批台账"]["状态分布"])
print("saved:", OUT)
