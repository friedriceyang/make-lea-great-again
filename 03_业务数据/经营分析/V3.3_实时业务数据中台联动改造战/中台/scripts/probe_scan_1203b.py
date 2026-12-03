# -*- coding: utf-8 -*-
import sqlite3, json

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== alerts 列 ==")
print([c[1] for c in cur.execute("PRAGMA table_info(alerts)")])
for r in cur.execute("SELECT * FROM alerts ORDER BY alert_id"):
    d=dict(r); print(d.get("alert_id"), "|", d.get("status"), "|", str(d.get("type"))[:40])

print("\n== approvals 状态 ==")
for r in cur.execute("SELECT apr_id,status,receipt FROM approvals ORDER BY apr_id"):
    print(dict(r))

print("\n== action_pool 状态 ==")
for r in cur.execute("SELECT status, COUNT(*) c FROM action_pool GROUP BY status"):
    print(dict(r))

print("\n== customers 分层 ==")
for r in cur.execute("SELECT tier, COUNT(*) c FROM customers GROUP BY tier ORDER BY tier"):
    print(dict(r))
for r in cur.execute("SELECT risk_level, COUNT(*) c FROM customers GROUP BY risk_level"):
    print(dict(r))

print("\n== 最近 audit_log 8 条 ==")
for r in cur.execute("SELECT log_id,table_name,change_type,record_id,role,changed_at FROM audit_log ORDER BY log_id DESC LIMIT 8"):
    print(dict(r))

print("\n== backend_monthly 2026-12 ==")
for r in cur.execute("SELECT period,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt FROM backend_monthly WHERE period='2026-12' ORDER BY source"):
    print(dict(r))

print("\n== v37_orders 12 月 ==")
for r in cur.execute("SELECT period, COUNT(*) c, ROUND(SUM(amount),2) a FROM v37_orders WHERE period='2026-12' GROUP BY period"):
    print(dict(r))
print("v37 最新下单时间:", cur.execute("SELECT MAX(order_date) FROM v37_orders").fetchone()[0])

print("\n== agent_tasks 未完成 ==")
for r in cur.execute("SELECT task_id,role,title,status FROM agent_tasks WHERE status NOT IN ('已完成','已排除','已关闭') ORDER BY task_id"):
    print(dict(r))

con.close()
