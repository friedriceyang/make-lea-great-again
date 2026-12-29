# -*- coding: utf-8 -*-
import json,os,re,urllib.request,concurrent.futures
from html import unescape
D=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W=os.path.join(D,"work","20261229","01"); P=os.path.join(W,"pages"); os.makedirs(P,exist_ok=True)
prev=json.load(open(os.path.join(D,"data","inquiry_collect_20261228.json"),encoding="utf-8"))
prevurl={x.get("source_url") for x in prev["web_collected"]+prev["web_expired"]}
items=[]
for f in ("local_recent_hits_20261229.json","central_recent_hits_20261229.json"):
    items+=json.load(open(os.path.join(W,f),encoding="utf-8"))["hits"]
items=[x for x in items if x["time"]>="2026-12-28 09:00"]
seen=set(); cand=[]
for x in items:
    if x["url"] in prevurl or x["url"] in seen: continue
    seen.add(x["url"]); cand.append(x)
cand.sort(key=lambda x:x["time"], reverse=True)
pick=[7,12,15,16,18,21,22,24,25,29,31,32,40,44,47,49,50,54,55,58,59,60,61,62,63,64,65,67,72,74,77,79,80,84,86,88,89,90,91,96,97,98,99,100,101,102,103,104,105,106]
sel=[cand[i-1] for i in pick]
def fetch(t):
    pid,x=t
    url=x["url"]
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    h=urllib.request.urlopen(req,timeout=30).read().decode("utf-8","ignore")
    h=re.sub(r"<script.*?</script>|<style.*?</style>","",h,flags=re.S|re.I)
    tx=unescape(re.sub(r"<[^>]+>","\n",h))
    tx="\n".join(s.strip() for s in tx.splitlines() if s.strip())
    open(os.path.join(P,pid+".txt"),"w",encoding="utf-8").write(url+"\n"+tx)
    y=dict(x); y["page"]=pid; y["text_len"]=len(tx); return y
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    res=list(ex.map(fetch,[(f"p{i:02d}",x) for i,x in enumerate(sel,1)]))
json.dump({x["page"]:x for x in res},open(os.path.join(P,"fetch_index.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("fetched",len(res))
for x in res: print(x["page"],x["time"],x.get("region",""),x.get("buyer","")[:20],x["title"][:60],x["text_len"])