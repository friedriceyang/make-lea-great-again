# -*- coding: utf-8 -*-
"""04/05 只读分析 2026-12-21 G采通双源取数：核对唯一单号、日期分布、与库差异。"""
import collections
import decimal
import json
import os
import sqlite3

D = decimal.Decimal
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
SRC = os.path.join(ZT, "work", "20261221", "17", "g3_orders_pull_20261221.json")
OUT = os.path.join(ZT, "work", "20261221", "17", "analyze_pull_20261221.json")
d = json.load(open(SRC, encoding="utf-8"))

jw_rows = d["jw_orders"]
jd_rows = d["jd_orders"]
jw_codes = [o["orderCode"] for o in jw_rows]
jd_codes = [o["jdOrderId"] for o in jd_rows]


def stats(rows, time_key):
    bydate = {}
    for r in rows:
        dt = (r.get(time_key) or "")[:10]
        bydate.setdefault(dt, [0, 0.0])
        bydate[dt][0] += 1
        bydate[dt][1] += float(D(str(r.get("price") or 0)))
    return {k: {"cnt": v[0], "amt": round(v[1], 2)} for k, v in sorted(bydate.items())}


con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
db_total = con.execute("select count(*) from v37_orders").fetchone()[0]
db_max = con.execute("select max(order_date) from v37_orders").fetchone()[0]
db_dec = con.execute("select count(distinct order_code), round(sum(amount),2) from v37_orders where period='2026-12'").fetchone()
db_dec_src = [dict(r) for r in con.execute("""select source, count(distinct order_code) cnt,
    round(sum(amount),2) amt from v37_orders where period='2026-12' group by source order by source""")]
db_monthly = [dict(r) for r in con.execute("""select id,period,source,order_cnt,amt,finished_cnt,finished_amt,
    intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,updated_at from backend_monthly
    where id in (9,26,27) order by id""")]
existing_all = set(r[0] for r in con.execute("select order_code from v37_orders"))
existing_dec = set(r[0] for r in con.execute("select order_code from v37_orders where period='2026-12'"))

jw_counter = collections.Counter(jw_codes)
jw_dups = {k: v for k, v in jw_counter.items() if v > 1}
jd_counter = collections.Counter(jd_codes)
jd_dups = {k: v for k, v in jd_counter.items() if v > 1}

jw_by_code = {}
for o in jw_rows:
    jw_by_code.setdefault(o["orderCode"], []).append(o)
jd_by_code = {}
for o in jd_rows:
    jd_by_code.setdefault(o["jdOrderId"], []).append(o)

new = []
for code, rows in jw_by_code.items():
    if code not in existing_all:
        o = rows[0]
        new.append({
            "order_code": code, "source": "JW军网",
            "order_date": (o.get("orderTime") or "")[:10],
            "amount": float(D(str(o.get("price") or 0))),
            "project": o.get("project"), "sales": o.get("sales"),
            "platform": o.get("platform"), "rows": len(rows),
            "all_amounts": [float(D(str(r.get("price") or 0))) for r in rows],
            "all_times": [r.get("orderTime") for r in rows],
        })
for code, rows in jd_by_code.items():
    if code not in existing_all:
        o = rows[0]
        new.append({
            "order_code": code, "source": "JD京东",
            "order_date": o.get("orderTimeBJTDate") or (o.get("orderTimeBJT") or "")[:10],
            "amount": float(D(str(o.get("price") or 0))),
            "project": o.get("project"), "sales": o.get("sales"),
            "platform": o.get("shop"), "rows": len(rows),
            "all_amounts": [float(D(str(r.get("price") or 0))) for r in rows],
            "all_times": [r.get("orderTimeBJT") for r in rows],
        })
new.sort(key=lambda x: (x["order_date"], x["source"], x["order_code"]))

pull_codes = set(jw_by_code) | set(jd_by_code)
db_dec_codes = list(existing_dec)
db_only = sorted(set(db_dec_codes) - pull_codes)

jw_unique_sum = round(sum(float(D(str(rows[-1].get("price") or 0))) for rows in jw_by_code.values()), 2)
jd_unique_sum = round(sum(float(D(str(rows[-1].get("price") or 0))) for rows in jd_by_code.values()), 2)

res = {
    "pulled_at": d.get("pulled_at"), "range": d.get("range"), "salespersonId": d.get("salespersonId"),
    "jw_api_total": d.get("jw_api_total"), "jd_api_total": d.get("jd_api_total"),
    "jw_scanned": d.get("jw_total_scanned"), "jd_scanned": d.get("jd_total_scanned"),
    "jw_rows": len(jw_rows), "jd_rows": len(jd_rows),
    "jw_unique": len(jw_by_code), "jd_unique": len(jd_by_code),
    "jw_dups": jw_dups, "jd_dups": jd_dups,
    "overlap_jw_jd": sorted(set(jw_by_code) & set(jd_by_code)),
    "jw_bydate": stats(jw_rows, "orderTime"),
    "jd_bydate": stats(jd_rows, "orderTimeBJTDate"),
    "jw_unique_amount": jw_unique_sum, "jd_unique_amount": jd_unique_sum,
    "pull_unique_cnt": len(pull_codes),
    "pull_unique_amount": round(jw_unique_sum + jd_unique_sum, 2),
    "db_total": db_total, "db_max_date": db_max,
    "db_dec": {"cnt": db_dec[0], "amt": db_dec[1]},
    "db_dec_by_source": db_dec_src,
    "db_backend_monthly": db_monthly,
    "db_only_codes": db_only,
    "new_count": len(new), "new_amount": round(sum(x["amount"] for x in new), 2),
    "new_items": new,
    "new_jw_sales_null": [x for x in new if x["source"] == "JW军网" and not x.get("sales")],
    "new_by_date": {},
}
by_date = {}
for x in new:
    by_date.setdefault(x["order_date"], {"cnt": 0, "amt": 0.0})
    by_date[x["order_date"]]["cnt"] += 1
    by_date[x["order_date"]]["amt"] = round(by_date[x["order_date"]]["amt"] + x["amount"], 2)
res["new_by_date"] = by_date
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({k: res[k] for k in (
    "pulled_at", "jw_rows", "jd_rows", "jw_unique", "jd_unique", "jw_dups", "jd_dups",
    "overlap_jw_jd", "pull_unique_cnt", "pull_unique_amount", "db_total", "db_max_date",
    "db_dec", "db_dec_by_source", "db_only_codes", "new_count", "new_amount",
    "new_by_date", "new_jw_sales_null")}, ensure_ascii=False, indent=2))
print("--- new items ---")
for x in new:
    print(x)
print("--- jw bydate ---")
print(json.dumps(res["jw_bydate"], ensure_ascii=False))
print("--- jd bydate ---")
print(json.dumps(res["jd_bydate"], ensure_ascii=False))
print("--- backend_monthly ---")
print(json.dumps(db_monthly, ensure_ascii=False, indent=2))
con.close()
print("OUT", OUT)