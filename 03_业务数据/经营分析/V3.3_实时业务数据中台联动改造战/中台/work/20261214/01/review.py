# -*- coding: utf-8 -*-
import json, io, sys, re, datetime
sys.stdout.reconfigure(encoding='utf-8')
WORK = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/01'
R=json.load(io.open(WORK+'/verify_raw.json',encoding='utf-8'))
def dkey(dl):
    m=re.search(r'(20\d{2})[-年](\d{1,2})[-月](\d{1,2})[日]?\s*(\d{0,2})[:：时]?(\d{0,2})',dl or '')
    if not m: return None
    y,mo,da,h,mi=m.groups(); h=h or '0'; mi=mi or '0'
    return f"{y}-{int(mo):02d}-{int(da):02d} {int(h):02d}:{int(mi):02d}"
for i,e in enumerate(R):
    dk=dkey(e['deadline'])
    pd=e['page_dates']
    match = dk in pd if dk else '待核'
    print('='*100)
    print(f"[{i+1:02d}] {e['inq_id']} HTTP={e['raw_http_status']} err={e.get('fetch_error')}")
    print(f"  台账deadline={e['deadline']}  key={dk}  页面命中={match}")
    print(f"  title(台账): {e['name']}")
    print(f"  title(页面): {e['page_title']}")
    print(f"  页面全部日期: {pd}")
    print(f"  摘录: {e['snippet']}")
