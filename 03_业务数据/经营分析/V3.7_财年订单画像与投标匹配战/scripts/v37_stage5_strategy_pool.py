# -*- coding: utf-8 -*-
"""V3.7 阶段五：客户策略入行动池（03杨炒饼）。
合规：均为内部经营假设，未经客户确认；未授权前不联系、不报价、不投标、不承诺供货。"""
import os, sqlite3, datetime, json, sys

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB); import store as _store; _store.Store()
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
prof = con.execute("SELECT * FROM v37_cust_profile").fetchall()

existing = {(r["cust_id"], r["opp_source"]) for r in con.execute("SELECT cust_id,opp_source FROM action_pool")}
ins = 0
for r in prof:
    tag = r["strategy_tag"]
    if tag not in ("已有纸品采购·复购主推", "头部综合客户"): continue
    key = (r["cust_id"], "V3.7 财年订单画像")
    if key in existing: continue
    cats = json.loads(r["cats_json"] or "{}")
    top = sorted(cats.items(), key=lambda kv: -kv[1])
    top_str = "、".join(f"{k}{v}行" for k, v in top[:3])
    if tag == "已有纸品采购·复购主推":
        opp_type = "存量纸品复购 + 天章复印纸规格补齐"
        hypothesis = f"历史已有复印/打印纸采购 {r['copy_rows']} 行，可围绕天章复印纸做复购承接与规格（A4/A3/克重/包箱）补齐（内部假设，待客户确认与库存报价核验）"
        priority = "P1"
    else:
        opp_type = "头部客户品类深耕 + 防流失"
        hypothesis = f"财年采购 {r['fy_order_cnt']} 单 / {r['fy_order_amt']:.0f} 元，多品类分销；以高频品类维护粘性、交叉品类择优拓展（内部假设，待客户确认）"
        priority = "P2"
    evidence = f"V3.7 财年(2026-04-01起) JD {r['fy_order_cnt']} 单 / {r['fy_order_amt']:.0f} 元；复印纸 {r['copy_rows']} 行；品类 {top_str}；地区 {r['region'] or '未知'}"
    next_action = ("内部研究：核对主体主数据与历史品类；纸品在售SKU/准入/库存/报价由04杨炒蛋核验；"
                   "外部联系待P-01授权；未授权前不接触客户、不报价、不投标、不承诺供货")
    blocker = "主体未核验；供货/库存/报价待P-03核验；外部联系待P-01授权；无真实询单证据"
    pool_id = f"POOL-V37-{ins+1:03d}"
    con.execute(
        "INSERT INTO action_pool(pool_id,cust_id,opp_source,opp_type,evidence,hypothesis,risk,"
        "next_action,owner_role,status,blocker,exit_condition,priority,created_at,updated_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (pool_id, r["cust_id"], "V3.7 财年订单画像", opp_type, evidence, hypothesis,
         "主体未核验；品类集中；候选品类供货/资质待核验；需求待验证",
         next_action, "03杨炒饼", "内部研究待验证", blocker,
         "主体核验不通过；候选品类无在售SKU/资质；客户明确无需求即退出", priority, NOW, NOW))
    ins += 1

con.execute("INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            ("BULK", "action_pool", "IMPORT", None, f"V3.7 策略行动候选 {ins} 项", "03杨炒饼",
             "V3.7 客户策略入池", NOW, "基于 v37_cust_profile 财年订单画像，内部假设待验证"))
con.commit()
print("新增行动池条目", ins)
for r in con.execute("SELECT pool_id,cust_id,priority,opp_type FROM action_pool WHERE opp_source='V3.7 财年订单画像'"):
    print(r["pool_id"], r["cust_id"], r["priority"], r["opp_type"])
con.close()
