import json, io, sys, sqlite3
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
db = ROOT + r'\data\ops.db'
snap_p = ROOT + r'\data\snapshot.json'
d = json.load(open(snap_p, encoding='utf-8'))

print('=== snapshot fy_monthly ===')
print(json.dumps(d['fy_monthly'], ensure_ascii=False, indent=1))
print('=== fy_month_customers keys ===', list(d['fy_month_customers'].keys()))
k0 = list(d['fy_month_customers'].keys())[0]
print('sample', k0, json.dumps(d['fy_month_customers'][k0], ensure_ascii=False)[:600])

con = sqlite3.connect('file:' + db + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
print('\n=== tables ===')
for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(r[0])

for tbl in ['orders', 'v37_orders', 'customers']:
    print('\n=== schema', tbl, '===')
    try:
        for r in con.execute(f"PRAGMA table_info({tbl})"):
            print(' ', r['name'], r['type'])
        n = con.execute(f"SELECT COUNT(*) c FROM {tbl}").fetchone()['c']
        print('  rows', n)
        row = con.execute(f"SELECT * FROM {tbl} LIMIT 1").fetchone()
        if row:
            print('  sample keys:', list(row.keys()))
            print('  sample:', json.dumps(dict(row), ensure_ascii=False, default=str)[:500])
    except Exception as e:
        print('  ERR', e)
