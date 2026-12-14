# -*- coding: utf-8 -*-
"""V3.7A 指挥舱图表数据聚合：从 ops.db 聚合 dash 块，注入 snapshot.json / data.js。
口径纪律：正向订单(amt>=0)计入有效业绩，红冲(amt<0)不计；缺失月份保留为空、不填零；
测试/隔离数据保留测试标记；未核验供货状态不改写。原始订单只读。"""
import os, sqlite3, json, collections, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZT = os.path.join(BASE, "..", "V3.3_实时业务数据中台联动改造战", "中台")
DB = os.path.join(ZT, "data", "ops.db")
SNAP = os.path.join(ZT, "data", "snapshot.json")
JS = os.path.join(ZT, "data", "data.js")

def dist(rows, key):
    c = collections.Counter()
    for r in rows:
        k = r.get(key) or "未知"
        c[k] += 1
    return [{"name": k, "value": v} for k, v in c.most_common()]

def main():
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    # ---- orders 聚合（正向计入有效业绩）----
    monthly = {}
    chan = {}
    cat = {}
    chan_cust = collections.defaultdict(set)
    for o in con.execute("SELECT period,channel,product_l1,cust_id,amt FROM orders"):
        amt = o["amt"] or 0
        p = o["period"] or "未知"
        m = monthly.setdefault(p, {"period": p, "amt": 0.0, "cnt": 0, "cust": set()})
        if amt >= 0:  # 有效正向
            m["amt"] += amt; m["cnt"] += 1; m["cust"].add(o["cust_id"])
        ch = chan.setdefault(o["channel"] or "未知", {"name": o["channel"] or "未知", "amt": 0.0, "cnt": 0})
        ct = cat.setdefault(o["product_l1"] or "未知", {"name": o["product_l1"] or "未知", "amt": 0.0, "cnt": 0})
        if amt >= 0:
            ch["amt"] += amt; ch["cnt"] += 1
            ct["amt"] += amt; ct["cnt"] += 1
    monthly_list = []
    for p, m in sorted(monthly.items()):
        amt = round(m["amt"], 2); cnt = m["cnt"]; cust = len(m["cust"])
        monthly_list.append({"period": p, "amt": amt, "cnt": cnt, "cust_cnt": cust,
                             "aov": round(amt / cnt, 2) if cnt else 0})
    channel_list = [{"name": v["name"], "amt": round(v["amt"], 2), "cnt": v["cnt"]}
                    for v in sorted(chan.values(), key=lambda x: -x["amt"])]
    category_list = [{"name": v["name"], "amt": round(v["amt"], 2), "cnt": v["cnt"]}
                     for v in sorted(cat.values(), key=lambda x: -x["amt"])]

    def rows(table):
        return [dict(r) for r in con.execute(f"SELECT * FROM {table}")]

    customers = rows("customers")
    opps = rows("opportunities")
    tasks = rows("agent_tasks")
    alerts = rows("alerts")
    approvals = rows("approvals")
    skus = rows("sku_checks")
    matches = rows("tender_matches")
    tenders = rows("tenders")
    pool = rows("action_pool")
    inquiry = rows("v37_inquiry")
    v37match = rows("v37_match")

    valid_amt = round(sum(m["amt"] for m in monthly_list), 2)
    valid_cnt = sum(m["cnt"] for m in monthly_list)
    cust_cnt = len({c["cust_id"] for c in customers})
    repurchase_cust = sum(1 for c in customers if (c["repurchase"] or 0) > 0)
    kpi = {
        "valid_amt": valid_amt, "valid_cnt": valid_cnt, "cust_cnt": cust_cnt,
        "aov": round(valid_amt / valid_cnt, 2) if valid_cnt else 0,
        "repurchase_cust": repurchase_cust, "opp_cnt": len(opps),
        "card_cnt": len(rows("action_cards")),
        "approval_pending": sum(1 for a in approvals if a["status"] in ("待审批", "待申请", "未进入流程")),
        "check_pending": sum(1 for s in skus if "待核验" in (s["status"] or "")),
        "alert_open": sum(1 for a in alerts if a["status"] in ("待核", "部分待核", "待复核")),
    }

    top_customers = sorted(
        [{"cust_id": c["cust_id"], "name": c["name"], "amt_wan": c["amt_wan"] or 0,
          "orders": c["orders"] or 0, "months": c["months"] or 0,
          "repurchase": c["repurchase"] or 0, "tier": c["tier"],
          "risk_level": c["risk_level"], "research_status": c["research_status"]}
         for c in customers], key=lambda x: -x["amt_wan"])

    task_role = [{"name": r, "value": n} for r, n in
                 collections.Counter(t["role"] for t in tasks).most_common()]
    task_status = dist(tasks, "status")
    opp_stage = dist(opps, "stage")
    opp_verify = dist(opps, "verify_status")
    opp_approval = dist(opps, "approval_status")
    alert_type = [{"name": (a["type"] or "未知")[:14], "value": 1} for a in alerts]
    alert_status = dist(alerts, "status")

    def level_of(m): return m.get("review_level") or m.get("match_level") or "M0"
    match_level = [{"name": k, "value": v} for k, v in
                   collections.Counter(level_of(m) for m in matches).most_common()]
    match_is_test = sum(1 for m in matches if m.get("is_test") == 1)
    tender_is_test = sum(1 for t in tenders if t.get("is_test") == 1)

    pool_priority = dist(pool, "priority")
    inq_cat = dist(inquiry, "cat_key")
    inq_paper = [{"name": "纸品", "value": sum(1 for i in inquiry if i["paper_flag"] == 1)},
                 {"name": "非纸品", "value": sum(1 for i in inquiry if i["paper_flag"] != 1)}]
    v37_level = [{"name": k, "value": v} for k, v in
                 collections.Counter(m["match_level"] for m in v37match).most_common()]

    dash = {
        "kpi": kpi,
        "monthly": monthly_list,
        "channel": channel_list,
        "category": category_list,
        "top_customers": top_customers,
        "cust_tier": dist(customers, "tier"),
        "task_role": task_role, "task_status": task_status,
        "opp_stage": opp_stage, "opp_verify": opp_verify, "opp_approval": opp_approval,
        "alert_type": alert_type, "alert_status": alert_status,
        "match_level": match_level, "match_is_test": match_is_test, "tender_is_test": tender_is_test,
        "pool_priority": pool_priority,
        "inq_cat": inq_cat, "inq_paper": inq_paper, "v37_level": v37_level,
        "gen_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    snap = json.load(open(SNAP, encoding="utf-8"))
    snap["dash"] = dash
    with open(SNAP, "w", encoding="utf-8") as f:
        json.dump(snap, f, ensure_ascii=False, indent=1)
    with open(JS, "w", encoding="utf-8") as f:
        f.write("window.SNAPSHOT = " + json.dumps(snap, ensure_ascii=False) + ";\n")

    print("dash 聚合完成：月度", len(monthly_list), "渠道", len(channel_list), "品类", len(category_list),
          "客户", cust_cnt, "复购", repurchase_cust, "机会", len(opps), "任务", len(tasks))
    print("有效金额", valid_amt, "有效订单", valid_cnt, "客单价", kpi["aov"])
    con.close()

if __name__ == "__main__":
    main()
