import os,re
P=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261228\01\pages"
for n in [20,22]:
    lines=[x.strip() for x in open(os.path.join(P,f"p{n:02d}.txt"),encoding="utf-8").read().splitlines() if x.strip()]
    print(f"\n=== p{n:02d} ===")
    for i,s in enumerate(lines):
        if (n==20 and re.search(r'2026年12月|2027年|截止|响应|预算|最高限价|数量|耗材|纸',s) and len(s)<180) or (n==22 and re.search(r'2026-12-31|包总限价|总限价|单价|平方米|预算|￥|万元',s) and len(s)<180):
            print(s[:170])
