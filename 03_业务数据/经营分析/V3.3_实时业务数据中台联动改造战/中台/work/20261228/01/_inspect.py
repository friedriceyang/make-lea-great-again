import re,sys,os
P=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261228\01\pages"
for n in [3,13,14,15,16,17,18,22,23,24,25,29,31,32,33]:
    lines=[x.strip() for x in open(os.path.join(P,f"p{n:02d}.txt"),encoding="utf-8").read().splitlines() if x.strip()]
    print(f"\n=== p{n:02d} ===")
    for i,s in enumerate(lines):
        if re.search(r'2026年12月(2[89]|3[01])日|2027年0[12]月|截止|开标|开启|提交时间|报价时间|获取.*时间|响应文件|预算金额|最高限价|数量|采购内容|采购标的|台式计算机|计算机|耗材|配件|纸张|家具',s) and len(s)<200:
            print(s[:190])
