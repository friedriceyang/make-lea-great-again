# -*- coding: utf-8 -*-
import json, io, sys, re, ssl, gzip, urllib.request, urllib.error, datetime
sys.stdout.reconfigure(encoding='utf-8')
WORK = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/01'
R=json.load(io.open(WORK+'/verify_raw.json',encoding='utf-8'))
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
def fetch(url,t=20):
    req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9','Accept-Encoding':'gzip'})
    with urllib.request.urlopen(req,timeout=t,context=ctx) as r:
        b=r.read(); enc=r.headers.get('Content-Encoding','')
        if enc=='gzip': b=gzip.decompress(b)
        return r.status,r.geturl(),r.headers.get('Content-Type',''),b,None
def clean(h):
    t=re.sub(r'<script.*?</script>',' ',h,flags=re.S|re.I)
    t=re.sub(r'<style.*?</style>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'&nbsp;',' ',t); t=re.sub(r'\s+',' ',t)
    return t.strip()
DAT=re.compile(r'(20\d{2})[-年/](\d{1,2})[-月/](\d{1,2})[日]?\s*(\d{0,2})[:：时]?(\d{0,2})')
def dates(t):
    out=[]
    for m in DAT.finditer(t):
        y,mo,da,h,mi=m.groups(); h=h or '0'; mi=mi or '0'
        out.append(f"{y}-{int(mo):02d}-{int(da):02d} {int(h):02d}:{int(mi):02d}")
    return sorted(set(out))

for r in R:
    if r['inq_id']=='WEB-20261213-006':
        last=None
        for attempt in range(3):
            try:
                st,final,ct,b,err=fetch(r['source_url']); last=(st,final,ct,b,err)
                if st==200: break
            except Exception as e:
                last=(None,r['source_url'],'',b'',f'{type(e).__name__}: {e}')
        st,final,ct,b,err=last
        r['raw_http_status']=st; r['fetch_error']=err; r['final_url']=final
        if b and st==200:
            m=re.search(r'charset=([\w-]+)',ct or '',re.I); cs=m.group(1) if m else 'utf-8'
            try: h=b.decode(cs)
            except: h=b.decode('utf-8','replace')
            txt=clean(h)
            mt=re.search(r'<title>(.*?)</title>',h,re.S|re.I)
            r['page_title']=re.sub(r'\s+',' ',mt.group(1)).strip() if mt else ''
            r['page_text']=txt; r['page_dates']=dates(txt)
            j=txt.find('博罗县人民医院')
            r['snippet']=(txt[max(0,j-20):j+120] if j>=0 else txt[:120])[:120]
        print('patched', r['inq_id'], 'status', st, 'dates', r['page_dates'], 'snippet', r['snippet'][:60])
json.dump(R, io.open(WORK+'/verify_raw.json','w',encoding='utf-8'), ensure_ascii=False, indent=2)
print('ok')
