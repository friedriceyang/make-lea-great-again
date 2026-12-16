# -*- coding: utf-8 -*-
import json, io, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

# tables
tabs = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
print("TABLES:", tabs)

# v37_inquiry schema
cols = [r[1] for r in cur.execute("PRAGMA table_info(v37_inquiry)")]
print("\nv37_inquiry cols:", cols)

n = cur.execute("SELECT COUNT(*) FROM v37_inquiry").fetchone()[0]
print("v37_inquiry rows:", n)

# anchors
for sql, label in [
    ("SELECT MAX(pub) FROM v37_inquiry", "MAX(pub)"),
    ("SELECT MAX(deadline) FROM v37_inquiry", "MAX(deadline)"),
    ("SELECT COUNT(*) FROM v37_inquiry WHERE deadline >= '2026-12-14'", "deadline>=2026-12-14"),
    ("SELECT COUNT(*) FROM v37_inquiry WHERE pub >= '2026-12-07'", "pub>=2026-12-07 (近7日)"),
]:
    v = cur.execute(sql).fetchone()[0]
    print(f"  {label}: {v}")

# load web_collected
p = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/inquiry_collect_20261214.json'
d = json.load(io.open(p, encoding='utf-8'))
web = d['web_collected']

def norm(s):
    return (s or '').strip().replace('（','(').replace('）',')').replace(' ','').lower()

rows = cur.execute("SELECT * FROM v37_inquiry").fetchall()
existing = {(norm(r['name']), norm(r['buyer'])): r for r in rows}

dup = []
for e in web:
    k = (norm(e['name']), norm(e['buyer']))
    if k in existing:
        r = existing[k]
        dup.append((e['inq_id'], e['name'][:30], r['inq_id'] if 'inq_id' in r.keys() else dict(r).get('inq_id')))

print("\n重复条数(按 name+buyer):", len(dup))
for x in dup:
    print("  DUP:", x)

# also loose match: name-only
name_idx = {}
for r in rows:
    name_idx.setdefault(norm(r['name']), []).append(r)
print("\n名称相同(放宽, buyer 可能不同)的比对:")
for e in web:
    hits = name_idx.get(norm(e['name']), [])
    if hits:
        for h in hits:
            hid = h['inq_id'] if 'inq_id' in h.keys() else dict(h).get('inq_id')
            print("  NAME-MATCH:", e['inq_id'], '<->', hid, h['buyer'][:25])

print("\ntenders rows:", cur.execute("SELECT COUNT(*) FROM tenders").fetchone()[0])
for r in cur.execute("SELECT tender_id, title FROM tenders"):
    print("  TENDER:", tuple(r))
print("tender_matches rows:", cur.execute("SELECT COUNT(*) FROM tender_matches").fetchone()[0])
print("distinct tender_id in matches:", cur.execute("SELECT COUNT(DISTINCT tender_id) FROM tender_matches").fetchone()[0])

con.close()
