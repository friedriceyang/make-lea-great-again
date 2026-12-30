import sqlite3, json, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect(os.path.join(ZT, "data", "ops.db")); con.row_factory = sqlite3.Row; cur = con.cursor()
print("== tables ==")
for r in cur.execute("select name from sqlite_master where type='table' order by name"):
    print(r[0], end=" | ")
print()
print("== v37_orders cols ==")
print([r[1] for r in cur.execute("pragma table_info(v37_orders)")])
print("== audit_log cols ==")
print([r[1] for r in cur.execute("pragma table_info(audit_log)")])
print("== backend_monthly cols ==")
print([r[1] for r in cur.execute("pragma table_info(backend_monthly)")])
print("== audit_log today ==")
for r in cur.execute("select record_id, table_name, change_type, role, task, changed_at, substr(after_summary,1,120) a from audit_log where changed_at >= '2026-12-30' order by changed_at"):
    print(dict(r))
print("== latest audit_log ==")
for r in cur.execute("select record_id, role, task, changed_at from audit_log order by changed_at desc limit 8"):
    print(dict(r))
print("== agent_tasks cols ==")
print([r[1] for r in cur.execute("pragma table_info(agent_tasks)")])
print("== agent_tasks today ==")
for r in cur.execute("select * from agent_tasks where substr(updated_at,1,10)='2026-12-30' limit 30"):
    d=dict(r); print({k:(str(v)[:90] if v is not None else None) for k,v in d.items()})
con.close()
