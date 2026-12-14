# -*- coding: utf-8 -*-
"""05杨炒锅 · 1127 主台账结构核验：字段缺失率、编号唯一性、跨表关联完整性"""
import os, json
import pandas as pd

P = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx"
OUT = r"D:\makeleagreatagain\03_业务数据\数据台账\20261130_数据核验\核验底稿"

sheets = ["商机主台账", "客户主档案", "跟进任务台账", "数据质量与风险台账", "商机关联索引", "历史采购明细表"]
d = {s: pd.read_excel(P, sheet_name=s, dtype=str).fillna("") for s in sheets}

R = {}
miss_rows = []
for s, df in d.items():
    for col in df.columns:
        rate = round(float((df[col].astype(str).str.strip() == "").mean()*100), 1)
        miss_rows.append({"表": s, "字段": col, "缺失率%": rate, "行数": len(df)})
pd.DataFrame(miss_rows).to_csv(os.path.join(OUT, "1127主台账_字段缺失率.csv"), index=False, encoding="utf-8-sig")

R["表行数"] = {s: len(df) for s, df in d.items()}
R["高缺失字段(>50%)"] = [m for m in miss_rows if m["缺失率%"] > 50]

# 编号唯一性
uniq = {}
for s, col in [("商机主台账", "商机编号"), ("客户主档案", "客户编号"),
               ("跟进任务台账", "任务编号"), ("数据质量与风险台账", "数据问题编号")]:
    c = d[s][col]
    uniq[s] = {"行数": len(c), "唯一值": int(c.nunique()), "重复": int(len(c)-c.nunique()),
               "空值": int((c.str.strip() == "").sum())}
R["编号唯一性"] = uniq

# 跨表关联
opp_ids = set(d["商机主台账"]["商机编号"].str.strip())
cust_ids = set(d["客户主档案"]["客户编号"].str.strip())
R["关联核验"] = {
    "任务关联商机_孤儿": sorted(set(d["跟进任务台账"]["关联商机编号"].str.strip())-opp_ids-{""}),
    "任务关联客户_孤儿": sorted(set(d["跟进任务台账"]["关联客户编号"].str.strip())-cust_ids-{""}),
    "索引关联商机_孤儿": sorted(set(d["商机关联索引"]["关联商机编号"].str.strip())-opp_ids-{""}),
    "索引关联客户_孤儿": sorted(set(d["商机关联索引"]["客户编号"].str.strip())-cust_ids-{""}),
    "历史采购关联客户_孤儿": sorted(set(d["历史采购明细表"]["客户编号"].str.strip())-cust_ids-{""}),
}
# 商机等级/状态取值一致性
R["商机等级取值"] = d["商机主台账"]["商机等级"].value_counts().to_dict()
R["商机状态取值"] = d["商机主台账"]["商机状态"].value_counts().to_dict()
R["质量台账状态"] = d["数据质量与风险台账"]["处理状态"].value_counts().to_dict()

print(json.dumps(R, ensure_ascii=False, indent=1))
with open(os.path.join(OUT, "1127主台账结构核验.json"), "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=2)
