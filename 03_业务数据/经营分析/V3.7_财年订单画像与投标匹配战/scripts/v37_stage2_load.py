# -*- coding: utf-8 -*-
"""V3.7 阶段二：清洗结果入中台 SQLite（v37_orders / v37_cust_profile）。
口径：财年起点 2026-04-01；JD 订单级金额，商品行用于品类/纸品标记；JW 渠道归集不强行归户。
策略标签与建议为内部经营假设，未经客户确认，证据等级=历史订单记录。"""
import json, os, sqlite3, datetime, re, collections, sys

LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
import store as _store
_store.Store()  # 初始化 DDL（含 V3.7 新表）

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.7_财年订单画像与投标匹配战"
DATA = os.path.join(BASE, "data")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

jd = json.load(open(os.path.join(DATA, "v37_jd_orders.json"), encoding="utf-8"))
jw = json.load(open(os.path.join(DATA, "v37_jw_orders.json"), encoding="utf-8"))
agg = json.load(open(os.path.join(DATA, "v37_cust_agg.json"), encoding="utf-8"))["cust_agg"]

con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
# 地域（既有 profile）
region = {r["cust_id"]: (r["province"] or "", r["city"] or "")
          for r in con.execute("SELECT cust_id,province,city FROM customer_profile")}
cust_names = {r["cust_id"]: r["name"] for r in con.execute("SELECT cust_id,name FROM customers")}

con.execute("DELETE FROM v37_orders")
con.execute("DELETE FROM v37_cust_profile")

# ---- 订单明细 ----
def ins_order(r, src):
    period = r["order_date"][:7]
    con.execute(
        "INSERT INTO v37_orders(order_code,source,cust_id,customer_name,order_date,period,amount,proj,"
        "channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,fetched_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (r["order_code"], src, r["cust_id"], r["customer_name"], r["order_date"], period,
         r["amount"], r["proj"], r["channel_cat"], r["sku"], r["sku_num"],
         r["paper_flag"], "复印纸/打印纸" if r["paper_flag"] else "", r["address"],
         r["contact"], r["phone"], NOW))

for r in jd: ins_order(r, "JD京东")
for r in jw: ins_order(r, "JW军网")

# ---- 客户月度聚合（JD 订单级，去重订单号）----
monthly = collections.defaultdict(lambda: collections.Counter())
order_amt = {}
for r in jd:
    if not r["cust_id"]: continue
    p = r["order_date"][:7]
    if r["order_code"] not in order_amt:
        order_amt.setdefault(r["order_code"], (r["cust_id"], r["amount"], p))
for code, (cid, amt, p) in order_amt.items():
    monthly[cid][p] += amt

# ---- 策略标签 / 建议 ----
def strategy(a):
    amt = a["order_amt"]; copy = a["copy_rows"]; cats = a["cats"]
    top_cat = max(cats.items(), key=lambda kv: kv[1])[0] if cats else "未知"
    if amt >= 500000:
        tag = "头部综合客户"
    elif copy > 0:
        tag = "已有纸品采购·复购主推"
    elif amt >= 100000:
        tag = "成长型客户"
    else:
        tag = "常规客户"
    parts = [f"财年 JD {a['order_cnt']} 单 / {amt:.0f} 元，主导品类：{top_cat}。"]
    if copy > 0:
        parts.append(f"历史含复印纸/打印纸 {copy} 行，可结合天章复印纸做复购与规格补齐（内部假设，待核验库存与报价）。")
    elif a["paper_rows"] > 0:
        parts.append("历史有凭证纸/绘图纸等其他纸品，办公复印纸尚未成单，可做品类拓展（内部假设）。")
    else:
        parts.append("历史未见纸品采购，若场景为办公/军需单位，可纳入复印纸交叉采购候选（内部假设，待客户确认）。")
    parts.append(f"高频品类：{top_cat}；下一步先核验主体与在售商品，未授权前不报价、不承诺供货。")
    return tag, "".join(parts), top_cat

for a in agg:
    cid = a["cust_id"]
    tag, note, top_cat = strategy(a)
    mon = {k: round(v, 2) for k, v in sorted(monthly[cid].items())}
    prov, city = region.get(cid, ("", ""))
    con.execute(
        "INSERT INTO v37_cust_profile(cust_id,name,fy_order_cnt,fy_order_amt,jd_cnt,jd_amt,"
        "paper_rows,copy_rows,cats_json,top_skus_json,paper_brands_json,monthly_json,region,"
        "strategy_tag,strategy_note,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (cid, cust_names.get(cid, a["name"]), a["order_cnt"], a["order_amt"],
         a["order_cnt"], a["order_amt"], a["paper_rows"], a["copy_rows"],
         json.dumps(a["cats"], ensure_ascii=False),
         json.dumps(a["top_skus"], ensure_ascii=False),
         json.dumps(a["paper_brands"], ensure_ascii=False),
         json.dumps(mon, ensure_ascii=False), f"{prov}/{city}".strip("/"),
         tag, note, NOW))

con.execute("INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            ("BULK", "v37_orders/v37_cust_profile", "IMPORT", None,
             f"V3.7 财年订单 {len(jd)} 商品行/JD {len(order_amt)} 单，JW {len(jw)} 单；客户画像 {len(agg)} 户",
             "05杨炒锅", "V3.7 财年订单画像入库", NOW, "G采通后台抓取，财年起点 2026-04-01"))
con.commit()

print("JD 商品行", len(jd), "JD 订单", len(order_amt), "JW 单", len(jw), "画像客户", len(agg))
print("月度覆盖客户", len(monthly))
for a in agg[:10]:
    tag, _, _ = strategy(a)
    print(f"{a['cust_id']} {cust_names.get(a['cust_id'],a['name'])[:20]:<20} {a['order_cnt']}单/{a['order_amt']:.0f}元 [{tag}]")
con.close()
