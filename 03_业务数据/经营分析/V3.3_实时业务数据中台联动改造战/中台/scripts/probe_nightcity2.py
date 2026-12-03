import json, io, sys, sqlite3
from collections import Counter, defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
db = ROOT + r'\data\ops.db'
con = sqlite3.connect('file:' + db + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row

print('=== v37_orders status_code / status ===')
for r in con.execute("SELECT status_code, status, COUNT(*) c FROM v37_orders GROUP BY status_code, status"):
    print(dict(r))

print('\n=== amount sign by period (row-level) ===')
for r in con.execute("""SELECT period, COUNT(*) rows,
  SUM(CASE WHEN amount>0 THEN 1 ELSE 0 END) pos_rows,
  SUM(CASE WHEN amount<0 THEN 1 ELSE 0 END) neg_rows,
  ROUND(SUM(CASE WHEN amount>0 THEN amount ELSE 0 END),2) pos_amt,
  ROUND(SUM(CASE WHEN amount<0 THEN amount ELSE 0 END),2) neg_amt
  FROM v37_orders GROUP BY period ORDER BY period"""):
    print(dict(r))

print('\n=== distinct order_code per period ===')
for r in con.execute("""SELECT period, COUNT(DISTINCT order_code) c FROM v37_orders GROUP BY period ORDER BY period"""):
    print(dict(r))

print('\n=== source ===')
for r in con.execute("SELECT source, COUNT(*) c, ROUND(SUM(amount),2) a FROM v37_orders GROUP BY source"):
    print(dict(r))

print('\n=== customer_name null/empty ===')
print(con.execute("SELECT COUNT(*) c FROM v37_orders WHERE customer_name IS NULL OR customer_name=''").fetchone()['c'])

print('\n=== orders table period/amt/ro ===')
for r in con.execute("""SELECT period, COUNT(*) rows, ROUND(SUM(amt),2) amt FROM orders GROUP BY period ORDER BY period"""):
    print(dict(r))

print('\n=== alerts cols ===')
for r in con.execute("PRAGMA table_info(alerts)"):
    print(r['name'], r['type'])
print('\n=== audit_log cols ===')
for r in con.execute("PRAGMA table_info(audit_log)"):
    print(r['name'], r['type'])
print('\n=== agent_tasks cols ===')
for r in con.execute("PRAGMA table_info(agent_tasks)"):
    print(r['name'], r['type'])
print('\n=== customers tier count ===')
for r in con.execute("SELECT tier, COUNT(*) c FROM customers GROUP BY tier"):
    print(dict(r))
