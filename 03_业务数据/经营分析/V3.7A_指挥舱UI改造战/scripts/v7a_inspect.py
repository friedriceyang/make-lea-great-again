import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
p = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\snapshot.json'
d = json.load(open(p, encoding='utf-8'))
print('TOP KEYS:', list(d.keys()))
dash = d.get('dash', {})
print('DASH KEYS:', list(dash.keys()))
print('\n=== kpi ===')
for k,v in dash.get('kpi', {}).items():
    print(f'  {k} = {v}')
print('\n=== monthly[0] ===')
m = dash.get('monthly', [])
print('  count=', len(m))
if m: print('  sample=', json.dumps(m[0], ensure_ascii=False))
for key in ['channel','category','top_customers','cust_tier','task_role','task_status','opp_stage','alert_type','alert_status','match_level','pool_priority','v37_level']:
    v = dash.get(key)
    if isinstance(v, list):
        print(f'\n=== {key} ({len(v)}) ===')
        for row in v[:6]:
            print('  ', json.dumps(row, ensure_ascii=False)[:160])
    elif isinstance(v, dict):
        print(f'\n=== {key} dict ===', json.dumps(v, ensure_ascii=False)[:300])
# 探测是否有 today / delta / 当日 / 今日 字段
def walk(o, path=''):
    if isinstance(o, dict):
        for k,vv in o.items():
            if any(t in k.lower() for t in ['today','delta','today_','_today','daily','new_']):
                print('  FIELD', path+'/'+k, '=', str(vv)[:80])
            walk(vv, path+'/'+k)
    elif isinstance(o, list) and o and isinstance(o[0], dict):
        walk(o[0], path+'[0]')
walk(d)
print('\n=== meta ===')
print(json.dumps(d.get('meta', d.get('data_meta', {})), ensure_ascii=False)[:500])
