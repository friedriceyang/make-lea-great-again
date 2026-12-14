# -*- coding: utf-8 -*-
import sqlite3, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()

print("=== orders schema cols ===")
for r in c.execute('PRAGMA table_info("orders")'):
    print(" ", r[1], r[2])

print("\n=== 未闭环任务 ===")
for r in c.execute("""SELECT task_id, role, title, status, related_cust, updated_at FROM agent_tasks
 WHERE status NOT IN ('已完成') ORDER BY status, role"""):
    print(" | ".join(str(x) for x in r))

print("\n=== 告警（未闭环） ===")
for r in c.execute("""SELECT alert_id, type, description, owner, status, created_at FROM alerts
 WHERE status NOT IN ('已复核（闭环100%）','已处置') ORDER BY created_at"""):
    print(" | ".join(str(x) for x in r))

print("\n=== 审批 ===")
for r in c.execute("""SELECT apr_id, obj, action, status, approver, period FROM approvals ORDER BY status"""):
    print(" | ".join(str(x) for x in r))

print("\n=== 行动卡 10 张 ===")
for r in c.execute("""SELECT card_id, cust_id, priority, status, approval_status, owner_role, blocker, updated_at FROM action_cards ORDER BY priority"""):
    print(" | ".join(str(x) for x in r))
con.close()
