# -*- coding: utf-8 -*-
import json, os, urllib.request, datetime as dt

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SNAP = os.path.join(ROOT, "nightcity", "data", "snapshot.json")
snap = json.load(open(SNAP, encoding="utf-8"))
fresh = snap.get("freshness", {})
print("=== freshness.modules (after) ===")
for m in fresh.get("modules", []):
    print(m)
print("stale_count:", fresh.get("stale_count"))

inq = next((m for m in fresh.get("modules", []) if m["module"] == "inquiry"), None)
if inq:
    print("\ninquiry as_of:", inq["as_of"], "| stale:", inq["stale"], "| age:", inq["age_days"], "| sla:", inq["sla_days"])
    print("as_of >= 2026-12-14:", str(inq["as_of"])[:10] >= "2026-12-14")
    print("not stale:", inq["stale"] is False)

for url in ("http://127.0.0.1:8899/", "http://127.0.0.1:8899/nightcity/data/snapshot.json"):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            body = r.read()
            print("\nGET", url, "->", r.status, "bytes", len(body))
    except Exception as e:
        print("\nGET", url, "-> ERROR", repr(e))
