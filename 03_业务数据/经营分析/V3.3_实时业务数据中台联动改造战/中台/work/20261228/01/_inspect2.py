import os,re
P=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261228\01\pages"
for n in [3,17,22]:
    lines=[x.strip() for x in open(os.path.join(P,f"p{n:02d}.txt"),encoding="utf-8").read().splitlines() if x.strip()]
    print(f"\n=== p{n:02d} ===")
    for i,s in enumerate(lines):
        if (n==17 and (re.search(r'2027年01月|2026年12月|截止时间|预算金额|最高限价|台式计算机',s) and len(s)<180)) or (n==3 and re.search(r'台式|数量|特定资格|专门面向|联合体|预算|最高限价|采购需求|级|包',s) and len(s)<180) or (n==22 and re.search(r'竞价号|包总限价|LED|平方米|单价限价|数量|报价时间',s) and len(s)<180):
            print(s[:170])
