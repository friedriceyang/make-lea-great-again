import json, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
snap = json.load(open(os.path.join(ZT, "data", "snapshot.json"), encoding="utf-8"))
fy = json.load(open(os.path.join(ZT, "nightcity", "data", "fy.json"), encoding="utf-8"))
print("meta", snap.get("meta"))
print("backend.total", snap["backend"]["total"])
print("kpi", snap.get("kpi"))
dec = next(m for m in fy.get("months", []) if m.get("key") == "2026-12")
print("fy dec", dec)
print("fy top", {k: fy[k] for k in ("positive", "negative", "net", "customerCount") if k in fy})
print("fy months count", len(fy.get("months", [])))
