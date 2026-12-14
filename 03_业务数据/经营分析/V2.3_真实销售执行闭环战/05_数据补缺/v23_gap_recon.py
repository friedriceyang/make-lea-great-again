# -*- coding: utf-8 -*-
"""
V2.3 D_P1 缺口只读复算脚本（05杨炒锅·数据台账专员，06杨炒勺协同质检）
口径：只读 V2.1 底座与 V2.2 成果，不回写、不推测、不补值。
仅标准库 csv/collections/os/io/json。
"""
import csv, json, os, io
from collections import Counter, defaultdict

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
OUT_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.3_真实销售执行闭环战\05_数据补缺"


def read_csv(name):
    p = os.path.join(BASE, name)
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows


def is_blank(v):
    return v is None or str(v).strip() == "" or str(v).strip().lower() in ("未分类",) if False else (v is None or str(v).strip() == "")


def blank(v):
    return v is None or str(v).strip() == ""


orders = read_csv("fact_order.csv")
lines = read_csv("fact_order_line.csv")
skus = read_csv("dim_sku.csv")

# ---------- 订单侧 ----------
status_all = Counter(r["deliver_status"].strip() for r in orders)
chan_all = Counter(r["platform_channel"].strip() for r in orders)
valid = [r for r in orders if r["deliver_status"].strip() != "已取消"]
cancelled = [r for r in orders if r["deliver_status"].strip() == "已取消"]
chan_valid = Counter(r["platform_channel"].strip() for r in valid)

valid_ids = {r["order_id"] for r in valid}
order_chan = {r["order_id"]: r["platform_channel"].strip() for r in orders}
order_status = {r["order_id"]: r["deliver_status"].strip() for r in orders}

# ---------- 订单行侧 ----------
line_orders = {l["order_id"] for l in lines}
line_by_chan_all = Counter(order_chan.get(l["order_id"], "?") for l in lines)
valid_lines = [l for l in lines if l["order_id"] in valid_ids]
line_by_chan_valid = Counter(order_chan.get(l["order_id"], "?") for l in valid_lines)

# 行金额 / 销量（有效口径）
def fnum(v):
    try:
        return float(str(v).replace(",", "").strip())
    except Exception:
        return 0.0

valid_line_amt = round(sum(fnum(l["line_amt"]) for l in valid_lines), 2)
valid_qty = int(round(sum(fnum(l["qty"]) for l in valid_lines)))

# ---------- ISS22-001 JW 无明细 ----------
jw_all = [r for r in orders if r["platform_channel"].strip() == "JW"]
jw_valid = [r for r in valid if r["platform_channel"].strip() == "JW"]
jw_all_noline = [r for r in jw_all if r["order_id"] not in line_orders]
jw_valid_noline = [r for r in jw_valid if r["order_id"] not in line_orders]

# ---------- ISS22-002 JD 分页缺口（底座可核部分：JD 单/行勾稽） ----------
jd_all = [r for r in orders if r["platform_channel"].strip() == "JD"]
jd_valid = [r for r in valid if r["platform_channel"].strip() == "JD"]
jd_all_noline = [r for r in jd_all if r["order_id"] not in line_orders]

# ---------- ISS22-018 单位空 ----------
unit_empty_lines_all = [l for l in lines if blank(l["unit"])]
unit_empty_lines_valid = [l for l in valid_lines if blank(l["unit"])]
sku_unit_empty = [s for s in skus if blank(s["unit"])]

# ---------- ISS22-019 品类主数据 ----------
sku_cat_unclassified = [s for s in skus if s["cat_id"].strip() == "未分类"]
sku_cat_other = [s for s in skus if s["cat_name"].strip() == "其他不匹配"]
sku_brand_undisclosed = [s for s in skus if s["brand"].strip() == "未披露"]

# ---------- 锚点对账 ----------
valid_amt = round(sum(fnum(r["order_amt"]) for r in valid), 2)
anchor = {
    "fact_order 行数": len(orders),
    "fact_order_line 行数": len(lines),
    "dim_sku 行数": len(skus),
    "有效口径订单数": len(valid),
    "有效口径订单金额": valid_amt,
    "有效口径订单行次": len(valid_lines),
    "有效口径行金额": valid_line_amt,
    "有效口径销量": valid_qty,
    "JW 有效订单": chan_valid.get("JW", 0),
    "JD 有效订单": chan_valid.get("JD", 0),
}

result = {
    "基准日": "2026-11-28",
    "口径": "有效口径=剔 deliver_status=已取消；行口径≠订单销售额；只读底座复算",
    "锚点对账": anchor,
    "订单状态分布_全口径": dict(status_all),
    "渠道分布_全口径": dict(chan_all),
    "渠道分布_有效": dict(chan_valid),
    "ISS22-001_JW无明细": {
        "JW 全口径订单数": len(jw_all),
        "JW 有效订单数": len(jw_valid),
        "JW 全口径无明细订单数": len(jw_all_noline),
        "JW 有效无明细订单数": len(jw_valid_noline),
        "J清单登记": "2150 条 JW 订单无 fact_order_line 行",
        "规格锚点表述": "JW 2,044 有效单无明细",
        "备注": "2150 为全口径（含已取消）；2044 为有效口径；以复算分口径为准。",
    },
    "ISS22-002_JD分页缺口": {
        "JD 全口径订单数": len(jd_all),
        "JD 有效订单数": len(jd_valid),
        "JD 底座内无明细订单数": len(jd_all_noline),
        "JD 有效行次": line_by_chan_valid.get("JD", 0),
        "J清单登记": "JD 约 200 条订单/明细分页缺口（源接口分页未取全）",
        "备注": "约 200 条缺口无法在底座内直接核出，属接口分页待补拉；底座仅能核对已入库单/行勾稽。",
    },
    "ISS22-018_单位空": {
        "订单行单位空_全口径": len(unit_empty_lines_all),
        "订单行单位空_有效口径": len(unit_empty_lines_valid),
        "dim_sku 单位空": len(sku_unit_empty),
        "J清单登记": "7054 行 unit 为空；dim_sku 4901 条中单位空 4463",
    },
    "ISS22-019_品类主数据": {
        "dim_sku 总行数": len(skus),
        "cat_id=未分类": len(sku_cat_unclassified),
        "cat_name=其他不匹配": len(sku_cat_other),
        "brand=未披露": len(sku_brand_undisclosed),
        "J清单登记": "cat_id=未分类 4901；brand=未披露 4901；品类维度无法分组",
    },
    "行次按渠道_全口径": dict(line_by_chan_all),
    "行次按渠道_有效": dict(line_by_chan_valid),
}

os.makedirs(OUT_DIR, exist_ok=True)
out = os.path.join(OUT_DIR, "v23_gap_recon.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(json.dumps(result, ensure_ascii=False, indent=2))
