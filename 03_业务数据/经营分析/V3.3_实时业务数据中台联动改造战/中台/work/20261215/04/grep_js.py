# -*- coding: utf-8 -*-
import re, os
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
for fn in ["app.cf93aaf2.js", "6405.601afe29.js"]:
    text = open(os.path.join(RAW, fn), encoding="utf-8", errors="replace").read()
    print("="*30, fn, len(text))
    for kw in ["/api/", "/apinew/", "login", "md5", "MD5", "encrypt", "password", "Login"]:
        idxs = [m.start() for m in re.finditer(re.escape(kw), text)]
        print(f"  {kw}: {len(idxs)}")
        for i in idxs[:6]:
            seg = text[max(0,i-90):i+110].replace("\n"," ")
            print("    …", seg)
