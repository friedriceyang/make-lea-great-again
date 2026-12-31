# -*- coding: utf-8 -*-
import json,os,re,urllib.request,concurrent.futures
from html import unescape
D=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W=os.path.join(D,"work","20261231","01"); P=os.path.join(W,"pages"); os.makedirs(P,exist_ok=True)
cand=json.load(open(os.path.join(W,"candidates_all_new.json"),encoding="utf-8"))
pick=[3,18,20,21,23,29,34,49,51,54,61,66,72,75,79,96,109,113,116,127,128,129,130,140,142,146]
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
for x in res: print(x["page"],x["time"],x.get("region",""),x.get("buyer","")[:20],x["title"][:70],x["text_len"])
