# -*- coding: utf-8 -*-
import json, io, sys, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

def get(url):
    with urllib.request.urlopen(url, timeout=6) as r:
        return r.status, r.read()

for path in ["/", "/data/data.js", "/data/snapshot.json"]:
    try:
        code, body = get("http://127.0.0.1:8899" + path)
        print(path, "HTTP", code, "bytes", len(body))
    except Exception as e:
        print(path, "ERR", e)

code, body = get("http://127.0.0.1:8899/data/snapshot.json")
d = json.loads(body.decode("utf-8"))
print("has dash:", "dash" in d, "| has backend:", "backend" in d)
print("backend total:", d["backend"]["total"])
print("backend monthly rows:", len(d["backend"]["monthly"]))
print("dash monthly rows:", len(d["dash"]["monthly"]))
