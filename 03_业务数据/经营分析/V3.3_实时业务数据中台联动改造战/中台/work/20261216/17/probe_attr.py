import json, sqlite3
m=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
j=json.load(open(m+r"\work\20261216\17\g3_orders_pull_20261216_1700.json",encoding="utf-8"))
j15=json.load(open(m+r"\work\20261215\17\g3_orders_pull_20261215_1700.json",encoding="utf-8"))
for tag,src in [("12-15",j15),("12-16",j)]:
    print(tag, "JW sales:", {str(v):sum(1 for o in src["jw_orders"] if str(o.get("sales"))==str(v)) for v in set(json.dumps(o.get("sales")) for o in src["jw_orders"])})
    print(tag, "JW null amt:", round(sum(float(o["price"]) for o in src["jw_orders"] if not o.get("sales")),2))
con=sqlite3.connect(m+r"\data\ops.db"); cur=con.cursor()
db_codes=set(r[0] for r in cur.execute("select distinct order_code from v37_orders where period='2026-12'"))
new=[]
for o in j["jw_orders"]:
    if o["orderCode"] not in db_codes: new.append(("JW",o["orderCode"],o.get("sales"),float(o["price"]),o["orderTime"]))
for o in j["jd_orders"]:
    if str(o["jdOrderId"]) not in db_codes: new.append(("JD",str(o["jdOrderId"]),o.get("sales"),float(o["price"]),o.get("orderTimeBJT")))
print("new total",len(new),round(sum(x[3] for x in new),2))
print("new by src", {s:(sum(1 for x in new if x[0]==s),round(sum(x[3] for x in new if x[0]==s),2)) for s in ("JW","JD")})
print("new JW sales null count/amt", sum(1 for x in new if x[0]=="JW" and not x[2]), round(sum(x[3] for x in new if x[0]=="JW" and not x[2]),2))
print("new JW sales 杨帆 count/amt", sum(1 for x in new if x[0]=="JW" and x[2]), round(sum(x[3] for x in new if x[0]=="JW" and x[2]),2))
for x in new[:35]: print(x)
