# -*- coding: utf-8 -*-
"""05杨炒锅 · 2026年11月业绩汇总（截至11-28）"""
import os, json
import pandas as pd

BASE = r"D:\makeleagreatagain\03_业务数据"
FY26 = os.path.join(BASE, r"经营分析\FY26业绩分析_20261130\杨帆_FY26_订单筛选明细.csv")
OUT = os.path.join(BASE, r"数据台账\20261130_数据核验\核验底稿")
os.makedirs(OUT, exist_ok=True)

f = pd.read_csv(FY26, encoding="utf-8-sig", dtype=str, keep_default_na=False)
f["amt"] = f["金额(元)"].astype(float)
f["月"] = f["业务日期"].str[:7]
f["客户编码"] = f["客户编码"].str.strip()

nov = f[f["月"] == "2026-11"].copy()
oct_ = f[f["月"] == "2026-10"].copy()
R = {}

def head(df, col, n=10):
    s = df[df["amt"] >= 0].groupby(col)["amt"].agg(["count", "sum"]).sort_values("sum", ascending=False)
    s["万"] = (s["sum"]/1e4).round(2)
    return s.head(n)

# 月度趋势（全口径：正向净额）
trend = f.groupby("月").agg(行数=("amt", "size"), 净额=("amt", "sum"))
trend["万"] = (trend["净额"]/1e4).round(2)
trend["户数"] = f.groupby("月")["客户编码"].nunique()
trend["正向笔数"] = f[f["amt"] >= 0].groupby("月").size()
trend["客单价"] = (trend["净额"]/trend["正向笔数"]).round(2)
R["月度趋势"] = trend.reset_index().to_dict("records")

# 11月总览
pos = nov[nov["amt"] >= 0]
R["11月"] = {
    "行数": len(nov), "正向笔数": len(pos), "正向金额_元": round(float(pos["amt"].sum()), 2),
    "正向金额_万": round(float(pos["amt"].sum())/1e4, 2),
    "红冲笔数": int((nov["amt"] < 0).sum()), "红冲金额_元": round(float(nov.loc[nov["amt"] < 0, "amt"].sum()), 2),
    "净额_万": round(float(nov["amt"].sum())/1e4, 2),
    "客户数": int(nov["客户编码"].nunique()),
    "客单价_元": round(float(pos["amt"].sum())/len(pos), 2),
    "日均单": round(len(pos)/28, 1), "日均金额_万": round(float(pos["amt"].sum())/1e4/28, 2),
    "单笔中位数_元": round(float(pos["amt"].median()), 2),
    "单笔最大_元": float(pos["amt"].max()), "单笔最小_元": float(pos["amt"].min()),
    "千元以下单占比": round(float((pos["amt"] < 1000).mean()*100), 1),
    "万元以上单数量": int((pos["amt"] >= 10000).sum()),
    "万元以上单金额_万": round(float(pos.loc[pos["amt"] >= 10000, "amt"].sum())/1e4, 2),
}
# 环比
R["环比"] = {}
for k, dfv in [("11月", nov), ("10月", oct_), ("9月", f[f["月"] == "2026-09"])]:
    p = dfv[dfv["amt"] >= 0]
    R["环比"][k] = {"笔数": len(p), "金额_万": round(float(p["amt"].sum())/1e4, 2),
                  "户数": int(dfv["客户编码"].nunique()),
                  "客单价": round(float(p["amt"].sum())/len(p), 2)}
R["环比"]["11月vs10月_笔数"] = f'{R["环比"]["11月"]["笔数"]-R["环比"]["10月"]["笔数"]:+d}'
R["环比"]["11月vs10月_金额增幅%"] = round((R["环比"]["11月"]["金额_万"]/R["环比"]["10月"]["金额_万"]-1)*100, 1)
R["环比"]["9-11月合计_万"] = round(sum(R["环比"][m]["金额_万"] for m in ["9月", "10月", "11月"]), 2)
R["环比"]["4-8月合计_万"] = round(sum(r["万"] for r in R["月度趋势"] if r["月"] <= "2026-08"), 2)

# 来源结构
src = pos.groupby("单据来源")["amt"].agg(["count", "sum"])
src["万"] = (src["sum"]/1e4).round(2); src["占比%"] = (src["sum"]/pos["amt"].sum()*100).round(1)
R["来源"] = src.reset_index().to_dict("records")

# 品类结构
for lvl in ["产品一级", "产品二级"]:
    g = pos.groupby(lvl)["amt"].agg(["count", "sum"])
    g["万"] = (g["sum"]/1e4).round(2); g["占比%"] = (g["sum"]/pos["amt"].sum()*100).round(1)
    R[lvl] = g.sort_values("sum", ascending=False).reset_index().head(6).to_dict("records")

# 客户结构
cust = pos.groupby(["客户编码", "客户名称"])["amt"].agg(["count", "sum"]).sort_values("sum", ascending=False).reset_index()
cust["万"] = (cust["sum"]/1e4).round(2)
cust["占比%"] = (cust["sum"]/pos["amt"].sum()*100).round(1)
cust["笔均_元"] = (cust["sum"]/cust["count"]).round(2)
cust.to_csv(os.path.join(OUT, "11月_客户明细.csv"), index=False, encoding="utf-8-sig")
R["客户"] = {
    "户数": len(cust),
    "TOP1": cust.iloc[0][["客户名称", "万", "count"]].to_dict(),
    "TOP5_万": round(float(cust.head(5)["sum"].sum())/1e4, 2),
    "TOP5占比%": round(float(cust.head(5)["sum"].sum())/pos["amt"].sum()*100, 1),
    "TOP10占比%": round(float(cust.head(10)["sum"].sum())/pos["amt"].sum()*100, 1),
    "TOP10": cust.head(10)[["客户名称", "万", "count"]].to_dict("records"),
    "单笔客户数": int((cust["count"] == 1).sum()),
    "≥3笔客户数": int((cust["count"] >= 3).sum()),
}
R["客户"]["TOP10客户金额合计_万"] = round(float(cust.head(10)["sum"].sum())/1e4, 2)

# 新客 / 留存
first_month = f.groupby("客户编码")["月"].min()
nov_codes = set(nov["客户编码"])
oct_codes = set(oct_["客户编码"])
R["客户流动"] = {
    "11月新客(首单在11月)": sorted(nov_codes & {c for c in nov_codes if first_month.get(c) == "2026-11"}),
    "11月新客数": len([c for c in nov_codes if first_month.get(c) == "2026-11"]),
    "10月有11月无(流失/沉默)": sorted(oct_codes - nov_codes),
    "10月有11月无_户数": len(oct_codes - nov_codes),
    "11月新增于10月_户数": len(nov_codes - oct_codes),
    "10月获利11月回流": sorted((nov_codes & oct_codes)),
}
# 新客贡献
new_codes = [c for c in nov_codes if first_month.get(c) == "2026-11"]
R["客户流动"]["新客贡献_万"] = round(float(pos[pos["客户编码"].isin(new_codes)]["amt"].sum())/1e4, 2)
lost = sorted(oct_codes - nov_codes)
oct_amt = oct_[oct_["amt"] >= 0].groupby("客户编码")["amt"].sum()/1e4
R["客户流动"]["10月流失客户10月业绩_万"] = round(float(sum(oct_amt.get(c, 0) for c in lost)), 2)

# 日节奏
daily = pos.groupby("业务日期")["amt"].agg(["count", "sum"]).reset_index()
daily["万"] = (daily["sum"]/1e4).round(2)
daily.to_csv(os.path.join(OUT, "11月_按日节奏.csv"), index=False, encoding="utf-8-sig")
R["日节奏"] = {
    "峰值日": daily.loc[daily["sum"].idxmax()][["业务日期", "count", "万"]].to_dict(),
    "峰值日TOP5": daily.nlargest(5, "sum")[["业务日期", "count", "万"]].to_dict("records"),
    "零单日数": 28 - len(daily),
}
# 周节奏（按 ISO 周）
pos2 = pos.copy(); pos2["d"] = pd.to_datetime(pos2["业务日期"])
pos2["周"] = pos2["d"].dt.isocalendar().week.astype(int)
wk = pos2.groupby("周")["amt"].agg(["count", "sum"])
wk["万"] = (wk["sum"]/1e4).round(2)
R["日节奏"]["按周"] = wk.reset_index().to_dict("records")

# 大额单
big = pos.nlargest(10, "amt")[["客户名称", "业务日期", "订单编号", "产品一级", "产品二级", "单据来源", "金额(元)"]]
big.to_csv(os.path.join(OUT, "11月_大额单TOP10.csv"), index=False, encoding="utf-8-sig")
R["大额单"] = big.to_dict("records")

# 数据质量
R["数据质量"] = {
    "重复订单编号行": int(nov["订单编号"].duplicated().sum()),
    "重复单号": sorted(nov[nov["订单编号"].duplicated(keep=False)]["订单编号"].unique().tolist()),
    "客户名占位/异常": sorted(set(n for n in nov["客户名称"].unique() if len(n) <= 3)),
    "单据来源取值": nov["单据来源"].value_counts().to_dict(),
    "产品二级为空": int((nov["产品二级"].str.strip() == "").sum()),
}

with open(os.path.join(OUT, "11月业绩汇总.json"), "w", encoding="utf-8") as fp:
    json.dump(R, fp, ensure_ascii=False, indent=2, default=str)
print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
