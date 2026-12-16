import json, os
m=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
d=json.load(open(os.path.join(m,"data","cust_inq_match_20261216.json"),encoding="utf-8"))
print("meta",d.get("meta")); print("caliber",str(d.get("caliber"))[:300]); print("funnel",d.get("funnel")); print("matches type",type(d.get("matches")),len(d.get("matches") or []))
if isinstance(d.get("matches"),list) and d["matches"]: print(d["matches"][0].keys())
p=json.load(open(os.path.join(m,"data","public_bid_ledger_20261216.json"),encoding="utf-8"))
print("ledger meta", {k:p[k] for k in ("date","generated_at","owner_role","new_verified","window_closed_or_expired","leads_not_counted","dedup_issues") if k in p and not isinstance(p[k],(list,dict))})
for k in ("new_verified","window_closed_or_expired","leads_not_counted","dedup_issues"):
    print(k, len(p.get(k) or []))
