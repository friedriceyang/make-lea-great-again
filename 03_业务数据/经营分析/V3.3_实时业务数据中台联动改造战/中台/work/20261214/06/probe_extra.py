# -*- coding: utf-8 -*-
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
cur = con.cursor()

print('=== audit_log change_type all-time ===')
for r in cur.execute("SELECT change_type,COUNT(*) FROM audit_log GROUP BY change_type ORDER BY 2 DESC"):
    print(r)

print('\n=== opportunities status ===')
try:
    for r in cur.execute("SELECT status,COUNT(*) FROM opportunities GROUP BY status"):
        print(r)
    print('opportunities total=', cur.execute('SELECT COUNT(*) FROM opportunities').fetchone()[0])
except Exception as e:
    print('ERR', e)

print('\n=== v37_match level ===')
try:
    for r in cur.execute("SELECT match_level,COUNT(*) FROM v37_match GROUP BY match_level"):
        print(r)
    print('v37_match total=', cur.execute('SELECT COUNT(*) FROM v37_match').fetchone()[0])
except Exception as e:
    print('ERR', e)

print('\n=== audit_log today gaps (timestamps) ===')
ts = [r[0] for r in cur.execute("SELECT changed_at FROM audit_log WHERE date(changed_at)='2026-12-14' ORDER BY changed_at")]
for i,(a,b) in enumerate(zip(ts, ts[1:])):
    print(a, '->', b)

print('\n=== customers: research_status x owner_role ===')
for r in cur.execute("SELECT research_status,owner_role,COUNT(*) FROM customers GROUP BY research_status,owner_role ORDER BY 1,2"):
    print(r)

print('\n=== action_cards: next_action/entry/goal empty counts ===')
print('entry empty=', cur.execute("SELECT COUNT(*) FROM action_cards WHERE entry IS NULL OR entry=''").fetchone()[0])
print('next_action empty=', cur.execute("SELECT COUNT(*) FROM action_cards WHERE next_action IS NULL OR next_action=''").fetchone()[0])
print('goal empty=', cur.execute("SELECT COUNT(*) FROM action_cards WHERE goal IS NULL OR goal=''").fetchone()[0])

con.close()
