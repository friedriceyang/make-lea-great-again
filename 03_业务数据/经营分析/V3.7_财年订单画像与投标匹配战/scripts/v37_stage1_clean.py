# -*- coding: utf-8 -*-
"""V3.7 阶段一：清洗 G采通抓取订单，映射中台客户，聚合客户财年画像。
只读 raw JSON；不写中台库，产出中间 JSON/CSV 供核对。"""
import json, datetime, re, collections, sqlite3, os, csv

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.7_财年订单画像与投标匹配战"
DATA = os.path.join(BASE, "data")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
FY_START = "2026-04-01"

def bj(iso):
    if not iso: return None
    try:
        dt = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return (dt + datetime.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(iso)[:19]

def norm(s):
    return re.sub(r"[\s()（）·\-—_]", "", (s or "")).lower()

# ---- 中台客户映射 ----
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
cust_rows = con.execute("SELECT cust_id,name,tier,amt_wan,orders,last_date FROM customers").fetchall()
con.close()
cust_by_name = {norm(r["name"]): (r["cust_id"], r["name"], r["tier"]) for r in cust_rows}
cust_ids = {r["cust_id"] for r in cust_rows}

# ---- 品类 / 复印纸识别 ----
PAPER_EXCLUDE = ["纸篓", "抽纸", "干手纸", "卫生纸", "卷纸", "标签纸", "贴纸", "不干胶",
                 "湿巾", "纸杯", "纸巾", "手帕纸", "电脑打印纸", "针式", "面巾", "厨房纸"]
def is_paper(name):
    n = name or ""
    if any(k in n for k in PAPER_EXCLUDE): return False
    if "复印纸" in n: return True
    if "打印纸" in n and re.search(r"A4|A3|a4|a3|b5|B5|16K|80克|70G|70g|500张|白纸", n): return True
    if re.search(r"(A4|A3|a4|a3)\s*(白纸|复印|打印)", n): return True
    return False

def paper_kind(name):
    """办公复印纸 vs 其他纸（凭证/绘图/工程）"""
    n = name or ""
    if any(k in n for k in ["凭证", "绘图纸", "工程复印", "CAD", "大白纸", "A1", "台帐", "单据"]): return "其他纸"
    return "复印纸/打印纸"

def channel_cat(proj, sku):
    p = proj or ""
    for k in ["居家", "3C", "数码", "户外", "工业品", "消费品"]:
        if k in p:
            return {"3C": "3C数码", "数码": "3C数码"}.get(k, k)
    if "文具" in (sku or "") or "办公" in p: return "办公耗材"
    return "其他"

raw = json.load(open(os.path.join(DATA, "v37_raw_orders.json"), encoding="utf-8"))

# ---- JD 清洗 + 映射 ----
jd_orders = []
unmatched = collections.Counter()
for o in raw["jd"]:
    d = bj(o["time"])
    if not d or d[:10] < FY_START: continue
    svc = o["svc"] or ""
    hit = cust_by_name.get(norm(svc))
    cust_id, cname, tier = hit if hit else (None, svc, "待建档")
    paper_rows = []
    cats = collections.Counter()
    for it in (o.get("items") or []):
        nm = it["nm"] or ""
        paper = is_paper(nm)
        cat = channel_cat(o["proj"], nm)
        cats[cat] += 1
        if paper: paper_rows.append(nm)
        jd_orders.append({
            "source": "JD京东", "order_code": o["code"], "cust_id": cust_id, "customer_name": cname,
            "order_date": d[:10], "amount": float(o["price"] or 0), "proj": o["proj"],
            "channel_cat": cat, "sku": nm, "sku_num": it["n"], "paper_flag": 1 if paper else 0,
            "address": o["addr"], "contact": o["name"], "phone": o["phone"],
        })
    if not cust_id:
        unmatched[svc] += 1

# ---- JW 清洗（主体字段弱，按渠道/地域归集，不强行归户）----
jw_orders = []
for o in raw["jw"]:
    d = o["time"] or ""
    if not d or d[:10] < FY_START: continue
    jw_orders.append({
        "source": "JW军网", "order_code": o["code"], "cust_id": None, "customer_name": None,
        "order_date": d[:10], "amount": float(o["price"] or 0), "proj": o["proj"],
        "channel_cat": "军网渠道", "sku": "", "sku_num": None, "paper_flag": 0,
        "address": o["addr"], "contact": o["name"], "phone": o["phone"],
    })

# ---- 客户聚合（仅 JD 可归户部分）----
agg = collections.defaultdict(lambda: {
    "orders": {}, "cats": collections.Counter(), "paper_rows": 0,
    "copy_rows": 0, "skus": collections.Counter(), "brands": collections.Counter(),
    "addresses": set()
})
BRANDS = ["天章", "新绿天章", "乐活天章", "天章风", "信易安", "得力", "亚太森博", "百旺", "及至", "珊瑚海"]
for r in jd_orders:
    if not r["cust_id"]: continue
    a = agg[r["cust_id"]]
    a["orders"].setdefault(r["order_code"], r["amount"])
    a["cats"][r["channel_cat"]] += 1
    if r["address"]: a["addresses"].add(r["address"][:30])
    if r["sku"]:
        a["skus"][r["sku"][:40]] += 1
        if r["paper_flag"]:
            a["paper_rows"] += 1
            if paper_kind(r["sku"]) == "复印纸/打印纸": a["copy_rows"] += 1
            for b in BRANDS:
                if b in r["sku"]: a["brands"][b] += 1

cust_agg = []
name_by_id = {v[0]: v[1] for v in cust_by_name.values()}
for cid, a in agg.items():
    order_cnt = len(a["orders"])
    order_amt = round(sum(a["orders"].values()), 2)
    cust_agg.append({
        "cust_id": cid, "name": name_by_id.get(cid, ""),
        "order_cnt": order_cnt, "order_amt": order_amt,
        "paper_rows": a["paper_rows"], "copy_rows": a["copy_rows"],
        "cats": dict(a["cats"]), "top_skus": a["skus"].most_common(8),
        "paper_brands": a["brands"].most_common(6),
        "addresses": list(a["addresses"])[:3],
    })
cust_agg.sort(key=lambda x: -x["order_amt"])

summary = {
    "jd_fy_order_lines": len(jd_orders), "jw_fy_orders": len(jw_orders),
    "jd_order_cnt": len({r["order_code"] for r in jd_orders}),
    "jd_customers_matched": len(agg),
    "jd_order_amt": round(sum({r["order_code"]: r["amount"] for r in jd_orders}.values()), 2),
    "jw_amt": round(sum(r["amount"] for r in jw_orders), 2),
    "jd_paper_rows": sum(r["paper_flag"] for r in jd_orders),
    "unmatched_svc": dict(unmatched.most_common()),
}
json.dump({"summary": summary, "cust_agg": cust_agg},
          open(os.path.join(DATA, "v37_cust_agg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(jd_orders, open(os.path.join(DATA, "v37_jd_orders.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump(jw_orders, open(os.path.join(DATA, "v37_jw_orders.json"), "w", encoding="utf-8"), ensure_ascii=False)

print("=== 汇总 ===")
print(json.dumps(summary, ensure_ascii=False, indent=1))
print("\n=== 已归户客户 TOP15（JD 订单金额）===")
for c in cust_agg[:15]:
    print(f"{c['cust_id']} {c['name'][:22]:<22} {c['order_cnt']}单/{c['order_amt']:.0f}元 纸品{c['paper_rows']}行(复印{c['copy_rows']}) 品类{c['cats']}")
