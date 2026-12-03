# -*- coding: utf-8 -*-
import json, io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
txt = open(os.path.join(base, "data", "data.js"), encoding="utf-8").read()
m = re.search(r"window\.SNAPSHOT = (\{.*\});\s*$", txt, re.S)
d = json.loads(m.group(1))
print("keys:", [k for k in d.keys()])
print("fy_monthly len:", len(d.get("fy_monthly", [])))
print("fy_month_customers months:", list(d.get("fy_month_customers", {}).keys()))
