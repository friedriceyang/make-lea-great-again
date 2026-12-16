# -*- coding: utf-8 -*-
import json, io, sys, re, ssl, gzip, datetime, os
import urllib.request, urllib.error
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台'
WORK = BASE + '/work/20261214/01'
d = json.load(io.open(BASE+'/data/inquiry_collect_20261214.json', encoding='utf-8'))
web = d['web_collected']

ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA=('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')
BASELINE = datetime.date(2026,12,14)

def fetch(url, timeout=20):
    req=urllib.request.Request(url, headers={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9',
        'Accept':'text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8','Accept-Encoding':'gzip, deflate'})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            b=r.read(); enc=r.headers.get('Content-Encoding','')
            if enc=='gzip': b=gzip.decompress(b)
            return r.status, r.geturl(), r.headers.get('Content-Type',''), b, None
    except urllib.error.HTTPError as e:
        return e.code, url, '', b'', str(e)
    except Exception as e:
        return None, url, '', b'', f'{type(e).__name__}: {e}'

def decode(b, ct):
    m=re.search(r'charset=([\w-]+)',ct or '',re.I); cs=m.group(1) if m else None
    for c in ([cs] if cs else [])+['utf-8','gbk','gb2312','latin1']:
        if not c: continue
        try: return b.decode(c)
        except Exception: pass
    return b.decode('utf-8',errors='replace')

def clean_html(html):
    t=re.sub(r'<script.*?</script>',' ',html,flags=re.S|re.I)
    t=re.sub(r'<style.*?</style>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<[^>]+>',' ',t)
    t=re.sub(r'&nbsp;',' ',t); t=re.sub(r'&[a-z]+;',' ',t)
    return re.sub(r'\s+',' ',t).strip()

def page_title(html):
    m=re.search(r'<title>(.*?)</title>',html,re.S|re.I)
    if m: return re.sub(r'\s+',' ',m.group(1)).strip()
    m=re.search(r'json\.noticeTitle\s*=\s*"([^"]*)"',html)
    if m: return m.group(1)
    return ''

DATE_PAT = re.compile(r'(20\d{2})[-年](\d{1,2})[-月](\d{1,2})[日]?\s*(\d{0,2})[:：时]?(\d{0,2})')
def norm_dates(text):
    out=[]
    for m in DATE_PAT.finditer(text):
        y,mo,da,h,mi=m.groups()
        h=h or '0'; mi=mi or '0'
        out.append(f"{y}-{int(mo):02d}-{int(da):02d} {int(h):02d}:{int(mi):02d}")
    return sorted(set(out))

def deadline_key(dl):
    if not dl: return None
    m=DATE_PAT.search(dl)
    if not m: return None
    y,mo,da,h,mi=m.groups(); h=h or '0'; mi=mi or '0'
    return f"{y}-{int(mo):02d}-{int(da):02d} {int(h):02d}:{int(mi):02d}"

def keywords(name):
    s=re.sub(r'[（(].*?[)）]','',name)
    parts=re.split(r'[\s，,、/·\-:：]+', s)
    return [p for p in parts if len(p)>=3]

def extract_pdf_text(b):
    try:
        from pypdf import PdfReader
        import io as _io
        r=PdfReader(_io.BytesIO(b))
        txt=[]
        for pg in r.pages[:12]:
            txt.append(pg.extract_text() or '')
        return re.sub(r'\s+',' ',' '.join(txt)).strip()
    except Exception as e:
        return f'__PDFERR__ {type(e).__name__}: {e}'

results=[]
for i,e in enumerate(web):
    url=e['source_url']
    st,final,ct,b,err=fetch(url)
    rec=dict(e)
    rec['raw_http_status']=st
    rec['fetch_error']=err
    rec['final_url']=final
    rec['page_title']=''
    rec['page_text']=''
    rec['page_dates']=[]
    rec['snippet']=''
    rec['pdf_text']=''
    if b:
        is_pdf = ('pdf' in ct.lower()) or url.lower().endswith('.pdf')
        if is_pdf:
            txt=extract_pdf_text(b)
            rec['pdf_text']=txt[:500]
            rec['page_text']=txt
            rec['page_dates']=norm_dates(txt)
            if txt and not txt.startswith('__PDFERR__'):
                rec['page_title']=txt[:60]
        else:
            html=decode(b,ct)
            rec['page_title']=page_title(html)
            txt=clean_html(html)
            rec['page_text']=txt
            rec['page_dates']=norm_dates(txt)
        # snippet: locate distinctive keyword
        kws=keywords(e['name'])
        snip=''
        for kw in kws:
            j=rec['page_text'].find(kw)
            if j>=0:
                snip=rec['page_text'][max(0,j-20):j+120]
                break
        if not snip:
            snip=rec['page_text'][:120]
        rec['snippet']=snip[:120]
    results.append(rec)
    print(f"[{i+1:02d}] {e['inq_id']} HTTP={st} title={rec['page_title'][:50]} dates={rec['page_dates'][:4]}")

json.dump(results, io.open(WORK+'/verify_raw.json','w',encoding='utf-8'), ensure_ascii=False, indent=2)
print('\nsaved verify_raw.json')
