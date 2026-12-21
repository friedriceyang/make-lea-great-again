# -*- coding: utf-8 -*-
import json, os
M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
d = json.load(open(os.path.join(M,"data","cust_inq_match_20261218.json"), encoding="utf-8"))
for cname, rec in d["matches"].items():
    prov = rec.get("province") or rec.get("cust_province") or ""
    city = rec.get("city") or ""
    # print any with 湖北/浙江/吉林/北京/黑龙江 or top_l2 办公
    if any(k in (prov+city) for k in ["湖北","浙江","吉林","北京","黑龙江"]) or rec.get("top_l2") == "办公":
        print(cname, "|", prov, "|", city, "|", rec.get("grade"), "|", rec.get("top_l2"), "|", rec.get("match_state"))
print("sample keys", list(next(iter(d["matches"].values())).keys()))
print("sample full", json.dumps(d["matches"]["北京铭邦科技有限公司"], ensure_ascii=False, indent=1)[:1500])