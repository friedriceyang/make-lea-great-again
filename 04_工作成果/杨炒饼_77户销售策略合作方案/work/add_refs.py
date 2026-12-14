# -*- coding: utf-8 -*-
import json, os
W = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work"
p = os.path.join(W, "references.json")
d = json.load(open(p, encoding="utf-8"))
ids = {r["id"] for r in d["references"]}
add = [
    (89, "前两大客户合计184.63万元，占全库26.7%", "120.17+64.46=184.63；184.63/690.52=26.74%"),
    (90, "46户业绩不足5万元（含5户零业绩），占77户的59.7%", "分档计数：<5万46户（含0业绩5户）；46/77=59.7%"),
    (91, "分层户均业绩：A层35.53万、B层10.24万、C层1.59万、D层0.33万", "461.89/13=35.53；184.38/18=10.24；36.64/23=1.59；7.61/23=0.33"),
]
for i, fact, deriv in add:
    if i not in ids:
        d["references"].append({
            "id": i, "fact": fact,
            "sources": [{"source": "客户画像库.csv", "locator": "全表 77 行聚合", "evidence": deriv}],
            "kind": "calculated", "status": "基于源表计算的内部经营口径", "derivation": deriv,
        })
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(d["references"]), d["references"][-1]["id"])
