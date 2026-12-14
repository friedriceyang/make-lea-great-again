# -*- coding: utf-8 -*-
"""
V3.5 模块三：区域标讯与客户匹配引擎
边界：未获 P-04 公开检索授权，本轮无真实标讯入库；以下标讯为明确标记的隔离测试数据（is_test=1），
仅用于验证匹配代码路径，不计入真实商机统计，不认定为真实需求/授权/可投标。
匹配维度：地域(geo)、品类(category)、历史采购(history)、主营关联(business，当前主营待核不参与评级)。
分级（03/05/06 设计，00 审定）：
  M1 多项证据：历史采购过该品类 + 地域(省份)一致；
  M2 一定关联：历史采购过该品类但地域未知/不一致；或地域一致仅一级品类重合；
  M3 弱关联：仅地域一致，品类无重合；
  M0 不匹配：品类无重合且地域不一致/未知。
匹配等级不代表真实需求、客户授权、可投标或客户必然参与。
"""
import os, sys, sqlite3, datetime
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); c = s.conn
T = "V3.5标讯匹配"

# ---------- 隔离测试标讯 ----------
test_tenders = [
    dict(tender_id="TENDER-TEST-01", title="【隔离测试】办公耗材框架采购公告（非真实公告）", buyer="测试采购单位-昆明",
         province="云南", city="昆明", district="未知", category_l1="后保物资", category_l2="办公",
         budget="待核", deadline="待核", conditions="办公耗材供货能力", qualification="资质待核",
         method="公开采购（模拟）", source="隔离测试-模拟来源", source_url="隔离测试数据-无真实链接",
         publish_date="2026-11-29", verify_status="隔离测试-非真实商机", match_status="隔离测试待验证", is_test=1),
    dict(tender_id="TENDER-TEST-02", title="【隔离测试】链路服务采购项目（非真实公告）", buyer="测试采购单位-哈尔滨",
         province="黑龙江", city="哈尔滨", district="未知", category_l1="G采通", category_l2="链路",
         budget="待核", deadline="待核", conditions="链路服务与交付能力", qualification="资质待核",
         method="公开采购（模拟）", source="隔离测试-模拟来源", source_url="隔离测试数据-无真实链接",
         publish_date="2026-11-29", verify_status="隔离测试-非真实商机", match_status="隔离测试待验证", is_test=1),
    dict(tender_id="TENDER-TEST-03", title="【隔离测试】军需物资采购项目（非真实公告）", buyer="测试采购单位-长沙",
         province="湖南", city="长沙", district="未知", category_l1="大G采通", category_l2="军需",
         budget="待核", deadline="待核", conditions="军需合规与资质要求高", qualification="资质待核",
         method="公开采购（模拟）", source="隔离测试-模拟来源", source_url="隔离测试数据-无真实链接",
         publish_date="2026-11-29", verify_status="隔离测试-非真实商机", match_status="隔离测试待验证", is_test=1),
]
COLS = ["tender_id","title","buyer","province","city","district","category_l1","category_l2","budget",
        "deadline","conditions","qualification","method","source","source_url","publish_date",
        "verify_status","match_status","is_test","note"]
for t in test_tenders:
    t["note"] = "品类/地域由脚本匹配验证用；禁止外发、禁止计入商机"
    c.execute(f"INSERT OR REPLACE INTO tenders({','.join(COLS)}) VALUES({','.join('?'*len(COLS))})",
              [t.get(k) for k in COLS])

# ---------- 客户历史采购品类集 ----------
cust_cat = {}
for r in c.execute("SELECT cust_id, product_l1, product_l2 FROM orders WHERE product_l1 IS NOT NULL"):
    u = cust_cat.setdefault(r["cust_id"], {"l1": set(), "l2": set()})
    u["l1"].add(r["product_l1"]); u["l2"].add(r["product_l2"])
profiles = {r["cust_id"]: dict(r) for r in c.execute("SELECT * FROM customer_profile")}
cards = {r["cust_id"]: dict(r) for r in c.execute("SELECT cust_id,product_check,entity_check,approval_status,status FROM action_cards")}

def match(cust_id, t):
    prov, city, tl1, tl2 = t["province"], t["city"], t["category_l1"], t["category_l2"]
    p = profiles.get(cust_id, {})
    cat = cust_cat.get(cust_id, {"l1": set(), "l2": set()})
    geo_prov = p.get("province", "未知") == prov
    geo_city = p.get("city", "未知") == city
    cat_l2 = tl2 in cat["l2"]
    cat_l1 = tl1 in cat["l1"]
    hist = cat_l2  # 二级品类重合才算历史采购过该品类；一级品类重合仅作弱线索
    geo = geo_prov or geo_city
    dims = {"geo": "省份一致" if geo_prov else ("城市一致" if geo_city else "地域不一致/未知"),
            "category": ("二级品类重合" if cat_l2 else ("一级品类弱重合" if cat_l1 else "品类无重合")),
            "history": "历史采购过该二级品类" if hist else "无该二级品类成交记录",
            "business": "主营待核，未参与评级"}
    if hist and geo:
        level = "M1"
    elif hist:
        level = "M2"
    elif geo or cat_l1:
        level = "M3"
    else:
        level = "M0"
    reasons = [f"{k}: {v}" for k, v in dims.items()]
    card = cards.get(cust_id, {})
    supply = card.get("product_check", "待核验") or "待核验"
    entity = card.get("entity_check", "待核") or "待核"
    completeness = "品类/地域来自订单与名称推断；主体、资质、联系人待核"
    return level, reasons, dims, supply, entity, completeness

# 清空旧隔离匹配记录后重算（真实匹配记录本轮为空）
c.execute("DELETE FROM tender_matches WHERE is_test=1")
mid = 0
for t in test_tenders:
    tid = t["tender_id"]; prov = t["province"]
    for cust_id in profiles:
        level, reasons, dims, supply, entity, completeness = match(cust_id, t)
        if level == "M0":
            continue  # 不匹配不沉淀关联记录
        mid += 1
        cr = c.execute("SELECT amt_wan,orders FROM customers WHERE cust_id=?", (cust_id,)).fetchone()
        next_action = "内部研究：核对主体主数据与品类历史；未授权前不接触客户、不报价、不投标"
        risk = "主体未核验；商品/资质待核验；军需类合规要求高" if t["category_l2"] == "军需" else "主体未核验；商品/资质待核验"
        c.execute("""INSERT OR REPLACE INTO tender_matches
          (match_id,tender_id,cust_id,match_level,reason,dim_geo,dim_category,dim_history,dim_business,
           risk,completeness,supply_status,entity_status,next_action,matched_at,role,source,status,is_test)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (f"TM-TEST-{mid:03d}", tid, cust_id, level, "；".join(reasons),
           dims["geo"], dims["category"], dims["history"], dims["business"],
           risk, completeness, supply, entity, next_action, now(), "03杨炒饼",
           "V3.5隔离测试匹配（非真实商机）", "隔离测试待验证", 1))

s._log("BULK", "tenders/tender_matches", "IMPORT", None,
       "3条隔离测试标讯；M1/M2/M3匹配记录仅验证引擎路径，不计真实商机（01杨炒面/03杨炒饼协同）", "03杨炒饼", T,
       "未获P-04检索授权，无真实标讯；测试数据is_test=1隔离；匹配等级不代表需求/授权/可投标")
s.conn.commit()

print("测试标讯:", c.execute("SELECT count(*) FROM tenders").fetchone()[0])
print("匹配记录:", c.execute("SELECT count(*) FROM tender_matches").fetchone()[0])
for r in c.execute("""SELECT m.match_id,m.tender_id,m.cust_id,m.match_level,m.dim_geo,m.dim_category,m.dim_history
                      FROM tender_matches m ORDER BY m.tender_id,m.match_level"""):
    print(" ", tuple(r))
s.export_snapshot()
