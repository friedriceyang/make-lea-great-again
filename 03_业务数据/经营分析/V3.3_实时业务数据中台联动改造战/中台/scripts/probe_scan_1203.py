# -*- coding: utf-8 -*-
import sqlite3, json, collections, datetime

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

BASE = {"orders":2221,"v37_orders":2525,"customers":77,"opportunities":62,
        "action_pool":36,"action_cards":10,"sku_checks":9,"agent_tasks":54,
        "tenders":3,"tender_matches":108,"approvals":9,"alerts":9,
        "analysis_reports":7,"audit_log":477}

print("== 计数对比 (基线 -> 当前) ==")
for t,b in BASE.items():
    try:
        n=cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        flag = "  <<< 变化" if n!=b else ""
        print(f"{t}: {b} -> {n}{flag}")
    except Exception as e:
        print(t,"ERR",e)

print("\n== opportunities 状态分布 ==")
for r in cur.execute("SELECT verify_status, approval_status, COUNT(*) c FROM opportunities GROUP BY verify_status, approval_status"):
    print(dict(r))

print("\n== approvals 明细 ==")
for r in cur.execute("SELECT * FROM approvals ORDER BY rowid"):
    d=dict(r); print(json.dumps(d,ensure_ascii=False,default=str)[:240])

print("\n== alerts 状态 ==")
for r in cur.execute("SELECT alert_id,type,status,owner_role FROM alerts ORDER BY alert_id"):
    print(dict(r))

print("\n== action_pool 状态/类型 ==")
for r in cur.execute("SELECT status, COUNT(*) c FROM action_pool GROUP BY status"):
    print(dict(r))

print("\n== action_cards 优先级 ==")
for r in cur.execute("SELECT priority, COUNT(*) c FROM action_cards GROUP BY priority"):
    print(dict(r))

print("\n== sku_checks 状态 ==")
try:
    for r in cur.execute("SELECT * FROM sku_checks ORDER BY rowid"):
        d=dict(r); print(json.dumps(d,ensure_ascii=False,default=str)[:200])
except Exception as e:
    print("err",e)

print("\n== customers 分层 ==")
for r in cur.execute("SELECT tier, COUNT(*) c FROM customers GROUP BY tier ORDER BY tier"):
    print(dict(r))
for r in cur.execute("SELECT risk_level, COUNT(*) c FROM customers GROUP BY risk_level"):
    print(dict(r))

print("\n== 最近 audit_log 8 条 ==")
for r in cur.execute("SELECT log_id,table_name,change_type,record_id,role,changed_at FROM audit_log ORDER BY log_id DESC LIMIT 8"):
    print(dict(r))

print("\n== 12 月订单(后台补齐口径) backend_monthly ==")
for r in cur.execute("SELECT period,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt FROM backend_monthly WHERE period='2026-12' ORDER BY source"):
    print(dict(r))

print("\n== v37_orders 12 月明细计数 ==")
try:
    for r in cur.execute("SELECT period, COUNT(*) c, ROUND(SUM(amount),2) a FROM v37_orders WHERE period='2026-12' GROUP BY period"):
        print(dict(r))
    print("v37 最新下单时间:", cur.execute("SELECT MAX(order_date) FROM v37_orders").fetchone()[0])
except Exception as e:
    print("err",e)

con.close()
