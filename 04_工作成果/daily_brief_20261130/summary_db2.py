# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== customers tier counts ==")
for r in cur.execute("SELECT tier, COUNT(*) n, ROUND(SUM(amt_wan),2) amt, SUM(orders) ord FROM customers GROUP BY tier ORDER BY tier"):
    print(dict(r))

print("\n== customers risk_level counts ==")
for r in cur.execute("SELECT risk_level, COUNT(*) n FROM customers GROUP BY risk_level"):
    print(dict(r))

print("\n== v37_inquiry status ==")
for r in cur.execute("SELECT status, COUNT(*) n FROM v37_inquiry GROUP BY status"):
    print(dict(r))

print("\n== v37_inquiry days_left>7 ==")
print(cur.execute("SELECT COUNT(*) n FROM v37_inquiry WHERE days_left>7").fetchone()["n"])

print("\n== tender_matches is_test / status ==")
for r in cur.execute("SELECT is_test, status, COUNT(*) n FROM tender_matches GROUP BY is_test, status"):
    print(dict(r))

print("\n== tenders ==")
for r in cur.execute("SELECT tender_id, title, buyer, category_l1, deadline, verify_status, match_status, is_test FROM tenders"):
    print(dict(r))

print("\n== records touched today 2026-11-30 ==")
for t, col in [("agent_tasks","updated_at"),("action_cards","updated_at"),("action_pool","updated_at"),("opportunities","updated_at"),("customers","updated_at")]:
    n = cur.execute(f"SELECT COUNT(*) n FROM {t} WHERE {col} LIKE '2026-11-30%'").fetchone()["n"]
    print(t, n)

print("\n== agent_tasks today detail ==")
for r in cur.execute("SELECT task_id, role, title, status, updated_at FROM agent_tasks WHERE updated_at LIKE '2026-11-30%' ORDER BY role"):
    print(dict(r))

print("\n== category_month latest ==")
for r in cur.execute("SELECT period, l1, l2, amt, order_cnt FROM category_month ORDER BY period DESC, amt DESC LIMIT 12"):
    print(dict(r))
con.close()
