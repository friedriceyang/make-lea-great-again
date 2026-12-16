# -*- coding: utf-8 -*-
import json, io, sys
sys.stdout.reconfigure(encoding='utf-8')
WORK = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/01'
R=json.load(io.open(WORK+'/staging_tenders.json',encoding='utf-8'))
req=['inq_id','name','buyer','province','city','pub','deadline','days_left','budget','cat_key','source_platform','source_url','verify_state','raw_http_status','evidence_snippet','paper_flag','paper_kind','expired','note']
bad=0
for x in R:
    for k in req:
        if k not in x: print('MISSING',x['inq_id'],k); bad+=1
    if not x['evidence_snippet']: print('EMPTY SNIPPET',x['inq_id']); bad+=1
    if x['raw_http_status'] is None: print('NO HTTP',x['inq_id']); bad+=1
    if len(x['evidence_snippet'])>120: print('SNIPPET>120',x['inq_id']); bad+=1
print('records',len(R),'issues',bad)
from collections import Counter
print(Counter(x['verify_state'] for x in R))
print(Counter(x['cat_key'] for x in R))
print('paper_flag=1:', sum(1 for x in R if x['paper_flag']==1))
# list sorted by days_left for near-deadline
for x in sorted(R,key=lambda r:(r['days_left'] is None, r['days_left'] if r['days_left'] is not None else 9999)):
    print(f"  days_left={x['days_left']} {x['inq_id']} {x['verify_state']} {x['name'][:30]}")
