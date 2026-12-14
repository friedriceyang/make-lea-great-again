# -*- coding: utf-8 -*-
import re, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data'
def load(p):
    t = open(p, encoding='utf-8').read()
    i = t.index('{'); j = t.rindex('}')
    return json.loads(t[i:j+1])
for tag, fn in [('NEW','data.js'), ('OLD','data.js.bak_v7')]:
    s = load(D+'\\'+fn)
    print('===', tag, '===')
    print('顶层键:', list(s.keys()))
    print('kpi:', s.get('kpi'))
    for k in ['customers','opportunities','series','channels','categories','cards','tasks','alerts','approvals','action_pool']:
        v = s.get(k)
        print(' ', k, len(v) if isinstance(v,list) else type(v).__name__)
    if s.get('customers'):
        print('  customers[0] 键:', list(s['customers'][0].keys()))
