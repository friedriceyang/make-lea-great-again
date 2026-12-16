import json, sqlite3, os, glob
m=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
c=sqlite3.connect(m+r"\data\ops.db"); c.row_factory=sqlite3.Row
print("agent_tasks cols", [x[1] for x in c.execute("pragma table_info(agent_tasks)")])
print("latest tasks:")
for r in c.execute("select * from agent_tasks order by updated_at desc limit 8"):
    print({k:r[k] for k in r.keys()})
print("audit today:")
for r in c.execute("select * from audit_log where date(changed_at)='2026-12-16' order by changed_at"):
    print(dict(r))
print("files today under work:")
for p in sorted(glob.glob(m+r"\work\20261216\**\*", recursive=True)):
    if os.path.isfile(p): print(os.path.relpath(p,m), os.path.getsize(p))
print("today role dirs/files 00-06:")
for role in ["00","01","02","03","04","05","06"]:
    ps=[p for p in glob.glob(m+r"\%s\**\*"%role, recursive=True) if os.path.isfile(p) and "20261216" in os.path.basename(p)]
    print(role, len(ps), [os.path.relpath(x,m) for x in ps[:10]])
print("reports today:")
for p in sorted(glob.glob(m+r"\reports\*20261216*")): print(os.path.basename(p), os.path.getsize(p))
