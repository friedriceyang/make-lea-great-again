# -*- coding: utf-8 -*-
import sqlite3, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
con = sqlite3.connect('file:'+DB+'?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
def q(sql, args=()):
    return [dict(r) for r in cur.execute(sql, args).fetchall()]

print('=== agent_tasks 列 ===')
print([r['name'] for r in cur.execute("PRAGMA table_info(agent_tasks)")])

print('\n=== agent_tasks 未完成 ===')
for r in q("SELECT task_id,role,title,status,updated_at FROM agent_tasks WHERE status NOT IN ('已完成','已闭环') ORDER BY role"):
    print(' ', json.dumps(r, ensure_ascii=False)[:240])

print('\n=== opportunities 状态 ===')
for r in q("SELECT verify_status,approval_status,COUNT(*) n FROM opportunities GROUP BY verify_status,approval_status"):
    print(' ', r)

print('\n=== customers 分层 ===')
for r in q("SELECT tier, COUNT(*) n FROM customers GROUP BY tier"):
    print(' ', r)

print('\n=== tenders / tender_matches ===')
try:
    for r in q("SELECT * FROM tenders ORDER BY rowid DESC LIMIT 10"):
        print(' T', json.dumps(r, ensure_ascii=False)[:220])
except Exception as e:
    print(' tenders err', e)
try:
    for r in q("SELECT * FROM tender_matches ORDER BY rowid DESC LIMIT 10"):
        print(' M', json.dumps(r, ensure_ascii=False)[:220])
except Exception as e:
    print(' matches err', e)

print('\n=== audit_log 最近 10 条 ===')
for r in q("SELECT * FROM audit_log ORDER BY rowid DESC LIMIT 10"):
    print(' ', json.dumps(r, ensure_ascii=False)[:240])
con.close()
