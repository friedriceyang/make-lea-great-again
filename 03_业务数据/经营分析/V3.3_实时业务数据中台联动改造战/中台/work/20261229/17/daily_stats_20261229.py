# -*- coding: utf-8 -*-
import json, sqlite3, os, datetime
ZT=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W=os.path.join(ZT,"work","20261229","17")
src=json.load(open(os.path.join(W,"g3_orders_pull_20261229_17.json"),encoding="utf-8"))
an=json.load(open(os.path.join(W,"analyze_pull_20261229.json"),encoding="utf-8"))
jw={}
for o in src["jw_orders"]:
    k=o["orderCode"]; jw[k]=max(jw.get(k,0.0), float(o.get("price") or 0))
jd={}
for o in src["jd_orders"]:
    k=o["jdOrderId"]; jd[k]=max(jd.get(k,0.0), float(o.get("price") or 0))
pull={"jw_rows":len(src["jw_orders"]),"jw_unique":len(jw),"jw_amount":round(sum(jw.values()),2),"jw_dups":len(src["jw_orders"])-len(jw),
 "jd_rows":len(src["jd_orders"]),"jd_unique":len(jd),"jd_amount":round(sum(jd.values()),2),
 "total_unique":len(jw)+len(jd),"total_amount":round(sum(jw.values())+sum(jd.values()),2),
 "jw_total":src.get("jw_api_total"),"jw_scanned":src.get("jw_total_scanned"),"jd_total":src.get("jd_api_total"),"jd_scanned":src.get("jd_total_scanned")}
new=an.get("new_items") or []
ns={"count":len(new),"amount":round(sum(float(x["amount"]) for x in new),2)}
for s in ("JW军网","JD京东"):
    arr=[x for x in new if x["source"]==s]; ns[s]={"count":len(arr),"amount":round(sum(float(x["amount"]) for x in arr),2)}
ns["by_date"]={}
for x in new:
    d=x["order_date"]; ns["by_date"].setdefault(d,{"count":0,"amount":0.0}); ns["by_date"][d]["count"]+=1; ns["by_date"][d]["amount"]=round(ns["by_date"][d]["amount"]+float(x["amount"]),2)
con=sqlite3.connect(os.path.join(ZT,"data","ops.db")); cur=con.cursor()
bydate=[{"date":r[0],"cnt":r[1],"amt":r[2]} for r in cur.execute("select order_date,count(distinct order_code),round(sum(amount),2) from v37_orders where period='2026-12' group by order_date order by order_date")]
dec=cur.execute("select count(distinct order_code),round(sum(amount),2),round(avg(amount),2) from v37_orders where period='2026-12'").fetchone()
srcrows=cur.execute("select source,count(distinct order_code),round(sum(amount),2) from v37_orders where period='2026-12' group by source").fetchall()
strows=cur.execute("select status,count(distinct order_code),round(sum(amount),2) from v37_orders where period='2026-12' group by status").fetchall()
fy=json.load(open(os.path.join(ZT,"nightcity","data","fy.json"),encoding="utf-8"))
dec_fy=next(m for m in fy["months"] if m.get("key")=="2026-12")
backend=cur.execute("select period,id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,updated_at from backend_monthly where period in ('2026-11','2026-12') order by period,id").fetchall()
top=cur.execute("select customer_name,count(*),round(sum(amount),2) from (select order_code,max(customer_name) customer_name,max(amount) amount from v37_orders where period='2026-12' group by order_code) group by customer_name order by sum(amount) desc limit 8").fetchall()
audits=cur.execute("select log_id,record_id,role,task,changed_at from audit_log order by log_id desc limit 8").fetchall()
try:
    n_orders=cur.execute("select count(*) from v37_orders").fetchone()[0]
except Exception as e:
    n_orders=None
out={"pull":pull,"new":ns,"dec":dec,"dec_by_source":srcrows,"dec_by_status":strows,"dec_by_date":bydate,
 "dec_fy":{k:dec_fy.get(k) for k in ("positive","customerCount","negRows","negative")},
 "backend_nov_dec":backend,"fy_core":{k:fy[k] for k in ("fiscalYear","sourceCutoff","positive","negative","net","customerCount")},
 "top_customers_dec":top,"shares":{},"rows":n_orders,"recent_audits":audits}
for s,c,a in srcrows: out["shares"][s+"_cnt"]=round(c/dec[0]*100,2); out["shares"][s+"_amt"]=round(a/dec[1]*100,2)
for s,c,a in strows: out["shares"][s+"_cnt"]=round(c/dec[0]*100,2); out["shares"][s+"_amt"]=round(a/dec[1]*100,2)
json.dump(out,open(os.path.join(W,"daily_stats_20261229.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print(json.dumps(out,ensure_ascii=False,indent=2))
snap=json.load(open(os.path.join(ZT,"data","snapshot.json"),encoding="utf-8"))
print("--- snap meta ---"); print(json.dumps(snap.get("meta"),ensure_ascii=False,indent=2))
print("--- snap backend.total ---"); print(json.dumps(snap["backend"]["total"],ensure_ascii=False,indent=2))
print("--- snap kpi ---"); print(json.dumps(snap.get("kpi"),ensure_ascii=False,indent=2))
print("--- mtimes ---")
for p in ["data/ops.db","data/snapshot.json","nightcity/data/fy.json","nightcity/dist/index.html","index.html","reports/中台V3.4_20261215.html"]:
    fp=os.path.join(ZT,p); print(p, os.path.getsize(fp), datetime.datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M:%S"))
con.close()