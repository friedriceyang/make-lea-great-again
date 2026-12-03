#!/usr/bin/env python3
"""把 data/*.json 注入 src/template.html，产出单文件 dist/index.html（零依赖，双击即可打开）。
用法: python3 build.py [--snap data/snapshot.json] [--fy data/fy.json] [--out dist/index.html]"""
import json,argparse,os
ap=argparse.ArgumentParser();ap.add_argument('--snap',default='data/snapshot.json');ap.add_argument('--fy',default='data/fy.json');ap.add_argument('--out',default='dist/index.html');a=ap.parse_args()
j=lambda p:json.dumps(json.load(open(p,encoding='utf-8')),ensure_ascii=False,separators=(',',':'))
t=open('src/template.html',encoding='utf-8').read()
for k in ('__D__','__FY__','__MAP__'):assert k in t,'模板缺少占位符 '+k
t=t.replace('__D__',j(a.snap)).replace('__FY__',j(a.fy)).replace('__MAP__',j('src/china-map.json'))
os.makedirs(os.path.dirname(a.out) or '.',exist_ok=True);open(a.out,'w',encoding='utf-8').write(t);print('built',a.out,len(t),'bytes')
