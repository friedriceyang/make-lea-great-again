# -*- coding: utf-8 -*-
import json
p = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\snapshot.json"
d = json.load(open(p, encoding="utf-8"))
print("top keys:", list(d.keys()))
dash = d.get("dash", {})
print("dash keys:", list(dash.keys()))
print("kpi:", json.dumps(dash.get("kpi", {}), ensure_ascii=False, indent=1)[:800])
mon = dash.get("monthly", [])
print("monthly n:", len(mon))
if mon: print("monthly[0]:", json.dumps(mon[0], ensure_ascii=False))
if mon: print("monthly[-1]:", json.dumps(mon[-1], ensure_ascii=False))
print("meta:", json.dumps(d.get("meta", {}), ensure_ascii=False)[:400])
