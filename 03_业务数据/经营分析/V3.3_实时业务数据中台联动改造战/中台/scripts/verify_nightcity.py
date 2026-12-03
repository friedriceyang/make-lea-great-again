import json, io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
NC = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\nightcity'
html = open(NC + r'\dist\index.html', encoding='utf-8').read()

print('size', len(html))
for ph in ('__D__', '__FY__', '__MAP__'):
    print('placeholder', ph, 'left:', ph in html)

# 手机号 / 联系人字段泄露检查
phones = re.findall(r'1[3-9]\d{9}', html)
print('phone-like matches:', len(phones), phones[:3])
for fld in ('"contact"', '"phone"', '联系人', '联系电话'):
    print('field', fld, 'present:', fld in html)

# 解析数据源 JSON（内嵌同源，build.py 注入）
D = json.load(open(NC + r'\data\snapshot.json', encoding='utf-8'))
FY = json.load(open(NC + r'\data\fy.json', encoding='utf-8'))
print('D keys:', len(D), 'cust', len(D['cust']), 'feed', len(D['feed']),
      'roles', list(D['roles'].keys()))
print('feed[0]', json.dumps(D['feed'][0], ensure_ascii=False))
print('kpi', json.dumps(D['kpi'], ensure_ascii=False))
print('FY positive', FY['positive'], 'negative', FY['negative'],
      'net', FY['net'], 'negRows', FY['negativeRows'], 'cust', FY['customerCount'])
print('months', [(x['key'], x['status'], x['customerCount']) for x in FY['months']])
# feed 内严禁出现联系人/电话键
assert all('contact' not in f and 'phone' not in f for f in D['feed'])
