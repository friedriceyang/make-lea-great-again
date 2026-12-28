# -*- coding: utf-8 -*-
import os,re,sys,json
P=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261228\01\pages"
idx=json.load(open(os.path.join(P,"fetch_index.json"),encoding="utf-8"))
a,b=int(sys.argv[1]),int(sys.argv[2])
dt=re.compile(r'20(?:26|27)年\d{1,2}月\d{1,2}日\s*\d{1,2}[时:：]\d{1,2}分?(?:\d{1,2}秒)?')
for n in range(a,b+1):
    pid=f"p{n:02d}"; lines=[x.strip() for x in open(os.path.join(P,pid+".txt"),encoding="utf-8").read().splitlines() if x.strip()]
    print(f"\n=== {pid} | {idx[pid]['time']} | {idx[pid].get('region','')} | {idx[pid].get('buyer','') or idx[pid]['title']} ===")
    # project no / name / budget
    for i,s in enumerate(lines):
        if re.search(r'项目编号\s*[：:]',s) or ('项目编号' in s and i+1<len(lines) and len(s)<12):
            print("NO:",s, (lines[i+1] if len(s)<12 and i+1<len(lines) else ""))
            break
    for i,s in enumerate(lines):
        if s in ('预算金额','预算金额：','预算金额（元）：','预算金额（元）:') or re.match(r'^预算金额[：:]',s):
            print("BUD:",s, lines[i+1] if len(s)<12 else "")
        if re.search(r'最高限价',s) and len(s)<120:
            print("MAX:",s, lines[i+1] if (len(s)<15 and i+1<len(lines)) else "")
    for i,s in enumerate(lines):
        if re.search(r'获取(采购|招标|询价|谈判|磋商)文件时间|获取文件时间',s):
            print("ACQ:",s, lines[i+1] if i+1<len(lines) and len(s)<18 else "")
            break
    # dates with context
    seen=set(); c=0
    for i,s in enumerate(lines):
        for m in dt.finditer(s):
            prev=lines[i-1] if i else ""; seg=(prev[-40:]+" | " if len(prev)<80 and re.search(r'截止|开启|开标|获取|递交|提交|报名|时间',prev) else "")+s[:140]
            if seg not in seen:
                seen.add(seg); print("DATE:",seg); c+=1
            if c>=6: break
        if c>=6: break
    # qualification
    qc=0
    for s in lines:
        if re.search(r'专门面向中小企业|不专门面向|不接受联合体|接受联合体|特定资格要求|资格承诺制|出版物经营许可证|信用记录',s) and len(s)<220:
            print("QUAL:",s[:200]); qc+=1
            if qc>=4: break
    # contact
    for i,s in enumerate(lines):
        if s in ('项目联系人','项目联系电话','采购单位联系方式','联系人：','联系电话：','联系人','联系电话'):
            nxt=lines[i+1] if i+1<len(lines) else ""
            if len(nxt)<60: print("CONT:",s,nxt)
    # content
    for i,s in enumerate(lines):
        if re.search(r'^采购内容[：:]|^采购标的$|^采购需求[：:]',s):
            print("ITEM:",s, lines[i+1][:120] if len(s)<10 and i+1<len(lines) else "")
            break
