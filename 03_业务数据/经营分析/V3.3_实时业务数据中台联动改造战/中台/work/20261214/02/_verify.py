# -*- coding: utf-8 -*-
import sqlite3, json, sys, io, datetime, statistics, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db"
BASE = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/02"
REF = datetime.date(2026,12,14)
con = sqlite3.connect("file:"+DB+"?mode=ro", uri=True); con.row_factory=sqlite3.Row
cur = con.cursor()
st = {x["cust_id"]: x for x in json.load(open(os.path.join(BASE,"staging_customers.json"),encoding="utf-8"))}

for cid in ["B2130-BJA195","B2356-ZJL057"]:
    x = st[cid]
    print("="*60); print(cid, x["name"])
    # orders monthly fresh
    om = [dict(r) for r in cur.execute("SELECT period m, COUNT(*) cnt, ROUND(SUM(amt),2) amt FROM orders WHERE cust_id=? AND period>='2025-12' GROUP BY period ORDER BY period",(cid,))]
    json_m = [(m["m"],m["cnt"],m["amt"]) for m in x["monthly"]]
    db_m = [(r["m"],r["cnt"],r["amt"]) for r in om]
    print("  monthly match:", json_m==db_m, "| db:", db_m)
    ot = cur.execute("SELECT COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders WHERE cust_id=?",(cid,)).fetchone()
    print("  avg_amt json:", x["avg_amt"], "db:", round(ot["amt"]/ot["n"],2), "match:", abs(x["avg_amt"]-round(ot["amt"]/ot["n"],2))<0.01)
    # v37 gap
    dates = sorted(set(r[0] for r in cur.execute("SELECT DISTINCT order_date FROM v37_orders WHERE cust_id=? ORDER BY order_date",(cid,))))
    dd=[datetime.date.fromisoformat(d) for d in dates]; gaps=[(dd[i]-dd[i-1]).days for i in range(1,len(dd))]
    med = round(statistics.median(gaps),1) if gaps else None
    print("  gap median json:", x["median_gap_days"], "db:", med, "match:", x["median_gap_days"]==med)
    pr = cur.execute("SELECT ROUND(SUM(paper_flag=1)*1.0/COUNT(*),4) p FROM v37_orders WHERE cust_id=?",(cid,)).fetchone()["p"]
    print("  paper_ratio json:", x["paper_ratio"], "db:", pr, "match:", abs(x["paper_ratio"]-pr)<0.0001)
    pk=[dict(r) for r in cur.execute("SELECT paper_kind, COUNT(*) n FROM v37_orders WHERE cust_id=? AND paper_flag=1 AND paper_kind<>'' GROUP BY paper_kind",(cid,))]
    print("  paper_kinds db:", [(r["paper_kind"],r["n"]) for r in pk])
    sk=[dict(r) for r in cur.execute("SELECT sku, COUNT(*) n FROM v37_orders WHERE cust_id=? GROUP BY sku ORDER BY n DESC, sku LIMIT 5",(cid,))]
    print("  top sku db:", [(r["sku"][:20],r["n"]) for r in sk])
    ch=[dict(r) for r in cur.execute("SELECT channel_cat, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE cust_id=? GROUP BY channel_cat ORDER BY amt DESC",(cid,))]
    print("  channel db:", [(r["channel_cat"],r["n"],r["amt"]) for r in ch])
    sil=(REF-datetime.date.fromisoformat(x["last_date"])).days
    print("  silent json:", x["silent_days"], "db:", sil, "match:", x["silent_days"]==sil)
con.close()
