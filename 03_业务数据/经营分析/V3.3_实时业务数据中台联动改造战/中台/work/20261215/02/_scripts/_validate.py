# -*- coding: utf-8 -*-
import json, os, sqlite3, datetime
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\02"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"

with open(os.path.join(BASE, "customer_evidence_20261215.json"), encoding="utf-8") as f:
    ev = json.load(f)

print("JSON parse: OK")
print("prospects:", len(ev["prospects"]))
for p in ev["prospects"]:
    tiers = {x["tier"] for x in p["facts"]}
    print(" -", p["inq_id"], p["buyer"], "facts=", len(p["facts"]), "tiers=", sorted(tiers), "internal_found=", p["internal_history"]["found"])

rf = ev["redflush"]
print("redflush:", rf["identification"], "| customers=", len(rf["customers"]), "| records=", len(rf["records"]))
print("summary:", rf["summary"])

# 复算合计核对
uri = "file:" + DB.replace("\\", "/") + "?mode=ro"
con = sqlite3.connect(uri, uri=True); con.execute("PRAGMA query_only=ON")
cnt, tot = con.execute("SELECT COUNT(*), ROUND(SUM(amt),2) FROM orders WHERE amt<0").fetchone()
cust = con.execute("SELECT COUNT(DISTINCT cust_id) FROM orders WHERE amt<0").fetchone()[0]
print("复算 orders 负金额: rows=", cnt, "sum=", tot, "customers=", cust)
assert cnt == 14 and abs(float(tot) - (-123371.48)) < 0.001 and cust == 7
con.close()

# 文件清单
for fn in sorted(os.listdir(BASE)):
    fp = os.path.join(BASE, fn)
    print(os.path.getsize(fp), fn)
print("validate OK", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
