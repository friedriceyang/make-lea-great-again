# -*- coding: utf-8 -*-
import csv, io, sys, json, collections, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
recs = []
with open(os.path.join(OUT,"杨帆_FY26_订单筛选明细.csv"), encoding="utf-8-sig") as fp:
    for r in csv.DictReader(fp):
        r["amt"] = float(r["金额(元)"]); r["month"] = r["业务日期"][:7]
        recs.append(r)
pos = [x for x in recs if x["amt"]>=0]
total = sum(x["amt"] for x in pos)

# 客户聚合
cust = collections.defaultdict(lambda: {"rows":0,"amt":0.0,"months":set(),"code":"","name":""})
for x in pos:
    c = cust[x["客户编码"]]; c["rows"]+=1; c["amt"]+=x["amt"]; c["months"].add(x["month"])
    c["name"]=x["客户名称"]; c["code"]=x["客户编码"]
cl = sorted(cust.values(), key=lambda c:-c["amt"])
print("正向总额(元):", round(total,2), " 万:", round(total/10000,2))
print("客户数:", len(cl))

# 分层
bands = {"≥50万":0,"20-50万":0,"10-20万":0,"<10万":0}
band_amt = {k:0.0 for k in bands}
for c in cl:
    w = c["amt"]/10000
    if w>=50: k="≥50万"
    elif w>=20: k="20-50万"
    elif w>=10: k="10-20万"
    else: k="<10万"
    bands[k]+=1; band_amt[k]+=c["amt"]
print("\n客户分档(户/金额万/金额占比):")
for k in bands:
    print(f"  {k}: {bands[k]} 户, {round(band_amt[k]/10000,2)}万, {round(band_amt[k]/total*100,1)}%")

# 复购
rep = [c for c in cl if c["rows"]>=2]
print("\n复购客户(≥2笔):", len(rep), "户; 单笔客户:", len(cl)-len(rep), "户")

# 集中度
for n in [5,10,20]:
    a = sum(c["amt"] for c in cl[:n])
    print(f"  TOP{n} 金额 {round(a/10000,2)}万, 占比 {round(a/total*100,1)}%")

# 大单 >=10万 单笔
big = [x for x in pos if x["amt"]>=100000]
print("\n单笔≥10万订单:", len(big), "笔, 合计", round(sum(x['amt'] for x in big)/10000,2),"万")
for x in sorted(big,key=lambda y:-y["amt"]):
    print("  ", x["业务日期"], x["客户名称"][:20], round(x["amt"]/10000,2),"万", x["产品二级"])

# 沉默客户: 最后交易 <=2026-08
silent = [c for c in cl if max(c["months"])<="2026-08"]
print("\n最后交易≤2026-08(沉默待激活):", len(silent))
for c in sorted(silent,key=lambda c:c["amt"])[:15]:
    print("  ", c["code"], c["name"][:20], round(c["amt"]/10000,2),"万", "活跃月", len(c["months"]), "末次", max(c["months"]))

# 活跃月份分布
mcount = collections.Counter(len(c["months"]) for c in cl)
print("\n活跃月份数分布(月份数:户数):", dict(sorted(mcount.items())))

# RDC 月度
RDC={"哈市RDC","沈阳RDC","长春RDC"}
print("\nRDC 9月以来月度:")
for r in RDC:
    mm = collections.defaultdict(float)
    for x in pos:
        if x["客户名称"]==r: mm[x["month"]]+=x["amt"]
    print("  ", r, {k:round(v/10000,2) for k,v in sorted(mm.items())})

# 9-11月 vs 4-8月
early = sum(x["amt"] for x in pos if x["month"]<="2026-08")
late = sum(x["amt"] for x in pos if x["month"]>="2026-09")
print("\n4-8月正向(万):", round(early/10000,2), " 9-11月正向(万):", round(late/10000,2))

# 存补充 JSON
extra = {
  "bands": {k:{"cust":bands[k],"amt_wan":round(band_amt[k]/10000,2)} for k in bands},
  "repurchase_cust": len(rep),
  "concentration": {f"TOP{n}": round(sum(c['amt'] for c in cl[:n])/total*100,1) for n in [5,10,20]},
  "big_orders": [{"date":x["业务日期"],"cust":x["客户名称"],"amt_wan":round(x["amt"]/10000,2),"cat":x["产品二级"]} for x in sorted(big,key=lambda y:-y["amt"])],
  "silent": [{"code":c["code"],"name":c["name"],"amt_wan":round(c["amt"]/10000,2),"months":len(c["months"]),"last":max(c["months"])} for c in sorted(silent,key=lambda c:-c["amt"])],
}
json.dump(extra, open(os.path.join(OUT,"fy26_extra.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nsaved extra json")
