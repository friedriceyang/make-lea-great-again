# -*- coding: utf-8 -*-
import json, sqlite3, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W = os.path.join(ZT, "work", "20261231", "17")
src = json.load(open(os.path.join(W, "g3_orders_pull_20261231_17.json"), encoding="utf-8"))
jw = {}
for o in src["jw_orders"]:
    k = o["orderCode"]; v = float(o.get("price") or 0)
    if k in jw:
        jw[k]["_dups"] = jw[k].get("_dups", 0) + 1
        jw[k]["amount"] = max(jw[k]["amount"], v)
    else:
        jw[k] = {"order_code": k, "source": "JW军网", "order_date": (o.get("orderTime") or "")[:10],
                 "amount": v, "sales": o.get("sales") or "", "project": o.get("project") or "", "_dups": 0}
jd = {}
for o in src["jd_orders"]:
    k = o["jdOrderId"]; v = float(o.get("price") or 0)
    d = o.get("orderTimeBJTDate") or (o.get("orderTimeBJT") or "")[:10]
    if k in jd:
        jd[k]["_dups"] = jd[k].get("_dups", 0) + 1
        jd[k]["amount"] = max(jd[k]["amount"], v)
    else:
        jd[k] = {"order_code": k, "source": "JD京东", "order_date": d, "amount": v,
                 "sales": o.get("sales") or "", "customer": o.get("serverCompany") or "",
                 "project": o.get("project") or "", "_dups": 0}
overlap = set(jw) & set(jd)
pull = [dict(v) for k, v in jw.items() if k not in overlap] + [dict(v) for k, v in jd.items() if k not in overlap]
con = sqlite3.connect(os.path.join(ZT, "data", "ops.db")); con.row_factory = sqlite3.Row; cur = con.cursor()
db_codes = set(r[0] for r in cur.execute("select order_code from v37_orders"))
db_dec_codes = set(r[0] for r in cur.execute("select order_code from v37_orders where period='2026-12'"))
new = [x for x in pull if x["order_code"] not in db_codes]
old_in_db = [x for x in pull if x["order_code"] in db_codes]
print("pull unique", len(pull), "amount", round(sum(x["amount"] for x in pull), 2))
print("jw rows/unique/amt", len(src["jw_orders"]), len(jw), round(sum(x["amount"] for x in jw.values()), 2))
print("jd rows/unique/amt", len(src["jd_orders"]), len(jd), round(sum(x["amount"] for x in jd.values()), 2))
print("overlap", overlap)
print("db total rows", len(db_codes), "dec unique", len(db_dec_codes))
print("db_only in Dec", len([c for c in db_dec_codes if c not in set(x["order_code"] for x in pull)]))
print("NEW count", len(new), "amount", round(sum(x["amount"] for x in new), 2))
for x in sorted(new, key=lambda z: (z["order_date"], z["source"], z["order_code"])):
    print("NEW", x["order_date"], x["source"], x["order_code"], x["amount"], repr(x["sales"]), x["project"][:40], x.get("customer",""))
print("--- NEW date 12-30/31 ---")
for x in sorted(new, key=lambda z: z["order_date"]):
    if x["order_date"] >= "2026-12-30":
        print("NEW2", x["order_date"], x["source"], x["order_code"], x["amount"], repr(x["sales"]), x["project"][:40], x.get("customer",""))
print("--- DB Dec stats ---")
for r in cur.execute("select count(distinct order_code) c, round(sum(amount),2) a, round(avg(amount),2) av from v37_orders where period='2026-12'"):
    print(dict(r))
for r in cur.execute("select source,count(distinct order_code) c, round(sum(amount),2) a from v37_orders where period='2026-12' group by source"):
    print(dict(r))
for r in cur.execute("select status,count(distinct order_code) c, round(sum(amount),2) a from v37_orders where period='2026-12' group by status"):
    print(dict(r))
print("max order_date", cur.execute("select max(order_date) from v37_orders").fetchone()[0])
for r in cur.execute("select order_date,count(distinct order_code) c, round(sum(amount),2) a from v37_orders where period='2026-12' and order_date>='2026-12-24' group by order_date order by order_date"):
    print(dict(r))
print("backend_monthly 9/26/27:")
for r in cur.execute("select id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,updated_at from backend_monthly where id in (9,26,27)"):
    print(dict(r))
print("existing pull orders:", len(old_in_db))
an = {"pulled_at": src["pulled_at"], "range": src["range"], "salespersonId": src["salespersonId"],
      "jw_api_total": src["jw_api_total"], "jd_api_total": src["jd_api_total"],
      "jw_scanned": src["jw_total_scanned"], "jd_scanned": src["jd_total_scanned"],
      "jw_rows": len(src["jw_orders"]), "jd_rows": len(src["jd_orders"]),
      "jw_unique": len(jw), "jd_unique": len(jd), "overlap": len(overlap),
      "pull_unique_cnt": len(pull), "pull_unique_amount": round(sum(x["amount"] for x in pull), 2),
      "new_count": len(new), "new_amount": round(sum(x["amount"] for x in new), 2),
      "new_items": [{"order_code": x["order_code"], "source": x["source"], "order_date": x["order_date"],
                     "amount": x["amount"], "sales": x["sales"], "project": x["project"], "customer": x.get("customer","")}
                    for x in sorted(new, key=lambda z: (z["order_date"], z["source"], z["order_code"]))],
      "db_new_12_30": [x for x in new if x["order_date"]=="2026-12-30"],
      "db_new_12_31": [x for x in new if x["order_date"]=="2026-12-31"],
      "db_dec_only_count": len([c for c in db_dec_codes if c not in set(x["order_code"] for x in pull)])}
json.dump(an, open(os.path.join(W, "analyze_pull_20261231.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
con.close()
