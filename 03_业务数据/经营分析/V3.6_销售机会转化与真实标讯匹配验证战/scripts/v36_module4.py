# -*- coding: utf-8 -*-
"""
V3.6 战线四：匹配引擎质量校准（05杨炒锅 / 06杨炒勺 / 03杨炒饼）
- 归档 V3.5 初版规则 v1.0，发布校准版 v1.1（保留旧版本与变更记录）；
- 逐条复核 108 条隔离匹配的证据质量，写复核等级 review_level 与说明；
- 不只调分数：检查每条四维证据；主体/供货待核标注为证据受限；隔离数据不冒充真实匹配。
"""
import os, sys, sqlite3
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); c = s.conn
T = "V3.6战线四匹配引擎校准"

# 1. 规则版本落库（v1.0 归档保留，v1.1 现行）
s.upsert_rule_version({
    "version": "v1.0",
    "rule_scope": "隔离测试标讯-客户匹配（V3.5初版）",
    "m1_rule": "二级品类重合 + 历史采购过该二级品类 + 省份一致",
    "m2_rule": "二级品类重合（历史采购过），地域未知/不一致",
    "m3_rule": "仅地域一致，或仅一级品类弱重合",
    "m0_rule": "品类无重合且地域不一致/未知（不沉淀记录）",
    "weights": "历史采购 ≈ 品类重合 > 地域一致；主营待核未参与评级",
    "degrade_rule": "主营待核不加分；主体/供货待核未在初版单独标注",
    "status": "已归档",
    "change_note": "V3.5初版复核发现：M2偏宽（买过品类即入M2，未看客户粘性/体量）；未标注主体与供货证据受限；可解释性仅综合依据。",
    "changed_by": "05杨炒锅", "supersedes": "",
}, "05杨炒锅", T, "旧版规则归档，保留变更记录")

s.upsert_rule_version({
    "version": "v1.1",
    "rule_scope": "隔离测试标讯-客户匹配（V3.6校准版，现行）",
    "m1_rule": "二级品类重合 + 历史成交 + 省份一致 + 客户粘性证据（订单≥3 或 复购≥2）；主体/供货待核，标注证据受限",
    "m2_rule": "二级品类重合 + 历史成交，但地域不一致/未知；或省份一致但粘性不足（成交薄）",
    "m3_rule": "仅地域一致无品类重合；或一级弱重合且无成交记录",
    "m0_rule": "品类无重合且地域不一致/未知，不构成匹配",
    "weights": "历史采购真实成交 > 品类重合度 > 地域一致 > 主营关联（主营待核前不计分）",
    "degrade_rule": "主营待核不加分；主体未核验不得升为外部候选；供货待核验不标记可供货；地域/品类数据缺失降一档；证据不足不得升级",
    "status": "现行",
    "change_note": "V3.6校准：收紧M2门槛并纳入客户粘性；M1附主体/供货受限标注；每条保留四维分维结果+综合依据+复核说明；复核基于真实历史订单与名称线索，未调虚分。",
    "changed_by": "05杨炒锅", "supersedes": "v1.0",
}, "05杨炒锅", T, "校准版规则现行；旧版 v1.0 保留可追溯")

# 2. 逐条复核
rows = c.execute("""SELECT m.match_id,m.tender_id,m.cust_id,m.match_level,m.dim_geo,m.dim_category,m.dim_history,
       m.dim_business, cu.orders, cu.repurchase
       FROM tender_matches m LEFT JOIN customers cu ON m.cust_id=cu.cust_id""").fetchall()

def review(r):
    geo_hit = r["dim_geo"] == "省份一致"
    cat2 = r["dim_category"] == "二级品类重合"
    weak1 = r["dim_category"] == "一级品类弱重合"
    hist = r["dim_history"] == "历史采购过该二级品类"
    orders = r["orders"] or 0
    rep = r["repurchase"] or 0
    sticky = orders >= 3 or rep >= 2
    if cat2 and hist:
        if geo_hit and sticky:
            return "M1", "二级品类重合且历史成交；省份一致；客户具备粘性证据（订单%d/复购%d）。主体未核验、供货待核验，证据受限，不代表真实需求/授权/可投标。" % (orders, rep)
        if geo_hit and not sticky:
            return "M2", "二级品类重合且有成交；省份一致但成交薄（订单%d/复购%d），未达M1粘性门槛；主体/供货待核验。" % (orders, rep)
        return "M2", "二级品类重合且历史成交；地域不一致/未知待核；主体/供货待核验，需进一步验证地域与主营关联。"
    if weak1:
        return ("M3", "一级品类弱重合；" + ("省份一致，弱关联仅供研究。" if geo_hit else "地域不一致/未知，弱关联仅供研究。"))
    # 品类无重合
    return ("M3", "仅地域一致，无品类重合与成交记录，弱关联仅供内部研究。") if geo_hit else \
           ("M0", "品类无重合且地域不一致/未知，不构成有效匹配。")

new_dist = {}
moved = []
for r in rows:
    lvl, note = review(r)
    old = r["match_level"]
    s.review_match(r["match_id"], lvl, note, "v1.1", "05杨炒锅", T,
                   "按v1.1规则复核；初版等级 match_level 保留可追溯")
    new_dist[lvl] = new_dist.get(lvl, 0) + 1
    if lvl != old:
        moved.append((r["match_id"], old, lvl, r["cust_id"]))

print("v1.1 复核分级分布:", dict(sorted(new_dist.items())))
print(f"等级发生调整: {len(moved)} 条")
for m in moved:
    print("  ", m)
s.export_snapshot()
