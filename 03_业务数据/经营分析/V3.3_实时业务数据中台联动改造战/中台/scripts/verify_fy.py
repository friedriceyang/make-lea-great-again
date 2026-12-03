# -*- coding: utf-8 -*-
import json, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(base, "data", "snapshot.json"), encoding="utf-8"))
print("fy_monthly rows:", len(d["fy_monthly"]))
for m in d["fy_monthly"]:
    print(" ", m["period"], "data" if m["has_data"] else "空", m["cnt"], round(m["amt"], 2))
print("fy_month_customers months:", list(d["fy_month_customers"].keys()))
for p, rows in list(d["fy_month_customers"].items())[:2]:
    print(" ", p, "top3:", [(r["name"], round(r["amt"], 2), r["cnt"]) for r in rows[:3]])
