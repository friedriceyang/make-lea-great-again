# -*- coding: utf-8 -*-
import csv, io, sys, os, collections, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
recs=[]
with open(os.path.join(OUT,"杨帆_FY26_订单筛选明细.csv"), encoding="utf-8-sig") as fp:
    for r in csv.DictReader(fp):
        r["amt"]=float(r["金额(元)"]); r["month"]=r["业务日期"][:7]; recs.append(r)
pos=[x for x in recs if x["amt"]>=0]

# 客户聚合
cust=collections.defaultdict(lambda:{"rows":0,"amt":0.0,"months":set(),"name":"","l2":collections.Counter(),"l1":collections.Counter()})
for x in pos:
    c=cust[x["客户编码"]]; c["rows"]+=1; c["amt"]+=x["amt"]; c["months"].add(x["month"])
    c["name"]=x["客户名称"]; c["l2"][x["产品二级"]]+=1; c["l1"][x["产品一级"]]+=1
cl=list(cust.values())
n=len(cl)
rep=[c for c in cl if c["rows"]>=2]
single=[c for c in cl if c["rows"]==1]
print("客户数:",n," 复购户(≥2笔):",len(rep)," 单笔户:",len(single))
print("复购客户占比: %.1f%%" % (len(rep)/n*100))

# 复购次数分布
buckets={"1笔":0,"2-5笔":0,"6-20笔":0,"20笔以上":0}
for c in cl:
    r=c["rows"]
    if r==1: buckets["1笔"]+=1
    elif r<=5: buckets["2-5笔"]+=1
    elif r<=20: buckets["6-20笔"]+=1
    else: buckets["20笔以上"]+=1
print("\n复购次数分布:",buckets)

# 分档复购
def band(w):
    if w>=50: return "A≥50万"
    if w>=20: return "B20-50万"
    if w>=10: return "C10-20万"
    return "D<10万"
band_stat=collections.defaultdict(lambda:[0,0])
for c in cl:
    b=band(c["amt"]/10000); band_stat[b][0]+=1
    if c["rows"]>=2: band_stat[b][1]+=1
print("\n分档复购率:")
for b in ["A≥50万","B20-50万","C10-20万","D<10万"]:
    t,r=band_stat[b]; print(f"  {b}: {r}/{t} = {r/t*100:.0f}%" if t else f"  {b}: -")

# 品类复购客户数
l2_cust=collections.defaultdict(set); l2_amt=collections.Counter(); l2_rows=collections.Counter()
for x in pos:
    l2_cust[x["产品二级"]].add(x["客户编码"]); l2_amt[x["产品二级"]]+=x["amt"]; l2_rows[x["产品二级"]]+=1
print("\n二级品类(金额万/笔数/覆盖客户数):")
for k,v in l2_amt.most_common():
    print(f"  {k}: {v/10000:.2f}万 / {l2_rows[k]}笔 / {len(l2_cust[k])}户")

# 月度
mon=collections.defaultdict(lambda:[0,0.0])
for x in pos:
    mon[x["month"]][0]+=1; mon[x["month"]][1]+=x["amt"]
print("\n月度(笔/万元):")
for k in sorted(mon): print(f"  {k}: {mon[k][0]} / {mon[k][1]/10000:.2f}")

# 近三月基线
last3=["2026-09","2026-10","2026-11"]
a3=sum(mon[m][1] for m in last3); c3=sum(mon[m][0] for m in last3)
print("\n近三月合计: %.2f万 / %d笔, 月均 %.2f万 / %.0f笔" % (a3/10000,c3,a3/3/10000,c3/3))
# 9+10 完整两月均值
a910=mon["2026-09"][1]+mon["2026-10"][1]; c910=mon["2026-09"][0]+mon["2026-10"][0]
print("9-10月完整两月: %.2f万 / %d笔, 月均 %.2f万 / %.0f笔" % (a910/10000,c910,a910/2/10000,c910/2))

# 客户画像 TOP 品类（金额前15户）
top=sorted(cl,key=lambda c:-c["amt"])[:15]
print("\nTOP15 客户画像:")
for c in top:
    top2=c["l2"].most_common(2)
    print(f"  {c['name'][:18]} | {c['amt']/10000:.1f}万 {c['rows']}笔 月数{len(c['months'])} | 常购: {top2}")

# 存 JSON
out={
 "cust_total":n, "repurchase_cust":len(rep), "single_cust":len(single),
 "repurchase_ratio":round(len(rep)/n*100,1),
 "repurchase_buckets":buckets,
 "band_repurchase":{b:{"total":band_stat[b][0],"rep":band_stat[b][1]} for b in band_stat},
 "l2":{k:{"amt_wan":round(v/10000,2),"rows":l2_rows[k],"cust":len(l2_cust[k])} for k,v in l2_amt.items()},
 "monthly":{m:{"rows":mon[m][0],"amt_wan":round(mon[m][1]/10000,2)} for m in mon},
 "last3_avg_wan":round(a3/3/10000,2), "last3_avg_rows":round(c3/3),
 "sep_oct_avg_wan":round(a910/2/10000,2), "sep_oct_avg_rows":round(c910/2),
}
json.dump(out, open(os.path.join(OUT,"fy26_repurchase.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nsaved fy26_repurchase.json")
