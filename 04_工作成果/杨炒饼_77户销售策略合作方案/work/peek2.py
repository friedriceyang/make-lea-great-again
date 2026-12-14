# -*- coding: utf-8 -*-
import json, collections
p = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work\customers.json"
d = json.load(open(p, encoding="utf-8"))
for k in ["行动时间建议", "需求验证方向", "产品切入点", "客户策略", "经营目标"]:
    c = collections.Counter(x[k] for x in d)
    print("##", k)
    for v, n in c.most_common():
        print(f"  [{n}] {v}")
print("## 零业绩")
print([(x["客户编码"], x["客户名称"], x["历史业绩(万元)"]) for x in d if float(x["历史业绩(万元)"]) == 0])
print("## 红冲")
print([(x["客户编码"], x["交易特征"]) for x in d if "红冲" in x["交易特征"]])
print("## 低可信")
print([(x["客户编码"], x["历史业绩(万元)"]) for x in d if x["判断可信度"] == "低"])
