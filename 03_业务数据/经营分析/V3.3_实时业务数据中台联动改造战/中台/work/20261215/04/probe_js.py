# -*- coding: utf-8 -*-
import urllib.request, urllib.error, ssl, socket, os, traceback

BASE = "https://g3-manage.tlwok.com"
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
print("env proxy:", {k:v for k,v in os.environ.items() if "proxy" in k.lower()})
try:
    print("DNS:", socket.gethostbyname("g3-manage.tlwok.com"))
except Exception as e:
    print("DNS fail:", e)

for path in ["/js/app.cf93aaf2.js", "/js/6405.601afe29.js"]:
    req = urllib.request.Request(BASE+path, headers={"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            body = r.read()
            fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", os.path.basename(path))
            open(fn,"wb").write(body)
            print("OK", path, r.status, len(body))
    except Exception as e:
        traceback.print_exc()
