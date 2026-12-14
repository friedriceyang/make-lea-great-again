# -*- coding: utf-8 -*-
import sqlite3, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()

tabs = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("=== 表计数 ===")
for t in tabs:
    try:
        n = c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        print(f"{t}: {n}")
    except Exception as e:
        print(t, "ERR", e)

def dump(sql, label, limit=50):
    print(f"\n=== {label} ===")
    try:
        rows = c.execute(sql).fetchall()
        print("行数:", len(rows))
        for r in rows[:limit]:
            print(dict(r))
    except Exception as e:
        print("ERR", e)

# 任务卡状态
dump("SELECT * FROM agent_tasks ORDER BY rowid", "agent_tasks")
# 行动池状态分布
try:
    print("\n=== action_pool 优先级/状态分布 ===")
    for r in c.execute("SELECT priority, status, COUNT(*) n FROM action_pool GROUP BY priority, status"):
        print(dict(r))
except Exception as e:
    print("action_pool ERR", e)
# 审批
dump("SELECT * FROM approvals ORDER BY rowid", "approvals")
# 告警
dump("SELECT * FROM alerts ORDER BY rowid", "alerts", 30)
# 商机状态
try:
    print("\n=== opportunities 状态分布 ===")
    for r in c.execute("SELECT status, COUNT(*) n FROM opportunities GROUP BY status"):
        print(dict(r))
except Exception as e:
    print("opp ERR", e)
# SKU 核验状态
try:
    print("\n=== sku_checks 状态分布 ===")
    for r in c.execute("SELECT status, COUNT(*) n FROM sku_checks GROUP BY status"):
        print(dict(r))
except Exception as e:
    print("sku ERR", e)

# 最近 audit_log / analysis_reports
dump("SELECT * FROM audit_log ORDER BY rowid DESC LIMIT 8", "audit_log 最近")
dump("SELECT report_id,title,period,created_at FROM analysis_reports ORDER BY created_at DESC LIMIT 6", "analysis_reports 最近")

con.close()
