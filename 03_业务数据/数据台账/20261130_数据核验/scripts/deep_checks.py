# -*- coding: utf-8 -*-
"""05杨炒锅 · 深度核验（第二轮）：重复单号、去重规则、TOP10口径、77户跨表一致性"""
import os, json
import pandas as pd

BASE = r"D:\makeleagreatagain\03_业务数据"
OUT = os.path.join(BASE, r"数据台账\20261130_数据核验\核验底稿")
FY26 = os.path.join(BASE, r"经营分析\FY26业绩分析_20261130\杨帆_FY26_订单筛选明细.csv")
FACT = os.path.join(BASE, r"经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表\fact_order.csv")
V31 = os.path.join(BASE, r"经营分析\V3.1_真实客户经营学习与精准销售策略训练战")
FACT31 = os.path.join(V31, r"数据底座\订单交易事实表.csv")
MAIN31 = os.path.join(V31, r"数据底座\客户经营主表.csv")
PROF31 = os.path.join(V31, r"分析成果\客户画像库.csv")
STRAT31 = os.path.join(V31, r"分析成果\精准销售策略库.csv")

def rd(p):
    return pd.read_csv(p, encoding="utf-8-sig", dtype=str, keep_default_na=False)

R = {}
# ---- 1. FY26 重复单号明细 ----
fy = rd(FY26); fy["amt"] = fy["金额(元)"].astype(float)
dup = fy[fy.duplicated("订单编号", keep=False)].sort_values("订单编号")
dup[["客户名称", "客户编码", "业务日期", "订单编号", "产品一级", "单据来源", "金额(元)", "口径标记"]] \
    .to_csv(os.path.join(OUT, "FY26_重复订单编号明细.csv"), index=False, encoding="utf-8-sig")
R["FY26重复单号"] = {
    "涉及行": len(dup), "涉及单号": int(dup["订单编号"].nunique()),
    "按单号去重后金额_万": round(dup.drop_duplicates("订单编号")["amt"].sum()/1e4, 2),
    "全部行金额_万": round(dup["amt"].sum()/1e4, 2),
    "重复虚增_万": round((dup["amt"].sum()-dup.drop_duplicates("订单编号")["amt"].sum())/1e4, 2),
    "明细": dup[["客户名称", "业务日期", "订单编号", "金额(元)", "口径标记"]].to_dict("records"),
}
# 重复单号是否同客户同金额（判断是否真重复）
g = dup.groupby("订单编号").agg(行数=("amt", "size"), 客户数=("客户编码", "nunique"),
                             金额数=("amt", "nunique"), 合计=("amt", "sum"))
R["FY26重复单号"]["按单号特征"] = g.reset_index().to_dict("records")

# ---- 2. FY26 TOP10 正向口径复算 ----
pos = fy[fy["amt"] >= 0]
top = pos.groupby("客户编码")["amt"].sum().sort_values(ascending=False)
R["FY26_TOP10_gross"] = [{"客户编码": k, "万": round(v/1e4, 2)} for k, v in top.head(10).items()]
R["FY26_TOP10_gross合计_万"] = round(top.head(10).sum()/1e4, 2)

# ---- 3. FACT 去重规则核验：同号不同金额的组 ----
fo = rd(FACT); fo["order_amt"] = fo["order_amt"].astype(float)
key = ["platform_channel", "order_no_platform"]
dupg = fo[fo.duplicated(key, keep=False)]
rows = []
for (plat, no), grp in dupg.groupby(key):
    if grp["order_amt"].nunique() > 1 or grp["deliver_status"].nunique() > 1:
        rows.append({"平台": plat, "单号": no, "单数": len(grp),
                     "金额": "|".join(f'{x:,.2f}' for x in grp["order_amt"]),
                     "状态": "|".join(grp["deliver_status"]),
                     "金额差": round(grp["order_amt"].max()-grp["order_amt"].min(), 2)})
amt_diff = pd.DataFrame(rows).sort_values("金额差", ascending=False)
amt_diff.to_csv(os.path.join(OUT, "快照_同号不同金额组.csv"), index=False, encoding="utf-8-sig")
R["FACT去重"] = {
    "同号组数": int(len(dupg.groupby(key))),
    "同号但金额或状态不同的组数": len(rows),
    "保留首行的去重金额_万": round(fo.drop_duplicates(key, keep="first")["order_amt"].sum()/1e4, 2),
    "保留已签收优先的去重金额_万": round(
        fo.sort_values("deliver_status", key=lambda s: s.map({"已签收": 0, "在途": 1, "待发货": 2, "待核实": 3, "已取消": 4}))
          .drop_duplicates(key, keep="first")["order_amt"].sum()/1e4, 2),
    "台账值_万": 4400.78,
    "金额差异组TOP": amt_diff.head(5).to_dict("records"),
}

# ---- 4. 77户 跨表一致性：数据底座主表 vs 分析成果画像库 ----
vf = rd(FACT31); vf["amt"] = vf["金额(元)"].astype(float); vf["客户编码"] = vf["客户编码"].str.strip()
vm = rd(MAIN31); vm["客户编码"] = vm["客户编码"].str.strip()
pr = rd(PROF31); pr["客户编码"] = pr["客户编码"].str.strip()
st = rd(STRAT31); st["客户编码"] = st["客户编码"].str.strip()

agg = vf.groupby("客户编码").agg(明细笔数=("amt", "size"), 明细净额=("amt", "sum"),
                              明细负笔=("amt", lambda s: int((s < 0).sum())),
                              明细负额=("amt", lambda s: float(s[s < 0].sum())))
m = vm.set_index("客户编码")
c = m.join(agg, how="left")
c["台账净额_元"] = (c["交易金额(万元)"].astype(float)*1e4).round(2)
c["金额差_元"] = (c["明细净额"]-c["台账净额_元"]).round(2)
c["笔数差"] = c["明细笔数"]-c["订单笔数"].astype(int)
c["红冲笔数差"] = c["明细负笔"]-c["红冲负金额笔数"].astype(int)
c["红冲金额差"] = (c["明细负额"]-c["红冲负金额合计(元)"].astype(float)).round(2)
R["V31勾稽"] = {
    "户数": len(c),
    "笔数差非零户": int((c["笔数差"] != 0).sum()),
    "金额差绝对值最大_元": round(float(c["金额差_元"].abs().max()), 2),
    "金额差|<=50元(万元舍入)户": int((c["金额差_元"].abs() <= 50.01).sum()),
    "金额差>50元户": int((c["金额差_元"].abs() > 50.01).sum()),
    "红冲笔数差非零户": int((c["红冲笔数差"] != 0).sum()),
    "红冲金额差绝对值最大_元": round(float(c["红冲金额差"].abs().max()), 2),
    "净额合计_万": round(float(vf["amt"].sum())/1e4, 2),
    "正向合计_万": round(float(vf.loc[vf["amt"] >= 0, "amt"].sum())/1e4, 2),
    "负向行数": int((vf["amt"] < 0).sum()),
    "负向金额_元": round(float(vf.loc[vf["amt"] < 0, "amt"].sum()), 2),
}
c.reset_index()[["客户编码", "客户名称", "订单笔数", "明细笔数", "笔数差", "交易金额(万元)",
                "台账净额_元", "明细净额", "金额差_元", "红冲负金额笔数", "明细负笔", "红冲笔数差"]] \
    .to_csv(os.path.join(OUT, "77户_底座主表核验.csv"), index=False, encoding="utf-8-sig")

# 画像库 vs 主表 业绩是否一致
pr["业绩"] = pr["历史业绩(万元)"].astype(float)
cmp = pr.set_index("客户编码")[["客户名称", "业绩"]].join(
    m[["交易金额(万元)"]].rename(columns={"交易金额(万元)": "底表业绩"}), how="outer")
cmp["底表业绩"] = cmp["底表业绩"].astype(float)
cmp["差"] = (cmp["业绩"]-cmp["底表业绩"]).round(2)
R["V31跨表"] = {
    "画像库户数": len(pr), "主表户数": len(m),
    "业绩不一致户数": int((cmp["差"].abs() > 0.005).sum()),
    "画像库净额合计_万": round(float(cmp["业绩"].sum()), 2),
    "主表净额合计_万": round(float(cmp["底表业绩"].sum()), 2),
    "画像库有主表无": sorted(set(pr["客户编码"])-set(m.index)),
    "主表有画像库无": sorted(set(m.index)-set(pr["客户编码"])),
}
# 策略库/画像库/作战清单 编码集合一致性
sets = {"画像库": set(pr["客户编码"]), "策略库": set(st["客户编码"])}
R["V31跨表"]["策略库户数"] = len(sets["策略库"])
R["V31跨表"]["策略库与画像库编码差"] = sorted(sets["策略库"] ^ sets["画像库"])

print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
with open(os.path.join(OUT, "深度核验结果.json"), "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=2, default=str)
