# -*- coding: utf-8 -*-
"""03杨炒饼：按底册分层与研究底稿生成客户策略分册（内部准备稿）。
只读 roster/research，不写 ops.db；金额只用台账 amt_wan 与 v37.amt_wan，不相加。
"""
import json, io, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROSTER = os.path.join(BASE, "customer_roster_20261203.json")
RESEARCH = os.path.join(BASE, "customer_research_20261203.json")
OUT = os.path.join(BASE, "customer_strategy_section_20261203.json")

THIN = {"沈阳牧泽贸易有限公司", "甘南领先未来科技有限公司", "南通蓝洁纺织品有限公司"}
RECENT_PERIODS = {"2026-10", "2026-11", "2026-12"}


def load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def doubt_of(tier_check):
    """从研究底稿 tier_check 提取存疑句（去掉前缀「存疑：」）。"""
    if not tier_check:
        return ""
    if tier_check.startswith("存疑"):
        return re.sub(r"^存疑[：:]\s*", "", tier_check).strip()
    return ""


def track_for(x):
    tier = x["tier"]
    st = x.get("struct_type") or ""
    risk = x.get("risk_tags") or ""
    periods = (x.get("v37") or {}).get("periods") or []
    recent = any(p in RECENT_PERIODS for p in periods)
    silent = "沉默" in risk
    if tier == "A":
        if recent and not silent and "高复购" in st:
            return "维护加固"
        return "复购激活"
    if tier == "B":
        if "高复购" in st and recent:
            return "复购激活"
        return "培育观察"
    return "培育观察"


def ledger_basis(x):
    v37 = x.get("v37") or {}
    periods = v37.get("periods") or []
    p = "、".join(periods) if periods else "无 v37 记录"
    cats = v37.get("cats") or {}
    cat_s = "、".join(f"{k}{v}" for k, v in cats.items()) if cats else "无 v37 品类记录"
    return (
        f"台账口径：累计成交 {x.get('amt_wan')} 万元 / {x.get('orders')} 笔，"
        f"{x.get('months')} 个有单月，复购 {x.get('repurchase')} 笔，{x.get('categories')} 个品类；"
        f"结构类型「{x.get('struct_type') or '未标注'}」；风险标记：{x.get('risk_tags') or '无'}；"
        f"主力品类：{x.get('top_l2') or '未标注'}。"
        f"v37 去重整单：{v37.get('orders', 0)} 笔 / {v37.get('amt_wan', 0)} 万元，"
        f"最近成交 {v37.get('last_date') or '无'}，有单月份 {p}，品类分布 {cat_s}。"
        f"（来源：底册 amt_wan/orders/months/repurchase/categories/struct_type/risk_tags/top_l2/v37；研究底稿 value_basis/tier_check；两套口径不相加、不互算同比）"
    )


def build_ledger(x, rv):
    tier = x["tier"]
    track = track_for(x)
    v37 = x.get("v37") or {}
    main = x.get("top_l2") or "未标注品类"
    doubt = doubt_of(rv.get("tier_check", ""))

    if track == "维护加固":
        entry = (f"以既有主力品类（{main}）的持续成交为基础巩固现有复购关系："
                 f"台账 {x.get('orders')} 笔、复购 {x.get('repurchase')} 笔，"
                 f"v37 有单月份 {('、'.join(v37.get('periods') or []) or '无记录')}。")
        nxt = "梳理历史成交品类与履约记录，在授权范围内维护既有合作节奏，跟踪是否出现续采需求信号；商务条件待业务核价与授权后另行确认。"
    elif track == "复购激活":
        entry = (f"以历史成交品类（{main}）为线索，先核实复购连续性："
                 f"台账 {x.get('orders')} 笔、复购 {x.get('repurchase')} 笔，"
                 f"v37 最近成交 {v37.get('last_date') or '无记录'}。")
        nxt = "核对最近成交时点与复购中断/沉默原因，整理历史成交品类清单，待授权后再接触核实续采意向；样本与信号不足前不做成交型判断。"
    else:
        entry = (f"以现有少量成交记录（{main}）为线索先补全画像与需求样本："
                 f"台账 {x.get('orders')} 笔 / {x.get('amt_wan')} 万元，"
                 f"结构类型「{x.get('struct_type') or '未标注'}」。")
        nxt = "补录行业/主营画像与成交结构，持续观察台账与 v37 新增成交信号；样本不足前不安排成交型动作，不推断未验证品类需求。"

    if doubt:
        nxt = f"先核实研究底稿标注疑点：{doubt}；疑点澄清前不进入成交型开发。" + nxt

    basis = ledger_basis(x)
    if doubt:
        basis += f" 研究底稿 tier_check：{rv.get('tier_check')}。"
    ev = "事实" if rv.get("evidence") == "事实" else "待核实"
    return {"cust_id": x.get("cust_id", "") or "", "grade": tier,
            "strategy": {"track": track, "entry": entry, "next": nxt, "basis": basis, "evidence": ev}}


def build_thin(x, rv):
    v37 = x.get("v37") or {}
    periods = v37.get("periods") or []
    cats = v37.get("cats") or {}
    cat_s = "、".join(f"{k}{v}" for k, v in cats.items()) if cats else "无"
    entry = (f"基于 v37 已有少量成交事实先验证需求与复购可能：v37 去重整单 {v37.get('orders', 0)} 笔 / "
             f"{v37.get('amt_wan', 0)} 万元，最近成交 {v37.get('last_date') or '无'}，"
             f"有单月份 {'、'.join(periods) or '无'}，品类分布 {cat_s}；样本薄、置信度低。")
    nxt = "补充台账记录与复购样本，核实主体资质与需求品类；样本补齐前不定级、不出成交型结论。"
    basis = (f"研究底稿 value_basis：{rv.get('value_basis', '')} "
             f"（来源：v37 去重整单口径；未入 customers 台账，in_db=false；样本薄，结论置信度低）")
    return {"cust_id": "", "grade": "待评定",
            "strategy": {"track": "薄样本验证", "entry": entry, "next": nxt,
                         "basis": basis, "evidence": "待核实"}}


def build_empty(x, rv):
    extra = ""
    gaps = rv.get("data_gaps") or []
    for g in gaps:
        if "近似" in g or "关联" in g:
            extra = f" 另：{g}。"
    entry = "暂无成交证据，先建档观察、待需求信号；无台账成交记录与 v37 记录，不评级、不推断需求品类。"
    nxt = "先完成主体建档与资料登记，持续观察台账/v37 是否补录成交信号；待有成交样本或授权后再评估开发路径，本轮不主动接触。"
    basis = (f"研究底稿 value_basis：{rv.get('value_basis', '')}；tier_check：{rv.get('tier_check', '')}。"
             f"（来源：底册 roster_status=名单新增·暂无成交；口径包第 8 条：无成交记录不评级不推断需求）{extra}")
    return {"cust_id": "", "grade": "待评定",
            "strategy": {"track": "待开发培育", "entry": entry, "next": nxt,
                         "basis": basis, "evidence": "待核实"}}


def main():
    roster = load(ROSTER)
    research = load(RESEARCH)
    rs = research["research"]
    strategy = {}
    for x in roster["customers"]:
        name = x["name"]
        rv = rs.get(name, {})
        status = x.get("roster_status", "")
        if status == "名单新增·薄样本" or name in THIN:
            strategy[name] = build_thin(x, rv)
        elif status == "名单新增·暂无成交":
            strategy[name] = build_empty(x, rv)
        else:
            strategy[name] = build_ledger(x, rv)

    out = {
        "meta": {
            "generated_at": "2026-12-03",
            "owner": "杨帆",
            "sources": ["customer_roster_20261203.json", "customer_research_20261203.json"],
            "note": "内部准备稿；未授权不外联、不报价、不承诺供货/交期",
        },
        "strategy": strategy,
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    # 统计
    import collections
    grades = collections.Counter(v["grade"] for v in strategy.values())
    tracks = collections.Counter(v["strategy"]["track"] for v in strategy.values())
    print("户数:", len(strategy))
    print("grade:", dict(grades))
    print("track:", dict(tracks))


if __name__ == "__main__":
    main()
