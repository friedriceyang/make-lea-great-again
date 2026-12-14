# -*- coding: utf-8 -*-
"""05杨炒锅 · 数据台账数据核验（2026-11-30）
对今日四套台账口径独立复算：FY26杨帆业绩 / 11月本地明细 / G采通订单快照 / V3.1 77户台账
输出：核验底稿/复算结果.json、差异清单.csv、77户勾稽明细.csv
"""
import os, json, re
import pandas as pd

BASE = r"D:\makeleagreatagain\03_业务数据"
OUT = os.path.join(BASE, r"数据台账\20261130_数据核验\核验底稿")
os.makedirs(OUT, exist_ok=True)

FY26 = os.path.join(BASE, r"经营分析\FY26业绩分析_20261130\杨帆_FY26_订单筛选明细.csv")
NOV = os.path.join(BASE, r"经营分析\FY26业绩分析_20261130\本地_202611_杨帆明细.csv")
FACT = os.path.join(BASE, r"经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表\fact_order.csv")
V31FACT = os.path.join(BASE, r"经营分析\V3.1_真实客户经营学习与精准销售策略训练战\数据底座\订单交易事实表.csv")
V31MAIN = os.path.join(BASE, r"经营分析\V3.1_真实客户经营学习与精准销售策略训练战\数据底座\客户经营主表.csv")

R = {}          # 复算结果
DIFF = []       # 差异清单行

def add_diff(item, 台账值, 复算值, 差异, 结论, 依据):
    DIFF.append({"核验项": item, "台账值": 台账值, "复算值": 复算值,
                 "差异": 差异, "判定": 结论, "识别依据": 依据})

def rd(p):
    return pd.read_csv(p, encoding="utf-8-sig", dtype=str, keep_default_na=False)

# ============ A. FY26 杨帆业绩台账 ============
fy = rd(FY26)
fy["amt"] = fy["金额(元)"].astype(float)
fy["客户编码"] = fy["客户编码"].str.strip()
R["FY26"] = {
    "行数": len(fy),
    "销售员取值": sorted(fy["销售员"].unique().tolist()),
    "口径标记分布": fy["口径标记"].value_counts().to_dict(),
    "日期区间": [fy["业务日期"].min(), fy["业务日期"].max()],
    "正向笔数": int((fy["amt"] >= 0).sum()),
    "正向金额_元": round(float(fy.loc[fy["amt"] >= 0, "amt"].sum()), 2),
    "负向笔数": int((fy["amt"] < 0).sum()),
    "负向金额_元": round(float(fy.loc[fy["amt"] < 0, "amt"].sum()), 2),
    "客户数": int(fy["客户编码"].nunique()),
    "重复订单编号行": int(fy["订单编号"].duplicated().sum()),
}
R["FY26"]["客单价_元"] = round(R["FY26"]["正向金额_元"] / R["FY26"]["正向笔数"], 2)

# 正向口径的重复单号（同单号多行）
pos = fy[fy["amt"] >= 0]
dup_pos = pos[pos.duplicated("订单编号", keep=False)]
R["FY26"]["正向重复单号行数"] = int(len(dup_pos))
R["FY26"]["正向重复单号数"] = int(dup_pos["订单编号"].nunique())

# TOP10 户
top = (fy.groupby("客户编码")["amt"].sum().sort_values(ascending=False))
R["FY26"]["TOP10"] = [{"客户编码": k, "金额_万": round(v/1e4, 2)} for k, v in top.head(10).items()]
R["FY26"]["TOP10金额_万"] = round(top.head(10).sum()/1e4, 2)
R["FY26"]["TOP10占比"] = round(top.head(10).sum()/R["FY26"]["正向金额_元"]*100, 1)

# RDC 专项（口径标记应为 9月以来）
rdc = {"B0027-JLA001": "长春RDC", "B0037-HLA001": "哈市RDC", "B0021-LNA001": "沈阳RDC"}
R["FY26"]["RDC"] = {}
for code, name in rdc.items():
    sub = fy[fy["客户编码"] == code]
    p = sub[sub["amt"] >= 0]
    R["FY26"]["RDC"][name] = {
        "笔数": int(len(p)), "金额_万": round(p["amt"].sum()/1e4, 2),
        "口径标记": sub["口径标记"].value_counts().to_dict(),
        "首单": sub["业务日期"].min(), "末单": sub["业务日期"].max(),
    }

# 与报告值比对（报告：2486笔/1251.88万/85户/13行-5.79万/客单5035.71）
rep = {"正向笔数": 2486, "正向金额_万": 1251.88, "客户数": 85, "负向笔数": 13, "负向金额_万": -5.79}
calc_pos_wan = round(R["FY26"]["正向金额_元"]/1e4, 2)
add_diff("FY26全体·正向笔数", rep["正向笔数"], R["FY26"]["正向笔数"], R["FY26"]["正向笔数"]-rep["正向笔数"],
         "一致" if R["FY26"]["正向笔数"] == rep["正向笔数"] else "不一致",
         "CSV 逐行计数 amt>=0")
add_diff("FY26全体·正向金额(万)", rep["正向金额_万"], calc_pos_wan, round(calc_pos_wan-rep["正向金额_万"], 2),
         "一致" if abs(calc_pos_wan-rep["正向金额_万"]) < 0.01 else "不一致", "CSV 求和 amt>=0")
add_diff("FY26全体·客户数", rep["客户数"], R["FY26"]["客户数"], R["FY26"]["客户数"]-rep["客户数"],
         "一致" if R["FY26"]["客户数"] == rep["客户数"] else "不一致", "客户编码去重")
add_diff("FY26全体·红冲行数", rep["负向笔数"], R["FY26"]["负向笔数"], R["FY26"]["负向笔数"]-rep["负向笔数"],
         "一致" if R["FY26"]["负向笔数"] == rep["负向笔数"] else "不一致", "CSV 计数 amt<0")
add_diff("FY26全体·红冲金额(万)", rep["负向金额_万"], round(R["FY26"]["负向金额_元"]/1e4, 2),
         round(R["FY26"]["负向金额_元"]/1e4-rep["负向金额_万"], 2), "见复算值", "CSV 求和 amt<0")

# ============ B. 11月本地明细 ============
nv = rd(NOV)
nv["amt"] = nv["金额(元)"].astype(float)
nv["客户编码"] = nv["客户编码"].str.strip()
R["NOV"] = {
    "行数": len(nv),
    "正向笔数": int((nv["amt"] >= 0).sum()),
    "正向金额_万": round(nv.loc[nv["amt"] >= 0, "amt"].sum()/1e4, 2),
    "负向笔数": int((nv["amt"] < 0).sum()),
    "负向金额_元": round(nv.loc[nv["amt"] < 0, "amt"].sum(), 2),
    "客户数": int(nv["客户编码"].nunique()),
    "日期区间": [nv["业务日期"].min(), nv["业务日期"].max()],
    "按来源_正向": (nv[nv["amt"] >= 0].groupby("单据来源")["amt"]
                 .agg(["count", "sum"]).assign(万=lambda d: (d["sum"]/1e4).round(2))
                 .drop(columns="sum").reset_index().to_dict("records")),
}
add_diff("11月·总行数", 541, len(nv), len(nv)-541, "一致" if len(nv) == 541 else "不一致", "CSV 行数")
add_diff("11月·正向笔数", 540, R["NOV"]["正向笔数"], R["NOV"]["正向笔数"]-540,
         "一致" if R["NOV"]["正向笔数"] == 540 else "不一致", "amt>=0 计数")
add_diff("11月·正向金额(万)", 322.09, R["NOV"]["正向金额_万"], round(R["NOV"]["正向金额_万"]-322.09, 2),
         "一致" if abs(R["NOV"]["正向金额_万"]-322.09) < 0.01 else "不一致", "amt>=0 求和")
add_diff("11月·客户数", 47, R["NOV"]["客户数"], R["NOV"]["客户数"]-47,
         "一致" if R["NOV"]["客户数"] == 47 else "不一致", "客户编码去重")

# ============ C. G采通订单快照 ============
fo = rd(FACT)
fo["order_amt"] = fo["order_amt"].astype(float)
fo["order_date"] = pd.to_datetime(fo["order_date"])
R["FACT"] = {
    "行数": len(fo),
    "金额_元": round(float(fo["order_amt"].sum()), 2),
    "日期区间": [str(fo["order_date"].min().date()), str(fo["order_date"].max().date())],
    "销售员": sorted(fo["sales_id"].unique().tolist()),
    "平台": fo["platform_channel"].value_counts().to_dict(),
    "状态_单数": fo["deliver_status"].value_counts().to_dict(),
    "状态_金额_万": (fo.groupby("deliver_status")["order_amt"].sum()/1e4).round(2).to_dict(),
    "data_source": fo["data_source"].value_counts().to_dict(),
    "evidence_level": fo["evidence_level"].value_counts().to_dict(),
}
key = ["platform_channel", "order_no_platform"]
dd = fo.drop_duplicates(subset=key, keep="first")
R["FACT"]["去重后单数"] = len(dd)
R["FACT"]["去重后金额_元"] = round(float(dd["order_amt"].sum()), 2)
R["FACT"]["镜像单数"] = len(fo) - len(dd)
R["FACT"]["镜像金额_元"] = round(float(fo["order_amt"].sum() - dd["order_amt"].sum()), 2)
R["FACT"]["重复单号组"] = int(fo[fo.duplicated(subset=key, keep=False)]["order_no_platform"].nunique())
R["FACT"]["提交期_峰值单日"] = str(fo.groupby(fo["order_date"].dt.date).size().idxmax())

big = fo[fo["order_amt"] >= 500000][["order_id", "order_no_platform", "cust_id", "order_date", "order_amt", "deliver_status"]]
R["FACT"]["大额>=50万"] = [
    {"order_id": r.order_id, "order_no": r.order_no_platform, "cust_id": r.cust_id,
     "date": str(r.order_date.date()), "amt": float(r.order_amt), "status": r.deliver_status}
    for r in big.itertuples()]
R["FACT"]["大额合计_元"] = round(float(big["order_amt"].sum()), 2)

for item, rep_v, calc_v, tol in [
    ("快照·原始单数", 6961, len(fo), 0),
    ("快照·原始金额(万)", 4572.45, round(fo["order_amt"].sum()/1e4, 2), 0.01),
    ("快照·去重后单数", 6920, len(dd), 0),
    ("快照·去重后金额(万)", 4400.78, round(dd["order_amt"].sum()/1e4, 2), 0.01),
]:
    d = round(calc_v-rep_v, 2)
    add_diff(item, rep_v, calc_v, d, "一致" if abs(d) <= tol else "不一致", "CSV 独立复算")
add_diff("快照·大额>=50万合计(元)", 2179645.00, R["FACT"]["大额合计_元"],
         round(R["FACT"]["大额合计_元"]-2179645.00, 2),
         "一致" if abs(R["FACT"]["大额合计_元"]-2179645.00) < 1 else "不一致",
         "订单级 order_amt>=50万 求和（2单：809,645 + 1,370,200）")

# ============ D. V3.1 77户台账勾稽 ============
vf = rd(V31FACT)
vf["amt"] = vf["金额(元)"].astype(float)
vf["客户编码"] = vf["客户编码"].str.strip()
vm = rd(V31MAIN)
vm["客户编码"] = vm["客户编码"].str.strip()
R["V31"] = {
    "事实表行数": len(vf),
    "事实表金额_万": round(float(vf["amt"].sum())/1e4, 2),
    "事实表日期区间": [vf["业务日期"].min(), vf["业务日期"].max()],
    "客户数": int(vf["客户编码"].nunique()),
    "主表行数": len(vm),
    "负向笔数": int((vf["amt"] < 0).sum()),
    "负向金额_元": round(float(vf.loc[vf["amt"] < 0, "amt"].sum()), 2),
    "销售员分布": vf["销售员"].value_counts().to_dict(),
}
R["V31"]["正向金额_万"] = round(float(vf.loc[vf["amt"] >= 0, "amt"].sum())/1e4, 2)

# 主表逐户勾稽
agg = vf.groupby("客户编码").agg(明细笔数=("amt", "size"), 明细金额=("amt", "sum"))
chk = vm.set_index("客户编码").copy()
chk["台账笔数"] = chk["订单笔数"].astype(int)
chk["台账金额_元"] = (chk["交易金额(万元)"].astype(float)*1e4).round(2)
chk = chk.join(agg, how="left").fillna({"明细笔数": 0, "明细金额": 0})
chk["笔数差"] = chk["明细笔数"] - chk["台账笔数"]
chk["金额差_元"] = (chk["明细金额"] - chk["台账金额_元"]).round(2)
chk["勾稽判定"] = chk.apply(
    lambda r: "一致" if (r["笔数差"] == 0 and abs(r["金额差_元"]) <= 1) else "不一致", axis=1)
chk["台账客单价_元"] = (chk["客单价(元)"].astype(float)).round(2)
chk["复算客单价_元"] = (chk["明细金额"]/chk["台账笔数"]).round(2)
chk["客单价差_元"] = (chk["复算客单价_元"] - chk["台账客单价_元"]).round(2)
out_cols = ["客户名称", "台账笔数", "明细笔数", "笔数差", "台账金额_元", "明细金额",
            "金额差_元", "勾稽判定", "台账客单价_元", "复算客单价_元", "客单价差_元"]
chk_out = chk.reset_index()[["客户编码"] + out_cols].sort_values("金额差_元", key=abs, ascending=False)
chk_out.to_csv(os.path.join(OUT, "77户主表与明细勾稽.csv"), index=False, encoding="utf-8-sig")
R["V31"]["勾稽不一致户数"] = int((chk["勾稽判定"] == "不一致").sum())
R["V31"]["勾稽差异最大TOP5"] = [
    {"客户编码": r["客户编码"], "客户": r["客户名称"], "笔数差": int(r["笔数差"]),
     "金额差_元": float(r["金额差_元"])}
    for _, r in chk_out.head(5).iterrows()]

add_diff("77户·客户数", 77, R["V31"]["客户数"], R["V31"]["客户数"]-77,
         "一致" if R["V31"]["客户数"] == 77 else "不一致", "客户编码去重")
add_diff("77户·主表与事实表勾稽不一致户数", 0, R["V31"]["勾稽不一致户数"],
         R["V31"]["勾稽不一致户数"], "需复核" if R["V31"]["勾稽不一致户数"] else "一致",
         "逐户 明细笔数/金额 vs 主表订单笔数/交易金额")

# ============ E. 三套口径交叉 ============
fy_codes = set(fy["客户编码"].unique())
v31_codes = set(vm["客户编码"].unique())
nv_codes = set(nv["客户编码"].unique())
R["X"] = {
    "FY26户数": len(fy_codes), "V31户数": len(v31_codes), "11月户数": len(nv_codes),
    "FY26有_V31无": sorted(fy_codes - v31_codes),
    "V31有_FY26无": sorted(v31_codes - fy_codes),
    "11月有_FY26无": sorted(nv_codes - fy_codes),
}
# 77户在 FY26 窗口的业绩（供口径对照）
fy_amt = fy.groupby("客户编码")["amt"].sum()/1e4
R["X"]["77户_FY26正向业绩_万"] = round(sum(fy_amt.get(c, 0) for c in v31_codes), 2)
R["X"]["FY26全体正向_万"] = round(float(fy["amt"].sum())/1e4, 2)
R["X"]["V31_77户金额_万"] = R["V31"]["事实表金额_万"]
R["X"]["长春RDC_FY26_万"] = round(float(fy_amt.get("B0027-JLA001", 0)), 2)
R["X"]["长春RDC_V31_万"] = round(float(chk.loc["B0027-JLA001", "台账金额_元"])/1e4, 2)

add_diff("口径交叉·FY26户数 vs 77户台账户数", 85, len(v31_codes),
         len(v31_codes)-85, "差异可解释：时间窗与销售员口径不同，详见报告",
         "FY26=2026-04-01~11-28销售员口径；V31=2026-04-01~09-20客户归属口径")
add_diff("口径交叉·长春RDC业绩(万)", 110.62, R["X"]["长春RDC_V31_万"],
         round(R["X"]["长春RDC_V31_万"]-110.62, 2),
         "口径不同不可直接相减（FY26仅9月以来 vs V31为4-9月）", "分客户求和")

# 写出
pd.DataFrame(DIFF).to_csv(os.path.join(OUT, "复算与差异清单.csv"), index=False, encoding="utf-8-sig")
with open(os.path.join(OUT, "复算结果.json"), "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=2, default=str)

print("=== FY26 ===")
print(json.dumps({k: v for k, v in R["FY26"].items() if k != "TOP10"}, ensure_ascii=False, indent=1, default=str))
print("=== NOV ===")
print(json.dumps(R["NOV"], ensure_ascii=False, indent=1, default=str))
print("=== FACT ===")
print(json.dumps({k: v for k, v in R["FACT"].items() if k != "大额>=50万"}, ensure_ascii=False, indent=1, default=str))
print("=== V31 ===")
print(json.dumps(R["V31"], ensure_ascii=False, indent=1, default=str))
print("=== X ===")
print(json.dumps(R["X"], ensure_ascii=False, indent=1, default=str))
print("=== DIFF ===")
for d in DIFF:
    print(f'{d["判定"]}\t{d["核验项"]}\t台账={d["台账值"]}\t复算={d["复算值"]}\t差={d["差异"]}')
