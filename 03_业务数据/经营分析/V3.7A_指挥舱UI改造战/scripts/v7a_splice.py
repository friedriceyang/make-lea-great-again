# -*- coding: utf-8 -*-
import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
base = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
idx = base + r'\index.html'
eng = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.7A_指挥舱UI改造战\scripts\nexus_engine.js'

html = io.open(idx, encoding='utf-8').read()
engine = io.open(eng, encoding='utf-8').read().rstrip() + '\n'

start_marker = '/* ===== V6 能量晶体引擎'
si = html.find(start_marker)
if si < 0:
    print('START NOT FOUND'); sys.exit(1)
# 结束：从 si 起第一个独立的 })(); 行
ei = html.find('})();', si)
if ei < 0:
    print('END NOT FOUND'); sys.exit(1)
ei = html.find('\n', ei) + 1  # 吃掉整行
new_html = html[:si] + engine + html[ei:]
io.open(idx, 'w', encoding='utf-8', newline='\n').write(new_html)
print('replaced bytes:', ei - si, '->', len(engine))
print('old tail ctx:', repr(html[ei-40:ei]))
