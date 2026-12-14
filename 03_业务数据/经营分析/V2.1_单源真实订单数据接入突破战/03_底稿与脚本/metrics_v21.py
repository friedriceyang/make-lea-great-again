#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
metrics_v21.py — V2.1 单源真实订单数据接入突破战 · 指标复算底稿（06杨炒勺）

用途：从 02_迁入数据表 CSV 只读复算全部本轮可算指标，输出 metrics_stat.json，
      供 H_首次真实经营复盘报告.md 引用与复核。脚本可重跑，不回写任何迁入表。

口径（冻结于 build_spec.md §7 / 口径基线第三节）：
- 有效口径：剔除 deliver_status=已取消（源 state=-10）；全口径另列，两套不相加。
- 金额：amt_kind=DEAL，单位元；销售额只来自 fact_order.order_amt。
- 时间：JW 本地时间；JD 已转东八区。1 条 JW 订单 orderTime 为空，单列说明。
- 客户：联系人层级归并键 cust_id，非成交主体口径。
- 仅用 Python 标准库（csv/json/os/collections/statistics/datetime），禁 pandas。

基准日：2026-11-28（周六，UTC+8）
"""

import csv
import json
import os
import statistics
from collections import defaultdict, Counter
from datetime import date

# ---------------------------------------------------------------------------
# 路径与常量
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(HERE)
TABLE_DIR = os.path.join(BASE_DIR, "02_迁入数据表")
OUT_JSON = os.path.join(HERE, "metrics_stat.json")
FLAG_SNAPSHOT = os.path.join(HERE, "order_flag_snapshot.json")

BASE_DATE = date(2026, 11, 28)
WINDOW_START = date(2026, 8, 30)
WINDOW_END = date(2026, 11, 28)
BIG_ORDER_THRESHOLD = 1_000_000.0  # KPI-ORD-10 默认阈值 100 万元，可配置并写明

CHANNELS = ["JW", "JD"]


def _f(value):
    """安全转 float；空/非法 → 0.0（金额字段入库前已校验非负）。"""
    if value is None:
        return 0.0
    value = str(value).strip().replace(",", "")
    if value == "":
        return 0.0
    try:
        return float(value)
    except ValueError:
        return 0.0


def _i(value):
    if value is None or str(value).strip() == "":
        return 0
    try:
        return int(float(str(value).strip()))
    except ValueError:
        return 0


def _parse_date(text):
    text = (text or "").strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def read_csv(name):
    path = os.path.join(TABLE_DIR, name)
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def round2(x):
    return round(float(x) + 0.0, 2)


# ---------------------------------------------------------------------------
# 1. 读表
# ---------------------------------------------------------------------------
orders_raw = read_csv("fact_order.csv")
lines_raw = read_csv("fact_order_line.csv")
cust_raw = read_csv("dim_customer.csv")
sku_raw = read_csv("dim_sku.csv")
perf_raw = read_csv("fact_sales_perf.csv")
dq_raw = read_csv("fact_data_quality.csv")

orders = []
for r in orders_raw:
    d = _parse_date(r["order_date"])
    orders.append({
        "order_id": r["order_id"],
        "platform_channel": r["platform_channel"],
        "cust_id": r["cust_id"],
        "order_date": d,
        "order_date_text": r["order_date"].strip(),
        "sign_date": _parse_date(r["sign_date"]),
        "order_amt": _f(r["order_amt"]),
        "amt_kind": r["amt_kind"],
        "deliver_status": r["deliver_status"],
        "return_flag": r["return_flag"],
        "sales_id": r["sales_id"].strip(),
        "valid": r["deliver_status"] != "已取消",
    })

sku_name = {r["sku_id"]: r["sku_name"] for r in sku_raw}
cust_name = {r["cust_id"]: r["cust_name"] for r in cust_raw}
cust_short = {r["cust_id"]: r["cust_short_name"] for r in cust_raw}
cust_last = {r["cust_id"]: _parse_date(r["last_deal_date"]) for r in cust_raw}

order_by_id = {o["order_id"]: o for o in orders}

# ---------------------------------------------------------------------------
# 2. 订单总览：双口径 × 渠道
# ---------------------------------------------------------------------------
def caliber_summary(order_list):
    out = {}
    for ch in CHANNELS + ["total"]:
        subset = order_list if ch == "total" else [o for o in order_list if o["platform_channel"] == ch]
        out[ch] = {
            "orders": len(subset),
            "amt": round2(sum(o["order_amt"] for o in subset)),
        }
    return out


full_orders = orders
valid_orders = [o for o in orders if o["valid"]]

overview = {
    "full": caliber_summary(full_orders),
    "valid": caliber_summary(valid_orders),
}

# 有效口径派生指标
valid_amt_total = overview["valid"]["total"]["amt"]
valid_ord_total = overview["valid"]["total"]["orders"]
valid_cust = {o["cust_id"] for o in valid_orders}
full_cust = {o["cust_id"] for o in full_orders}

overview["valid_avg_order_amt"] = round2(valid_amt_total / valid_ord_total) if valid_ord_total else None
overview["valid_cust_cnt"] = len(valid_cust)
overview["valid_avg_amt_per_cust"] = round2(valid_amt_total / len(valid_cust)) if valid_cust else None
overview["full_cust_cnt"] = len(full_cust)

# 订单金额中位数（有效口径，KPI-ORD-06）
valid_amts = sorted(o["order_amt"] for o in valid_orders)
overview["median_valid_order_amt"] = round2(statistics.median(valid_amts)) if valid_amts else None

# 大单占比（KPI-ORD-10，阈值 100 万元）
big = [o for o in valid_orders if o["order_amt"] >= BIG_ORDER_THRESHOLD]
overview["big_order"] = {
    "threshold": BIG_ORDER_THRESHOLD,
    "cnt": len(big),
    "amt": round2(sum(o["order_amt"] for o in big)),
    "share": round2(sum(o["order_amt"] for o in big) / valid_amt_total) if valid_amt_total else None,
}

# 渠道结构占比（KPI-ORD-08，有效口径）
overview["sales_id_distinct"] = sorted({o["sales_id"] for o in orders if o["sales_id"]})

overview["channel_share_valid"] = {
    ch: {
        "amt_share": round2(overview["valid"][ch]["amt"] / valid_amt_total) if valid_amt_total else None,
        "order_share": round2(overview["valid"][ch]["orders"] / valid_ord_total) if valid_ord_total else None,
    }
    for ch in CHANNELS
}

# ---------------------------------------------------------------------------
# 3. 客户结构（有效口径，联系人层级）
# ---------------------------------------------------------------------------
cust_orders = defaultdict(list)
for o in valid_orders:
    cust_orders[o["cust_id"]].append(o)

repeat_cust = {c: os_ for c, os_ in cust_orders.items() if len(os_) >= 2}
single_cust = {c: os_ for c, os_ in cust_orders.items() if len(os_) == 1}

cust_rank = []
for c, os_ in cust_orders.items():
    amt = round2(sum(o["order_amt"] for o in os_))
    cust_rank.append({
        "cust_id": c,
        "cust_name": cust_name.get(c, ""),
        "contact_phone": cust_short.get(c, ""),
        "channels": sorted({o["platform_channel"] for o in os_}),
        "order_cnt": len(os_),
        "amt": amt,
        "share": round2(amt / valid_amt_total) if valid_amt_total else None,
    })
cust_rank.sort(key=lambda x: (-x["amt"], -x["order_cnt"], x["cust_id"]))

top20_cust = []
for i, row in enumerate(cust_rank[:20], start=1):
    row2 = {"rank": i}
    row2.update(row)
    top20_cust.append(row2)

def _cr(n):
    return round2(sum(r["amt"] for r in cust_rank[:n]) / valid_amt_total) if valid_amt_total else None

customers = {
    "valid_cust_cnt": len(cust_orders),
    "repeat_cust_cnt_ge2": len(repeat_cust),
    "single_order_cust_cnt": len(single_cust),
    "repeat_cust_share": round2(len(repeat_cust) / len(cust_orders)) if cust_orders else None,
    "top20": top20_cust,
    "cr1": _cr(1),
    "cr3": _cr(3),
    "cr5": _cr(5),
    "note": "客户为联系人层级归并键（JW=姓名+手机；JD=收件人+手机），非成交主体；"
            "母子单位/机关本部与直属单位未归并，禁止按名称相似合并。",
}

# 参考：复购客户采购间隔（KPI-CUST-06 / GROW-08 受限参考，样本与口径待核）
intervals = []
for c, os_ in repeat_cust.items():
    ds = sorted(o["order_date"] for o in os_ if o["order_date"])
    if len(ds) >= 2:
        intervals.append((ds[-1] - ds[0]).days / (len(ds) - 1))
customers["avg_interval_days_repeat_ref"] = {
    "customers_with_two_dates": len(intervals),
    "avg_interval_days": round2(statistics.mean(intervals)) if intervals else None,
    "note": "仅复购客户、按相邻成交自然日间隔平均；联系人层级，年度集中采购型未打标签，样本仅供参考。",
}

# 参考：距最后成交 >180 天客户（沉睡兜底口径，KPI-GROW-04 受限参考）
dormant = []
for c, last in cust_last.items():
    if last is not None:
        days = (BASE_DATE - last).days
        if days > 180:
            dormant.append({"cust_id": c, "cust_name": cust_name.get(c, ""), "days_since_last": days})
dormant.sort(key=lambda x: -x["days_since_last"])
customers["dormant_gt180_ref"] = {
    "cnt": len(dormant),
    "note": "按分析日 2026-11-28 距 last_deal_date >180 天兜底计数；未套用 1.5×平均间隔（间隔样本不足）；"
            "联系人层级，沉睡/流失结论待 02杨炒粉 核验主体后出具。",
    "top10": dormant[:10],
}

# ---------------------------------------------------------------------------
# 4. 商品结构（订单行口径；覆盖范围受限，见 note）
# ---------------------------------------------------------------------------
line_by_order = defaultdict(list)
for r in lines_raw:
    line_by_order[r["order_id"]].append(r)

# 仅挂到有效订单的行参与排名；取消单的行单列计数
valid_line_rows = []
cancelled_line_rows = []
for r in lines_raw:
    o = order_by_id.get(r["order_id"])
    if o is None:
        continue
    (valid_line_rows if o["valid"] else cancelled_line_rows).append(r)

sku_agg = defaultdict(lambda: {"amt": 0.0, "qty": 0, "orders": set(), "channels": set()})
sku_cust = defaultdict(set)
for r in valid_line_rows:
    o = order_by_id[r["order_id"]]
    sku = r["sku_id"]
    sku_agg[sku]["amt"] += _f(r["line_amt"])
    sku_agg[sku]["qty"] += _i(r["qty"])
    sku_agg[sku]["orders"].add(r["order_id"])
    sku_agg[sku]["channels"].add(o["platform_channel"])
    sku_cust[sku].add(o["cust_id"])

products = {
    "line_cnt_total": len(lines_raw),
    "line_cnt_valid_orders": len(valid_line_rows),
    "line_cnt_cancelled_orders": len(cancelled_line_rows),
    "dim_sku_cnt": len(sku_raw),
    "sku_in_line_cnt": len(sku_agg),
    "total_line_amt": round2(sum(_f(r["line_amt"]) for r in valid_line_rows)),
    "total_qty": sum(_i(r["qty"]) for r in valid_line_rows),
    "covered_orders": {
        "with_lines": len(line_by_order),
        "without_lines": {
            "JW": sum(1 for o in full_orders if o["platform_channel"] == "JW" and o["order_id"] not in line_by_order),
            "JD": sum(1 for o in full_orders if o["platform_channel"] == "JD" and o["order_id"] not in line_by_order),
        },
    },
    "note": "排名基于 fact_order_line 行口径：JD 4360 单全带商品行；JW 仅 451 条详情订单有商品行，"
            "其余 2150 单无明细接口、未造行。行金额合计不等于订单销售额（JW 无明细订单金额未入行），"
            "SKU 占比分母只能用行口径合计，禁止与订单销售额占比混用。品类主数据未建，按 SKU 名称归并展示。",
}

sku_rank = []
for sku, a in sku_agg.items():
    sku_rank.append({
        "sku_id": sku,
        "sku_name": sku_name.get(sku, ""),
        "channels": sorted(a["channels"]),
        "order_cnt": len(a["orders"]),
        "cust_cnt": len(sku_cust[sku]),
        "line_amt": round2(a["amt"]),
        "qty": a["qty"],
        "amt_share_in_lines": round2(a["amt"] / products["total_line_amt"]) if products["total_line_amt"] else None,
    })

by_amt = sorted(sku_rank, key=lambda x: (-x["line_amt"], -x["qty"], x["sku_id"]))
by_qty = sorted(sku_rank, key=lambda x: (-x["qty"], -x["line_amt"], x["sku_id"]))
products["top20_by_amt"] = [dict(rank=i, **r) for i, r in enumerate(by_amt[:20], start=1)]
products["top20_by_qty"] = [dict(rank=i, **r) for i, r in enumerate(by_qty[:20], start=1)]

# 复购 SKU：出现在 ≥2 个不同订单（KPI-SKU-11）
products["repeat_sku_cnt_ge2_orders"] = sum(1 for a in sku_agg.values() if len(a["orders"]) >= 2)

# 关联共现 Top10（KPI-SKU-07，仅含有明细订单，覆盖受限）
pair_counter = Counter()
for oid, rows in line_by_order.items():
    o = order_by_id.get(oid)
    if o is None or not o["valid"]:
        continue
    skus = sorted({r["sku_id"] for r in rows})
    if len(skus) < 2:
        continue
    for i in range(len(skus)):
        for j in range(i + 1, len(skus)):
            pair_counter[(skus[i], skus[j])] += 1
cooccur = []
for (a, b), cnt in pair_counter.most_common(10):
    cooccur.append({
        "sku_a": a, "name_a": sku_name.get(a, ""),
        "sku_b": b, "name_b": sku_name.get(b, ""),
        "order_cooccur_cnt": cnt,
    })
products["cooccur_top10"] = cooccur

# 行口径单位缺失统计（引用 ISS-V2-009）
products["line_unit_empty"] = sum(1 for r in lines_raw if (r["unit"] or "").strip() == "")

# ---------------------------------------------------------------------------
# 5. 月度趋势（有效口径，2024-03 ~ 2026-11；环比等长月；全口径另列）
# ---------------------------------------------------------------------------
def month_key(d):
    return d.strftime("%Y-%m") if d else None

def _new_month_bucket():
    return {ch: {"orders": 0, "amt": 0.0} for ch in CHANNELS}

month_valid = defaultdict(_new_month_bucket)
month_full = defaultdict(_new_month_bucket)

for o in orders:
    mk = month_key(o["order_date"])
    if mk is None:
        continue
    month_full[mk][o["platform_channel"]]["orders"] += 1
    month_full[mk][o["platform_channel"]]["amt"] += o["order_amt"]
    if o["valid"]:
        month_valid[mk][o["platform_channel"]]["orders"] += 1
        month_valid[mk][o["platform_channel"]]["amt"] += o["order_amt"]

def _with_total(month_map):
    for mk, b in month_map.items():
        b["total"] = {
            "orders": sum(b[c]["orders"] for c in CHANNELS),
            "amt": round2(sum(b[c]["amt"] for c in CHANNELS)),
        }

_with_total(month_full)
_with_total(month_valid)

all_months = sorted({mk for mk in month_valid.keys()} | {mk for mk in month_full.keys()})

def _mom(cur_amt, prev_amt):
    if prev_amt in (None, 0) or prev_amt is None:
        return None
    return round2((cur_amt - prev_amt) / prev_amt)

monthly_valid = []
for mk in all_months:
    row = {"month": mk}
    for ch in CHANNELS + ["total"]:
        row[ch] = {"orders": month_valid[mk][ch]["orders"],
                   "amt": round2(month_valid[mk][ch]["amt"])}
    monthly_valid.append(row)

# 环比（等长月；上期为 0 或首月置空并注明）
for idx, row in enumerate(monthly_valid):
    for ch in CHANNELS + ["total"]:
        if idx == 0:
            row[ch]["mom"] = None
            row[ch]["mom_note"] = "首月，无上期"
        else:
            prev = monthly_valid[idx - 1][ch]
            row[ch]["mom"] = _mom(row[ch]["amt"], prev["amt"])
            if row[ch]["mom"] is None:
                row[ch]["mom_note"] = "上期销售额为 0 或样本不足，不计环比"

monthly_full = []
for mk in all_months:
    row = {"month": mk}
    for ch in CHANNELS + ["total"]:
        row[ch] = {"orders": month_full[mk][ch]["orders"],
                   "amt": round2(month_full[mk][ch]["amt"])}
    monthly_full.append(row)

undated = [o for o in orders if o["order_date"] is None]
monthly_trend = {
    "range": "2024-03 ~ 2026-11",
    "valid": monthly_valid,
    "full": monthly_full,
    "undated": [{
        "order_id": o["order_id"],
        "channel": o["platform_channel"],
        "amt": round2(o["order_amt"]),
        "deliver_status": o["deliver_status"],
        "sign_date": o["sign_date"].isoformat() if o["sign_date"] else "",
    } for o in undated],
    "note": "有效口径月度汇总不含 1 条无日期有效单 368,000.00 元；环比仅对有上月同口径金额的月份计算，"
            "首月/上期为 0 置空注明。",
}

# ---------------------------------------------------------------------------
# 6. 90 天窗口（2026-08-30 ~ 2026-11-28）
# ---------------------------------------------------------------------------
def in_window(o):
    return o["order_date"] is not None and WINDOW_START <= o["order_date"] <= WINDOW_END

win_full = [o for o in full_orders if in_window(o)]
win_valid = [o for o in valid_orders if in_window(o)]

def _status_dist(order_list):
    dist = Counter(o["deliver_status"] for o in order_list)
    return {k: dist.get(k, 0) for k in ["已签收", "在途", "待发货", "已取消", "待核实"]}

window_90d = {
    "start": WINDOW_START.isoformat(),
    "end": WINDOW_END.isoformat(),
    "full": caliber_summary(win_full),
    "valid": caliber_summary(win_valid),
    "status_distribution_full": _status_dist(win_full),
    "status_distribution_valid": _status_dist(win_valid),
    "note": "JW 本地时间；JD 已转东八区。窗口内无日期单不计入。",
}

# ---------------------------------------------------------------------------
# 7. 订单异常与质检
# ---------------------------------------------------------------------------
cancelled = [o for o in full_orders if o["deliver_status"] == "已取消"]
pending_verify = [o for o in full_orders if o["deliver_status"] == "待核实"]
sign_before = [o for o in valid_orders if o["sign_date"] is not None and o["order_date"] is not None
               and o["sign_date"] < o["order_date"]]

cancel_by_ch = {}
for ch in CHANNELS + ["total"]:
    subset = cancelled if ch == "total" else [o for o in cancelled if o["platform_channel"] == ch]
    full_ch = full_orders if ch == "total" else [o for o in full_orders if o["platform_channel"] == ch]
    cancel_by_ch[ch] = {
        "orders": len(subset),
        "amt": round2(sum(o["order_amt"] for o in subset)),
        "order_share": round2(len(subset) / len(full_ch)) if full_ch else None,
        "amt_share": round2(sum(o["order_amt"] for o in subset) /
                            sum(o["order_amt"] for o in full_ch)) if full_ch else None,
    }

# finishFlag=1 计数（读快照；fact_order.return_flag 暂保持 N，不算退货率）
flag1 = {"cnt": 0, "JW": 0, "JD": 0, "order_ids": []}
if os.path.exists(FLAG_SNAPSHOT):
    with open(FLAG_SNAPSHOT, "r", encoding="utf-8") as fh:
        flag_snap = json.load(fh)
    for oid, info in flag_snap.items():
        if info.get("salesReturnFinishFlag") == 1:
            flag1["cnt"] += 1
            flag1[info.get("channel", "")] = flag1.get(info.get("channel", ""), 0) + 1
            flag1["order_ids"].append(oid)

anomalies = {
    "cancel": {
        "by_channel": cancel_by_ch,
        "note": "取消单取消原因源接口未提供（ANM-003 / ISS-V2-003），客户取消与库存/供货取消不可分；"
                "取消单不计入有效口径。",
    },
    "return_finish_flag1": {
        "cnt": flag1["cnt"],
        "JW": flag1["JW"],
        "JD": flag1["JD"],
        "note": "salesReturnFinishFlag=1 共 %d 单（JW %d / JD %d）；退货完成标记字典未核实，"
                "return_flag 暂保持 N，不臆造退货含义，不出退货退款率结论（ANM-009 / ISS-V2-010）。"
                % (flag1["cnt"], flag1["JW"], flag1["JD"]),
    },
    "status_pending_verify": {
        "cnt": len(pending_verify),
        "order_ids": [o["order_id"] for o in pending_verify],
        "note": "state=60 枚举外取值（2024 年老单），标待核实，不臆造含义（ANM-008 / ISS-V2-007）。",
    },
    "no_date": {
        "cnt": len(undated),
        "orders": [{
            "order_id": o["order_id"], "channel": o["platform_channel"],
            "amt": round2(o["order_amt"]), "deliver_status": o["deliver_status"],
        } for o in undated],
        "note": "1 条 JW 订单 orderTime 为空（ANM-001 / ISS-V2-001），未进月度汇总。",
    },
    "no_lines": {
        "JW": products["covered_orders"]["without_lines"]["JW"],
        "JD": products["covered_orders"]["without_lines"]["JD"],
        "note": "JW 2150 单无明细接口，登记「明细待补」，不造行（ANM-002 / ISS-V2-002）。",
    },
    "sign_before_order": {
        "cnt": len(sign_before),
        "order_ids": [o["order_id"] for o in sign_before],
        "note": "sign_date 早于 order_date 的异常单（ANM-004 / ISS-V2-004），交付周期计算时剔除。",
    },
}

# ---------------------------------------------------------------------------
# 8. 履约分布与完成率（KPI-ORD-01）
# ---------------------------------------------------------------------------
fulfillment = {
    "distribution_full": _status_dist(full_orders),
    "distribution_valid": _status_dist(valid_orders),
}
for scope, order_list in [("full", full_orders), ("valid", valid_orders)]:
    signed = sum(1 for o in order_list if o["deliver_status"] == "已签收")
    fulfillment["fulfill_rate_" + scope] = round2(signed / len(order_list)) if order_list else None

ful_by_ch = {}
for ch in CHANNELS:
    vlist = [o for o in valid_orders if o["platform_channel"] == ch]
    signed = sum(1 for o in vlist if o["deliver_status"] == "已签收")
    ful_by_ch[ch] = {"signed": signed, "valid_orders": len(vlist),
                     "fulfill_rate": round2(signed / len(vlist)) if vlist else None}
fulfillment["by_channel_valid"] = ful_by_ch

# 平均交付周期（KPI-ORD-04，受限：异常单剔除；promise 无关）
cycle_days = []
for o in valid_orders:
    if o["deliver_status"] == "已签收" and o["sign_date"] and o["order_date"]:
        if o["sign_date"] >= o["order_date"]:
            cycle_days.append((o["sign_date"] - o["order_date"]).days)
fulfillment["avg_lead_days_ref"] = {
    "sample": len(cycle_days),
    "avg_days": round2(statistics.mean(cycle_days)) if cycle_days else None,
    "median_days": round2(statistics.median(cycle_days)) if cycle_days else None,
    "note": "已签收且下单/签收日期齐全、签收不早于下单的订单；自然日；异常早签单已剔除。",
}

# ---------------------------------------------------------------------------
# 9. perf 台账对账（fact_sales_perf 月×渠道 有效口径）
# ---------------------------------------------------------------------------
perf_amt = round2(sum(_f(r["actual_amt"]) for r in perf_raw))
perf_orders = sum(_i(r["order_cnt"]) for r in perf_raw)
perf_recon = {
    "perf_rows": len(perf_raw),
    "perf_valid_amt": perf_amt,
    "perf_valid_order_cnt": perf_orders,
    "undated_order_cnt": len(undated),
    "undated_valid_amt": round2(sum(o["order_amt"] for o in undated if o["valid"])),
    "valid_caliber_amt_total": round2(valid_amt_total),
    "note": "perf 为月×渠道有效口径汇总；无日期有效单未进 perf。perf cust_cnt 为月×渠道去重之和，"
            "跨月重复客户不代表去重客户数。",
}

# ---------------------------------------------------------------------------
# 10. 锚点对账（应对 build_spec §1.1 / §1.2 冻结锚点，0 差异放行）
# ---------------------------------------------------------------------------
anchors_expected = {
    "jw_full": {"orders": 2601, "amt": 27694787.27},
    "jd_full": {"orders": 4360, "amt": 18029663.70},
    "full_total": {"orders": 6961, "amt": 45724450.97},
    "jw_cancel": {"orders": 127, "amt": 3544637.55},
    "jw_valid": {"orders": 2474, "amt": 24150149.72},
    "valid_total_amt": 42179813.42,
    "lines": 7704, "customers": 4819, "skus": 4901,
}
anchors_actual = {
    "jw_full": {"orders": overview["full"]["JW"]["orders"], "amt": overview["full"]["JW"]["amt"]},
    "jd_full": {"orders": overview["full"]["JD"]["orders"], "amt": overview["full"]["JD"]["amt"]},
    "full_total": {"orders": overview["full"]["total"]["orders"], "amt": overview["full"]["total"]["amt"]},
    "jw_cancel": {"orders": cancel_by_ch["JW"]["orders"], "amt": cancel_by_ch["JW"]["amt"]},
    "jw_valid": {"orders": overview["valid"]["JW"]["orders"], "amt": overview["valid"]["JW"]["amt"]},
    "valid_total_amt": overview["valid"]["total"]["amt"],
    "lines": len(lines_raw), "customers": len(cust_raw), "skus": len(sku_raw),
}
anchor_diff = {}
for k in ["jw_full", "jd_full", "full_total", "jw_cancel", "jw_valid"]:
    anchor_diff[k] = {
        "orders": anchors_actual[k]["orders"] - anchors_expected[k]["orders"],
        "amt": round2(anchors_actual[k]["amt"] - anchors_expected[k]["amt"]),
    }
anchor_diff["valid_total_amt"] = round2(anchors_actual["valid_total_amt"] - anchors_expected["valid_total_amt"])
anchor_diff["lines"] = anchors_actual["lines"] - anchors_expected["lines"]
anchor_diff["customers"] = anchors_actual["customers"] - anchors_expected["customers"]
anchor_diff["skus"] = anchors_actual["skus"] - anchors_expected["skus"]

# ---------------------------------------------------------------------------
# 11. 数据质量台账摘要（KPI-ALERT-06/07/08 引用）
# ---------------------------------------------------------------------------
dq_summary = {
    "issue_cnt": len(dq_raw),
    "by_type": dict(Counter(r["issue_type"] for r in dq_raw)),
    "by_severity": dict(Counter(r["severity"] for r in dq_raw)),
    "conflict_open": sum(1 for r in dq_raw if r["issue_type"] == "口径混用" and r["issue_status"] != "已闭环"),
    "issues": [{
        "issue_id": r["issue_id"], "table": r["table_name"], "field": r["field_name"],
        "rule_id": r["rule_id"], "issue_type": r["issue_type"], "severity": r["severity"],
        "error_count": _i(r["error_count"]), "status": r["issue_status"], "owner": r["owner_role"],
    } for r in dq_raw],
}

# ---------------------------------------------------------------------------
# 12. 78 项指标字典对照（可算 / 受限可算 / 空态 + 原因）
# ---------------------------------------------------------------------------
# status: 可算 / 受限可算 / 空态
KPI_REVIEW = [
    # PERF 12
    ("KPI-PERF-01", "销售额", "可算", "双口径分渠道；DEAL 口径，来源 fact_order.order_amt。"),
    ("KPI-PERF-02", "订单数", "可算", "双口径分渠道；有效口径剔除已取消。"),
    ("KPI-PERF-03", "成交客户数", "可算", "有效口径按 cust_id 去重；联系人层级，非主体口径。"),
    ("KPI-PERF-04", "客单价", "可算", "有效口径销售额 ÷ 有效成交客户数（分母为客户数）。"),
    ("KPI-PERF-05", "订单均价", "可算", "有效口径销售额 ÷ 有效订单数（分母为订单数）。"),
    ("KPI-PERF-06", "目标完成率", "空态", "fact_sales_perf.target_amt 全空，无目标数据；不得以去年同期实绩代替目标。"),
    ("KPI-PERF-07", "目标缺口额", "空态", "无目标额，缺口额无法计算。"),
    ("KPI-PERF-08", "业绩同比", "受限可算", "数据自 2024-03 起；JD 约 200 条最老记录分页缺口，早期样本不全，"
     "同起止日对照口径未冻结，本轮不出同比结论，仅留月度实绩供后续对照。"),
    ("KPI-PERF-09", "业绩环比", "可算", "月度等长周期；首月/上期为 0 置空注明。"),
    ("KPI-PERF-10", "预计达成额", "空态", "预测值禁止写入实绩位；本轮不外推，不产出预计达成。"),
    ("KPI-PERF-11", "人均产出", "受限可算", "sales_id 去重仅 110 一人；dim_sales 未接入，在岗/折算数据缺失，不出人效结论。"),
    ("KPI-PERF-12", "单月波动偏离度", "受限可算", "近 6 个月（不含当月）基线在 2024 早期样本不足；本轮仅对近月可算，不套用 ±25% 判定。"),
    # CUST 12
    ("KPI-CUST-01", "存量客户数", "可算", "dim_customer 中 cust_status=有效 去重计数；联系人层级。"),
    ("KPI-CUST-02", "新增客户数", "受限可算", "first_deal_date 基于非取消订单首单；本轮未指定期内窗口、无上期基准，"
     "新增判定待 02杨炒粉 定窗口后出数。"),
    ("KPI-CUST-03", "客户贡献占比", "可算", "TOP 客户金额 ÷ 有效销售额；联系人层级归并规则已注明。"),
    ("KPI-CUST-04", "客户集中度 CR3", "可算", "并列报 CR1/CR3/CR5；联系人层级口径。"),
    ("KPI-CUST-05", "客均品类数", "空态", "品类主数据未建，cat_id 全为未分类，无法按品类去重。"),
    ("KPI-CUST-06", "平均采购间隔", "受限可算", "复购客户相邻成交日间隔可算参考值；联系人层级、年度集采型未打标签，样本不足，仅供参考。"),
    ("KPI-CUST-07", "M 金额分", "空态", "联系人层级+交易主体未核验，本轮不打分。"),
    ("KPI-CUST-08", "F 频次分", "空态", "同上，近 12 月频次打分本轮不执行。"),
    ("KPI-CUST-09", "R 活跃分", "空态", "同上，活跃度打分本轮不执行。"),
    ("KPI-CUST-10", "客户价值总分", "空态", "M/F/R 均未打分，CFR 总分不出。"),
    ("KPI-CUST-11", "客户分层", "空态", "主体未核验、评分缺失，A/B/C/D 分层本轮不判定。"),
    ("KPI-CUST-12", "客户价值迁移", "空态", "无上期分层快照，迁移矩阵不出。"),
    # ORD 10
    ("KPI-ORD-01", "履约完成率", "可算", "已签收 ÷ 有效订单；分渠道并列。"),
    ("KPI-ORD-02", "订单取消率", "可算", "已取消 ÷ 下单总数；分渠道；客户/库存取消原因未提供，不可分列。"),
    ("KPI-ORD-03", "退货退款率", "空态", "finishFlag=1 字典未核实，return_flag 暂 N；不算退货率结论（ISS-V2-010）。"),
    ("KPI-ORD-04", "平均交付周期", "受限可算", "已签收且日期齐全、早签异常单剔除；自然日；承诺时效字段缺失，仅出参考均值/中位数。"),
    ("KPI-ORD-05", "逾期交付率", "空态", "promise_days 全空，无承诺时效，无法判定逾期。"),
    ("KPI-ORD-06", "订单金额中位数", "可算", "有效口径 order_amt 中位数，与均价并列。"),
    ("KPI-ORD-07", "单订单 SKU 行数", "受限可算", "仅含有明细订单；JW 2150 单无明细，口径分母须注明，结果偏低。"),
    ("KPI-ORD-08", "渠道结构占比", "可算", "有效口径分渠道金额/订单占比。"),
    ("KPI-ORD-09", "账期逾期率", "空态", "ar_due_date/ar_paid_date/credit_days 全空，无回款账期数据。"),
    ("KPI-ORD-10", "大单占比", "可算", "阈值默认 100 万元（已写明）；有效口径。"),
    # SKU 11
    ("KPI-SKU-01", "SKU 销售额", "可算", "行口径 Σ line_amt GROUP BY sku_id；覆盖范围见商品段注。"),
    ("KPI-SKU-02", "SKU 销量", "可算", "行口径 Σ qty；单位未折算（7054 行单位空），混装口径待主数据补齐。"),
    ("KPI-SKU-03", "SKU 金额占比", "受限可算", "分母只能用行口径合计；行金额≠订单销售额（JW 多数单无明细），禁止混用占比。"),
    ("KPI-SKU-04", "品类金额占比", "空态", "品类主数据未建，全部未分类，不强行归类。"),
    ("KPI-SKU-05", "SKU 客户覆盖率", "受限可算", "分母为成交客户数；JW 无明细订单客户购买内容未知，覆盖率系统性低估。"),
    ("KPI-SKU-06", "单 SKU 品类内集中度", "空态", "无品类归属，品类内集中度不可算。"),
    ("KPI-SKU-07", "关联共现次数", "受限可算", "仅含有明细订单；JD 全覆盖、JW 仅 451 单，共现组合覆盖不全，仅供参考。"),
    ("KPI-SKU-08", "客均 SKU 数", "受限可算", "同覆盖率限制，JW 无明细部分低估。"),
    ("KPI-SKU-09", "在售品类数", "空态", "cat_id 全未分类，在售品类数不可算。"),
    ("KPI-SKU-10", "SKU 四象限归类", "空态", "缺本期/上期可比增速与成本数据，四象限本轮不归类。"),
    ("KPI-SKU-11", "复购 SKU 数", "受限可算", "≥2 个不同订单；行覆盖范围受限，结果为下限参考。"),
    # FUNNEL 11
    ("KPI-FUNNEL-01", "线索数", "空态", "fact_opportunity 本轮空表，无线索来源。"),
    ("KPI-FUNNEL-02", "有效商机数", "空态", "商机表空，无 A/B/C 级商机。"),
    ("KPI-FUNNEL-03", "阶段存量", "空态", "无商机阶段记录。"),
    ("KPI-FUNNEL-04", "阶段转化率", "空态", "无阶段进出记录。"),
    ("KPI-FUNNEL-05", "整体商机转化率", "空态", "无有效商机分母与成交商机关联。"),
    ("KPI-FUNNEL-06", "阶段停滞天数", "空态", "无 last_advance_date / stage_enter_date 记录。"),
    ("KPI-FUNNEL-07", "停滞商机预算额", "空态", "无商机预算；BUDGET 口径不计销售额。"),
    ("KPI-FUNNEL-08", "成交周期中位数", "空态", "商机侧成交-接触周期无记录；订单侧交付周期见 KPI-ORD-04。"),
    ("KPI-FUNNEL-09", "预计成交价值", "空态", "无商机与阶段转化率样本；预测/加权价值不入实绩。"),
    ("KPI-FUNNEL-10", "商机按期动作率", "空态", "fact_follow_task 空表。"),
    ("KPI-FUNNEL-11", "投标中标率", "空态", "无投标参与/中标记录与订单关联。"),
    # GROW 12
    ("KPI-GROW-01", "复购客户数", "可算", "全周期 ≥2 笔有效订单（联系人层级）；非跨期复购口径，注明。"),
    ("KPI-GROW-02", "复购率", "受限可算", "字典分母为上期成交客户数；本轮无等长上期窗口基准，全周期复购占比仅参考。"),
    ("KPI-GROW-03", "客户留存率", "空态", "无上期成交客户集合，留存率不可算。"),
    ("KPI-GROW-04", "沉睡客户数", "受限可算", "按 >180 天兜底计数参考；平均间隔样本不足，未套 1.5×倍数；主体待核验。"),
    ("KPI-GROW-05", "流失客户数", "空态", "间隔倍数与连续周期判定均缺基线，不出流失结论。"),
    ("KPI-GROW-06", "流失率", "空态", "流失客户集合未定，流失率不可算。"),
    ("KPI-GROW-07", "金额缩减率", "空态", "无等长上期客户金额对比。"),
    ("KPI-GROW-08", "采购间隔倍数", "受限可算", "间隔参考值见 KPI-CUST-06；倍数判定样本不足。"),
    ("KPI-GROW-09", "品类拓展率", "空态", "品类主数据未建，新增品类不可判。"),
    ("KPI-GROW-10", "客户净增长", "空态", "新增/流失口径均未闭环，净增长不可勾稽。"),
    ("KPI-GROW-11", "增长机会潜在价值", "空态", "无商机清单；机会线索只列事实与推断，不做估值。"),
    ("KPI-GROW-12", "销售开发评价分", "空态", "新开客户标准化、跟进按期率、商机转化率三因子缺二，不打分。"),
    # ALERT 10
    ("KPI-ALERT-01", "预警条数", "空态", "fact_alert 空表；本轮异常走 fact_data_quality / F 清单，非四级预警。"),
    ("KPI-ALERT-02", "红色预警 24h 定责率", "空态", "无预警记录。"),
    ("KPI-ALERT-03", "预警时限内响应率", "空态", "无预警记录。"),
    ("KPI-ALERT-04", "预警闭环率", "空态", "无预警记录。"),
    ("KPI-ALERT-05", "平均处置时长", "空态", "无触发/关闭时间记录。"),
    ("KPI-ALERT-06", "关键字段缺失率", "可算", "引用 fact_data_quality 逐字段登记；本轮不汇总总平均。"),
    ("KPI-ALERT-07", "数据异常记录率", "可算", "引用 qc_stat.json 异常记录数与入库总数；明细见 DQ 台账。"),
    ("KPI-ALERT-08", "口径冲突未闭环数", "可算", "问题类型=口径混用且未闭环的 ISS 计数。"),
    ("KPI-ALERT-09", "跟进任务逾期率", "空态", "fact_follow_task 空表。"),
    ("KPI-ALERT-10", "异常波动指标数", "空态", "近 6 期基线样本不足，不纳入异常计数。"),
]

kpi_review = [{
    "kpi_id": kid, "name": name, "status": status, "reason": reason,
} for kid, name, status, reason in KPI_REVIEW]

status_counter = Counter(k["status"] for k in kpi_review)

# ---------------------------------------------------------------------------
# 13. 汇总输出
# ---------------------------------------------------------------------------
result = {
    "meta": {
        "base_date": BASE_DATE.isoformat(),
        "timezone": "UTC+8",
        "generator": "metrics_v21.py",
        "role": "06杨炒勺·销售复盘专员",
        "source_dir": os.path.relpath(TABLE_DIR, BASE_DIR),
        "caliber": {
            "valid": "剔除 deliver_status=已取消（源 state=-10）；待核实/在途/待发货/已签收均保留在有效口径内",
            "full": "全部订单（含已取消）；有效与全口径两套不相加",
            "amt_kind": "DEAL，单位元；销售额仅来自 fact_order.order_amt",
            "customer_key": "联系人层级归并键 cust_id，非成交主体",
        },
        "notes": [
            "JD 约 200 条最老记录分页缺口；JW 2150 单无明细接口。",
            "成本口径未授权核实：不算毛利/利润率，供货价不填。",
            "无目标数据：目标完成率/缺口保持空态。",
            "预测值不入实绩；事实/推断/待核实分档。",
        ],
    },
    "anchors": {"expected": anchors_expected, "actual": anchors_actual, "diff": anchor_diff},
    "order_overview": overview,
    "customers": customers,
    "products": products,
    "monthly_trend": monthly_trend,
    "window_90d": window_90d,
    "anomalies": anomalies,
    "fulfillment": fulfillment,
    "perf_reconciliation": perf_recon,
    "data_quality": dq_summary,
    "kpi_review": {
        "total": len(kpi_review),
        "status_counter": dict(status_counter),
        "items": kpi_review,
    },
}

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(result, fh, ensure_ascii=False, indent=2)

# 控制台对账输出
print("== 锚点对账 ==")
for k, v in anchor_diff.items():
    print(f"  {k}: {v}")
print("== 总览（有效口径）==")
print(f"  订单 {valid_ord_total}  金额 {valid_amt_total:.2f}  客户 {len(valid_cust)}")
print(f"  订单均价 {overview['valid_avg_order_amt']}  客单价 {overview['valid_avg_amt_per_cust']}")
print(f"  复购客户 {len(repeat_cust)}  仅一单 {len(single_cust)}")
print(f"  行 {len(lines_raw)}  行内 SKU {len(sku_agg)}  复购 SKU {products['repeat_sku_cnt_ge2_orders']}")
print(f"  KPI 对照: {dict(status_counter)}  合计 {len(kpi_review)}")
print(f"输出: {OUT_JSON}")
