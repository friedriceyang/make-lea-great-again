# -*- coding: utf-8 -*-
import re, os
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
text = open(os.path.join(RAW, "app.cf93aaf2.js"), encoding="utf-8", errors="replace").read()
for kw in ["initUser", "interceptors", "withCredentials", "token", "Authorization", "X-", "Cookie", "session", "admin/info", "getUser", "admin/me", "localStorage", "sessionStorage"]:
    idxs = [m.start() for m in re.finditer(re.escape(kw), text)]
    if idxs:
        print(f"== {kw}: {len(idxs)}")
        for i in idxs[:6]:
            print("   …", text[max(0,i-110):i+140].replace("\n"," "))
