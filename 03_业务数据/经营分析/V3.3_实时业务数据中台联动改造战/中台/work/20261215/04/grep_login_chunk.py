# -*- coding: utf-8 -*-
import re, os
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
for fn in ["3386.7fb9a50b.js", "OSSLogin.8ada4b36.js"]:
    text = open(os.path.join(RAW, fn), encoding="utf-8", errors="replace").read()
    print("="*25, fn, len(text))
    for kw in ["/api/", "/apinew/", "login", "Login", "md5", "MD5", "encrypt", "password", "username", "account", "captcha", "token"]:
        idxs = [m.start() for m in re.finditer(re.escape(kw), text)]
        if idxs:
            print(f"  {kw}: {len(idxs)}")
            for i in idxs[:8]:
                print("    …", text[max(0,i-100):i+130].replace("\n"," "))
