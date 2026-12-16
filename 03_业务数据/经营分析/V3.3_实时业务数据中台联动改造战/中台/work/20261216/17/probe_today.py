import sqlite3, json
from collections import defaultdict
m=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
j=json.load(open(m+r"\work\20261216\17\g3_orders_pull_20261216_1700.json",encoding="utf-8"))
print("pulled",j["pulled_at"],"JW",len(j["jw_orders"]),"JD",len(j["jd_orders"]))
jw=j["jw_orders"]; jd=j["jd_orders"]
print("JW sales values", sorted(set(str(o.get("sales")) for o in jw)))
print("JD sales values", sorted(set(str(o.get("sales")) for o in jd))[:10])
print("JW date range", min(o["orderTime"] for o in jw), max(o["orderTime"] for o in jw))
print("JD date range", min(o["orderTimeBJT"] for o in jd), max(o["orderTimeBJT"] for o in jd))
today_jw=[o for o in jw if (o.get("orderTime") or "").startswith("2026-12-16")]
today_jd=[o for o in jd if (o.get("orderTimeBJT") or "").startswith("2026-12-16")]
print("today JW",len(today_jw),round(sum(float(o["price"]) for o in today_jw),2),"JD",len(today_jd),round(sum(float(o["price"]) for o in today_jd),2))
# duplicates by order code
codes=defaultdict(list)
for o in jw: codes[o["orderCode"]].append(float(o["price"]))
for o in jd: codes[str(o["jdOrderId"])].append(float(o["price"]))
dups={k:v for k,v in codes.items() if len(v)>1}
print("dup codes", len(dups), list(dups.items())[:10])
# db
con=sqlite3.connect(m+r"\data\ops.db"); cur=con.cursor()
print("db rows", cur.execute("select count(*), max(order_date), min(order_date) from v37_orders where period='2026-12'").fetchone())
print("db dec by source", cur.execute("select source,count(distinct order_code),round(sum(amount),2) from v37_orders where period='2026-12' group by source").fetchall())
print("db last fetched", cur.execute("select max(fetched_at) from v37_orders").fetchone())
# new vs db
db_codes=set(r[0] for r in cur.execute("select distinct order_code from v37_orders where period='2026-12'"))
new_codes=[]
for k in codes:
    if k not in db_codes: new_codes.append((k,codes[k][0]))
print("new not in db", len(new_codes), round(sum(v for _,v in new_codes),2), new_codes[:10])
print("backend_monthly dec", cur.execute("select id,order_cnt,amt,updated_at from backend_monthly where id in (9,26,27)").fetchall())
