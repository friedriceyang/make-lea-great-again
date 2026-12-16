import json
from pathlib import Path

zt = Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台")
snap = json.load(open(zt / "nightcity/data/snapshot.json", encoding="utf-8"))
print("generated_at", snap.get("generated_at"), "| data_version", snap.get("data_version"))
for m in snap.get("freshness", {}).get("modules", []):
    print("  freshness", m)
for k in ("innov", "xtrends"):
    d = snap.get(k) or {}
    print(k, "fetched_at=", d.get("fetched_at"), "items=", len(d.get("items") or []))
mm = snap.get("matchdoc") or snap.get("matches")
print("match keys present:", [k for k in snap.keys() if "match" in k.lower() or "strat" in k.lower()])
print("tasks_today", snap.get("tasks_today"))