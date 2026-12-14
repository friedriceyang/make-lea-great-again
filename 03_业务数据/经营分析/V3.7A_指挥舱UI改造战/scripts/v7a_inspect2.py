import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
p = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\snapshot.json'
d = json.load(open(p, encoding='utf-8'))
for key in ['tasks','alerts','opportunities','cards','approvals','action_pool']:
    v = d.get(key)
    if isinstance(v, list):
        print(f'\n=== {key} ({len(v)}) ===')
        if v:
            print('  keys:', list(v[0].keys()))
            for row in v[:4]:
                print('  ', json.dumps(row, ensure_ascii=False)[:220])
    elif isinstance(v, dict):
        print(f'\n=== {key} dict keys ===', list(v.keys())[:20])
# tasks 按角色/状态聚合
tasks = d.get('tasks', [])
if tasks:
    from collections import Counter
    print('\nTASK role counter:', Counter(t.get('role') or t.get('owner_role') or t.get('assignee') for t in tasks))
    print('TASK status counter:', Counter(t.get('status') for t in tasks))
    print('sample task:', json.dumps(tasks[0], ensure_ascii=False)[:300])
