# -*- coding: utf-8 -*-
import json, os, sqlite3

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
COL = os.path.join(ZT, "data", "inquiry_collect_20261215.json")
DB = os.path.join(ZT, "data", "ops.db")

with open(COL, "r", encoding="utf-8") as f:
    data = json.load(f)

for sec in ("existing_filtered", "existing_valid", "existing_expired", "web_expired", "web_leads"):
    arr = data.get(sec, [])
    hits = [x for x in arr if "贵州" in json.dumps(x, ensure_ascii=False) or "省委办公厅" in json.dumps(x, ensure_ascii=False)]
    print(f"\n=== {sec} ({len(arr)}) 贵州/省委 hits: {len(hits)} ===")
    for h in hits:
        print(json.dumps({k: h.get(k) for k in ("inq_id", "name", "pub", "deadline", "budget", "verify_state")}, ensure_ascii=False))

con = sqlite3.connect(DB)
cur = con.cursor()
print("\n=== DB budget 1705585 / 170.55 ===")
for r in cur.execute("SELECT inq_id,name,pub,deadline,status,budget FROM v37_inquiry WHERE budget IN (1705585.0, 1705585) OR budget BETWEEN 1705584 AND 1705586"):
    print(r)
print("\n=== DB name like 数码印刷 ===")
for r in cur.execute("SELECT inq_id,name,pub,deadline,status,budget FROM v37_inquiry WHERE name LIKE '%数码印刷%'"):
    print(r)

# how many duplicate names in DB
print("\n=== DB duplicate inquiry names ===")
for r in cur.execute("SELECT name, count(*) c FROM v37_inquiry GROUP BY name HAVING c>1"):
    print(r)
con.close()
