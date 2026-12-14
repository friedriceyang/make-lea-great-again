# -*- coding: utf-8 -*-
import json, io, sys
from collections import defaultdict, Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
p = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\snapshot.json'
d = json.load(open(p, encoding='utf-8'))
by = defaultdict(list)
for t in d['tasks']:
    by[t['role']].append(t['status'])
for r in ['00杨炒饭','01杨炒面','02杨炒粉','03杨炒饼','04杨炒蛋','05杨炒锅','06杨炒勺']:
    print(r, dict(Counter(by[r])))
print('\n阻断/进行中明细:')
for t in d['tasks']:
    if t['status'] in ('阻断-待授权','进行中'):
        print(' ', t['task_id'], t['role'], t['status'], '|', t['title'][:30])
