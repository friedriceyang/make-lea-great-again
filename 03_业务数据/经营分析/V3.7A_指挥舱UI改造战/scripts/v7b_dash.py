# -*- coding: utf-8 -*-
import re, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
D = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data'
t = open(D+r'\data.js.bak_v7', encoding='utf-8').read()
i = t.index('{'); j = t.rindex('}')
s = json.loads(t[i:j+1])
print('dash 类型:', type(s['dash']).__name__)
print(json.dumps(s['dash'], ensure_ascii=False, indent=1)[:3000])
