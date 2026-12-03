import json, io, sys, sqlite3
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
db = ROOT + r'\data\ops.db'
con = sqlite3.connect('file:' + db + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row

print('=== orders negative amt ===')
for r in con.execute("SELECT period, COUNT(*) c, ROUND(SUM(amt),2) s FROM orders WHERE amt<0 GROUP BY period"):
    print(dict(r))
print('neg total:', con.execute("SELECT ROUND(SUM(amt),2) s, COUNT(*) c FROM orders WHERE amt<0").fetchone())

print('\n=== agent_tasks status values ===')
for r in con.execute("SELECT role, status, COUNT(*) c FROM agent_tasks GROUP BY role,status ORDER BY role,status"):
    print(dict(r))

print('\n=== v37_match level ===')
for r in con.execute("SELECT match_level, status, COUNT(*) c FROM v37_match GROUP BY match_level,status"):
    print(dict(r))

print('\n=== opportunities stage ===')
for r in con.execute("SELECT stage, COUNT(*) c FROM opportunities GROUP BY stage"):
    print(dict(r))

print('\n=== v37_inquiry cat_key / province sample ===')
print(con.execute("SELECT COUNT(*) c FROM v37_inquiry").fetchone()['c'])
for r in con.execute("SELECT cat_key, COUNT(*) c FROM v37_inquiry GROUP BY cat_key"):
    print(dict(r))

snap = json.load(open(ROOT + r'\data\snapshot.json', encoding='utf-8'))
print('\n=== snap.backend ===')
print(json.dumps(snap.get('backend'), ensure_ascii=False)[:600])
print('\n=== dash keys ===', list(snap['dash'].keys()))
print('dash.kpi', json.dumps(snap['dash']['kpi'], ensure_ascii=False))
print('dash.category', json.dumps(snap['dash']['category'], ensure_ascii=False))
print('dash.channel', json.dumps(snap['dash']['channel'], ensure_ascii=False))
print('customer_profile[0] province?', json.dumps(snap['customer_profile'][0], ensure_ascii=False)[:300])
print('audit sample', json.dumps(snap['audit_log'][0], ensure_ascii=False))
