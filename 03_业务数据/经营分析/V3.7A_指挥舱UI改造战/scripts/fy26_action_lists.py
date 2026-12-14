# -*- coding: utf-8 -*-
import csv, io, sys, json, os, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
out_dir = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
act=json.load(open(os.path.join(out_dir,'fy26_actions.json'),encoding='utf-8'))
extra=json.load(open(os.path.join(out_dir,'fy26_extra.json'),encoding='utf-8'))

head=act['head']
silent=extra['silent']

def is_silent(c): return c['last']<='2026-08'

# T-01 头部清单
lines=["# 头部 A/B 档 17 户 · 复购加固内部清单（T-20261130-01）","",
"**口径**：FY26 明细正向成交；金额万元/笔数；末次日期为内部台账；本清单为内部研究草稿，未授权不外联、不报价、不承诺供货。","",
"## 一、活跃头部（末次 2026-09 及以后，复购加固优先）","",
"| 档位 | 客户 | 金额(万) | 笔数 | 活跃月 | 末次 | 主营品类 | 内部动作建议 |","|---|---|---|---|---|---|---|---|"]
for c in head:
    if is_silent(c): continue
    cats='、'.join(f"{k}×{v}" for k,v in c['cats'].items())
    if c['band']=='A':
        act_txt='梳理近三月采购节奏与品类缺口；内部回访要点待授权；交叉品类仅做需求试探'
    else:
        act_txt='跟踪复购频次与客单；品类缺口内部记录；续采周期待核实'
    lines.append(f"| {c['band']} | {c['name']} | {c['amt_wan']} | {c['cnt']} | {c['month_n']} | {c['last']} | {cats} | {act_txt} |")

lines+=["","## 二、已沉默头部（末次 ≤2026-08，转背景核实，暂不接触）","",
"| 档位 | 客户 | 金额(万) | 笔数 | 活跃月 | 末次 | 主营品类 | 处置 |","|---|---|---|---|---|---|---|---|"]
for c in head:
    if not is_silent(c): continue
    cats='、'.join(f"{k}×{v}" for k,v in c['cats'].items())
    lines.append(f"| {c['band']} | {c['name']} | {c['amt_wan']} | {c['cnt']} | {c['month_n']} | {c['last']} | {cats} | 转 T-02 背景核实；主体/需求未证实前不报价、不承诺供货 |")

lines+=["","> 备注：RDC 为仓配型客户（哈市/沈阳/长春），按渠道节点管理；金额与笔数为 9 月以来口径。"]
open(os.path.join(out_dir,'T01_头部17户复购加固清单_20261130.md'),'w',encoding='utf-8').write('\n'.join(lines))

# T-04 沉默分层
def tier(s):
    if s['amt_wan']>=5: return '优先复盘'
    if s['months']>=2 and s['amt_wan']>=1: return '优先复盘'
    if s['amt_wan']>=1: return '观察'
    if s['months']>=2: return '观察'
    return '暂不投入'
for s in silent: s['tier']=tier(s)
order={'优先复盘':0,'观察':1,'暂不投入':2}
silent.sort(key=lambda s:(order[s['tier']],-s['amt_wan']))

L=["# 沉默户分层激活清单（T-20261130-04）","",
"**口径**：末次交易 ≤2026-08 的客户，共 29 户；金额为 FY26 正向累计；本清单为内部研究，激活外联须单独授权。",""]
for t in ['优先复盘','观察','暂不投入']:
    grp=[s for s in silent if s['tier']==t]
    L+=["",f"## {t}（{len(grp)} 户）","",
"| 客户 | 编码 | 金额(万) | 活跃月 | 末次 | 处置理由 |","|---|---|---|---|---|---|"]
    for s in grp:
        reason={'优先复盘':'有体量或多次采购，先复盘流失/中断原因再决定是否激活',
                '观察':'小额或单次，列入观察池，不优先投入资源',
                '暂不投入':'金额≈0或单次，暂不主动激活，保留台账'}[t]
        L.append(f"| {s['name']} | {s['code']} | {s['amt_wan']} | {s['months']} | {s['last']} | {reason} |")
open(os.path.join(out_dir,'T04_沉默户分层激活清单_20261130.md'),'w',encoding='utf-8').write('\n'.join(L))

tc=collections.Counter(s['tier'] for s in silent)
print("T-01 清单已写；T-04 沉默分层:",dict(tc),"共",len(silent),"户")
for t in ['优先复盘','观察','暂不投入']:
    for s in [x for x in silent if x['tier']==t]:
        print(f"  [{t}] {s['name'][:20]:20} {s['amt_wan']}万 {s['months']}月 末次{s['last']}")
