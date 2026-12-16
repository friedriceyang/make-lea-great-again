# -*- coding: utf-8 -*-
import re, os
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
text = open(os.path.join(RAW, "app.cf93aaf2.js"), encoding="utf-8", errors="replace").read()
# webpack chunk filename map: look for patterns like 3386:"hash"
for cid in ["3386", "1875", "2687"]:
    for m in re.finditer(r'"?'+cid+r'"?\s*:\s*"([0-9a-f]+)"', text):
        print(cid, "->", m.group(1))
# dump the .u function body
mu = re.search(r'\.u=function\([^)]*\)\{[^}]*\}', text)
if mu:
    print(mu.group(0)[:1500])
# also list any chunk hash maps
for m in re.finditer(r'\{[0-9]+:"[0-9a-f]{8}"(?:,[0-9]+:"[0-9a-f]{8}")+\}', text):
    print("MAP:", m.group(0)[:600])
