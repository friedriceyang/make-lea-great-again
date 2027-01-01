# -*- coding: utf-8 -*-
import os,re,glob
W = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20270101\01\selected_pages"
KEYS = ["项目编号","采购编号","招标编号","预算金额","预算","最高限价","获取招标文件","获取采购文件","获取谈判文件","获取询价文件","报名","获取时间","文件获取","提交投标文件截止","响应文件提交截止","提交响应文件截止","投标截止","开标时间","开启时间","磋商时间","特定资格","资格要求","采购人","联系人","联系电话","代理机构","项目概况"]
out=[]
for fp in sorted(glob.glob(os.path.join(W,"*.txt")), key=lambda p:int(os.path.basename(p).split('_')[0])):
    t=open(fp,encoding='utf-8').read()
    lines=t.splitlines()
    head="\n".join(lines[:3])
    out.append("="*100+"\n"+os.path.basename(fp)+"\n"+head)
    seen=set()
    for i,l in enumerate(lines):
        if any(k in l for k in KEYS):
            # trim extremely long lines
            s=re.sub(r'\s+',' ',l)
            if len(s)>600: s=s[:600]+"…"
            if s not in seen:
                out.append(s); seen.add(s)
    # empty line
open(os.path.join(os.path.dirname(W),"extracted_fields.txt"),"w",encoding="utf-8").write("\n".join(out))
print("written",len(out))
