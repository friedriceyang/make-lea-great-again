# -*- coding: utf-8 -*-
import re, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data'
t = open(D+r'\data.js', encoding='utf-8').read()
i = t.index('{'); j = t.rindex('}')
s = json.loads(t[i:j+1])
print('含 dash:', 'dash' in s)
print('dash.kpi:', s['dash']['kpi'])
print('monthly 月数:', len(s['dash']['monthly']), 'top_customers:', len(s['dash']['top_customers']))
print('meta:', s['meta']['generated_at'], s['meta']['data_version'])
