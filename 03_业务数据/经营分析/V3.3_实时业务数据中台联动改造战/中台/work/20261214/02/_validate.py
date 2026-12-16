# -*- coding: utf-8 -*-
import json, io, sys, os
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
BASE = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/02"
d = json.load(open(os.path.join(BASE,"staging_customers.json"),encoding="utf-8"))
keys = {"cust_id","name","tier","amt_wan","orders_n","last_date","silent_days","monthly",
        "avg_amt","median_gap_days","paper_ratio","paper_kinds","top_skus","channels",
        "demand_hypotheses","entry_products","research_conclusion","evidence_level","gaps"}
print("户数:", len(d))
print("缺键:", [x["cust_id"] for x in d if not keys <= set(x)])
print("结论:", dict(Counter(x["research_conclusion"] for x in d)))
for x in d:
    assert x["monthly"], x["cust_id"]
    assert x["demand_hypotheses"], x["cust_id"]
print("月度/假设非空: OK")
# 文件存在性
for f in ["staging_customers.json","02_客户画像_20261214.md"]:
    p=os.path.join(BASE,f); print(f, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else 0)
