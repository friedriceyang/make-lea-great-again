# -*- coding: utf-8 -*-
import sqlite3, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db"
con = sqlite3.connect("file:"+DB+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

targets = [
 "B0027-JLA001","B2130-BJA195","B2351-BJA227","B1089-JSB035","B4280-BJA628",
 "B2356-ZJL057","B2699-JSA327","B2917-LNF450","B0021-LNA001","B2048-AHC037",
]

print("##### customers #####")
for cid in targets:
    r = cur.execute("SELECT * FROM customers WHERE cust_id=?", (cid,)).fetchone()
    if not r:
        print("MISSING", cid); continue
    d = dict(r)
    print("-"*70)
    for k in ["cust_id","name","tier","amt_wan","orders","months","categories","repurchase","last_date","research_status","evidence_level","main_products","demand_hypothesis","action_status","owner_role","note"]:
        print(f"  {k}: {d.get(k)}")

print("\n##### customer_profile #####")
for cid in targets:
    r = cur.execute("SELECT * FROM customer_profile WHERE cust_id=?", (cid,)).fetchone()
    if not r:
        print(cid, "-> no profile row"); continue
    d = dict(r)
    print("-"*70)
    for k in ["cust_id","province","city","industry","main_business","keywords","evidence_level","verify_status","fact_note","inference_note","hypothesis_note","unknown_note"]:
        print(f"  {k}: {d.get(k)}")

print("\n##### v37_cust_profile #####")
for cid in targets:
    r = cur.execute("SELECT * FROM v37_cust_profile WHERE cust_id=?", (cid,)).fetchone()
    if not r:
        print(cid, "-> no v37 profile row"); continue
    d = dict(r)
    print("-"*70)
    print(json.dumps(d, ensure_ascii=False, indent=1))

print("\n##### v37_orders sample (first 5) #####")
for r in cur.execute("SELECT * FROM v37_orders LIMIT 5"):
    print(dict(r))

print("\n##### v37_match #####")
for cid in targets:
    rows = cur.execute("SELECT * FROM v37_match WHERE cust_id=?", (cid,)).fetchall()
    if rows:
        print(cid, [dict(x) for x in rows])

print("\n##### tender_matches (is_test note) #####")
for cid in targets:
    rows = cur.execute("SELECT match_id,tender_id,match_level,reason,is_test,status FROM tender_matches WHERE cust_id=?", (cid,)).fetchall()
    if rows:
        print(cid, [dict(x) for x in rows])
con.close()
