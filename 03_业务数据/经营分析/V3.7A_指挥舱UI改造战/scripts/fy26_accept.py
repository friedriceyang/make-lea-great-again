# -*- coding: utf-8 -*-
import csv, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
recs=[]
with open(os.path.join(OUT,"杨帆_FY26_订单筛选明细.csv"), encoding="utf-8-sig") as fp:
    for r in csv.DictReader(fp):
        r["amt"]=float(r["金额(元)"]); recs.append(r)
pos=[x for x in recs if x["amt"]>=0]; neg=[x for x in recs if x["amt"]<0]
print("CSV 总行数:", len(recs))
print("正向笔数:", len(pos), " 正向金额(万):", round(sum(x['amt'] for x in pos)/10000,2))
print("负向笔数:", len(neg), " 负向金额(万):", round(sum(x['amt'] for x in neg)/10000,2))
print("去重客户:", len({x['客户编码'] for x in recs}))
print("客单价(元):", round(sum(x['amt'] for x in pos)/len(pos),2))
# 对账报告口径
assert len(recs)==2499, "rows mismatch"
assert len(pos)==2486, "pos mismatch"
assert abs(sum(x['amt'] for x in pos)/10000-1251.88)<0.01, "amt mismatch"
print("\n对账通过：与报告总览一致")
