# -*- coding: utf-8 -*-
"""
V2.2 诊断派生数据集构建脚本（05杨炒锅·数据台账专员）
- 输入：V2.1 底座 02_迁入数据表（只读，不覆盖）
- 输出：v22_customer_snapshot.csv / v22_sku_snapshot.csv / v22_snapshot_recon.json
- 口径：有效口径（剔 deliver_status=已取消）为主；窗口 2024-03-26 ~ 2026-11-27；
  近期对照窗 2026-08-30 ~ 2026-11-28；沉默参考 >180 天无有效订单。
- 纯标准库，幂等可重跑；CSV 一律 utf-8-sig（UTF-8 BOM）。
- 红线：不虚构库存/供货价/资质/品类；主体分层均为联系人级候选，证据等级沿用源表「待核实/待核」。
"""

import csv
import json
import os
from collections import defaultdict, Counter
from datetime import date, datetime

# ----------------------------------------------------------------------------
# 路径与常量
# ----------------------------------------------------------------------------
V21_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
V22_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.2_真实经营诊断与增长作战战役"
OUT_DIR = os.path.join(V22_DIR, "07_数据补缺及质检")

BASE_DATE = date(2026, 11, 28)
RECENT90_START = date(2026, 8, 30)   # 含端点
SILENT_DAYS = 180
NEAR_DAYS = 30

ORDER_CSV = os.path.join(V21_DIR, "fact_order.csv")
LINE_CSV = os.path.join(V21_DIR, "fact_order_line.csv")
CUST_CSV = os.path.join(V21_DIR, "dim_customer.csv")
SKU_CSV = os.path.join(V21_DIR, "dim_sku.csv")


# ----------------------------------------------------------------------------
# 工具函数
# ----------------------------------------------------------------------------
def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_date(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        return datetime.strptime(s[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def fnum(s):
    s = (s or "").strip()
    if not s:
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def fmt_money(v):
    return f"{v:.2f}"


def days_between(d1, d2):
    if d1 is None or d2 is None:
        return ""
    return (d2 - d1).days


# ----------------------------------------------------------------------------
# 读取底座
# ----------------------------------------------------------------------------
orders = read_csv(ORDER_CSV)
lines = read_csv(LINE_CSV)
cust_rows = read_csv(CUST_CSV)
sku_rows = read_csv(SKU_CSV)

order_map = {o["order_id"]: o for o in orders}
cust_map = {c["cust_id"]: c for c in cust_rows}
sku_map = {s["sku_id"]: s for s in sku_rows}

VALID_STATUS = "已取消"
valid_order_ids = {o["order_id"] for o in orders if o["deliver_status"] != VALID_STATUS}

# 有效订单行（父订单非已取消）
valid_lines = [ln for ln in lines if ln["order_id"] in valid_order_ids]

# ----------------------------------------------------------------------------
# 客户汇总
# ----------------------------------------------------------------------------
cust_orders = defaultdict(list)
for o in orders:
    cust_orders[o["cust_id"]].append(o)

cust_lines = defaultdict(list)
for ln in valid_lines:
    cust_id = order_map[ln["order_id"]]["cust_id"]
    cust_lines[cust_id].append(ln)

customer_snapshot = []
for c in cust_rows:
    cid = c["cust_id"]
    all_o = cust_orders.get(cid, [])
    valid_o = [o for o in all_o if o["order_id"] in valid_order_ids]
    vlines = cust_lines.get(cid, [])

    valid_amt = sum(fnum(o["order_amt"]) for o in valid_o)
    dates = [parse_date(o["order_date"]) for o in valid_o]
    dates = [d for d in dates if d is not None]
    first_d = min(dates) if dates else None
    last_d = max(dates) if dates else None

    sku_set = {ln["sku_id"] for ln in vlines}
    channels = sorted({o["platform_channel"] for o in valid_o} |
                       {o["platform_channel"] for o in all_o if o["platform_channel"]})
    channel = "/".join(channels) if channels else ""

    repeat_times = max(0, len(valid_o) - 1)

    # 活跃状态（沉默参考 >180 天；近 30 天近期成交；31~180 活跃；无有效单 仅取消单未成交）
    note_parts = []
    if not valid_o:
        active = "仅取消单未成交"
    elif last_d is None:
        active = "日期待补"
        note_parts.append("含无日期有效单，未进日期窗口")
    else:
        gap = (BASE_DATE - last_d).days
        if gap <= NEAR_DAYS:
            active = "近期成交"
        elif gap <= SILENT_DAYS:
            active = "活跃"
        else:
            active = "沉默参考(>180天)"

    phone = c.get("cust_short_name", "")
    if "*" in phone:
        note_parts.append("掩码电话，不可作归并/查重依据")
    if phone.strip() == "1":
        note_parts.append("占位电话待补录")
    if len(vlines) == 0 and len(valid_o) > 0:
        note_parts.append("所属订单 JW 无商品明细，采购SKU数/行次为下限")
    note_parts.append("联系人层级，交易主体待核验")

    customer_snapshot.append({
        "cust_id": cid,
        "暂定名称": c.get("cust_name", ""),
        "渠道": channel,
        "省份": c.get("province", ""),
        "城市": c.get("city", ""),
        "有效订单数": len(valid_o),
        "有效金额": fmt_money(valid_amt),
        "首单日期": first_d.isoformat() if first_d else "",
        "最近成交日期": last_d.isoformat() if last_d else "",
        "采购间隔天数": days_between(first_d, last_d),
        "采购SKU数": len(sku_set),
        "采购行次": len(vlines),
        "复购次数": repeat_times,
        "活跃状态": active,
        "证据等级": c.get("evidence_level", ""),
        "待核验事项": "；".join(note_parts),
        "证据来源": "fact_order.csv / dim_customer.csv（V2.1 底座，有效口径）",
    })

customer_snapshot.sort(key=lambda r: float(r["有效金额"]), reverse=True)

# ----------------------------------------------------------------------------
# SKU 汇总
# ----------------------------------------------------------------------------
sku_lines = defaultdict(list)
for ln in valid_lines:
    sku_lines[ln["sku_id"]].append(ln)

# 同单共现：order -> sku 集合
order_skus = defaultdict(set)
for ln in valid_lines:
    order_skus[ln["order_id"]].add(ln["sku_id"])

# 共现对计数
pair_counter = defaultdict(Counter)
for skus in order_skus.values():
    skus = sorted(skus)
    for i, a in enumerate(skus):
        for b in skus[i + 1:]:
            pair_counter[a][b] += 1
            pair_counter[b][a] += 1

sku_cust = defaultdict(set)
sku_order = defaultdict(set)
sku_cust_orders = defaultdict(lambda: defaultdict(set))
for ln in valid_lines:
    o = order_map[ln["order_id"]]
    sku_cust[ln["sku_id"]].add(o["cust_id"])
    sku_order[ln["sku_id"]].add(ln["order_id"])
    sku_cust_orders[ln["sku_id"]][o["cust_id"]].add(ln["order_id"])

sku_snapshot = []
for sku_id, vlines in sku_lines.items():
    meta = sku_map.get(sku_id, {})
    amt = sum(fnum(ln["line_amt"]) for ln in vlines)
    qty = sum(fnum(ln["qty"]) for ln in vlines)
    recent = [ln for ln in vlines if (parse_date(order_map[ln["order_id"]]["order_date"]) or date(1900, 1, 1)) >= RECENT90_START]
    recent_amt = sum(fnum(ln["line_amt"]) for ln in recent)
    recent_qty = sum(fnum(ln["qty"]) for ln in recent)

    # 复购订单数：同一客户再次购买该 SKU 的订单数（Σ max(0, n-1)）
    repeat_orders = sum(max(0, len(orders_set) - 1)
                         for orders_set in sku_cust_orders[sku_id].values())

    channels = sorted({order_map[ln["order_id"]]["platform_channel"] for ln in vlines})
    channel = "/".join(channels)

    unit = (meta.get("unit") or "").strip()
    if not unit:
        line_units = {ln["unit"].strip() for ln in vlines if ln["unit"].strip()}
        unit = line_units.pop() if len(line_units) == 1 else ""
    if not unit:
        unit = "待核验"

    # Top 共现 SKU（前 3，带共现次数）
    co = pair_counter.get(sku_id) or Counter()
    top_co = co.most_common(3)
    co_parts = []
    for other_id, cnt in top_co:
        other_name = sku_map.get(other_id, {}).get("sku_name", other_id)
        co_parts.append(f"{other_name}({cnt}次)")
    co_str = "；".join(co_parts)

    notes = []
    if (meta.get("cat_id") or "") == "未分类":
        notes.append("品类主数据未建，归属待核验")
    if unit == "待核验":
        notes.append("单位缺失待商品主数据/接口补录")
    if not (meta.get("supply_price") or "").strip():
        notes.append("供货价/限价未授权，成本毛利空态")
    notes.append("库存与授权证据缺失，供货能力待核验")

    sku_snapshot.append({
        "sku_id": sku_id,
        "sku_name": meta.get("sku_name", ""),
        "渠道": channel,
        "单位": unit,
        "行金额": fmt_money(amt),
        "销量": int(qty),
        "订单行次": len(vlines),
        "成交客户数": len(sku_cust[sku_id]),
        "复购订单数": repeat_orders,
        "近90天行金额": fmt_money(recent_amt),
        "近90天销量": int(recent_qty),
        "Top共现SKU": co_str,
        "证据等级": meta.get("sku_status", ""),
        "待核验事项": "；".join(notes),
        "证据来源": "fact_order_line.csv / dim_sku.csv（V2.1 底座，有效口径行）",
    })

sku_snapshot.sort(key=lambda r: float(r["行金额"]), reverse=True)

# ----------------------------------------------------------------------------
# 写 CSV
# ----------------------------------------------------------------------------
os.makedirs(OUT_DIR, exist_ok=True)

CUST_FIELDS = ["cust_id", "暂定名称", "渠道", "省份", "城市", "有效订单数", "有效金额",
               "首单日期", "最近成交日期", "采购间隔天数", "采购SKU数", "采购行次",
               "复购次数", "活跃状态", "证据等级", "待核验事项", "证据来源"]
SKU_FIELDS = ["sku_id", "sku_name", "渠道", "单位", "行金额", "销量", "订单行次",
              "成交客户数", "复购订单数", "近90天行金额", "近90天销量", "Top共现SKU",
              "证据等级", "待核验事项", "证据来源"]


def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


cust_out = os.path.join(OUT_DIR, "v22_customer_snapshot.csv")
sku_out = os.path.join(OUT_DIR, "v22_sku_snapshot.csv")
write_csv(cust_out, CUST_FIELDS, customer_snapshot)
write_csv(sku_out, SKU_FIELDS, sku_snapshot)

# ----------------------------------------------------------------------------
# 对账留痕
# ----------------------------------------------------------------------------
all_amt = sum(fnum(o["order_amt"]) for o in orders)
valid_orders = [o for o in orders if o["order_id"] in valid_order_ids]
valid_amt = sum(fnum(o["order_amt"]) for o in valid_orders)
line_amt = sum(fnum(ln["line_amt"]) for ln in valid_lines)
line_qty = sum(fnum(ln["qty"]) for ln in valid_lines)

recon = {
    "基准日": BASE_DATE.isoformat(),
    "口径": "有效口径（剔 deliver_status=已取消）；行口径≠订单销售额",
    "锚点对账": {
        "fact_order 行数": len(orders),
        "fact_order_line 行数": len(lines),
        "dim_customer 行数": len(cust_rows),
        "dim_sku 行数": len(sku_rows),
        "全口径订单金额": round(all_amt, 2),
        "有效口径订单数": len(valid_orders),
        "有效口径订单金额": round(valid_amt, 2),
        "有效口径行金额": round(line_amt, 2),
        "有效口径销量": int(line_qty),
        "有效口径订单行次": len(valid_lines),
    },
    "派生数据集": {
        "v22_customer_snapshot.csv 行数": len(customer_snapshot),
        "v22_sku_snapshot.csv 行数": len(sku_snapshot),
        "快照中有有效订单客户数": sum(1 for r in customer_snapshot if r["有效订单数"] > 0),
        "快照中仅取消单客户数": sum(1 for r in customer_snapshot if r["有效订单数"] == 0),
        "快照中有成交记录 SKU 数": len(sku_snapshot),
        "dim_sku 未成交 SKU 数": len(sku_rows) - len(sku_snapshot),
    },
    "活跃状态分布": dict(Counter(r["活跃状态"] for r in customer_snapshot)),
}

with open(os.path.join(OUT_DIR, "v22_snapshot_recon.json"), "w", encoding="utf-8") as f:
    json.dump(recon, f, ensure_ascii=False, indent=2)

print(json.dumps(recon, ensure_ascii=False, indent=2))
