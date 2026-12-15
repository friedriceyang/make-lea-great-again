# -*- coding: utf-8 -*-
"""客户评估去风险化（可重复执行，靠 CUSTVOL-V1 标记防重）：
   ① 06 客户清单：删「风险」列，改「体量」档（按台账累计金额分档）
   ② 客户档案弹窗：⑤ 风险记录 → ⑤ 交易体量（体量档/金额/订单/户均单值）
   ③ 07 风险与决策页：两块风险面板标注「仅风控视图，不参与客户分层与评级」
"""
import io
import os

ZT = os.environ.get("MLGA_ROOT") or r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
P = os.path.join(ZT, "nightcity_edit", "src", "template.html")

t = io.open(P, encoding="utf-8").read()
if "CUSTVOL-V1" in t:
    print("already patched:", P)
    raise SystemExit(0)

def rep(old, new, tag):
    global t
    if old not in t:
        raise SystemExit("MISS[%s]: %s" % (tag, old[:80]))
    t = t.replace(old, new, 1)

# 体量档工具函数
rep("const tierLabel=t=>t==='待评定'?'待评定':(t?t+' 类':'—');",
"""const tierLabel=t=>t==='待评定'?'待评定':(t?t+' 类':'—');
/* CUSTVOL-V1 客户体量档：只看台账累计金额，风险标记不参与评估 */
const volLabel=a=>a>=100?'大体量':a>=50?'中大':a>=10?'中量':a>0?'小量':'未成交';
const volCls=a=>a>=100?'tg-a':a>=50?'tg-b':a>=10?'tg-c':'tg-d';""",
    "vol-fn")

# ① 客户清单：风险列 → 体量列
rep("['订单','r'],['风险']],r.map(c=>",
    "['订单','r'],['体量']],r.map(c=>",
    "cust-th")
rep("""<td class="r">${c.o}</td><td><span class="tag ${riskTag(c.r||'')}">${esc(c.r||'—')}</span></td>""",
    """<td class="r">${c.o}</td><td><span class="tag ${volCls(c.a)}">${volLabel(c.a)}</span></td>""",
    "cust-td")

# ② 弹窗 ⑤ 块
rep("""${blk('⑤ 风险记录',[['风险标记',cv(c.r)],['风险标签',cv(c.rt)]],'风险标签来自台账待核标记，不表述为已认定事实风险。')}""",
"""${blk('⑤ 交易体量',[['体量档',volLabel(c.a)],['累计金额',c.a.toFixed(2)+' 万'],['订单数',n0(c.o)+' 笔'],['户均单值',c.o>0?n0(Math.round(c.a*10000/c.o))+' 元':'—']],'体量档按台账累计金额分档：≥100 万 大体量 / 50–100 万 中大 / 10–50 万 中量 / <10 万 小量；风险标记不再纳入客户评估。')}""",
    "cust-modal-vol")

# ③ 07 页两块加口径说明
rep("${panel('客户风险分布','基于台账风险标记'",
    "${panel('客户风险分布','台账风险标记 · 仅风控视图，不参与客户分层与评级'",
    "risk-donut")
rep("${panel('高风险客户 TOP12','台账风险标记 · 按金额'",
    "${panel('高风险客户 TOP12','台账风险标记 · 仅风控视图 · 不参与客户评级'",
    "risk-top12")

# ④ 口径提示补一句
rep("分层、主体类型待 P-02 核验，历史购买不等于当前需求。",
    "分层、主体类型待 P-02 核验，历史购买不等于当前需求；风险标记已不纳入客户评估，客户价值改按体量（累计金额 / 订单数）+ 分层判断。",
    "cust-note")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("patched cust no-risk ->", P, len(t.encode("utf-8")), "B")