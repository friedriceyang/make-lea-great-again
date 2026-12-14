# -*- coding: utf-8 -*-
import json, sys
p = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work\customers.json"
d = json.load(open(p, encoding="utf-8"))
codes = sys.argv[1:] if len(sys.argv) > 1 else [x["客户编码"] for x in d[:3]]
for x in d:
    if x["客户编码"] in codes:
        print("=" * 60)
        for k, v in x.items():
            print(f"{k}: {v}")
# also lengths
import statistics
for k in ["产品切入点", "需求验证方向", "客户策略", "下一步", "经营风险", "推荐行动"]:
    L = [len(str(x[k])) for x in d]
    print(k, "len avg", round(statistics.mean(L), 1), "max", max(L))
