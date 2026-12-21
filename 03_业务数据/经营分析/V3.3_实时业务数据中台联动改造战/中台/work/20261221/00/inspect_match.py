# -*- coding: utf-8 -*-
import json, os
M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
d = json.load(open(os.path.join(M,"data","cust_inq_match_20261218.json"), encoding="utf-8"))
print("keys", list(d.keys()))
print("meta", json.dumps(d.get("meta"), ensure_ascii=False, indent=1))
print("caliber", json.dumps(d.get("caliber"), ensure_ascii=False, indent=1))
print("funnel", json.dumps(d.get("funnel"), ensure_ascii=False, indent=1))
print("matches with items:")
for cname, rec in d.get("matches", {}).items():
    if rec.get("items"):
        print("--", cname, rec.get("match_state"), "items", len(rec["items"]))
        for it in rec["items"]:
            print("   ", it.get("inq_id"), it.get("deadline"), it.get("level"), it.get("title")[:80])
print("total matches", len(d.get("matches", {})))
print("top-level keys of one match:", json.dumps(next(iter(d["matches"].values())), ensure_ascii=False)[:800])