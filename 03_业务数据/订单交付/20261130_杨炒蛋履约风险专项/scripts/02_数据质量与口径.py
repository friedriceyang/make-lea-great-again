# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, os
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
OUT = r"D:\makeleagreatagain\03_业务数据\订单交付\20261130_杨炒蛋履约风险专项"
TODAY = pd.Timestamp("2026-11-28")
o = pd.read_csv(os.path.join(BASE,"fact_order.csv"), encoding="utf-8-sig", dtype=str)
l = pd.read_csv(os.path.join(BASE,"fact_order_line.csv"), encoding="utf-8-sig", dtype=str)
sk = pd.read_csv(os.path.join(BASE,"dim_sku.csv"), encoding="utf-8-sig", dtype=str)
cu = pd.read_csv(os.path.join(BASE,"dim_customer.csv"), encoding="utf-8-sig", dtype=str)
o["amt"]=pd.to_numeric(o.order_amt,errors="coerce").fillna(0)
o["order_dt"]=pd.to_datetime(o.order_date,errors="coerce")
o["age"]=(TODAY-o.order_dt).dt.days
o=o.merge(cu[["cust_id","cust_name","province","city"]],on="cust_id",how="left")
log=[]
def p(*a): log.append(" ".join(str(x) for x in a))

# A 无明细订单
has = set(l.order_id.unique())
o["有明细"]=o.order_id.isin(has)
p("===== 无商品明细订单 =====")
p(o.groupby(["platform_channel","有明细"]).agg(单数=("order_id","count"),金额=("amt","sum")).round(2).to_string())
p("无明细合计", (~o["有明细"]).sum(), "单", round(o[~o["有明细"]].amt.sum(),2), "元，金额占比", f"{o[~o['有明细']].amt.sum()/o.amt.sum():.1%}")
p("无明细按状态：")
p(o[~o["有明细"]].groupby("deliver_status").agg(单数=("order_id","count"),金额=("amt","sum")).round(2).to_string())

# B 重复单号
p("\n===== 同一平台单号出现多单 =====")
dup = o[o.duplicated(["platform_channel","order_no_platform"], keep=False) & o.order_no_platform.notna()]
p("涉及订单", len(dup), "单；单号组", dup.groupby(["platform_channel","order_no_platform"]).ngroups)
gg = dup.groupby(["platform_channel","order_no_platform"]).agg(单数=("order_id","count"),金额=("amt","sum"),状态=("deliver_status",lambda s:"/".join(sorted(set(s))))).sort_values("金额",ascending=False)
p(gg.head(25).round(2).to_string())
p("重复单号金额合计", round(dup.amt.sum(),2), "占全部", f"{dup.amt.sum()/o.amt.sum():.1%}")
dup[["order_id","order_no_platform","platform_channel","cust_id","order_date","order_amt","deliver_status"]].sort_values("order_no_platform").to_csv(os.path.join(OUT,"核验底稿","重复单号订单清单.csv"),index=False,encoding="utf-8-sig")

# C 僵尸在途
p("\n===== 超365天在途 =====")
z = o[(o.deliver_status=="在途")&(o.age>365)].sort_values("amt",ascending=False)
p(z[["order_id","order_no_platform","cust_id","order_date","age","order_amt"]].to_string())
p("合计", len(z), round(z.amt.sum(),2))

# D 待发货超7天
p("\n===== 待发货超7天 =====")
wf = o[(o.deliver_status=="待发货")&(o.age>7)]
p(wf[["order_id","order_no_platform","cust_id","order_date","age","order_amt"]].to_string())

# E 偏远省份
p("\n===== 偏远省份订单（近90天） =====")
remote=["新疆","西藏","青海","宁夏","内蒙古","海南","甘肃"]
r=o[o.province.isin(remote)&(o.age<=90)]
p(r.groupby(["province","deliver_status"]).agg(单数=("order_id","count"),金额=("amt","sum")).round(2).to_string())
p("近90天偏远订单", len(r), "单", round(r.amt.sum(),2))

# F TOP SKU（按金额）
p("\n===== 订单行金额TOP20 SKU =====")
l["line_n"]=pd.to_numeric(l.line_amt,errors="coerce").fillna(0)
s=l.groupby("sku_id").agg(行数=("line_id","count"),金额=("line_n","sum")).sort_values("金额",ascending=False).head(20)
s=s.merge(sk[["sku_id","sku_name","cat_name","brand","spec"]],on="sku_id",how="left")
p(s[["sku_name","brand","cat_name","行数","金额"]].round(2).to_string())
p("SKU主数据缺失", sk.sku_name.isna().sum(), "；品类未分类占比", f"{(sk.cat_name=='未分类').mean():.1%}")

# G 单笔金额异常
p("\n===== 金额极端值（>=50万） =====")
e=o[o.amt>=500000]
p(e[["order_id","order_no_platform","platform_channel","cust_id","order_date","order_amt","deliver_status"]].to_string())

# H 订单月份趋势（近12月）
p("\n===== 近12月订单/金额/取消 =====")
o["ym"]=o.order_dt.dt.to_period("M").astype(str)
t=o[o.order_dt>=pd.Timestamp("2025-12-01")].groupby("ym").agg(单数=("order_id","count"),金额=("amt","sum"))
t["取消单"]=o[o.deliver_status=="已取消"].groupby("ym").size().reindex(t.index).fillna(0).astype(int)
p(t.round(2).to_string())

open(os.path.join(OUT,"核验底稿","统计输出_02.txt"),"w",encoding="utf-8").write("\n".join(log))
print("OK")
