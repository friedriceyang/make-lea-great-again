# -*- coding: utf-8 -*-
import json, io, pprint
p = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\g3_pull_20261211_raw.json"
d = json.load(io.open(p, encoding="utf-8"))
print("top type:", type(d).__name__)
if isinstance(d, dict):
    print("top keys:", list(d.keys()))
    for k, v in d.items():
        print("---", k, type(v).__name__, (len(v) if hasattr(v, "__len__") else ""))
        if isinstance(v, list) and v:
            pprint.pprint(v[0])
            break
elif isinstance(d, list):
    print("len:", len(d))
    pprint.pprint(d[0])
