#!/usr/bin/env python3
"""脱敏工具：把真实 snapshot.json / fy.json 变成可公开分享的演示数据。
用法: python3 tools/anonymize.py --snap 真实snapshot.json --fy 真实fy.json --out data/
- 客户名 → 示例客户-001…（两个文件内同名客户映射一致）
- 金额按固定随机种子上下浮动 ±25%（比例结构保留，绝对值不再真实）
- 告警/日志文本中的客户名与人名一并替换
- 标讯项目名/采购单位 → 示例标讯-N / 示例采购单位-N；客户编码清空
"""
import json,random,argparse,os
ap=argparse.ArgumentParser();ap.add_argument('--snap',required=True);ap.add_argument('--fy',required=True);ap.add_argument('--out',default='data');ap.add_argument('--seed',type=int,default=37)
a=ap.parse_args();random.seed(a.seed)
S=json.load(open(a.snap));F=json.load(open(a.fy))
names={}
def nm(n):
    if n not in names:names[n]='示例客户-%03d'%(len(names)+1)
    return names[n]
fac=lambda:random.uniform(.75,1.25)
for c in S['cust']:
    k=fac();c['n']=nm(c['n']);c['a']=round(c['a']*k,2)
S['kpi']['valid_amt']=round(sum(c['a'] for c in S['cust'])*1e4,2)
for m in S['monthly']+S['v37m']:
    k=fac();m['amt']=round(m['amt']*k,2)
    if 'aov' in m:m['aov']=round(m['amt']/max(1,m['cnt']),2)
import re
real=sorted(names,key=len,reverse=True)
def scrub(t):
    for n in real:t=t.replace(n,names[n])
    return re.sub(r'杨帆','负责人甲',t)
for x in S.get('alerts',[]):x['t']=scrub(x['t']);x['o']=scrub(x['o'])
for x in S.get('log',[]):x['t']=scrub(x.get('t',''))
for i,x in enumerate(S['feed']):
    x['n']='示例标讯-%d'%(i+1);x['b']='示例采购单位-%d'%(i+1);x['bg']=round(x['bg']*fac(),2)
for m in F['months']:
    k=fac()
    if m.get('positive'):m['positive']=round(m['positive']*k,2)
    for p in m['products']:p['value']=round(p['value']*k,2)
    m['negative']=round(m['negative']*k,2)
    for c in m['customers']:
        c['n']=nm(c['n']);c['v']=round(c['v']*k,2)
        c['pr']=[[l,round(v*k,2)] for l,v in c['pr']]
F['positive']=round(sum(m['positive'] or 0 for m in F['months']),2)
F['negative']=round(sum(m['negative'] or 0 for m in F['months']),2);F['net']=round(F['positive']+F['negative'],2)
os.makedirs(a.out,exist_ok=True)
json.dump(S,open(os.path.join(a.out,'snapshot.json'),'w'),ensure_ascii=False,indent=1)
json.dump(F,open(os.path.join(a.out,'fy.json'),'w'),ensure_ascii=False,indent=1)
print('done ->',a.out,len(names),'customers anonymized')
