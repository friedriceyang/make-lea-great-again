# -*- coding: utf-8 -*-
import csv, io, sys, collections, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
recs = []
with open(os.path.join(OUT,"杨帆_FY26_订单筛选明细.csv"), encoding="utf-8-sig") as fp:
    for r in csv.DictReader(fp):
        r["amt"]=float(r["金额(元)"]); r["month"]=r["业务日期"][:7]; recs.append(r)
cust = collections.defaultdict(lambda:{"pos":0.0,"neg":0.0,"rows":0,"name":"","code":"","months":set()})
for x in recs:
    c=cust[x["客户编码"]]; c["rows"]+=1; c["name"]=x["客户名称"]; c["code"]=x["客户编码"]
    c["months"].add(x["month"])
    if x["amt"]>=0: c["pos"]+=x["amt"]
    else: c["neg"]+=x["amt"]
zero_pos=[c for c in cust.values() if c["pos"]==0]
print("客户总数:", len(cust), " 零正向(仅负向/空):", len(zero_pos))
for c in zero_pos:
    print("  零正向:", c["code"], c["name"][:22], "neg", round(c["neg"],2), "rows", c["rows"])
# 有正向且末次<=08
active_silent=[c for c in cust.values() if c["pos"]>0 and max(c["months"])<="2026-08"]
print("\n有正向但末次≤2026-08:", len(active_silent))
for c in sorted(active_silent,key=lambda c:-c["pos"]):
    print("  ", c["code"], c["name"][:22], round(c["pos"]/10000,2),"万", "末次", max(c["months"]), "月数", len(c["months"]))
# 11月数据截止日
nov=[x["业务日期"] for x in recs if x["month"]=="2026-11"]
print("\n11月订单数:", len(nov), "最晚日期:", max(nov) if nov else "-")
