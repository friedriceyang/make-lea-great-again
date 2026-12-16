# -*- coding: utf-8 -*-
# 只读探针：核对 JW/JD 原始返回字段结构（PII 不落盘，仅留键名与非敏感样例）。
import urllib.request, urllib.error, urllib.parse, http.cookiejar, ssl, json, hashlib, os

CFG = r"D:\MLGA\extracted_package\user_skills\g3-sale-order-export\config\account.json"
cfg = json.load(open(CFG, encoding="utf-8"))
BASE = cfg["site"].rstrip("/")
cj = http.cookiejar.CookieJar()
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), urllib.request.HTTPSHandler(context=ctx))
opener.addheaders=[("User-Agent","Mozilla/5.0")]

def call(path, method="GET", body=None, ctype=None, timeout=30):
    data=None; headers={"User-Agent":"Mozilla/5.0"}
    if body is not None:
        data=body if isinstance(body,bytes) else body.encode(); headers["Content-Type"]=ctype
    r=urllib.request.Request(BASE+path,data=data,method=method,headers=headers)
    with opener.open(r,timeout=timeout) as resp:
        return resp.status, resp.read()

md5pw=hashlib.md5(cfg["password"].encode()).hexdigest()
form=urllib.parse.urlencode({"name":cfg["username"],"password":md5pw})
call("/api/manage/admin/login","POST",form,"application/x-www-form-urlencoded")

out={}
# JW
st,b=call("/apinew/manage/order/pageList?pageNum=1&pageSize=3&salespersonId=110",timeout=30)
j=json.loads(b.decode("utf-8","replace"))
res=j.get("result") or {}
lst=res.get("list") or []
out["jw_total"]=res.get("total"); out["jw_count"]=len(lst)
if lst:
    rec=lst[0]
    out["jw_keys"]=sorted(rec.keys())
    out["jw_sample_nonpii"]={k:rec.get(k) for k in ["id","projectName","targetPlatformName","targetOrderCode","orderPrice","salesperson","orderTime","sourceType","tlwOrderId"]}
# JD
jd_body=json.dumps({"salesPersonId":110,"pageNum":1,"pageSize":3}).encode()
st3,b3=call("/api/manage/order/queryJdpOrderData","POST",jd_body,"application/json")
j3=json.loads(b3.decode("utf-8","replace"))
res3=j3.get("result") or {}
jdl=res3.get("jdPtradeOrders") or []
out["jd_total"]=res3.get("total"); out["jd_count"]=len(jdl)
if jdl:
    rec3=jdl[0]
    out["jd_keys"]=sorted(rec3.keys())
    out["jd_sample_nonpii"]={k:rec3.get(k) for k in ["jdOrderId","projectName","shopName","orderPrice","salesPersonName","serverCompanyName","serverName","orderTime"]}

RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),"raw","probe_fields_20261215.json")
json.dump(out,open(RAW,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print(json.dumps(out,ensure_ascii=False,indent=2))
