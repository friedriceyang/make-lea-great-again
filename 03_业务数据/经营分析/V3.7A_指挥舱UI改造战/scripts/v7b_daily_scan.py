# -*- coding: utf-8 -*-
import sqlite3, json, io, sys, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
con = sqlite3.connect('file:'+DB+'?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

def q(sql, args=()):
    return [dict(r) for r in cur.execute(sql, args).fetchall()]

print('=== 表清单 ===')
tabs = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print(' ', tabs)

print('\n=== action_pool 按状态/优先级 ===')
for r in q("SELECT status, priority, COUNT(*) n FROM action_pool GROUP BY status, priority ORDER BY priority, status"):
    print(' ', r)

print('\n=== action_pool 全量（活跃） ===')
for r in q("SELECT pool_id,cust_id,owner_role,priority,status,opp_type,substr(COALESCE(next_action,''),1,40) na,COALESCE(blocker,'') blk,updated_at FROM action_pool ORDER BY priority,updated_at"):
    print(' ', json.dumps(r, ensure_ascii=False))

print('\n=== approvals ===')
for r in q("SELECT apr_id,obj,action,status,approver,period FROM approvals ORDER BY apr_id"):
    print(' ', json.dumps(r, ensure_ascii=False))

print('\n=== alerts 状态分布 ===')
for r in q("SELECT status, COUNT(*) n FROM alerts GROUP BY status"):
    print(' ', r)

print('\n=== alerts 明细 ===')
for r in q("SELECT alert_id,type,owner,status FROM alerts ORDER BY alert_id"):
    print(' ', json.dumps(r, ensure_ascii=False))

print('\n=== agent_tasks 按角色/状态 ===')
for r in q("SELECT role,status,COUNT(*) n FROM agent_tasks GROUP BY role,status ORDER BY role,status"):
    print(' ', r)

print('\n=== agent_tasks 未完成 ===')
for r in q("SELECT task_id,role,title,status,blocker,updated_at FROM agent_tasks WHERE status NOT IN ('已完成','已闭环') ORDER BY role"):
    print(' ', json.dumps(r, ensure_ascii=False))

print('\n=== opportunities 计数/状态 ===')
for r in q("SELECT verify_status,approval_status,COUNT(*) n FROM opportunities GROUP BY verify_status,approval_status"):
    print(' ', r)

print('\n=== customers 分层/风险 ===')
try:
    for r in q("SELECT tier, COUNT(*) n FROM customers GROUP BY tier"):
        print(' ', r)
except Exception as e:
    print('  customers 分层查询失败', e)

print('\n=== audit_log 最近 12 条 ===')
for r in q("SELECT * FROM audit_log ORDER BY rowid DESC LIMIT 12"):
    print(' ', json.dumps(r, ensure_ascii=False)[:260])

con.close()
print('\nDB mtime:', time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(DB))))
