# -*- coding: utf-8 -*-
import sqlite3, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

def dump(title, sql, params=()):
    print("\n### " + title)
    rows = cur.execute(sql, params).fetchall()
    for r in rows:
        print(" | ".join(f"{k}={r[k]}" for k in r.keys()))
    print(f"({len(rows)} rows)")

print("== agent_tasks by role/status ==")
for r in cur.execute("SELECT role, status, COUNT(*) n FROM agent_tasks GROUP BY role, status ORDER BY role, status"):
    print(dict(r))

print("\n== agent_tasks not completed ==")
for r in cur.execute("SELECT task_id, role, title, status, related_cust, source, updated_at FROM agent_tasks WHERE status NOT IN ('completed','done','已完成','closed') ORDER BY role"):
    print(dict(r))

print("\n== action_cards status/priority/blocker/permission ==")
for r in cur.execute("SELECT card_id, role, cust_id, priority, status, approval_status, permission, blocker, product_check, entity_check, next_action FROM action_cards ORDER BY priority, card_id"):
    print(dict(r))

print("\n== action_pool status/priority/blocker ==")
for r in cur.execute("SELECT pool_id, cust_id, opp_type, priority, status, blocker, owner_role, next_action FROM action_pool ORDER BY priority, pool_id"):
    print(dict(r))

print("\n== approvals ==")
for r in cur.execute("SELECT apr_id, obj, action, status, approver, period, source FROM approvals ORDER BY status"):
    print(dict(r))

print("\n== alerts ==")
for r in cur.execute("SELECT alert_id, type, description, owner, status, ruling, source FROM alerts ORDER BY status"):
    print(dict(r))

print("\n== opportunities verify/approval/stage ==")
for r in cur.execute("SELECT verify_status, approval_status, stage, COUNT(*) n FROM opportunities GROUP BY verify_status, approval_status, stage"):
    print(dict(r))

print("\n== opportunities pending ==")
for r in cur.execute("SELECT opp_id, cust_id, demand, stage, verify_status, approval_status, next_task, source FROM opportunities WHERE verify_status NOT IN ('verified','已核实') OR approval_status NOT IN ('approved','已授权') ORDER BY verify_status LIMIT 40"):
    print(dict(r))

print("\n== customers by tier/action/risk ==")
for r in cur.execute("SELECT tier, action_status, risk_level, COUNT(*) n FROM customers GROUP BY tier, action_status, risk_level ORDER BY tier"):
    print(dict(r))

print("\n== sku_checks status/blocker ==")
for r in cur.execute("SELECT check_id, card_id, category, sku, admission, stock, price, qualification, auth_status, status, evidence FROM sku_checks"):
    print(dict(r))

con.close()
