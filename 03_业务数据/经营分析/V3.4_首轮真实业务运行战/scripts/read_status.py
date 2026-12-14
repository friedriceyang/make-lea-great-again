# -*- coding: utf-8 -*-
"""V3.4 首轮运行战 · 现状只读盘点（不写库）。读取中台首批10户及关联台账。"""
import os, sys, sqlite3, json
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
conn = sqlite3.connect(os.path.join(BASE, "data", "ops.db"))
conn.row_factory = sqlite3.Row

cards = [dict(r) for r in conn.execute("SELECT * FROM action_cards ORDER BY card_id")]
print("=== 首批行动卡 %d 张 ===" % len(cards))
for c in cards:
    print(f"\n[{c['card_id']}] {c['cust_id']} | {c['status']} | 优先级 {c['priority']}")
    print(f"  目标: {c['goal']}")
    print(f"  下一步: {c['next_action']}")
    print(f"  阻断: {c['blocker']}")
    print(f"  商品核验: {c['product_check']}")
    print(f"  主体核验: {c['entity_check']}")
    print(f"  审批: {c['approval_status']}")
    print(f"  反馈: {c['feedback']}")
    print(f"  复盘: {c['review']}")

print("\n=== 对应客户研究状态 ===")
for c in cards:
    row = conn.execute("SELECT cust_id,name,tier,action_priority,risk_level,research_status,demand_hypothesis,evidence_level,last_date,orders,amt_wan FROM customers WHERE cust_id=?", (c["cust_id"],)).fetchone()
    if row:
        print(f"{row['cust_id']} | {row['name']} | {row['tier']} | {row['action_priority']} | 风险:{row['risk_level']} | 研究:{row['research_status']} | 证据:{row['evidence_level']} | 末次:{row['last_date']} | {row['orders']}笔/{row['amt_wan']}万")

print("\n=== SKU 核验清单 ===")
for r in conn.execute("SELECT * FROM sku_checks ORDER BY check_id"):
    print(f"{r['check_id']} | {r['card_id']} | {r['category']} | {r['sku']} | 状态:{r['status']} | 证据:{r['evidence']} | 授权:{r['auth_status']}")

print("\n=== 审批待办 ===")
for r in conn.execute("SELECT * FROM approvals ORDER BY apr_id"):
    print(f"{r['apr_id']} | {r['obj']} | {r['action']} | {r['status']} | 回执:{r['receipt']}")

print("\n=== 告警 ===")
for r in conn.execute("SELECT alert_id,type,owner,status,description FROM alerts ORDER BY alert_id"):
    print(f"{r['alert_id']} | {r['type']} | {r['owner']} | {r['status']} | {r['description'][:60]}")

print("\n=== Agent 任务台账 ===")
for r in conn.execute("SELECT task_id,role,title,status,result,related_cust,related_card FROM agent_tasks ORDER BY task_id"):
    print(f"{r['task_id']} | {r['role']} | {r['status']} | {r['title']} | 关联:{r['related_cust']}/{r['related_card']}")

print("\n=== 订单指纹基线 ===")
n, amt = conn.execute("SELECT count(*), COALESCE(sum(amt),0) FROM orders").fetchone()
print(f"订单 {n} 笔 / signed 金额 {round(amt,2)}")
