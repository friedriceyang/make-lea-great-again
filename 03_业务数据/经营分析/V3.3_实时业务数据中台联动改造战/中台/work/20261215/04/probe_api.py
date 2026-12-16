# -*- coding: utf-8 -*-
# 只读探测：不带任何凭据/cookie 访问 G3 订单接口，记录未登录现象（不发送用户名密码）。
import urllib.request, urllib.error, json, ssl

BASE = "https://g3-manage.tlwok.com"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            body = r.read(400).decode("utf-8", "replace")
            return {"status": r.status, "body_head": body}
    except urllib.error.HTTPError as e:
        body = e.read(400).decode("utf-8", "replace")
        return {"status": e.code, "body_head": body}
    except Exception as e:
        return {"error": type(e).__name__ + ":" + str(e)}

def post(path, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            body = r.read(400).decode("utf-8", "replace")
            return {"status": r.status, "body_head": body}
    except urllib.error.HTTPError as e:
        body = e.read(400).decode("utf-8", "replace")
        return {"status": e.code, "body_head": body}
    except Exception as e:
        return {"error": type(e).__name__ + ":" + str(e)}

out = {
    "JW_pageList": get("/apinew/manage/order/pageList?pageNum=1&pageSize=1&salespersonId=110"),
    "JD_query": post("/api/manage/order/queryJdpOrderData", {"salesPersonId": 110, "pageNum": 1, "pageSize": 1}),
    "sales_list": get("/api/manage/common/data/salesperson/list"),
}
print(json.dumps(out, ensure_ascii=False, indent=2))
