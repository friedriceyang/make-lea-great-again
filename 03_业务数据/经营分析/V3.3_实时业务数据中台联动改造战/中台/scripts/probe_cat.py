import sqlite3, io, sys
from collections import defaultdict, Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
con = sqlite3.connect('file:' + db + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
seen = set()
cat_amt = defaultdict(float)
cat_rows = Counter()
per = defaultdict(lambda: defaultdict(float))
for r in con.execute("SELECT order_code,period,channel_cat,amount FROM v37_orders"):
    oc = r['order_code']
    if oc in seen:
        continue
    seen.add(oc)
    cat = r['channel_cat'] or '未知'
    amt = max(r['amount'] or 0, 0)
    cat_amt[cat] += amt
    cat_rows[cat] += 1
    per[r['period']][cat] += amt
print('distinct orders:', len(seen))
print('=== cat 去重后金额/单数 ===')
for c, v in sorted(cat_amt.items(), key=lambda kv: -kv[1]):
    print(f'  {c}: {v:.2f} / {cat_rows[c]}')
print('=== 2026-11 品类 ===')
for c, v in sorted(per['2026-11'].items(), key=lambda kv: -kv[1]):
    print(f'  {c}: {v:.2f}')
