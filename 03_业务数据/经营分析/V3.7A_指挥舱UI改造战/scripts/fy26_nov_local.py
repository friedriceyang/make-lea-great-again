# -*- coding: utf-8 -*-
import csv, io, sys, os, collections, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
recs=[]
with open(os.path.join(OUT,"杨帆_FY26_订单筛选明细.csv"), encoding="utf-8-sig") as fp:
    for r in csv.DictReader(fp):
        r["amt"]=float(r["金额(元)"]); recs.append(r)
nov=[x for x in recs if x["业务日期"].startswith("2026-11")]
pos=[x for x in nov if x["amt"]>=0]; neg=[x for x in nov if x["amt"]<0]
print("本地 11 月总行数:", len(nov))
print("正向笔数:", len(pos), " 正向金额(万):", round(sum(x['amt'] for x in pos)/10000,2))
print("负向笔数:", len(neg), " 负向金额(万):", round(sum(x['amt'] for x in neg)/10000,2))
print("客户数:", len({x['客户编码'] for x in nov}))
# 按单据来源
src=collections.defaultdict(lambda:[0,0.0])
for x in pos:
    src[x["单据来源"]][0]+=1; src[x["单据来源"]][1]+=x["amt"]
print("\n按单据来源(正向):")
for k,v in src.items():
    print(f"  {k}: {v[0]} 笔, {round(v[1]/10000,2)}万")
# 按品类一级
cat=collections.defaultdict(lambda:[0,0.0])
for x in pos:
    cat[x["产品一级"]][0]+=1; cat[x["产品一级"]][1]+=x["amt"]
print("\n按产品一级(正向):")
for k,v in cat.items():
    print(f"  {k}: {v[0]} 笔, {round(v[1]/10000,2)}万")
# 订单号样例
codes=[x["订单编号"] for x in nov]
print("\n订单编号样例:", codes[:5])
print("编号前缀分布:", collections.Counter(c[:4] for c in codes).most_common(8))
# 落盘本地11月明细
with open(os.path.join(OUT,"本地_202611_杨帆明细.csv"),"w",encoding="utf-8-sig",newline="") as fp:
    w=csv.DictWriter(fp, fieldnames=list(nov[0].keys()))
    w.writeheader(); w.writerows(nov)
print("\n已落盘 本地_202611_杨帆明细.csv")
