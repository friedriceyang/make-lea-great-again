# -*- coding: utf-8 -*-
"""砍掉 07「风险与决策」整页（可重复执行，靠 NORISKPAGE-V1 标记防重）：
   - 导航 TABS 去掉 risk 项（后面的页签自动前移编号）
   - 删除 P.risk 视图函数（客户风险分布 / 审批中心 / 待核告警 / 高风险客户 TOP12）
   - 删除该页三个模块来源映射
   - 旧链接 #risk 由 router 的兜底自动回落到经营总览
"""
import io
import os

ZT = os.environ.get("MLGA_ROOT") or r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
P = os.path.join(ZT, "nightcity_edit", "src", "template.html")

t = io.open(P, encoding="utf-8").read()
if "NORISKPAGE-V1" in t:
    print("already patched:", P)
    raise SystemExit(0)

# ① 导航
old_tabs = "['cust','客户视图'],['risk','风险与决策'],['agent','Agent监控']"
assert old_tabs in t, "TABS miss"
t = t.replace(old_tabs, "['cust','客户视图'],['agent','Agent监控']", 1)

# ② 视图函数整块删除
i = t.find("P.risk=()=>{")
j = t.find("P.innov=()=>{")
assert i > 0 and j > i, "P.risk block not found"
t = t[:i] + t[j:]

# ③ 模块来源映射
for line in (
    "  '客户风险分布':{r:'02杨炒粉',s:'customers 台账风险标记（高/中/低）'},\n",
    "  '审批中心 · 待决策':{r:'00杨炒饭',s:'approvals 审批闸门 · 外部动作须人工授权'},\n",
    "  '待核告警':{r:'05杨炒锅',s:'alerts 告警台账 · 无显式等级/金额字段'},\n",
):
    assert line in t, "moduleS miss: " + line[:20]
    t = t.replace(line, "", 1)

# ④ 标记
t = t.replace("/* ---- router ---- */",
              "/* NORISKPAGE-V1 2026-12-15 风险与决策页整体下线（用户口径：风险不纳入评估，不做对应分析） */\n/* ---- router ---- */", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("removed risk page ->", P, len(t.encode("utf-8")), "B")