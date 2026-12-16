# -*- coding: utf-8 -*-
# 只读探针：用 config/account.json 凭据做 MD5 登录，验证 cookie 会话能否读订单接口。
# 不打印用户名/密码/token/cookie 任何敏感值；不做任何写操作。
import urllib.request, urllib.error, urllib.parse, http.cookiejar, ssl, json, hashlib, os, time

CFG = r"D:\MLGA\extracted_package\user_skills\g3-sale-order-export\config\account.json"
cfg = json.load(open(CFG, encoding="utf-8"))
BASE = cfg["site"].rstrip("/")
username = cfg["username"]; password = cfg["password"]

ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj),
    urllib.request.HTTPSHandler(context=ctx))
opener.addheaders = [("User-Agent","Mozilla/5.0")]

def req(path, method="GET", body=None, ctype="application/x-www-form-urlencoded"):
    data = None
    headers = {"User-Agent":"Mozilla/5.0"}
    if body is not None:
        data = body if isinstance(body, bytes) else body.encode()
        headers["Content-Type"] = ctype
    r = urllib.request.Request(BASE+path, data=data, method=method, headers=headers)
    try:
        with opener.open(r, timeout=15) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return -1, (type(e).__name__+":"+str(e)).encode()

out = {}
# 1) login
md5pw = hashlib.md5(password.encode("utf-8")).hexdigest()
form = urllib.parse.urlencode({"name": username, "password": md5pw})
st, body = req("/api/manage/admin/login", "POST", form)
try:
    j = json.loads(body.decode("utf-8","replace"))
    out["login_http"] = st
    out["login_business"] = {"success": j.get("success"), "code": j.get("code"), "desc": j.get("desc")}
    # 不记录 result 里可能的敏感字段，仅记录是否有 result
    out["login_has_result"] = j.get("result") is not None
except Exception:
    out["login_http"] = st
    out["login_body_head"] = body[:200].decode("utf-8","replace")

# 2) 会话只读核验：JW 列表 1 条 + JD 1 条
st2, b2 = req("/apinew/manage/order/pageList?pageNum=1&pageSize=1&salespersonId=110")
try:
    j2 = json.loads(b2.decode("utf-8","replace"))
    out["jw_probe"] = {"success": j2.get("success"), "code": j2.get("code"),
                       "total": (j2.get("result") or {}).get("total") if isinstance(j2.get("result"), dict) else None}
except Exception:
    out["jw_probe"] = {"http": st2, "head": b2[:200].decode("utf-8","replace")}

jd_body = json.dumps({"salesPersonId":110,"pageNum":1,"pageSize":1}).encode()
st3, b3 = req("/api/manage/order/queryJdpOrderData","POST",jd_body,"application/json")
try:
    j3 = json.loads(b3.decode("utf-8","replace"))
    res3 = j3.get("result") or {}
    out["jd_probe"] = {"success": j3.get("success"), "code": j3.get("code"),
                       "total": res3.get("total") if isinstance(res3, dict) else None}
except Exception:
    out["jd_probe"] = {"http": st3, "head": b3[:200].decode("utf-8","replace")}

# cookie 仅记录数量与名称（不记值）
out["cookie_count"] = len(list(cj))
out["cookie_names"] = [c.name for c in cj]

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "probe_login2_20261215.json")
os.makedirs(os.path.dirname(RAW), exist_ok=True)
json.dump(out, open(RAW,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False, indent=2))
