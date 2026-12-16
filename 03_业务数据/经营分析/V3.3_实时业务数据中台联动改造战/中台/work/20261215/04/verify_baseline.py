# -*- coding: utf-8 -*-
import json, io
p = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\04\raw\db_baseline_ref_20261215.json"
d = json.load(io.open(p, encoding="utf-8"))
s = d["summary"]
print("intransit", s["intransit_baseline_cnt"], s["intransit_baseline_amt"])
print("d11", s["d11_cnt"], s["d11_amt"])
print("rows", len(d["intransit"]), len(d["d11"]))
assert len(d["intransit"]) == 92
assert len(d["d11"]) == s["d11_cnt"] == 13
print("OK")
