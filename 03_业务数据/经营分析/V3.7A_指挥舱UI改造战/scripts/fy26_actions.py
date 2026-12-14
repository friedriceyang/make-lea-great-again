# -*- coding: utf-8 -*-
import csv, io, sys, json, os, datetime, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
src = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130\杨帆_FY26_订单筛选明细.csv"
out_dir = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"

rows=[]
with open(src, encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f):
        try:
            amt=float(r['金额(元)'])
        except:
            amt=0.0
        r['_amt']=amt
        rows.append(r)

# 正向 vs 负向
pos=[r for r in rows if r['_amt']>=0]
neg=[r for r in rows if r['_amt']<0]

by=collections.defaultdict(lambda: {'amt':0.0,'cnt':0,'cats':collections.Counter(),'months':set(),'last':'','orders':0})
for r in pos:
    k=r['客户编码']; n=by[k]
    n['name']=r['客户名称']; n['amt']+=r['_amt']; n['cnt']+=1
    n['cats'][r['产品二级']]+=1
    n['months'].add(r['业务日期'][:7])
    if r['业务日期']>n['last']: n['last']=r['业务日期']

cust=[]
for k,n in by.items():
    cust.append({'code':k,'name':n['name'],'amt_wan':round(n['amt']/10000,2),'cnt':n['cnt'],
        'cats':dict(n['cats']),'months':sorted(n['months']),'month_n':len(n['months']),
        'last':n['last'],'avg':round(n['amt']/n['cnt'],2) if n['cnt'] else 0})
cust.sort(key=lambda x:-x['amt_wan'])

def band(w):
    if w>=50: return 'A'
    if w>=20: return 'B'
    if w>=10: return 'C'
    return 'D'

for c in cust: c['band']=band(c['amt_wan'])

head=[c for c in cust if c['band'] in ('A','B')]
silent=[c for c in cust if c['last']<='2026-08']

# 沉默分层
def silent_tier(c):
    if c['amt_wan']>=5 or c['month_n']>=2:
        return '优先复盘'
    if c['amt_wan']>=1:
        return '观察'
    return '暂不投入'
for c in silent: c['tier']=silent_tier(c)

res={'head':head,'silent':silent,
     'neg_customers':[{ 'name':r['客户名称'],'amt':round(r['_amt'],2),'order':r['订单编号'],'date':r['业务日期']} for r in neg]}
with open(os.path.join(out_dir,'fy26_actions.json'),'w',encoding='utf-8') as f:
    json.dump(res,f,ensure_ascii=False,indent=2)

print("头部 A/B 档户数:", len(head))
for c in head:
    print(f"[{c['band']}] {c['name'][:22]:22} {c['amt_wan']:7.2f}万 {c['cnt']:3}笔 活跃{c['month_n']}月 末次{c['last']} 品类{list(c['cats'].keys())}")
print("\n沉默户:", len(silent))
t=collections.Counter(c['tier'] for c in silent)
print("分层:", dict(t))
