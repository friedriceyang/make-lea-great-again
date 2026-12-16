import json, sqlite3, collections, datetime
from decimal import Decimal
m=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
j=json.load(open(m+r"\work\20261216\17\g3_orders_pull_20261216_1700.json",encoding="utf-8"))
print("pull meta:", {k:v for k,v in j.items() if k not in ("jw_orders","jd_orders")})
all=[]
for o in j["jw_orders"]:
    d=(o.get("orderTime") or "")[:10]
    all.append(dict(code=str(o["orderCode"]),src="JW",date=d,amt=Decimal(str(o["price"] or 0)),sales=o.get("sales"),proj=o.get("project"),orderTime=o.get("orderTime")))
for o in j["jd_orders"]:
    d=o.get("orderTimeBJTDate") or (o.get("orderTimeBJT") or "")[:10]
    all.append(dict(code=str(o["jdOrderId"]),src="JD",date=d,amt=Decimal(str(o["price"] or 0)),sales=o.get("sales"),proj=o.get("project"),orderTime=o.get("orderTimeBJT")))
print("rows:",len(all), "unique:",len(set(x["code"] for x in all)), "sum:",round(sum(x["amt"] for x in all),2), "sum_unique:",round(sum(v[0]["amt"] for v in {x["code"]:[x] for x in all}.values()),2))
# better unique first
uniq=collections.defaultdict(list)
for x in all: uniq[x["code"]].append(x)
print("unique codes",len(uniq),"sum first",round(sum(v[0]["amt"] for v in uniq.values()),2))
by=collections.defaultdict(set)
for x in all: by[x["code"]].add(float(x["amt"]))
dups={k:sorted(v) for k,v in by.items() if len(v)>1}
print("dup codes",len(dups),dups)
for src in ("JW","JD"):
    xs=[x for x in all if x["src"]==src]
    us={x["code"]:x for x in xs}
    print(src,"rows",len(xs),"unique",len(us),"sum first",round(sum(x["amt"] for x in us.values()),2),"date",min(x["date"] for x in xs),max(x["date"] for x in xs))
con=sqlite3.connect(m+r"\data\ops.db"); cur=con.cursor()
print("db before",cur.execute("select count(distinct order_code),round(sum(amount),2),min(order_date),max(order_date) from v37_orders where period='2026-12'").fetchone())
db_codes=set(r[0] for r in cur.execute("select distinct order_code from v37_orders where period='2026-12'"))
new=[us[0] for c,us in uniq.items() if c not in db_codes]
print("new",len(new),round(sum(x["amt"] for x in new),2),"by src", {s:(sum(1 for x in new if x["src"]==s),round(sum(x["amt"] for x in new if x["src"]==s),2)) for s in ("JW","JD")})
print("pull codes not in db",len([c for c in uniq if c not in db_codes]),"db codes not in pull",len([c for c in db_codes if c not in uniq]))
# new by date
nd=collections.defaultdict(lambda:[0,Decimal("0")])
for x in new: nd[x["date"]][0]+=1; nd[x["date"]][1]+=x["amt"]
print("new by date:", {k:(v[0],float(v[1])) for k,v in sorted(nd.items())})
# today (12-16) from pull unique
td=collections.defaultdict(lambda:[0,Decimal("0")])
for x in uniq.values():
    if x["date"]=="2026-12-16": td[x["src"]][0]+=1; td[x["src"]][1]+=x["amt"]
print("today pull:", {k:(v[0],float(v[1])) for k,v in td.items()})
# today db
print("today db:", cur.execute("select source,count(*),round(sum(amount),2) from v37_orders where period='2026-12' and order_date='2026-12-16' group by source").fetchall())
print("db not pull:", [c for c in db_codes if c not in uniq])
# sales null new JW details
print("new JW details:")
for x in new:
    if x["src"]=="JW": print(x["code"],x["date"],float(x["amt"]),x["sales"],x["proj"])
