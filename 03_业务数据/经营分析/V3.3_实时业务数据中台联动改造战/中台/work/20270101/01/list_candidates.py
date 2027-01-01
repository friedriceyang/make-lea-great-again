# -*- coding: utf-8 -*-
import json, os
from datetime import datetime
M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W = os.path.join(M, "work", "20270101", "01")
D = os.path.join(M, "data")
hits = []
for scope in ("local", "central"):
    doc = json.load(open(os.path.join(W, f"{scope}_recent_hits_20270101.json"), encoding="utf-8"))
    hits += doc["hits"]
    print(scope, doc["meta"], len(doc["hits"]), len(doc["all_recent"]))
prev = json.load(open(os.path.join(D, "inquiry_collect_20261231.json"), encoding="utf-8"))
prev_urls = set()
for key in ("existing_filtered", "existing_valid", "existing_expired", "web_collected", "web_expired", "web_leads", "non_core_excluded"):
    for x in prev.get(key, []) or []:
        if isinstance(x, dict) and x.get("source_url"):
            prev_urls.add(x["source_url"].strip())
CUT = "2026-12-31 08:45"
new = [x for x in hits if x["time"] > CUT and x["url"] not in prev_urls]
new.sort(key=lambda x: x["time"], reverse=True)
print("hits", len(hits), "prev_urls", len(prev_urls), "new after cutoff", len(new))
for i, x in enumerate(new, 1):
    print(f"{i:03d}\t{x['time']}\t{x['scope']}\t{x['cat']}\t{x.get('region','')}\t{x.get('buyer','')}\t{x['title']}\t{x['url']}")
json.dump({"cutoff": CUT, "count": len(new), "items": new}, open(os.path.join(W, "candidates_all_new.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
