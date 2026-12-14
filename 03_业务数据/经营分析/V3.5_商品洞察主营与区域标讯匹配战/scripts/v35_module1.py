# -*- coding: utf-8 -*-
"""
V3.5 模块一：商品销售情报引擎（品类级，基于真实订单聚合）
口径声明：
- 订单表无源商品名称/SKU/规格/品牌/数量字段，本轮分析粒度为一级/二级品类；相关指标标缺数据。
- 金额为正向订单金额（max(amt,0)），不含红冲冲抵；金额不等于利润，缺成本数据不计算毛利。
- 月度趋势仅覆盖真实有数据月份（2026-04/05/06/09）；7-8 月全局缺失，不填零、不认定下降。
"""
import os, sys, sqlite3, datetime
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); c = s.conn
T = "V3.5商品情报"

# ---------- 1. 品类字典（初始业务方向映射，低置信度，可人工纠正） ----------
DIR_MAP = {
    ("G采通", "链路"): ("IT设备及配件/链路服务", "据二级品类名称‘链路’初步归类，无商品明细支撑", "低"),
    ("G采通", "资质授权"): ("其他商品（资质授权服务）", "据‘资质授权’归类为服务类，非实体商品", "低"),
    ("B采通", "代运营服务"): ("其他商品（代运营服务）", "据‘代运营服务’归类为服务类", "低"),
    ("B采通", "撮合"): ("其他商品（撮合交易）", "据‘撮合’归类", "低"),
    ("后保物资", "办公"): ("办公用品及耗材", "据‘办公’关键词归入办公用品及耗材", "中"),
    ("行业物资", "办公"): ("办公用品及耗材", "据‘办公’关键词归入", "低"),
    ("大G采通", "军需"): ("劳保及安全用品/军需物资（待核）", "据‘军需’关键词，合规要求高，待资质核验", "低"),
    ("F+大G采通", "军需"): ("劳保及安全用品/军需物资（待核）", "据‘军需’关键词，待资质核验", "低"),
}
cats = c.execute("SELECT DISTINCT product_l1, product_l2 FROM orders WHERE product_l1 IS NOT NULL").fetchall()
for l1, l2 in cats:
    key = f"{l1}/{l2}"
    direction, basis, conf = DIR_MAP.get((l1, l2), ("其他商品", "未匹配关键词，归入其他，待人工纠正", "低"))
    c.execute("INSERT OR REPLACE INTO category_dict(cat_key,l1,l2,biz_direction,mapping_basis,confidence,correctable,note) VALUES(?,?,?,?,?,?,1,?)",
              (key, l1, l2, direction, basis, conf, "仅品类级映射；商品名/SKU/品牌待商品主数据补全后细化"))

# ---------- 2. 品类销售统计 ----------
orders = [dict(r) for r in c.execute("SELECT cust_id,period,product_l1,product_l2,amt FROM orders")]
total_amt = sum(max(o["amt"] or 0, 0) for o in orders)
total_cnt = len(orders)
agg = {}
for o in orders:
    key = (o["product_l1"], o["product_l2"])
    a = agg.setdefault(key, {"amt": 0.0, "cnt": 0, "custs": set()})
    a["amt"] += max(o["amt"] or 0, 0); a["cnt"] += 1; a["custs"].add(o["cust_id"])
# 复购客户：品类内订单≥2
repeat = {}
for o in orders:
    key = (o["product_l1"], o["product_l2"])
    repeat.setdefault(key, {}).setdefault(o["cust_id"], 0)
    repeat[key][o["cust_id"]] += 1
all_custs = {o["cust_id"] for o in orders}

for (l1, l2), a in agg.items():
    key = f"{l1}/{l2}"
    rc = sum(1 for v in repeat[(l1,l2)].values() if v >= 2)
    c.execute("""INSERT OR REPLACE INTO product_stats
      (stat_key,l1,l2,amt,order_cnt,cust_cnt,repeat_cust_cnt,amt_share,order_share,cust_coverage,completeness,caliber,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (key, l1, l2, round(a["amt"],2), a["cnt"], len(a["custs"]), rc,
       round(a["amt"]/total_amt,4) if total_amt else 0, round(a["cnt"]/total_cnt,4) if total_cnt else 0,
       round(len(a["custs"])/len(all_custs),4) if all_custs else 0,
       "缺商品名称/SKU/规格/品牌/数量字段；统计粒度为品类",
       "金额=正向订单金额(不含红冲冲抵)，非利润；无成本数据不计毛利", now()))

# ---------- 3. 月度品类趋势（不填缺失月） ----------
mon = {}
for o in orders:
    k = (o["period"], o["product_l1"], o["product_l2"])
    m = mon.setdefault(k, {"amt": 0.0, "cnt": 0})
    m["amt"] += max(o["amt"] or 0, 0); m["cnt"] += 1
for (p, l1, l2), m in mon.items():
    c.execute("INSERT OR REPLACE INTO category_month(period,l1,l2,amt,order_cnt) VALUES(?,?,?,?,?)",
              (p, l1, l2, round(m["amt"],2), m["cnt"]))

# ---------- 4. 客户采购结构 ----------
cust = {}
for o in orders:
    u = cust.setdefault(o["cust_id"], {"l1": set(), "l2": {}, "amt": 0.0, "cnt": 0})
    u["l1"].add(o["product_l1"]); u["l2"].setdefault(o["product_l2"], {"amt":0.0,"cnt":0})
    u["l2"][o["product_l2"]]["amt"] += max(o["amt"] or 0,0); u["l2"][o["product_l2"]]["cnt"] += 1
    u["amt"] += max(o["amt"] or 0,0); u["cnt"] += 1

for cid, u in cust.items():
    l2_cnt = len(u["l2"])
    top_l2 = max(u["l2"].items(), key=lambda kv: kv[1]["amt"])[0] if u["l2"] else ""
    top_l1 = next((o["product_l1"] for o in orders if o["cust_id"]==cid), "")
    repeat_l2 = [k for k,v in u["l2"].items() if v["cnt"] >= 2]
    combo = "、".join(sorted(u["l2"].keys()))
    if l2_cnt == 1: struct = "单品类集中"
    elif l2_cnt >= 3: struct = "多品类"
    else: struct = "双品类"
    if len(repeat_l2) >= 1 and u["cnt"] >= 10: struct += "/高复购"
    if u["amt"] < 50000 and l2_cnt <= 2: struct += "/结构较窄"
    # 扩展候选：其他客户采购而本客户未采购的二级品类（内部假设，非真实需求）
    other_l2 = {k for k in agg if k[1] and k[1] not in u["l2"]}
    expand = "、".join(sorted({k[1] for k in other_l2})[:4])
    row = c.execute("SELECT evidence_level FROM customers WHERE cust_id=?", (cid,)).fetchone()
    ev = row[0] if row and row[0] else "待核"
    c.execute("""INSERT OR REPLACE INTO customer_structure
      (cust_id,l1_cat_cnt,l2_cat_cnt,order_cnt,amt,top_l1,top_l2,repeat_l2,combo,struct_type,expand_candidate,evidence_level,note)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (cid, len(u["l1"]), l2_cnt, u["cnt"], round(u["amt"],2), top_l1, top_l2,
       "、".join(repeat_l2), combo, struct, expand, ev,
       "扩展候选为交叉采购内部假设，未经客户确认；品类级，无商品明细"))

s._log("BULK", "product_stats/category_month/customer_structure/category_dict", "IMPORT", None,
       f"品类{len(agg)}组；月度趋势{len(mon)}组；客户结构{len(cust)}户", "05杨炒锅", T,
       "聚合自真实订单2221行；金额口径max(amt,0)；缺失月不填零；无商品名/SKU/数量")
s.conn.commit()

# 输出核验摘要
print("品类字典:", c.execute("SELECT count(*) FROM category_dict").fetchone()[0])
print("品类统计:", c.execute("SELECT count(*) FROM product_stats").fetchone()[0])
print("月度趋势行:", c.execute("SELECT count(*) FROM category_month").fetchone()[0])
print("客户结构:", c.execute("SELECT count(*) FROM customer_structure").fetchone()[0])
print("总正向金额:", round(total_amt,2), "订单行:", total_cnt)
for r in c.execute("SELECT stat_key,amt,order_cnt,cust_cnt,amt_share FROM product_stats ORDER BY amt DESC"):
    print(" ", dict(zip(["key","amt","cnt","custs","share"], r)))
s.export_snapshot()
