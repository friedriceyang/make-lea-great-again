# -*- coding: utf-8 -*-
import sqlite3, json, os

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
cids = ["B3797-YNA570", "B1089-JSB035", "B3703-HLA462"]

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

# tables
tabs = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("TABLES:", tabs)

for t in ["customers", "customer_profile", "v37_cust_profile"]:
    if t in tabs:
        cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})").fetchall()]
        print(f"\n== {t} cols ==", cols)

for cid in cids:
    print("\n##########", cid)
    if "customers" in tabs:
        rows = cur.execute("SELECT * FROM customers WHERE cust_id=?", (cid,)).fetchall()
        for r in rows:
            d = dict(r)
            print("[customers]", json.dumps(d, ensure_ascii=False, default=str))
    if "customer_profile" in tabs:
        rows = cur.execute("SELECT * FROM customer_profile WHERE cust_id=?", (cid,)).fetchall()
        for r in rows:
            d = dict(r)
            print("[profile]", json.dumps(d, ensure_ascii=False, default=str))
    if "v37_cust_profile" in tabs:
        rows = cur.execute("SELECT * FROM v37_cust_profile WHERE cust_id=?", (cid,)).fetchall()
        for r in rows:
            d = dict(r)
            print("[v37profile]", json.dumps(d, ensure_ascii=False, default=str))
    if "orders" in tabs:
        rows = cur.execute("""SELECT COUNT(*) n, ROUND(SUM(amt),2) amt,
            SUM(CASE WHEN amt<0 THEN 1 ELSE 0 END) neg,
            ROUND(SUM(CASE WHEN amt<0 THEN amt ELSE 0 END),2) negamt,
            MIN(period) mn, MAX(period) mx FROM orders WHERE cust_id=?""", (cid,)).fetchone()
        print("[orders summary]", dict(rows))
        cats = cur.execute("""SELECT product_l1, product_l2, COUNT(*) n, ROUND(SUM(amt),2) amt
            FROM orders WHERE cust_id=? GROUP BY product_l1,product_l2 ORDER BY amt DESC""", (cid,)).fetchall()
        for c in cats:
            print("   cat", dict(c))

con.close()
