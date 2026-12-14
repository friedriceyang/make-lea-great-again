# -*- coding: utf-8 -*-
import sqlite3, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()
out = {}

def dist(table, col, where=""):
    q = f'SELECT "{col}", COUNT(*) FROM "{table}" {where} GROUP BY "{col}" ORDER BY 2 DESC'
    return {str(r[0]): r[1] for r in c.execute(q)}

out["customers_total"] = c.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
out["customers_research"] = dist("customers", "research_status")
out["customers_action"] = dist("customers", "action_status")
out["customers_tier"] = dist("customers", "tier")
out["customers_value"] = dist("customers", "value_priority")
out["customers_actionpri"] = dist("customers", "action_priority")
out["customers_risk"] = dist("customers", "risk_level")
out["customers_lastdate"] = c.execute("SELECT MIN(last_date), MAX(last_date) FROM customers").fetchone()

out["opp_total"] = c.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
out["opp_stage"] = dist("opportunities", "stage")
out["opp_verify"] = dist("opportunities", "verify_status")
out["opp_approval"] = dist("opportunities", "approval_status")
out["opp_owner"] = dist("opportunities", "owner_role")

out["cards_total"] = c.execute("SELECT COUNT(*) FROM action_cards").fetchone()[0]
out["cards_status"] = dist("action_cards", "status")
out["cards_priority"] = dist("action_cards", "priority")
out["cards_approval"] = dist("action_cards", "approval_status")
out["cards_permission"] = dist("action_cards", "permission")

out["pool_total"] = c.execute("SELECT COUNT(*) FROM action_pool").fetchone()[0]
out["pool_status"] = dist("action_pool", "status")
out["pool_priority"] = dist("action_pool", "priority")

out["tasks_total"] = c.execute("SELECT COUNT(*) FROM agent_tasks").fetchone()[0]
out["tasks_status"] = dist("agent_tasks", "status")
out["tasks_role"] = dist("agent_tasks", "role")

out["alerts_total"] = c.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
out["alerts_status"] = dist("alerts", "status")
out["alerts_owner"] = dist("alerts", "owner")

out["appr_total"] = c.execute("SELECT COUNT(*) FROM approvals").fetchone()[0]
out["appr_status"] = dist("approvals", "status")

out["sku_total"] = c.execute("SELECT COUNT(*) FROM sku_checks").fetchone()[0]
out["sku_status"] = dist("sku_checks", "status")
out["sku_auth"] = dist("sku_checks", "auth_status")

out["inq_total"] = c.execute("SELECT COUNT(*) FROM v37_inquiry").fetchone()[0]
out["inq_status"] = dist("v37_inquiry", "status")
out["inq_paper"] = dist("v37_inquiry", "paper_flag")

out["tender_total"] = c.execute("SELECT COUNT(*) FROM tenders").fetchone()[0]
out["tender_verify"] = dist("tenders", "verify_status")
out["tender_match"] = dist("tenders", "match_status")

out["orders_count"] = c.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
out["v37_count"] = c.execute("SELECT COUNT(*) FROM v37_orders").fetchone()[0]

# orders 业务日期范围
for col in ["biz_date","order_date","created_at"]:
    try:
        r = c.execute(f'SELECT MIN("{col}"), MAX("{col}") FROM orders').fetchone()
        if r[1]:
            out[f"orders_{col}"] = r
    except Exception as e:
        pass

print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
con.close()
