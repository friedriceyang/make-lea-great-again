# -*- coding: utf-8 -*-
import json, io, sys, os, glob, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = os.path.dirname(os.path.abspath(__file__))

def load(name):
    p = os.path.join(base, name)
    if not os.path.exists(p):
        return []
    return json.load(open(p, encoding="utf-8"))

jw = load("jw_raw.json")
jd = load("jd_raw.json")
print("JW rows:", len(jw), "JD rows:", len(jd))

def pick(rows, keys):
    vals = []
    for r in rows:
        for k in keys:
            v = r.get(k)
            if v:
                vals.append(str(v))
                break
    return vals

jw_times = pick(jw, ["orderTime", "createTime", "order_time", "createdTime"])
jd_times = pick(jd, ["orderTime", "createTime", "order_time", "createdTime"])
print("JW sample keys:", list(jw[0].keys()) if jw else "-")
print("JD sample keys:", list(jd[0].keys()) if jd else "-")
print("JW max time:", max(jw_times) if jw_times else "-")
print("JD max time:", max(jd_times) if jd_times else "-")
