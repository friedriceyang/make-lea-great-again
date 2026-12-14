import csv, json, os
from collections import Counter

BASE = r"H:/makeleagreatagain/03_业务数据/经营分析/V3.1_真实客户经营学习与精准销售策略训练战/数据底座"
OUT = r"H:/makeleagreatagain/07_Phase2_WorkBuddy版/_multiagent/main_verify/main_recompute.json"

def read_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

rows = read_csv(os.path.join(BASE, "订单交易事实表.csv"))
master = read_csv(os.path.join(BASE, "客户经营主表.csv"))
amounts = []
dates = []
customers = set()
orders = []
neg = []
for r in rows:
    a = float(r["金额(元)"] or 0)
    amounts.append(a)
    if r["业务日期"]:
        dates.append(r["业务日期"])
    if r["客户编码"]:
        customers.add(r["客户编码"])
    if r["订单编号"]:
        orders.append(r["订单编号"])
    if a < 0:
        neg.append({"订单编号": r["订单编号"], "客户名称": r["客户名称"], "金额": a})
order_counts = Counter(orders)
dup_orders = {k: v for k, v in order_counts.items() if v > 1}
months = sorted(set(d[:7] for d in dates))
l1 = Counter(r["产品一级"] for r in rows)
l2 = Counter(r["产品二级"] for r in rows)
res = {
    "source": "订单交易事实表.csv + 客户经营主表.csv",
    "fact_rows": len(rows),
    "headers": list(rows[0].keys()) if rows else [],
    "amount_sum_yuan": round(sum(amounts), 2),
    "amount_sum_wan": round(sum(amounts) / 10000, 2),
    "positive_count": sum(1 for a in amounts if a >= 0),
    "negative_count": sum(1 for a in amounts if a < 0),
    "negative_sum_yuan": round(sum(a for a in amounts if a < 0), 2),
    "zero_count": sum(1 for a in amounts if a == 0),
    "distinct_customers": len(customers),
    "distinct_orders": len(order_counts),
    "duplicate_order_groups": len(dup_orders),
    "duplicate_order_examples": list(dup_orders.items())[:5],
    "date_min": min(dates) if dates else None,
    "date_max": max(dates) if dates else None,
    "months_present": months,
    "months_missing_in_2026_04_09": sorted(set([f"2026-{m:02d}" for m in range(4, 10)]) - set(months)),
    "product_l1_top": l1.most_common(10),
    "product_l2_top": l2.most_common(10),
    "master_rows": len(master),
    "master_amount_sum_wan": round(sum(float(r["交易金额(万元)"] or 0) for r in master), 2),
    "negative_rows": neg[:20],
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
