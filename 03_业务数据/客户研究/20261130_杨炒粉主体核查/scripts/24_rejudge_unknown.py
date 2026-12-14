# -*- coding: utf-8 -*-
"""24 第三轮：按收货点性质逐户复判 13 户无法判定主体；21 户无证据保持无法判定。
只改 A 表类型/依据/待核验事项，不改 ops.db；同步 csv/xlsx 与 ent 缓存。"""
import sys, io, os, json
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import OUT_DIR

A_PATH = os.path.join(OUT_DIR, "A_主体主档核查台账.csv")
A = pd.read_csv(A_PATH, dtype=str).fillna("")

# 改判决定：type=None 表示保留无法判定
DECISIONS = {
    "S-027": ("服务商·撮合方",
        "依据：收货点性质=单位信箱（宗场镇陆鹰大道666号7-1信箱，指向终端单位）+ 订单来源=JD京东；局限：收货点判定的是订单最终使用方，主体自身是否代采/撮合未证，置信度中【推断·中；待工商原文/内部客户档案核】",
        None),
    "S-028": ("经销商·贸易商",
        "依据：收货点性质=居民小区/商业公寓/汽配城/创业中心等散单配送点（流通环节特征）+ 订单来源=JD京东；局限：主体自身是否转售分销未证，置信度中【推断·中；待工商原文/内部客户档案核】",
        None),
    "S-029": (None, None,
        "【待核验】收货点矛盾：5 次新兵营二大队101信箱（营区终端）与竹一村委、深圳福田地址并存，终端/流通指向冲突；待核主体身份与收货单位性质。"),
    "S-034": (None, None,
        "【待核验】收货点为普通街道门牌（兴隆大道二号/象山大道六号/绿营超市对面），无明确终端单位或流通地标，性质不明；待工商摘要或内部客户档案补证。"),
    "S-035": ("服务商·撮合方",
        "依据：收货点性质=人武部/武装部门卫室（终端单位）+ 订单来源=JD京东；局限：主体自身是否代采未证，置信度中【推断·中；待工商原文/内部客户档案核】",
        None),
    "S-042": (None, None,
        "【待核验】收货点混杂：台州海警局（终端）与海岛村镇/码头/工业点并存，终端与流通指向不清；待核主体身份。"),
    "S-043": (None, None,
        "【待核验】收货点为居民小区/村镇/院西门，无明确终端单位或流通地标，性质不明；待工商摘要或内部客户档案补证。"),
    "S-046": (None, None,
        "【待核验】收货点矛盾：总队医院（终端）与京福公路10号仓库（流通）并存，指向冲突；待核主体身份。"),
    "S-049": (None, None,
        "【待核验】收货点为村镇街道门牌，无明确地标，性质不明；待工商摘要或内部客户档案补证。"),
    "S-053": ("经销商·贸易商",
        "依据：收货点性质=菜鸟驿站（流通环节代收点）+ 订单来源=JD京东；局限：主体自身身份未证，置信度中【推断·中；待工商原文/内部客户档案核】",
        None),
    "S-060": ("服务商·撮合方",
        "依据：收货点性质=大学周边五号楼（院校周边）+ 订单来源=JD京东；局限：院校信号弱、主体自身是否代采未证，置信度中【推断·中；待工商原文/内部客户档案核】",
        None),
    "S-062": (None, None,
        "【待核验】收货点“内场”含义不明，无终端/流通地标；待工商摘要或内部客户档案补证。"),
    "S-064": (None, None,
        "【待核验】收货点“人五部”疑为单位/部队部门简称，与米业对面商业参照混杂，是否终端单位待核。"),
}

changed = []
for sid, (typ, basis, pending) in DECISIONS.items():
    idx = A.index[A["主体编号"] == sid]
    if len(idx) == 0:
        continue
    i = idx[0]
    if typ:
        old = A.at[i, "主体类型"]
        A.at[i, "主体类型"] = typ
        A.at[i, "类型判定依据"] = basis
        changed.append((sid, A.at[i, "现名称"], old, typ))
    if pending:
        A.at[i, "待核验事项"] = (A.at[i, "待核验事项"] + "；" + pending).strip("；")

# S-078 编码空显示为「无编码」
A.loc[A["客户编码"] == "", "客户编码"] = "无编码"

A.to_csv(A_PATH, index=False, encoding="utf-8-sig")
A.to_excel(A_PATH.replace(".csv", ".xlsx"), index=False)
A.to_pickle(os.path.join(OUT_DIR, "evidence", "_ent.pkl"))
A.to_csv(os.path.join(OUT_DIR, "evidence", "_unified_entities.csv"), index=False, encoding="utf-8-sig")

# 覆盖率统计
A["金额(万元)"] = pd.to_numeric(A["金额(万元)"], errors="coerce").fillna(0)
judged = A[A["主体类型"] != "无法判定"]
unknown = A[A["主体类型"] == "无法判定"]
k23 = A[A["客户编码"] != "无编码"]
k23_judged = k23[k23["主体类型"] != "无法判定"]
k23_unknown = k23[k23["主体类型"] == "无法判定"]
stats = {
    "89户口径_实质判定户数": len(judged),
    "89户口径_无法判定户数": len(unknown),
    "89户口径_覆盖率%": round(len(judged) / len(A) * 100, 1),
    "77户口径_实质判定户数": len(k23_judged),
    "77户口径_无法判定户数": len(k23_unknown),
    "77户口径_覆盖率%": round(len(k23_judged) / len(k23) * 100, 1),
    "90%验收线_77户需达户数": 70,
    "77口径差距户数": 70 - len(k23_judged),
    "无法判定金额(万元)": round(unknown["金额(万元)"].sum(), 2),
    "改判明细": changed,
    "类型分布": A["主体类型"].value_counts().to_dict(),
}
with open(os.path.join(OUT_DIR, "metrics_rejudge.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print(json.dumps(stats, ensure_ascii=False, indent=2))
