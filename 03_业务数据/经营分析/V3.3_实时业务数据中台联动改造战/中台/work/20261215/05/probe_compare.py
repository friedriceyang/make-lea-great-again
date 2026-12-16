# -*- coding: utf-8 -*-
import sqlite3, json, os

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
COL = os.path.join(ZT, "data", "inquiry_collect_20261215.json")

with open(COL, "r", encoding="utf-8") as f:
    data = json.load(f)
wc = data["web_collected"]

con = sqlite3.connect(DB)
cur = con.cursor()
db_ids = {r[0]: r for r in cur.execute("SELECT inq_id, name, pub, deadline, status, budget, verify_state FROM v37_inquiry")} if False else {}
cur.execute("SELECT inq_id, name, pub, deadline, status, budget FROM v37_inquiry")
db = {r[0]: r for r in cur.fetchall()}

print(f"web_collected = {len(wc)}")
for i, it in enumerate(wc):
    iid = it["inq_id"]
    in_db = iid in db
    print(f"\n[{i+1}] {iid}  in_db={in_db}")
    print(f"    name    : {it.get('name')}")
    print(f"    buyer   : {it.get('buyer')} | {it.get('province')}{it.get('city')}")
    print(f"    pub     : {it.get('pub')}  deadline: {it.get('deadline')}  expired={it.get('expired')}")
    print(f"    budget  : {it.get('budget')}  cat: {it.get('cat_key')}")
    print(f"    verify  : {it.get('verify_state')}")
    print(f"    platform : {it.get('source_platform')}")
    print(f"    url     : {it.get('source_url')}")
    print(f"    remark  : {it.get('remark')}")
    if in_db:
        d = db[iid]
        print(f"    DB row  : name={d[1]} | pub={d[2]} | deadline={d[3]} | status={d[4]} | budget={d[5]}")

print("\n=== DB rows with WEB-20261214-001 / WEB-20261214-002 ===")
for k in ("WEB-20261214-001", "WEB-20261214-002", "WEB-20261210-002"):
    cur.execute("SELECT inq_id,name,pub,deadline,status,budget FROM v37_inquiry WHERE inq_id=?", (k,))
    print(k, "->", cur.fetchall())

print("\n=== DB rows whose name contains 昆明 or 延安 or 浙大 or 浙江 or 民航 or 商务部 ===")
for r in cur.execute("SELECT inq_id,name,pub,deadline,status,budget FROM v37_inquiry WHERE name LIKE '%昆明%' OR name LIKE '%延安%' OR name LIKE '%浙大一%' OR name LIKE '%浙大%' OR name LIKE '%民航%' OR name LIKE '%商务部%'"):
    print(r)

con.close()
