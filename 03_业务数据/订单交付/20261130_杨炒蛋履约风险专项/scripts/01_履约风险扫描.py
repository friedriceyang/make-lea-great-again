# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, os, json
from datetime import datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
OUT = r"D:\makeleagreatagain\03_业务数据\订单交付\20261130_杨炒蛋履约风险专项"
TODAY = pd.Timestamp("2026-11-28")  # 数据快照日（updated_at）

o = pd.read_csv(os.path.join(BASE, "fact_order.csv"), encoding="utf-8-sig", dtype=str)
l = pd.read_csv(os.path.join(BASE, "fact_order_line.csv"), encoding="utf-8-sig", dtype=str)
cu = pd.read_csv(os.path.join(BASE, "dim_customer.csv"), encoding="utf-8-sig", dtype=str)

o["amt"] = pd.to_numeric(o["order_amt"], errors="coerce").fillna(0)
o["order_dt"] = pd.to_datetime(o["order_date"], errors="coerce")
o["sign_dt"] = pd.to_datetime(o["sign_date"], errors="coerce")
o["age"] = (TODAY - o["order_dt"]).dt.days
o["cycle"] = (o["sign_dt"] - o["order_dt"]).dt.days
o = o.merge(cu[["cust_id","cust_name","province","city"]], on="cust_id", how="left")

log = []
def p(*a): log.append(" ".join(str(x) for x in a))

# ---------- 1. 在途账龄 ----------
intransit = o[o.deliver_status == "在途"].copy()
bins = [-1, 7, 30, 60, 90, 180, 365, 99999]
labels = ["≤7天", "8-30天", "31-60天", "61-90天", "91-180天", "181-365天", ">365天"]
intransit["账龄档"] = pd.cut(intransit["age"], bins=bins, labels=labels)
p("\n===== 在途订单账龄结构 =====")
t = intransit.groupby("账龄档", observed=False).agg(订单数=("order_id","count"), 金额=("amt","sum")).round(2)
t["金额占比"] = (t["金额"]/intransit["amt"].sum()*100).round(1).astype(str)+"%"
p(t.to_string())
p("在途合计", len(intransit), "单", round(intransit.amt.sum(),2), "元")
p("超30天在途", (intransit.age>30).sum(), "单", round(intransit[intransit.age>30].amt.sum(),2), "元")
p("超90天在途", (intransit.age>90).sum(), "单", round(intransit[intransit.age>90].amt.sum(),2), "元")

cols = ["order_id","order_no_platform","platform_channel","cust_id","cust_name","province","city","order_date","age","order_amt","deliver_status"]
intransit.sort_values("age", ascending=False)[cols].to_csv(os.path.join(OUT,"核验底稿","在途订单全量清单.csv"), index=False, encoding="utf-8-sig")
intransit.sort_values("age", ascending=False)[cols].head(30).to_csv(os.path.join(OUT,"核验底稿","在途订单超期TOP30.csv"), index=False, encoding="utf-8-sig")

# ---------- 2. 状态与签收字段矛盾 ----------
p("\n===== 状态与签收日期矛盾 =====")
m1 = o[(o.deliver_status=="已签收") & (o.sign_dt.isna())]
p("已签收但无签收日期：", len(m1), "单，金额", round(m1.amt.sum(),2))
p(m1[["order_id","platform_channel","order_date","order_amt"]].head(15).to_string())
m2 = o[(o.deliver_status!="已签收") & (o.sign_dt.notna())]
p("非已签收但有签收日期：", len(m2), "单")

# ---------- 3. 签收周期（仅已签收且有日期） ----------
p("\n===== 签收周期（下单→签收，天） =====")
ok = o[(o.deliver_status=="已签收") & o.cycle.notna() & (o.cycle>=0)]
p("样本", len(ok), "单")
p(ok.groupby("platform_channel")["cycle"].describe(percentiles=[.5,.9,.95,.99]).round(1).to_string())
p("周期分档：")
p(pd.cut(ok.cycle, bins=[-1,1,3,7,15,30,60,99999], labels=["≤1天","2-3天","4-7天","8-15天","16-30天","31-60天",">60天"]).value_counts().sort_index().to_string())
long = ok[ok.cycle>30].sort_values("cycle", ascending=False)
p("超30天签收：", len(long), "单，金额", round(long.amt.sum(),2))
long[cols+["sign_date","cycle"]].to_csv(os.path.join(OUT,"核验底稿","签收超30天清单.csv"), index=False, encoding="utf-8-sig")
p(long[cols+["sign_date","cycle"]].head(20).to_string())

# ---------- 4. 已取消 ----------
p("\n===== 已取消订单 =====")
cx = o[o.deliver_status=="已取消"].copy()
p("取消", len(cx), "单", round(cx.amt.sum(),2), "元，取消率", f"{len(cx)/len(o):.1%}", "金额占比", f"{cx.amt.sum()/o.amt.sum():.1%}")
p("按月：")
p(cx.assign(ym=cx.order_dt.dt.to_period("M").astype(str)).groupby("ym").agg(单数=("order_id","count"), 金额=("amt","sum")).round(2).tail(18).to_string())
p("按客户TOP10：")
p(cx.groupby(["cust_id","cust_name"]).agg(单数=("order_id","count"), 金额=("amt","sum")).sort_values("金额",ascending=False).head(10).round(2).to_string())
p("按平台：")
p(cx.groupby("platform_channel").agg(单数=("order_id","count"), 金额=("amt","sum")).round(2).to_string())
cx[cols].sort_values("order_amt",ascending=False).to_csv(os.path.join(OUT,"核验底稿","已取消订单全量清单.csv"), index=False, encoding="utf-8-sig")

# ---------- 5. 待发货/待核实 ----------
p("\n===== 待发货/待核实 =====")
wt = o[o.deliver_status.isin(["待发货","待核实"])]
p(wt[cols].to_string())

# ---------- 6. 客户集中度与风险敞口 ----------
p("\n===== 客户金额TOP10及在途/取消敞口 =====")
g = o.groupby(["cust_id","cust_name"]).agg(订单数=("order_id","count"), 总金额=("amt","sum")).sort_values("总金额",ascending=False).head(10)
for cid,_ in g.iterrows():
    sub = o[o.cust_id==cid[0]]
    g.loc[cid,"在途额"] = sub[sub.deliver_status=="在途"].amt.sum()
    g.loc[cid,"取消额"] = sub[sub.deliver_status=="已取消"].amt.sum()
p(g.round(2).to_string())

# ---------- 7. 订单行质量 ----------
p("\n===== 订单行质量 =====")
l["qty_n"] = pd.to_numeric(l["qty"], errors="coerce")
l["price_n"] = pd.to_numeric(l["unit_price"], errors="coerce")
p("订单行", len(l), "；涉及订单", l.order_id.nunique())
p("SKU缺失行", l.sku_id.isna().sum(), "；SKU为空的订单", l[l.sku_id.isna()].order_id.nunique())
p("数量为空/0行", (l.qty_n.isna() | (l.qty_n<=0)).sum())
p("单价为空/0行", (l.price_n.isna() | (l.price_n<=0)).sum())
p("品类未分类行", (l.cat_id=="未分类").sum(), f"({(l.cat_id=='未分类').mean():.1%})")
bad = l[(l.qty_n.isna()) | (l.qty_n<=0) | (l.price_n.isna()) | (l.price_n<=0)]
bad.to_csv(os.path.join(OUT,"核验底稿","订单行字段异常清单.csv"), index=False, encoding="utf-8-sig")
p("异常行样例：")
p(bad.head(10).to_string())

# ---------- 8. 地域 ----------
p("\n===== 省份分布（订单数/金额/在途额） =====")
pv = o.groupby("province").agg(订单数=("order_id","count"), 金额=("amt","sum")).sort_values("金额",ascending=False)
pv["在途额"] = o[o.deliver_status=="在途"].groupby("province").amt.sum().reindex(pv.index).fillna(0)
p(pv.head(15).round(2).to_string())
p("省份空值订单", o.province.isna().sum())

# ---------- 9. 大额单 ----------
p("\n===== 单笔≥10万订单 =====")
big = o[o.amt>=100000].sort_values("amt",ascending=False)
p(len(big), "单", round(big.amt.sum(),2), "元")
p(big[cols].to_string())
big[cols].to_csv(os.path.join(OUT,"核验底稿","大额订单10万以上清单.csv"), index=False, encoding="utf-8-sig")

open(os.path.join(OUT,"核验底稿","统计输出_01.txt"),"w",encoding="utf-8").write("\n".join(log))
print("OK")
