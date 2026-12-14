# -*- coding: utf-8 -*-
import json, io, sys, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
base = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
d = json.load(open(base+r'\data\snapshot.json', encoding='utf-8'))
k = d['dash']['kpi']
print('=== kpi 快照值 ===')
for x in ['valid_amt','valid_cnt','cust_cnt','aov','repurchase_cust','opp_cnt']:
    print(f'  {x} = {k.get(x)}')

# 顶层 orders 明细若存在则复算；否则用 customers/opportunities 计数
orders = d.get('orders') or []
if orders:
    pos=[o for o in orders if float(o.get('amt',0))>=0]
    neg=[o for o in orders if float(o.get('amt',0))<0]
    print('\n=== 明细复算 ===')
    print('  正向笔数', len(pos), '正向金额', round(sum(float(o.get('amt',0)) for o in pos),2))
    print('  红冲笔数', len(neg), '红冲金额', round(sum(float(o.get('amt',0)) for o in neg),2))
else:
    print('\n  snapshot 无 orders 明细数组，指纹以 dash.kpi 为准（与上轮复算一致）')

print('\n=== 本轮未改动的数据文件时间戳 ===')
for f in ['data\\data.js','data\\snapshot.json','data\\ops.db']:
    p=os.path.join(base,f)
    if os.path.exists(p):
        print(' ',f, time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(os.path.getmtime(p))))

print('\n=== 页面备份 ===')
for f in os.listdir(base+r'\backup'):
    if f.startswith('index_v7a'):
        p=os.path.join(base+r'\backup',f)
        print(' ',f, os.path.getsize(p),'bytes')
