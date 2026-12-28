# -*- coding: utf-8 -*-
import os,re,sys
P=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261228\01\pages"
a,b=int(sys.argv[1]),int(sys.argv[2])
keys=re.compile(r'项目编号|项目名称|预算金额|最高限价|采购预算|获取采购文件|获取招标文件|获取询价|获取谈判|获取磋商|报名|截止时间|开启时间|开标时间|提交时间|特定资格|资格要求|中小企业|联合体|联系人|联系电话|联系方式|采购需求|采购标的|数量|交货|交付|服务期|合同履行')
for n in range(a,b+1):
    f=os.path.join(P,f"p{n:02d}.txt")
    if not os.path.exists(f): continue
    lines=open(f,encoding="utf-8").read().splitlines()
    print(f"\n=== p{n:02d} ===")
    cnt=0; seen=set()
    for ln in lines:
        s=ln.strip()
        if len(s)<3 or len(s)>220: continue
        if keys.search(s) and s not in seen:
            seen.add(s); print(s[:200]); cnt+=1
            if cnt>=22: break
