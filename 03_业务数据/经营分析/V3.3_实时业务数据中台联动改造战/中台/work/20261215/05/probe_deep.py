# -*- coding: utf-8 -*-
import sqlite3, json, os, re

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
COL = os.path.join(ZT, "data", "inquiry_collect_20261215.json")

with open(COL, "r", encoding="utf-8") as f:
    data = json.load(f)
wc = data["web_collected"]

con = sqlite3.connect(DB)
cur = con.cursor()

print("=== all DB rows WEB-20261214* / WEB-20261215* ===")
for r in cur.execute("SELECT inq_id,name,pub,deadline,status,budget FROM v37_inquiry WHERE inq_id LIKE 'WEB-20261214%' OR inq_id LIKE 'WEB-20261215%' ORDER BY inq_id"):
    print(r)

# name-based fuzzy match: pick a 4+ char Chinese core from name
def core(name):
    m = re.match(r"([\u4e00-\u9fa5]{4,})", name)
    return m.group(1) if m else name[:6]

print("\n=== per-item name existence check ===")
for it in wc:
    iid = it["inq_id"]
    nm = it["name"]
    c = core(nm)
    cur.execute("SELECT inq_id,name FROM v37_inquiry WHERE name LIKE ?", (f"%{c}%",))
    hits = cur.fetchall()
    cur.execute("SELECT inq_id,name FROM v37_inquiry WHERE inq_id=?", (iid,))
    idhit = cur.fetchall()
    print(f"\n{iid}")
    print(f"  台账名: {nm}")
    print(f"  按ID命中: {idhit}")
    print(f"  按名核({c}): {hits}")

# check expired-but-in-progress baseline
print("\n=== expired-but-in-progress baseline ===")
cur.execute("SELECT count(*) FROM v37_inquiry WHERE status='进行中' AND deadline IS NOT NULL AND deadline!='' AND deadline < '2026-12-15'")
print("deadline < 2026-12-15 AND 进行中:", cur.fetchone()[0])

# distinct deadline formats
print("\n=== deadline samples non-YYYY-MM-DD HH:MM ===")
for r in cur.execute("SELECT DISTINCT deadline FROM v37_inquiry"):
    d = r[0]
    if d and not re.match(r"^\d{4}-\d{2}-\d{2}", d):
        print("  ", repr(d))

con.close()
