# -*- coding: utf-8 -*-
import json, os, sys, datetime
ZT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
snap = os.path.join(ZT, 'nightcity', 'data', 'snapshot.json')
D = json.load(open(snap, encoding='utf-8'))
fy = json.load(open(os.path.join(ZT, 'nightcity', 'data', 'fy.json'), encoding='utf-8'))
print('meta.generated_at =', D.get('meta', {}).get('generated_at'))
print('snapshot mtime =', datetime.datetime.fromtimestamp(os.path.getmtime(snap)).strftime('%Y-%m-%d %H:%M:%S'))
print('fy =', json.dumps(fy, ensure_ascii=False))
fresh = D.get('freshness', {})
print('stale_count =', fresh.get('stale_count'))
for m in fresh.get('modules', []):
    print(json.dumps(m, ensure_ascii=False))
