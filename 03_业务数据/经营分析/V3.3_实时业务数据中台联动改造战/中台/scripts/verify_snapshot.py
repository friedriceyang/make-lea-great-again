# -*- coding: utf-8 -*-
import json, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(base, "data", "snapshot.json"), encoding="utf-8"))
print("top keys:", list(d.keys()))
dash = d.get("dash", {})
print("dash keys:", list(dash.keys()))
print("dash monthly:", dash.get("monthly"))
print("dash channel:", dash.get("channel"))
print("dash kpi:", dash.get("kpi"))
be = d.get("backend", {})
print("backend basis:", be.get("basis"))
print("backend total:", be.get("total"))
print("backend months:", len(be.get("monthly", [])))
for m in be.get("monthly", []):
    print("  ", m["period"], m["cnt"], round(m["amt"], 2),
          "完", m["finished_cnt"], m["finished_amt"],
          "在途", m["intransit_cnt"], m["intransit_amt"],
          "取消", m["canceled_cnt"], m["canceled_amt"])
print("backend channels:", be.get("channels"))
