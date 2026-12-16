# -*- coding: utf-8 -*-
import urllib.request, urllib.error, ssl, os, re
BASE = "https://g3-manage.tlwok.com"
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
cands = [
    "/js/3386.7fb9a50b.js",
    "/js/OSSLogin.8ada4b36.js",
    "/js/OSSLogin.10f0d18f.js",
    "/js/1875.8ada4b36.js",
]
for path in cands:
    req = urllib.request.Request(BASE+path, headers={"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            body = r.read()
            fn = os.path.join(RAW, os.path.basename(path))
            open(fn,"wb").write(body)
            print("OK", path, r.status, len(body))
    except Exception as e:
        print("FAIL", path, type(e).__name__, e)
