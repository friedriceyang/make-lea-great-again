# -*- coding: utf-8 -*-
"""20 证据回填 A 表：USCC/登记状态/公开核验状态；同步 4 条待核验疑点；C 级经营范围升级类型。
只回填已落盘 A 表，不新增行；不改 ops.db。回填结果同步 csv 与 xlsx。"""
import sys, io, os, json
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import OUT_DIR

A_PATH = os.path.join(OUT_DIR, "A_主体主档核查台账.csv")
EV_PATH = os.path.join(OUT_DIR, "evidence", "公开核验证据表.csv")

A = pd.read_csv(A_PATH, dtype=str).fillna("")
ev = pd.read_csv(EV_PATH, dtype=str).fillna("")

ev_by_code, ev_by_name = {}, {}
for _, r in ev.iterrows():
    if r["客户编码"].strip() and r["客户编码"].strip() != "台账未列客户编码":
        ev_by_code[r["客户编码"].strip()] = r
    if r["主体名称(台账现名)"].strip():
        ev_by_name[r["主体名称(台账现名)"].strip()] = r

def match_ev(name, code):
    if code and code in ev_by_code:
        return ev_by_code[code]
    if name in ev_by_name:
        return ev_by_name[name]
    for k, r in ev_by_name.items():
        if k and (k in name or name in k):
            return r
    return None

# 证据表有、A 表无的主体（不新增行，仅记录）
a_names = set(A["现名称"])
ev_only = []
for _, r in ev.iterrows():
    nm = r["主体名称(台账现名)"].strip()
    if nm and nm not in a_names and not any(nm in x or x in nm for x in a_names):
        ev_only.append(nm)

PENDING_FLAGS = {
    "北京轻舟行国际旅行社有限公司": "【待核验】2026-08-11 核准简易注销与台账交易月份 2026-04/05/06/09 交叉；缺注销前交易背景与主体有效性凭证，向内部台账/工商原文核，影响主体是否仍可建档。",
    "东陆装备科技有限公司": "【待核验】USCC 前缀 210106（沈阳）与公开摘要登记地安徽蚌埠五河不一致；缺迁入/换证记录或摘要差错复核，向工商原文核，影响主体归属地与资质判断。",
    "南京迈正智能科技有限公司": "【待核验】天眼查摘要载历史曾因住所无法联系被列入经营异常名录；当前是否移出未取得，向工商原文核，影响主体信用风险判断。",
    "沈阳天章乐活公社商贸有限公司": "【待核验】第二股东未取得；未见其与天章集团直接持股公开证据；关联公司定性待内部股权台账+工商原文复核。",
}

TRADE_SCOPE = ["批发", "零售", "销售", "百货", "贸易", "商贸", "工贸", "纺织品"]
upgraded, still_unknown, verified = [], [], []

for idx, row in A.iterrows():
    ev_row = match_ev(row["现名称"], row["客户编码"])
    if ev_row is None:
        still_unknown.append(row["现名称"]) if row["主体类型"] == "无法判定" else None
        continue
    verified.append(row["现名称"])
    # 回填三列
    uscc = ev_row["统一社会信用代码"].strip()
    if uscc and uscc != "未取得":
        A.at[idx, "统一社会信用代码"] = uscc
    reg = ev_row["登记状态"].strip()
    if reg:
        A.at[idx, "登记状态"] = reg
    hit = ev_row["名称命中情况"]
    if "未命中" in hit:
        A.at[idx, "公开核验状态"] = "未取得公开证据"
    elif "B" in ev_row["证据等级"]:
        A.at[idx, "公开核验状态"] = "已核验·B 级"
    elif "不一致" in hit:
        A.at[idx, "公开核验状态"] = "名称不一致·待核验"
    else:
        A.at[idx, "公开核验状态"] = "已核验·C 级摘要"
    # 待核验疑点同步
    if row["现名称"] in PENDING_FLAGS:
        A.at[idx, "待核验事项"] = (A.at[idx, "待核验事项"] + "；" + PENDING_FLAGS[row["现名称"]]).strip("；")
    # 类型升级：无法判定 + C 级经营范围含批发零售销售类 → 经销商·贸易商
    if row["主体类型"] == "无法判定":
        scope = ev_row["经营范围要点"]
        if any(k in scope for k in TRADE_SCOPE):
            old = row["主体类型"]
            A.at[idx, "主体类型"] = "经销商·贸易商"
            A.at[idx, "类型判定依据"] = row["类型判定依据"] + "；【升级】依据：C 级工商摘要·经营范围含批发/零售/销售类，具转售分销特征"
            A.at[idx, "证据等级"] = "C（第三方工商摘要，见 evidence/公开核验证据表.csv）"
            upgraded.append(row["现名称"])
        else:
            still_unknown.append(row["现名称"])
    else:
        if row["主体类型"] == "无法判定":
            still_unknown.append(row["现名称"])

# 保存 csv + xlsx
A.to_csv(A_PATH, index=False, encoding="utf-8-sig")
A.to_excel(A_PATH.replace(".csv", ".xlsx"), index=False)
ent = A.copy()
ent.to_pickle(os.path.join(OUT_DIR, "evidence", "_ent.pkl"))
ent.to_csv(os.path.join(OUT_DIR, "evidence", "_unified_entities.csv"), index=False, encoding="utf-8-sig")

stats = {
    "A 主体总数": len(A),
    "证据已核验回填户数": len(verified),
    "类型升级户数": len(upgraded),
    "升级名单": upgraded,
    "仍无法判定户数": len(still_unknown),
    "仍无法判定名单": still_unknown,
    "证据表有而 A 表无的主体（未新增行）": ev_only,
    "公开核验状态分布": A["公开核验状态"].value_counts().to_dict(),
    "主体类型分布": A["主体类型"].value_counts().to_dict(),
}
with open(os.path.join(OUT_DIR, "metrics_backfill.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print(json.dumps(stats, ensure_ascii=False, indent=2))
