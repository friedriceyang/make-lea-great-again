# -*- coding: utf-8 -*-
"""
V2.2 战役诊断主分析复算脚本（06杨炒勺·销售复盘专员）
----------------------------------------------------
- 数据源：V2.1 底座 02_迁入数据表（只读，不复写）
- 口径：有效口径为主（剔除 deliver_status=已取消），全口径并列；销售额仅取 order_amt(DEAL)
- 技术：Python 3.13 标准库（csv/json/collections/statistics/datetime/os），禁 pandas
- 输出：v22_diag_stat.json（UTF-8 BOM），与本脚本同目录
- 锚点：与 build_spec_V22 第二节已复核锚点逐项对账，差异必须为 0
"""
import csv
import json
import os
import statistics
import datetime
import collections

BASE_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
OUT_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.2_真实经营诊断与增长作战战役\07_数据补缺及质检"
OUT_JSON = os.path.join(OUT_DIR, "v22_diag_stat.json")

BASE_DATE = datetime.date(2026, 11, 28)
WIN_START = datetime.date(2026, 8, 30)   # 近期对照窗起
WIN_END = datetime.date(2026, 11, 28)    # 近期对照窗止
PRIOR_START = datetime.date(2026, 5, 31) # 派生：上一 90 天对照（仅作趋势参考）
PRIOR_END = datetime.date(2026, 8, 29)
SILENT_DAYS = 180
SILENT_THRESHOLD = BASE_DATE - datetime.timedelta(days=SILENT_DAYS)  # 2026-06-01


def load_csv(name):
    with open(os.path.join(BASE_DIR, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(x):
    x = (x or "").strip()
    return float(x) if x else 0.0


def pdate(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        return datetime.date.fromisoformat(s[:10])
    except ValueError:
        return None


def r2(x):
    return round(float(x) + 1e-9, 2)


# ---------- 载入 ----------
orders_raw = load_csv("fact_order.csv")
lines_raw = load_csv("fact_order_line.csv")
custs_raw = load_csv("dim_customer.csv")
skus_raw = load_csv("dim_sku.csv")
perf_raw = load_csv("fact_sales_perf.csv")
dq_raw = load_csv("fact_data_quality.csv")

orders = []
for o in orders_raw:
    orders.append({
        "order_id": o["order_id"].strip(),
        "platform_channel": o["platform_channel"].strip(),
        "cust_id": o["cust_id"].strip(),
        "order_date": pdate(o["order_date"]),
        "order_date_str": o["order_date"].strip()[:10],
        "sign_date": pdate(o["sign_date"]),
        "order_amt": fnum(o["order_amt"]),
        "amt_kind": o["amt_kind"].strip(),
        "deliver_status": o["deliver_status"].strip(),
        "cancel_reason": o["cancel_reason"].strip(),
        "return_flag": o["return_flag"].strip(),
        "sales_id": o["sales_id"].strip(),
        "evidence_level": o["evidence_level"].strip(),
        "valid": o["deliver_status"].strip() != "已取消",
    })

omap = {o["order_id"]: o for o in orders}
valid_orders = [o for o in orders if o["valid"]]
cancel_orders = [o for o in orders if not o["valid"]]

cust_map = {c["cust_id"].strip(): c for c in custs_raw}
sku_map = {s["sku_id"].strip(): s for s in skus_raw}

# 订单行：主口径为有效订单行；全量行（含取消单）并列参考
lines = []
for l in lines_raw:
    o = omap.get(l["order_id"].strip())
    lines.append({
        "line_id": l["line_id"].strip(),
        "order_id": l["order_id"].strip(),
        "sku_id": l["sku_id"].strip(),
        "qty": fnum(l["qty"]),
        "unit": l["unit"].strip(),
        "line_amt": fnum(l["line_amt"]),
        "valid": bool(o and o["valid"]),
        "channel": o["platform_channel"] if o else None,
    })
valid_lines = [l for l in lines if l["valid"]]

# ---------- 汇总工具 ----------
def agg(rows):
    amt = sum(o["order_amt"] for o in rows)
    cust = {o["cust_id"] for o in rows}
    by_ch = collections.defaultdict(lambda: {"orders": 0, "amt": 0.0, "cust": set()})
    for o in rows:
        b = by_ch[o["platform_channel"]]
        b["orders"] += 1
        b["amt"] += o["order_amt"]
        b["cust"].add(o["cust_id"])
    out = {"orders": len(rows), "amt": r2(amt), "cust_cnt": len(cust)}
    out["by_channel"] = {
        ch: {"orders": b["orders"], "amt": r2(b["amt"]), "cust_cnt": len(b["cust"])}
        for ch, b in by_ch.items()
    }
    return out


all_agg = agg(orders)
valid_agg = agg(valid_orders)
cancel_agg = agg(cancel_orders)

# 订单级派生指标（有效口径）
valid_cust_amt = collections.defaultdict(float)
valid_cust_orders = collections.Counter()
for o in valid_orders:
    valid_cust_amt[o["cust_id"]] += o["order_amt"]
    valid_cust_orders[o["cust_id"]] += 1

valid_amt = valid_agg["amt"]
valid_cnt = valid_agg["orders"]
valid_cust_cnt = valid_agg["cust_cnt"]
order_level = {
    "订单均价_元": r2(valid_amt / valid_cnt),
    "客单价_元": r2(valid_amt / valid_cust_cnt),
    "订单金额中位数_元": r2(statistics.median(o["order_amt"] for o in valid_orders)),
    "客户金额中位数_元": r2(statistics.median(valid_cust_amt.values())),
    "客户金额均值_元": r2(valid_amt / valid_cust_cnt),
}

# ---------- 月度（有效口径，分渠道） ----------
monthly = collections.defaultdict(lambda: {
    "JW": {"orders": 0, "amt": 0.0}, "JD": {"orders": 0, "amt": 0.0},
    "total": {"orders": 0, "amt": 0.0},
})
for o in valid_orders:
    if o["order_date"] is None:
        continue
    m = o["order_date_str"][:7]
    cell = monthly[m]
    cell[o["platform_channel"]]["orders"] += 1
    cell[o["platform_channel"]]["amt"] += o["order_amt"]
    cell["total"]["orders"] += 1
    cell["total"]["amt"] += o["order_amt"]

month_rows = []
prev = None
for m in sorted(monthly):
    cell = monthly[m]
    row = {"month": m}
    for ch in ("JW", "JD", "total"):
        row[ch] = {"orders": cell[ch]["orders"], "amt": r2(cell[ch]["amt"])}
    if prev is None:
        row["amt_mom_pct"] = None
        row["orders_mom_pct"] = None
        row["mom_note"] = "首月，环比置空"
    elif prev["total"]["orders"] == 0:
        row["amt_mom_pct"] = None
        row["orders_mom_pct"] = None
        row["mom_note"] = "上期为 0，环比置空"
    else:
        row["amt_mom_pct"] = r2((cell["total"]["amt"] - prev["total"]["amt"]) / prev["total"]["amt"] * 100)
        row["orders_mom_pct"] = r2((cell["total"]["orders"] - prev["total"]["orders"]) / prev["total"]["orders"] * 100)
        row["mom_note"] = ""
    month_rows.append(row)
    prev = cell

nodate_orders = [o for o in valid_orders if o["order_date"] is None]

# ---------- 90 天对照窗 ----------
def in_win(o, s, e):
    return o["order_date"] is not None and s <= o["order_date"] <= e

win90 = [o for o in valid_orders if in_win(o, WIN_START, WIN_END)]
prior90 = [o for o in valid_orders if in_win(o, PRIOR_START, PRIOR_END)]

def window_agg(rows):
    amt = sum(o["order_amt"] for o in rows)
    cust = {o["cust_id"] for o in rows}
    ch = collections.defaultdict(lambda: {"orders": 0, "amt": 0.0, "cust": set()})
    for o in rows:
        b = ch[o["platform_channel"]]
        b["orders"] += 1; b["amt"] += o["order_amt"]; b["cust"].add(o["cust_id"])
    return {
        "orders": len(rows), "amt": r2(amt), "cust_cnt": len(cust),
        "by_channel": {k: {"orders": v["orders"], "amt": r2(v["amt"]), "cust_cnt": len(v["cust"])} for k, v in ch.items()},
    }

window90_agg = window_agg(win90)
prior90_agg = window_agg(prior90)
window90_agg["vs_prior90"] = {
    "amt_pct": r2((window90_agg["amt"] - prior90_agg["amt"]) / prior90_agg["amt"] * 100) if prior90_agg["amt"] else None,
    "orders_pct": r2((window90_agg["orders"] - prior90_agg["orders"]) / prior90_agg["orders"] * 100) if prior90_agg["orders"] else None,
    "note": "派生对照窗（上一 90 天 2026-05-31~2026-08-29），非等长自然年同比",
}

# ---------- 渠道明细 ----------
line_order_ids = {l["order_id"] for l in lines}
valid_line_order_ids = {l["order_id"] for l in valid_lines}

channel_detail = {}
for ch in ("JW", "JD"):
    ch_valid = [o for o in valid_orders if o["platform_channel"] == ch]
    ch_all = [o for o in orders if o["platform_channel"] == ch]
    ch_valid_lines = [l for l in valid_lines if l["channel"] == ch]
    ch_cust = {o["cust_id"] for o in ch_valid}
    ch_repurchase = {c for c in ch_cust if valid_cust_orders[c] >= 2 and
                     sum(1 for o in ch_valid if o["cust_id"] == c) >= 2}
    detail_dates = [o["order_date"] for o in ch_all if o["order_id"] in line_order_ids and o["order_date"]]
    channel_detail[ch] = {
        "detail_date_min": min(detail_dates).isoformat() if detail_dates else None,
        "detail_date_max": max(detail_dates).isoformat() if detail_dates else None,
        "valid_orders": len(ch_valid),
        "valid_amt": r2(sum(o["order_amt"] for o in ch_valid)),
        "valid_cust_cnt": len(ch_cust),
        "repurchase_cust_cnt": len(ch_repurchase),
        "all_orders": len(ch_all),
        "all_amt": r2(sum(o["order_amt"] for o in ch_all)),
        "orders_with_valid_lines": len({o["order_id"] for o in ch_valid} & valid_line_order_ids),
        "orders_with_any_lines": len({o["order_id"] for o in ch_all} & line_order_ids),
        "missing_detail_orders_all": len(ch_all) - len({o["order_id"] for o in ch_all} & line_order_ids),
        "valid_lines": len(ch_valid_lines),
        "valid_line_amt": r2(sum(l["line_amt"] for l in ch_valid_lines)),
        "valid_line_qty": r2(sum(l["qty"] for l in ch_valid_lines)),
        "sku_touched": len({l["sku_id"] for l in ch_valid_lines}),
        "valid_missing_sign_date": sum(1 for o in ch_valid if o["sign_date"] is None),
        "amt_share_valid": r2(sum(o["order_amt"] for o in ch_valid) / valid_amt * 100),
        "orders_share_valid": r2(len(ch_valid) / valid_cnt * 100),
    }

# 跨渠道客户
jw_cust = {o["cust_id"] for o in valid_orders if o["platform_channel"] == "JW"}
jd_cust = {o["cust_id"] for o in valid_orders if o["platform_channel"] == "JD"}
cross_channel_cust = jw_cust & jd_cust

# ---------- 客户 ----------
cust_detail = {}
for cid, amt in valid_cust_amt.items():
    co = cust_map.get(cid, {})
    chs = {o["platform_channel"] for o in valid_orders if o["cust_id"] == cid}
    ds = [o["order_date"] for o in valid_orders if o["cust_id"] == cid and o["order_date"]]
    name = co.get("cust_name", "").strip()
    phone = co.get("cust_short_name", "").strip()
    placeholder = name in ("1", "", "未知", "无") or phone in ("1", "")
    cust_detail[cid] = {
        "cust_id": cid,
        "name": name, "phone": phone,
        "province": co.get("province", "").strip(),
        "city": co.get("city", "").strip(),
        "valid_orders": valid_cust_orders[cid],
        "valid_amt": r2(amt),
        "channels": sorted(chs),
        "first_deal": min(ds).isoformat() if ds else None,
        "last_deal": max(ds).isoformat() if ds else None,
        "placeholder": placeholder,
    }

cust_sorted_amt = sorted(cust_detail.values(), key=lambda x: (-x["valid_amt"], -x["valid_orders"], x["cust_id"]))
cust_sorted_orders = sorted(cust_detail.values(), key=lambda x: (-x["valid_orders"], -x["valid_amt"], x["cust_id"]))

def cr(n, sorted_list, total):
    s = sum(x["valid_amt"] for x in sorted_list[:n])
    return {"cr": f"CR{n}", "cust_cnt": n, "amt": r2(s), "share_pct": r2(s / total * 100) if total else None}

customer_concentration = [cr(n, cust_sorted_amt, valid_amt) for n in (1, 3, 5, 10)]
# 剔除占位联系人（姓名/电话为「1」，待核实）后的集中度参考；规则派生，不替代原始口径
clean_list = [x for x in cust_sorted_amt if not x["placeholder"]]
customer_concentration_clean = [cr(n, clean_list, valid_amt) for n in (1, 3, 5, 10)]

repurchase_cust = {cid for cid, v in valid_cust_orders.items() if v >= 2}
silent_cust = {cid for cid, x in cust_detail.items() if x["last_deal"] and pdate(x["last_deal"]) < SILENT_THRESHOLD}
placeholder_custs = [x for x in cust_detail.values() if x["placeholder"]]

customer_block = {
    "valid_contact_cnt": valid_cust_cnt,
    "dim_cust_cnt": len(custs_raw),
    "cust_only_in_cancelled": len({o["cust_id"] for o in cancel_orders} - {o["cust_id"] for o in valid_orders}),
    "repurchase_cust_cnt": len(repurchase_cust),
    "repurchase_share_pct": r2(len(repurchase_cust) / valid_cust_cnt * 100),
    "silent_cust_cnt_180d": len(silent_cust),
    "silent_threshold": SILENT_THRESHOLD.isoformat(),
    "cross_channel_cust_cnt": len(cross_channel_cust),
    "concentration": customer_concentration,
    "concentration_excluding_placeholder": customer_concentration_clean,
    "top20_by_amt": [{k: v for k, v in x.items()} for x in cust_sorted_amt[:20]],
    "top10_by_orders": [{k: v for k, v in x.items()} for x in cust_sorted_orders[:10]],
    "placeholder_custs": [{k: v for k, v in x.items()} for x in placeholder_custs],
    "note": "cust_id 为联系人归并键，非成交主体；全部排名/分层为【联系人级·候选】；占位联系人（姓名或电话为「1」）标待核实，不据此判集中度风险",
}

# ---------- 商品（行口径，有效订单行） ----------
sku_detail = {}
for l in valid_lines:
    d = sku_detail.setdefault(l["sku_id"], {
        "sku_id": l["sku_id"], "lines": 0, "amt": 0.0, "qty": 0.0,
        "orders": set(), "custs": set(), "channels": set(), "first": None, "last": None,
    })
    d["lines"] += 1
    d["amt"] += l["line_amt"]
    d["qty"] += l["qty"]
    d["orders"].add(l["order_id"])
    d["channels"].add(l["channel"])
    o = omap[l["order_id"]]
    if o["order_date"]:
        d["orders"].add(l["order_id"])
        if d["first"] is None or o["order_date"] < d["first"]:
            d["first"] = o["order_date"]
        if d["last"] is None or o["order_date"] > d["last"]:
            d["last"] = o["order_date"]
    d["custs"].add(o["cust_id"])

for sid, d in sku_detail.items():
    sd = sku_map.get(sid, {})
    d["sku_name"] = sd.get("sku_name", "").strip()
    d["brand"] = sd.get("brand", "").strip()
    d["channel_scope"] = sd.get("channel_scope", "").strip()

line_amt_total = sum(l["line_amt"] for l in valid_lines)
line_qty_total = sum(l["qty"] for l in valid_lines)
line_all_amt = sum(l["line_amt"] for l in lines)
line_all_qty = sum(l["qty"] for l in lines)

# 近 90 天行口径（趋势对照用）
win_lines = [l for l in valid_lines if in_win(omap[l["order_id"]], WIN_START, WIN_END)]
window90_line = {
    "lines": len(win_lines),
    "line_amt": r2(sum(l["line_amt"] for l in win_lines)),
    "qty": r2(sum(l["qty"] for l in win_lines)),
    "sku_cnt": len({l["sku_id"] for l in win_lines}),
    "order_cnt": len({l["order_id"] for l in win_lines}),
}

sku_list = list(sku_detail.values())
sku_by_amt = sorted(sku_list, key=lambda x: (-x["amt"], -x["lines"], x["sku_id"]))
sku_by_qty = sorted(sku_list, key=lambda x: (-x["qty"], -x["amt"], x["sku_id"]))
sku_by_lines = sorted(sku_list, key=lambda x: (-x["lines"], -x["amt"], x["sku_id"]))

def sku_cr(n):
    s = sum(x["amt"] for x in sku_by_amt[:n])
    return {"cr": f"CR{n}", "sku_cnt": n, "line_amt": r2(s),
            "share_pct": r2(s / line_amt_total * 100) if line_amt_total else None}

def slim(d):
    return {
        "sku_id": d["sku_id"], "sku_name": d["sku_name"],
        "channels": sorted(d["channels"]), "lines": d["lines"],
        "line_amt": r2(d["amt"]), "qty": r2(d["qty"]),
        "orders": len(d["orders"]), "cust_cnt": len(d["custs"]),
        "first_deal": d["first"].isoformat() if d["first"] else None,
        "last_deal": d["last"].isoformat() if d["last"] else None,
    }

repeat_skus = [d for d in sku_list if len(d["orders"]) >= 2]
active90_skus = {l["sku_id"] for l in valid_lines if in_win(omap[l["order_id"]], WIN_START, WIN_END)}
no_valid_line_skus = [{"sku_id": s, "sku_name": sku_map[s].get("sku_name", "").strip()} for s in sku_map if s not in sku_detail]
inactive_skus = [d for d in sku_list if d["sku_id"] not in active90_skus]
new90_skus = [d for d in sku_list if d["first"] is not None and WIN_START <= d["first"] <= WIN_END]

# 共现：同一有效订单内 ≥2 个不同 SKU
pair_counter = collections.Counter()
order_sku_set = collections.defaultdict(set)
for l in valid_lines:
    order_sku_set[l["order_id"]].add(l["sku_id"])
for oid, sids in order_sku_set.items():
    if len(sids) >= 2:
        ss = sorted(sids)
        for i in range(len(ss)):
            for j in range(i + 1, len(ss)):
                pair_counter[(ss[i], ss[j])] += 1
cooccur = []
for (a, b), n in pair_counter.most_common(15):
    cooccur.append({"sku_a": a, "name_a": sku_map.get(a, {}).get("sku_name", "").strip(),
                    "sku_b": b, "name_b": sku_map.get(b, {}).get("sku_name", "").strip(),
                    "same_order_pairs": n})

# 名称关键词归并（线索口径，非品类主数据）
BUCKETS = [
    ("纸品（复印/打印/皮纹/本/信封）", ["复印纸", "打印纸", "皮纹纸", "彩喷纸", "书写纸", "纸品", "笔记本", "信封", "档案袋", "资料册"]),
    ("书写文具（笔/墨水/修正）", ["笔", "墨水", "修正液", "修正带", "胶棒"]),
    ("打印耗材（硒鼓/粉盒/墨盒/碳粉）", ["硒鼓", "粉盒", "墨盒", "碳粉", "墨粉", "色带"]),
    ("收纳文件（文件夹/档案/文件架）", ["文件夹", "档案", "文件框", "文件架", "文件栏"]),
    ("清洁劳保（拖把/抹布/手套/清洁）", ["拖", "抹布", "巾", "手套", "清洁", "扫把", "桶", "洗洁精", "皂", "防护"]),
    ("电脑外设（鼠标/键盘/U盘/线材）", ["鼠标", "键盘", "U盘", "数据线", "读卡器", "显示器", "耳机"]),
    ("电源电池（电池/插排/充电）", ["电池", "插排", "充电", "电源", "插板"]),
    ("胶粘装订（胶带/订书/胶水）", ["胶带", "订书机", "订书钉", "胶水", "装订"]),
]

def bucket_of(name):
    for bname, kws in BUCKETS:
        for k in kws:
            if k in name:
                return bname
    return "其他/未归并"

bucket_stat = collections.defaultdict(lambda: {"lines": 0, "amt": 0.0, "qty": 0.0, "sku": set()})
bucket_ch = collections.defaultdict(lambda: collections.defaultdict(lambda: {"lines": 0, "amt": 0.0}))
for d in sku_list:
    b = bucket_of(d["sku_name"])
    bucket_stat[b]["lines"] += d["lines"]
    bucket_stat[b]["amt"] += d["amt"]
    bucket_stat[b]["qty"] += d["qty"]
    bucket_stat[b]["sku"].add(d["sku_id"])
    for ch in d["channels"]:
        bucket_ch[b][ch]["lines"] += d["lines"]
        bucket_ch[b][ch]["amt"] += d["amt"]

product_block = {
    "line_caliber_note": "行口径 Σline_amt / Σqty GROUP BY sku_id；行金额 ≠ 订单销售额；覆盖率/共现受 JW 无明细限制，为下限",
    "valid_line_cnt": len(valid_lines),
    "window90_line": window90_line,
    "valid_line_amt": r2(line_amt_total),
    "valid_line_qty": r2(line_qty_total),
    "all_line_amt_ref": r2(line_all_amt),
    "all_line_qty_ref": r2(line_all_qty),
    "dim_sku_cnt": len(sku_map),
    "sku_with_valid_line": len(sku_list),
    "sku_no_valid_line": len(no_valid_line_skus),
    "no_valid_line_sku_list": no_valid_line_skus,
    "repeat_sku_cnt": len(repeat_skus),
    "active90_sku_cnt": len(active90_skus),
    "inactive_sku_cnt": len(inactive_skus),
    "new_in90_sku_cnt": len(new90_skus),
    "concentration": [sku_cr(n) for n in (1, 3, 5, 10)],
    "top20_by_line_amt": [slim(d) for d in sku_by_amt[:20]],
    "top20_by_qty": [slim(d) for d in sku_by_qty[:20]],
    "top10_by_lines": [slim(d) for d in sku_by_lines[:10]],
    "repeat_sku_top10": [slim(d) for d in sorted(repeat_skus, key=lambda x: (-x["amt"], -x["lines"]))[:10]],
    "inactive_top10": [slim(d) for d in sorted(inactive_skus, key=lambda x: (-x["amt"], -x["lines"]))[:10]],
    "new90_top10": [slim(d) for d in sorted(new90_skus, key=lambda x: (-x["amt"], -x["lines"]))[:10]],
    "cooccur_top15": cooccur,
    "bucket_summary": {b: {"lines": v["lines"], "amt": r2(v["amt"]), "qty": r2(v["qty"]), "sku_cnt": len(v["sku"])}
                        for b, v in sorted(bucket_stat.items(), key=lambda kv: -kv[1]["amt"])},
    "bucket_by_channel": {b: {ch: {"lines": vv["lines"], "amt": r2(vv["amt"])} for ch, vv in cv.items()}
                          for b, cv in bucket_ch.items()},
}

# ---------- 数据完整度 / 质量 ----------
unit_empty = sum(1 for l in valid_lines if not l["unit"])
dq_block = {
    "valid_missing_sign_date": sum(1 for o in valid_orders if o["sign_date"] is None),
    "line_unit_empty_valid": unit_empty,
    "line_unit_empty_all": sum(1 for l in lines if not l["unit"]),
    "sku_ref_missing_in_dim": len({l["sku_id"] for l in lines} - set(sku_map)),
    "orders_missing_lines": {
        ch: {
            "all": channel_detail[ch]["missing_detail_orders_all"],
            "valid": channel_detail[ch]["valid_orders"] - channel_detail[ch]["orders_with_valid_lines"],
        } for ch in ("JW", "JD")
    },
    "no_date_valid_orders": [{"order_id": o["order_id"], "amt": r2(o["order_amt"]), "status": o["deliver_status"]}
                             for o in nodate_orders],
    "dim_cust_evidence_pending": sum(1 for c in custs_raw if c["evidence_level"].strip() == "待核实"),
    "dim_cust_tier_empty": sum(1 for c in custs_raw if not c["cust_tier"].strip()),
    "perf_target_empty": sum(1 for p in perf_raw if not p["target_amt"].strip()),
    "dq_issues": [{
        "issue_id": d["issue_id"], "rule_id": d["rule_id"], "issue_type": d["issue_type"],
        "severity": d["severity"], "error_count": d["error_count"], "field_name": d["field_name"],
        "sample_desc": d["sample_desc"],
    } for d in dq_raw],
}

# perf 月度对账（有效口径复算 vs fact_sales_perf 快照）
perf_match = 0
perf_total = 0
perf_mismatch = []
perf_idx = {(p["period_start"][:7], p["platform_channel"]): p for p in perf_raw}
for m, cell in monthly.items():
    for ch in ("JW", "JD"):
        p = perf_idx.get((m, ch))
        if not p:
            continue
        perf_total += 1
        try:
            p_amt = float(p["actual_amt"]); p_cnt = int(p["order_cnt"]); p_cust = int(p["cust_cnt"])
        except ValueError:
            continue
        if abs(p_amt - cell[ch]["amt"]) <= 0.01 and p_cnt == cell[ch]["orders"]:
            perf_match += 1
        else:
            perf_mismatch.append({"month": m, "channel": ch, "perf_amt": p_amt, "calc_amt": r2(cell[ch]["amt"]),
                                  "perf_cnt": p_cnt, "calc_cnt": cell[ch]["orders"]})

# ---------- 锚点对账 ----------
anchors_expected = {
    "all_orders": 6961, "all_amt": 45724450.97,
    "all_jw_orders": 2601, "all_jw_amt": 27694787.27,
    "all_jd_orders": 4360, "all_jd_amt": 18029663.70,
    "valid_orders": 6834, "valid_amt": 42179813.42,
    "valid_jw_orders": 2474, "valid_jw_amt": 24150149.72,
    "valid_jd_orders": 4360, "valid_jd_amt": 18029663.70,
    "cancel_orders": 127, "cancel_amt": 3544637.55,
    "valid_contacts": 4789,
    "lines": 7704, "lines_jw": 2297, "lines_jd": 5407,
    "skus": 4901, "skus_jw": 641, "skus_jd": 4260,
    "line_amt": 20740763.24, "line_qty": 254856, "unit_empty": 7054,
}
anchors_computed = {
    "all_orders": all_agg["orders"], "all_amt": r2(all_agg["amt"]),
    "all_jw_orders": all_agg["by_channel"]["JW"]["orders"], "all_jw_amt": r2(all_agg["by_channel"]["JW"]["amt"]),
    "all_jd_orders": all_agg["by_channel"]["JD"]["orders"], "all_jd_amt": r2(all_agg["by_channel"]["JD"]["amt"]),
    "valid_orders": valid_agg["orders"], "valid_amt": r2(valid_agg["amt"]),
    "valid_jw_orders": valid_agg["by_channel"]["JW"]["orders"], "valid_jw_amt": r2(valid_agg["by_channel"]["JW"]["amt"]),
    "valid_jd_orders": valid_agg["by_channel"]["JD"]["orders"], "valid_jd_amt": r2(valid_agg["by_channel"]["JD"]["amt"]),
    "cancel_orders": cancel_agg["orders"], "cancel_amt": r2(cancel_agg["amt"]),
    "valid_contacts": valid_agg["cust_cnt"],
    "lines": len(lines), "lines_jw": sum(1 for l in lines if l["channel"] == "JW"),
    "lines_jd": sum(1 for l in lines if l["channel"] == "JD"),
    "skus": len(sku_map),
    "skus_jw": sum(1 for s in skus_raw if s["channel_scope"].strip() == "JW"),
    "skus_jd": sum(1 for s in skus_raw if s["channel_scope"].strip() == "JD"),
    "line_amt": r2(line_amt_total), "line_qty": r2(line_qty_total),
    "unit_empty": sum(1 for l in lines if not l["unit"]),
}
anchor_diff = {}
for k, exp in anchors_expected.items():
    got = anchors_computed[k]
    if isinstance(exp, float):
        d = round(abs(got - exp), 2)
    else:
        d = abs(got - exp)
    anchor_diff[k] = {"expected": exp, "computed": got, "diff": d, "ok": d == 0}

status_dist = collections.Counter(o["deliver_status"] for o in orders)

# ---------- 空态 / 受限清单 ----------
empty_states = [
    {"item": "成本与毛利", "status": "空态", "reason": "dim_sku.supply_price / price_ceiling 全空，成本口径未授权；不录供货价、不估算毛利"},
    {"item": "目标完成率", "status": "空态", "reason": "fact_sales_perf.target_amt 65 行全空，无目标台账；不计算达成率/缺口"},
    {"item": "同比（月/年）", "status": "空态", "reason": "无等长授权上期基准，2026-11 为不完整月；仅提供 90 天窗 vs 上一 90 天派生对照，不做同比定论"},
    {"item": "客户分层", "status": "空态（候选）", "reason": "dim_customer.cust_tier 全空、evidence_level 全为待核实；本轮分层仅为【联系人级·候选建议】"},
    {"item": "品类主数据", "status": "未建", "reason": "dim_sku.cat_id 全为未分类、cat_name 其他不匹配；商品归并仅按 SKU 名称关键词作线索展示"},
    {"item": "销量单位", "status": "受限", "reason": "7,054 行单位为空（全口径），单位口径不可比；数量汇总仅作参考"},
    {"item": "JW 订单明细", "status": "受限", "reason": "JW 2,150 单无明细（全口径）；行口径商品/共现/覆盖率为下限"},
    {"item": "JD 分页缺口", "status": "待核实", "reason": "V2.1 记录 JD 约 200 条分页未取全；本轮以已入库 CSV 为准，缺口不补造"},
    {"item": "客户归并", "status": "待核实", "reason": "15 项客户归并待裁决；cust_id 为联系人归并键，非成交主体"},
    {"item": "字典待核", "status": "待核实", "reason": "state=60 共 8 条、salesReturnFinishFlag=1 共 125 单字典待核；dim_sales 未接"},
    {"item": "四张空表", "status": "无源", "reason": "fact_opportunity / fact_follow_task / fact_alert / fact_hist_purchase 仅空表头，无来源数据"},
]

result = {
    "meta": {
        "generated_at": BASE_DATE.isoformat(),
        "base_date": BASE_DATE.isoformat(),
        "window": {"start": WIN_START.isoformat(), "end": WIN_END.isoformat(),
                   "prior_start": PRIOR_START.isoformat(), "prior_end": PRIOR_END.isoformat()},
        "source_dir": BASE_DIR,
        "caliber": "有效口径（剔已取消）为主，全口径并列；销售额仅取 order_amt(DEAL)；行口径金额≠订单销售额",
        "script": "v22_diag_metrics.py",
    },
    "anchor_reconciliation": {
        "all_ok": all(v["ok"] for v in anchor_diff.values()),
        "diff_count": sum(1 for v in anchor_diff.values() if not v["ok"]),
        "items": anchor_diff,
        "status_distribution_all": dict(status_dist),
    },
    "overview": {"all_caliber": all_agg, "valid": valid_agg, "cancelled": cancel_agg},
    "order_level": order_level,
    "monthly": month_rows,
    "no_date_valid_orders": [o["order_id"] for o in nodate_orders],
    "window90": {"current": window90_agg, "prior90": prior90_agg},
    "channel": channel_detail,
    "customer": customer_block,
    "product": product_block,
    "data_quality": dq_block,
    "perf_reconciliation": {"rows": perf_total, "match": perf_match, "mismatch": perf_mismatch},
    "empty_states": empty_states,
}

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT_JSON, "w", encoding="utf-8-sig", newline="") as f:
    json.dump(result, f, ensure_ascii=False, indent=2, default=str)

# 控制台对账摘要
print("anchor diff_count:", result["anchor_reconciliation"]["diff_count"])
for k, v in anchor_diff.items():
    if not v["ok"]:
        print("MISMATCH", k, v)
print("valid:", valid_agg)
print("window90:", window90_agg["orders"], window90_agg["amt"])
print("perf match:", perf_match, "/", perf_total)
print("JSON ->", OUT_JSON)
