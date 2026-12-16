# -*- coding: utf-8 -*-
# 只读：从 G3 前端 SPA 反查登录接口路径与 JS 包；不发送凭据，不打印任何敏感值。
import urllib.request, urllib.error, ssl, json, re, os

BASE = "https://g3-manage.tlwok.com"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def fetch(path, method="GET", body=None):
    req = urllib.request.Request(BASE + path, data=body, method=method,
                                 headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return -1, (type(e).__name__ + ":" + str(e)).encode()

status, html = fetch("/")
print("INDEX", status, len(html))
text = html.decode("utf-8", "replace")
print(text[:800])
js = re.findall(r'src="([^"]+\.js[^"]*)"', text)
css = re.findall(r'href="([^"]+\.css[^"]*)"', text)
print("JS:", js)
print("CSS:", css)
# save html
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
os.makedirs(RAW, exist_ok=True)
open(os.path.join(RAW, "index.html"), "w", encoding="utf-8").write(text)
for j in js:
    url = j if j.startswith("http") else BASE + (j if j.startswith("/") else "/" + j)
    s, body = fetch(url)
    fn = os.path.join(RAW, os.path.basename(j.split("?")[0]))
    open(fn, "wb").write(body)
    print("JSBUNDLE", j, s, len(body), "->", fn)
