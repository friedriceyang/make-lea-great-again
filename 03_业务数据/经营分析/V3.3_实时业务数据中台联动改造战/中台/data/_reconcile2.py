# -*- coding: utf-8 -*-
import sqlite3, urllib.parse, json, os, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data"
ROSTER = os.path.join(BASE, "customer_roster_20261203.json")
DB = os.path.join(BASE, "ops.db")

uri = "file:" + urllib.parse.quote(DB) + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

roster = json.load(open(ROSTER, encoding="utf-8"))
custs = roster["customers"]

# dedup by order_code per customer_name
cur.execute("""
  SELECT customer_name,
         COUNT(DISTINCT order_code) n,
         ROUND(SUM(amount),2) amt,
         MAX(order_date) last,
         COUNT(DISTINCT period) periods
  FROM v37_orders GROUP BY customer_name
""")
v37 = {r["customer_name"]: dict(r) for r in cur.fetchall()}

mism = []
for c in custs:
    v = c.get("v37")
    if not v:
        continue
    db = v37.get(c["name"])
    if v["orders"] == 0:
        if db and db["n"] > 0:
            mism.append((c["name"], "底册v37=0 但库内有去重整单", v, db))
        continue
    if not db:
        mism.append((c["name"], "库内无记录", v, None))
        continue
    if db["n"] != v["orders"]:
        mism.append((c["name"], "去重整单数不一致", v, db))
    elif abs((db["amt"] or 0) - (v["amt_wan"] or 0) * 10000) > 100:
        mism.append((c["name"], "金额不一致", v, db))

print("v37 去重整单口径差异:", len(mism))
for x in mism:
    print(x)

# structure table cross-check
cur.execute("SELECT * FROM customer_structure")
st = {r["cust_id"]: dict(r) for r in cur.fetchall()}
cur.execute("SELECT * FROM customer_profile")
pf = {r["cust_id"]: dict(r) for r in cur.fetchall()}
sdiff = []
for c in custs:
    if c["roster_status"] != "已有台账":
        continue
    s = st.get(c["cust_id"])
    if not s:
        sdiff.append((c["name"], "structure 缺"))
        continue
    if s["struct_type"] != c["struct_type"]:
        sdiff.append((c["name"], "struct_type", c["struct_type"], s["struct_type"]))
    if s["top_l2"] != c["top_l2"]:
        sdiff.append((c["name"], "top_l2", c["top_l2"], s["top_l2"]))
print("\nstructure 差异:", len(sdiff))
for x in sdiff[:30]:
    print(x)

# tier distribution stats for self-consistency review
print("\n=== 台账户 tier × amt/orders/repurchase 概览 ===")
for c in custs:
    if c["roster_status"] == "已有台账":
        v = c.get("v37") or {}
        print(f'{c["tier"]}\t{c["amt_wan"]}\tord={c["orders"]}\tmon={c["months"]}\trep={c["repurchase"]}\tcat={c["categories"]}\t{v.get("orders",0)}\t{v.get("amt_wan",0)}\t{c["struct_type"]}\t{c["risk_tags"]}\t{c["name"]}')

con.close()
