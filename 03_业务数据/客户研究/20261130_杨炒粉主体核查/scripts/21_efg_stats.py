# -*- coding: utf-8 -*-
"""21 汇总 E/F/G 所需统计数字（全部读自已落盘台账，不引入新数字）。"""
import sys, io, json, os
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import OUT_DIR

A = pd.read_csv(os.path.join(OUT_DIR, "A_主体主档核查台账.csv"), dtype=str).fillna("")
B = pd.read_csv(os.path.join(OUT_DIR, "B_主体归并建议表.csv"), dtype=str).fillna("")
C = pd.read_csv(os.path.join(OUT_DIR, "C_异常清单.csv"), dtype=str).fillna("")
D = pd.read_csv(os.path.join(OUT_DIR, "D_口径对照表.csv"), dtype=str).fillna("")

A["金额(万元)"] = pd.to_numeric(A["金额(万元)"], errors="coerce").fillna(0)
A["关联订单笔数"] = pd.to_numeric(A["关联订单笔数"], errors="coerce").fillna(0).astype(int)

print("=== 类型分布（户数 / 金额万 / 占比） ===")
tot = A["金额(万元)"].sum()
g = A.groupby("主体类型").agg(户数=("现名称", "count"), 金额=("金额(万元)", "sum")).sort_values("金额", ascending=False)
g["金额占比%"] = (g["金额"] / tot * 100).round(1)
print(g.to_string())
print("A 总金额(万):", round(tot, 2), " 总户数:", len(A))

print("\n=== B 归并建议分布 ===")
print(B["是否建议合并(是/否/仅观察)"].value_counts().to_dict())
for act in B["是否建议合并(是/否/仅观察)"].unique():
    sub = B[B["是否建议合并(是/否/仅观察)"] == act]
    print(act, "组数:", len(sub), " 涉及成员:", sub["成员名称"].str.cat(sep="；")[:120])

print("\n=== TOP10 ===")
top = A.sort_values("金额(万元)", ascending=False).head(10)
for _, r in top.iterrows():
    print(f"{r['主体编号']} | {r['现名称']} | {r['主体类型']} | {r['关联订单笔数']}笔 | {r['金额(万元)']}万 | {r['首交易日期']}~{r['末交易日期']} | {r['公开核验状态']} | {r['统一社会信用代码']}")

print("\n=== TOP11-20 ===")
for _, r in A.sort_values("金额(万元)", ascending=False).iloc[10:20].iterrows():
    print(f"{r['主体编号']} | {r['现名称']} | {r['主体类型']} | {r['金额(万元)']}万")

print("\n=== 公开核验状态分布 ===")
print(A["公开核验状态"].value_counts().to_dict())

print("\n=== C 表金额影响列 ===")
for _, r in C.iterrows():
    print(r["异常项ID"], "|", r["类别"], "|", r["金额影响"][:40])
