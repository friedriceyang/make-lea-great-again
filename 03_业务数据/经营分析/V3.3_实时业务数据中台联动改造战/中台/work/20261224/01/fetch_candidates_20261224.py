# -*- coding: utf-8 -*-
"""2026-12-24 候选公告原文抓取（只读，落 pages/*.txt）。"""
import os, re, json, urllib.request
from html import unescape
OUT = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(OUT, "pages"); os.makedirs(PAGES, exist_ok=True)
URLS = {
 "p01_旺苍教育局触控一体机": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261223_27935132.htm",
 "p02_近代物理所LED屏二次": "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261223_27935067.htm",
 "p03_鄂州家具框架协议": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261223_27934943.htm",
 "p04_奎屯公安打印机耗材": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261223_27934858.htm",
 "p05_奎屯公安办公生活用品": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261223_27934854.htm",
 "p06_嵩县教育电脑机房": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261223_27934638.htm",
 "p07_重庆五院复印纸": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261223_27934503.htm",
 "p08_昆山教育局高中家具": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261223_27934419.htm",
 "p09_四川疾控打印扫描二次": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261223_27934299.htm",
 "p10_新余老干中心LED屏": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261223_27934312.htm",
 "p11_牡丹江红旗医院床垫衣柜": "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261223_27932674.htm",
 "p12_凉山消防办公用品定点": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261223_27932355.htm",
 "p13_荆州开发区高中电脑": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261223_27933926.htm",
 "p14_广安友谊中学机房二次": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261223_27932419.htm",
 "p15_北师大珠海家具": "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261223_27932086.htm",
 "p16_中国地大武汉宿舍家具": "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261223_27932142.htm",
 "p17_中央民大附中家具": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261223_27932196.htm",
 "p18_达州通川公安被装": "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261223_27932910.htm",
 "p19_鹰潭师范附小云机房": "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261223_27930928.htm",
 "p20_贵州理工计算机实验室": "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261223_27930871.htm",
 "p21_济南天桥消防家具": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261223_27929671.htm",
 "p22_新疆医科大3D打印": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261223_27934766.htm",
 "p23_江陵教育局幼儿园家具": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261222_27926463.htm",
 "p24_马关图书馆家具": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27919378.htm",
 "p25_太原机场办公宿舍家具": "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261221_27919072.htm",
 "p26_婺源公安办公家具": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27916622.htm",
 "p27_昆明铁路开远办公耗材": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261217_27902135.htm",
 "p28_西宁消防家具": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261217_27899311.htm",
 "p29_重庆理工投影仪": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261218_27904012.htm",
 "p30_四川分中心服务器": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261218_27904337.htm",
 "p31_中国艺术研究院网络设备": "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261222_27926060.htm",
 "p32_民航总医院备份一体机": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261217_27901447.htm",
}
def fetch(u):
    req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    raw=urllib.request.urlopen(req,timeout=35).read(); h=None
    for enc in ("utf-8","gbk","gb18030"):
        try: h=raw.decode(enc); break
        except Exception: pass
    if h is None: h=raw.decode("utf-8","ignore")
    t=re.sub(r"<script.*?</script>|<style.*?</style>","",h,flags=re.S|re.I)
    t=re.sub(r"<[^>]+>","\n",t); t=unescape(t)
    return "\n".join(x.strip() for x in t.splitlines() if x.strip())
out={}
for k,u in URLS.items():
    try:
        txt=fetch(u); fp=os.path.join(PAGES,k+".txt"); open(fp,"w",encoding="utf-8").write(txt)
        out[k]={"url":u,"ok":True,"chars":len(txt)}; print(k,"OK",len(txt))
    except Exception as e:
        out[k]={"url":u,"ok":False,"error":str(e)}; print(k,"ERR",e)
json.dump(out,open(os.path.join(PAGES,"fetch_index.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
