# -*- coding: utf-8 -*-
import urllib.request,re,json,os
from html import unescape
OUT=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261222\01"
os.makedirs(os.path.join(OUT,"pages"),exist_ok=True)
urls={
"p1_试卷纸":"http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27920718.htm",
"p2_昆明办公用品":"http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27920518.htm",
"p3_昆明打耗材":"http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27920509.htm",
"p4_沧州复印纸":"http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27919734.htm",
"p5_福清打耗":"http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27919642.htm",
"p6_漳州一体机":"http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27919978.htm",
"p7_铁路一体机":"http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27919719.htm",
"p8_黑龙江高院耗材":"http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27918129.htm",
"p9_万源硒鼓":"http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27917716.htm",
"p10_大渡口复印纸":"http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27914980.htm",
"p11_伊通电脑":"http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27914912.htm",
"p12_九江法院计算机":"http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27916735.htm",
"p13_资兴电脑":"http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27919097.htm",
"p14_伊美电脑":"http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27920430.htm",
"p15_信访一体机":"http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27916711.htm",
"p16_陕西家具框架":"http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27920121.htm",
"p17_外交部打印设备":"http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261221_27919757.htm",
"p18_肿瘤医院硒鼓":"http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261218_27908801.htm",
}
out={}
for k,u in urls.items():
    try:
        req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
        raw=urllib.request.urlopen(req,timeout=30).read()
        h=None
        for enc in ("utf-8","gbk"):
            try: h=raw.decode(enc); break
            except: pass
        t=re.sub(r"<script.*?</script>|<style.*?</style>","",h,flags=re.S|re.I)
        t=re.sub(r"<[^>]+>","\n",t); t=unescape(t)
        lines=[x.strip() for x in t.splitlines() if x.strip()]
        open(os.path.join(OUT,"pages",k+".txt"),"w",encoding="utf-8").write("\n".join(lines))
        out[k]={"url":u,"ok":True,"lines":len(lines)}
        print(k,"OK",len(lines))
    except Exception as e:
        out[k]={"url":u,"ok":False,"error":str(e)}; print(k,"ERR",e)
json.dump(out,open(os.path.join(OUT,"pages","fetch_index.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
