# -*- coding: utf-8 -*-
"""05 · HTTP 静态验收取证：记录各端点状态码/字节数/快照 generated_at，落盘 JSON。"""
import datetime as dt
import http.client
import json
import os

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
WORK5 = os.path.join(BASE, "work", "20261215", "05")
HOSTS = ["127.0.0.1", "192.168.35.84"]
PATHS = ["/", "/data/snapshot.json", "/nightcity/data/snapshot.json"]

def fetch(host, path):
    c = http.client.HTTPConnection(host, 8899, timeout=10)
    c.request("GET", path, headers={"Accept-Encoding": "identity"})
    r = c.getresponse()
    body = r.read()
    gen = ""
    if path.endswith(".json"):
        try:
            gen = json.loads(body.decode("utf-8")).get("meta", {}).get("generated_at", "")
        except Exception:
            gen = "(解析失败)"
    c.close()
    return {"status": r.status, "bytes": len(body), "generated_at": gen}

out = {"probed_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
       "server": "serve.py 8899 --bind 0.0.0.0 --directory <中台根目录>", "endpoints": []}
for h in HOSTS:
    for p in PATHS:
        try:
            rec = {"host": h, "path": p}
            rec.update(fetch(h, p))
        except Exception as e:
            rec = {"host": h, "path": p, "error": str(e)}
        out["endpoints"].append(rec)
        print(h, p, rec)

with open(os.path.join(WORK5, "http_evidence_20261215.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
