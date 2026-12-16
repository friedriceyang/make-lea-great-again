# -*- coding: utf-8 -*-
# 汇总本轮只读核查证据到 raw/（不含任何用户名/密码/token/cookie）。
import json, os, datetime, socket, urllib.request, urllib.error, ssl

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
os.makedirs(RAW, exist_ok=True)
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
BASE = "https://g3-manage.tlwok.com"

def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            return {"status": r.status, "body_head": r.read(400).decode("utf-8", "replace")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "body_head": e.read(400).decode("utf-8", "replace")}
    except Exception as e:
        return {"error": type(e).__name__ + ":" + str(e)}

def post(path, payload):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            return {"status": r.status, "body_head": r.read(400).decode("utf-8", "replace")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "body_head": e.read(400).decode("utf-8", "replace")}
    except Exception as e:
        return {"error": type(e).__name__ + ":" + str(e)}

evidence = {
    "captured_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "network": {"dns": socket.gethostbyname("g3-manage.tlwok.com")},
    "api_no_session": {
        "JW_pageList": get("/apinew/manage/order/pageList?pageNum=1&pageSize=1&salespersonId=110"),
        "JD_query": post("/api/manage/order/queryJdpOrderData", {"salesPersonId": 110, "pageNum": 1, "pageSize": 1}),
        "sales_list": get("/api/manage/common/data/salesperson/list"),
    },
    "note": "以上请求未携带任何凭据/cookie；返回 code=00001 用户未登陆。未尝试账号密码登录。",
}
with open(os.path.join(RAW, "api_probe_result.json"), "w", encoding="utf-8") as f:
    json.dump(evidence, f, ensure_ascii=False, indent=2)
print("saved", os.path.join(RAW, "api_probe_result.json"))
