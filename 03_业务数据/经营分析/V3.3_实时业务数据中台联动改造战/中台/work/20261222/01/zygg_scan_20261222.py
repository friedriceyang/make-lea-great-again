# -*- coding: utf-8 -*-
import re, json, os, urllib.request, concurrent.futures
from html import unescape
OUT=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261222\01"
CATS=["gkzb","xjgg","jzxtpgg","jzxcs","dylygg"]
BASE="http://www.ccgp.gov.cn/cggg/zygg/{cat}/index{page}.htm"
KEY=re.compile(r"复印纸|打印|耗材|办公|文具|硒鼓|墨盒|墨粉|色带|档案|劳保|防护|工作服|床垫|被装|营具|家具|货架|文件柜|碎纸|显示屏|麦克风|计算机|电脑|一体机|扫描仪|投影|框架协议|集采|集中采购|定点|电子卖场|纸")
HEAD={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
def fetch(url):
    req=urllib.request.Request(url,headers=HEAD)
    with urllib.request.urlopen(req,timeout=25) as r: return r.read().decode("utf-8","ignore")
def parse(cat,page):
    suffix="" if page==0 else "_%d"%page
    url=BASE.format(cat=cat,page=suffix)
    try: h=fetch(url)
    except Exception as e: return cat,page,[],str(e)
    items=[]
    for m in re.finditer(r'<li>\s*<a href="([^"]+)"[^>]*title="([^"]*)"[^>]*>.*?</a>\s*发布时间：<em>([^<]+)</em>',h,re.S):
        href,title,ts=[unescape(x).strip() for x in m.groups()]
        if href.startswith("./"): href="http://www.ccgp.gov.cn/cggg/zygg/%s/%s"%(cat,href[2:])
        items.append({"cat":cat,"title":title,"time":ts,"url":href})
    return cat,page,items,None
jobs=[(c,p) for c in CATS for p in range(0,16)]
res=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
    for f in concurrent.futures.as_completed([ex.submit(parse,c,p) for c,p in jobs]):
        cat,page,items,err=f.result()
        if err: print("ERR",cat,page,err)
        res.extend(items)
seen=set(); uniq=[]
for x in res:
    if x["url"] in seen: continue
    seen.add(x["url"]); uniq.append(x)
recent=[x for x in uniq if x["time"]>="2026-12-15"]
hits=[x for x in recent if KEY.search(x["title"])]
hits.sort(key=lambda x:x["time"],reverse=True)
json.dump({"all_recent":recent,"hits":hits},open(os.path.join(OUT,"zygg_recent_hits_20261222.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("fetched unique",len(uniq),"recent>=12-15",len(recent),"hits",len(hits))
for x in hits: print(x["time"],"|",x["cat"],"|",x["title"][:130],"|",x["url"])
