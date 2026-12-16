# -*- coding: utf-8 -*-
import json, io, sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
WORK = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/01'
R=json.load(io.open(WORK+'/staging_tenders.json',encoding='utf-8'))
assert len(R)==21, len(R)
req=['inq_id','name','buyer','province','city','pub','deadline','days_left','budget','cat_key','source_platform','source_url','verify_state','raw_http_status','evidence_snippet','paper_flag','paper_kind','expired','note']
for x in R:
    for k in req: assert k in x, (x['inq_id'],k)
    assert x['raw_http_status'] is not None
    assert x['evidence_snippet']
    assert len(x['evidence_snippet'])<=120
from collections import Counter
print('条数', len(R), Counter(x['verify_state'] for x in R))
print('cat', Counter(x['cat_key'] for x in R))
print('paper_flag=1', sum(x['paper_flag']==1 for x in R))
# md 发布卡字数
md=io.open(WORK+'/01_标讯台账_20261214.md',encoding='utf-8').read()
m=re.search(r'title: (.*)',md); print('title 字数', len(m.group(1)), m.group(1))
m=re.search(r'result: (.*)',md); print('result 字数', len(m.group(1)), m.group(1)[:50])
for f in ['staging_tenders.json','01_标讯台账_20261214.md']:
    p=os.path.join(WORK,f); print(f, os.path.exists(p), os.path.getsize(p), p)
