import json,re,os
D=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W=os.path.join(D,"work","20261228","01")
prev=json.load(open(os.path.join(D,"data","inquiry_collect_20261225.json"),encoding="utf-8"))
prevurl={x.get("source_url") for x in prev["web_collected"]+prev["web_expired"]}
items=[]
for f in ("local_recent_hits_20261228.json","central_recent_hits_20261228.json"):
    items+=json.load(open(os.path.join(W,f),encoding="utf-8"))["hits"]
seen=set(); cand=[]
for x in items:
    if x["time"]<"2026-12-25 08:37": continue
    if x["url"] in prevurl or x["url"] in seen: continue
    seen.add(x["url"]); cand.append(x)
print("new keyword hits since 12-25 08:37:",len(cand))
for i,x in enumerate(cand,1):
    print(f"{i:02d} | {x['time']} | {x['scope']} | {x.get('region','')} | {x.get('buyer','')} | {x['title']} | {x['url']}")
