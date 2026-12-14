# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, os
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
OUT = r"D:\makeleagreatagain\03_业务数据\订单交付\20261130_杨炒蛋履约风险专项"
TODAY = pd.Timestamp("2026-11-28")
o = pd.read_csv(os.path.join(BASE,"fact_order.csv"), encoding="utf-8-sig", dtype=str)
cu = pd.read_csv(os.path.join(BASE,"dim_customer.csv"), encoding="utf-8-sig", dtype=str)
o["amt"]=pd.to_numeric(o.order_amt,errors="coerce").fillna(0)
o["order_dt"]=pd.to_datetime(o.order_date,errors="coerce")
o["age"]=(TODAY-o.order_dt).dt.days
o=o.merge(cu[["cust_id","cust_name","province","city"]],on="cust_id",how="left")
log=[]
def p(*a): log.append(" ".join(str(x) for x in a))

prio={"已签收":0,"在途":1,"待发货":2,"待核实":3,"已取消":4}
o["prio"]=o.deliver_status.map(prio).fillna(9)
ded=o.sort_values(["prio","amt"],ascending=[True,False]).drop_duplicates(["platform_channel","order_no_platform"],keep="first")
p("===== 去重前后 =====")
p("原始", len(o), "单", round(o.amt.sum(),2))
p("去重", len(ded), "单", round(ded.amt.sum(),2))
p("重复/镜像单", len(o)-len(ded), "单", round(o.amt.sum()-ded.amt.sum(),2), "元")
p("\n去重后状态：")
p(ded.groupby("deliver_status").agg(单数=("order_id","count"),金额=("amt","sum")).round(2).to_string())
p("\n去重后取消率(单)", f"{(ded.deliver_status=='已取消').mean():.2%}", "金额占比", f"{ded[ded.deliver_status=='已取消'].amt.sum()/ded.amt.sum():.2%}")
p("\n去重后在途账龄：")
it=ded[ded.deliver_status=="在途"]
p(pd.cut(it.age,bins=[-1,7,30,90,365,99999],labels=["≤7天","8-30天","31-90天","91-365天",">365天"]).value_counts().sort_index().to_string())
p("去重在途合计",len(it),round(it.amt.sum(),2))
p("去重后>30天在途", (it.age>30).sum(), round(it[it.age>30].amt.sum(),2))

# 需盯办清单
watch=[]
def add(cat,df,note):
    for _,r in df.iterrows():
        watch.append({"风险类别":cat,"订单号":r.order_id,"平台":r.platform_channel,"平台单号":r.order_no_platform,
                      "客户":r.cust_name,"省份":r.province,"下单日":r.order_date,"账龄(天)":r.age,
                      "金额":round(r.amt,2),"状态":r.deliver_status,"处置说明":note})
add("僵尸在途(>90天)", ded[(ded.deliver_status=="在途")&(ded.age>90)].sort_values("amt",ascending=False),
    "立即查承运/仓储实物，7日内出结论：补发/退款/关单")
add("超期在途(31-90天)", ded[(ded.deliver_status=="在途")&(ded.age.between(31,90))].sort_values("amt",ascending=False),
    "3个工作日内取得承运轨迹与签收凭证")
add("待发货超7天", ded[(ded.deliver_status=="待发货")&(ded.age>7)], "24小时内确认库存并出库")
add("历史待核实", ded[ded.deliver_status=="待核实"].sort_values("age",ascending=False), "核实是否已完结，做状态清零或关单")
add("大额在途(≥5万)", ded[(ded.deliver_status=="在途")&(ded.amt>=50000)].sort_values("amt",ascending=False), "逐单核实履约进度并留书面凭证")
w=pd.DataFrame(watch).drop_duplicates(["风险类别","订单号"])
w.to_csv(os.path.join(OUT,"核验底稿","当前需盯办订单清单.csv"),index=False,encoding="utf-8-sig")
p("\n===== 盯办清单 =====")
p(w.groupby("风险类别").agg(单数=("订单号","count"),金额=("金额","sum")).round(2).to_string())
p("合计", len(w), round(w["金额"].sum(),2))

# 重复单号组（去重后仍异常）
p("\n===== 重复单号组明细（39组）=====")
dup=o[o.duplicated(["platform_channel","order_no_platform"],keep=False)]
gg=dup.groupby(["platform_channel","order_no_platform"]).agg(单数=("order_id","count"),金额=("amt","sum"),
    状态=("deliver_status",lambda s:"/".join(sorted(set(s)))),客户=("cust_name","first"),下单日=("order_date","first")).reset_index().sort_values("金额",ascending=False)
gg.to_csv(os.path.join(OUT,"核验底稿","重复单号39组明细.csv"),index=False,encoding="utf-8-sig")
p(gg.head(10).to_string())

# 交付节奏：近30天日均
p("\n===== 近30天日均订单 =====")
r30=o[o.age<=30]
p("近30天", len(r30), "单", round(r30.amt.sum(),2), "元，日均", round(len(r30)/30,1), "单")
p("近30天在途", len(r30[r30.deliver_status=='在途']), "单", round(r30[r30.deliver_status=='在途'].amt.sum(),2))

open(os.path.join(OUT,"核验底稿","统计输出_03.txt"),"w",encoding="utf-8").write("\n".join(log))
print("OK")
