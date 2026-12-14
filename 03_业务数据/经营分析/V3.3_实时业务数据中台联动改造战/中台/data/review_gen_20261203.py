# -*- coding: utf-8 -*-
"""
06杨炒勺 · 客户复盘分册生成（2026-12-03）
- 只读 customer_roster_20261203.json / customer_research_20261203.json / ops.db(file:ro)
- 不写 ops.db；不联网；两套金额口径不相加、不互算同比；缺成本毛利不推算利润。
- 三态：事实（底册字段/库记录可复算）/ 推断（写推理链与置信度）/ 待核实（缺材料）。
"""
import json, sqlite3, sys, os, collections, re

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
ROSTER_P = os.path.join(BASE, "customer_roster_20261203.json")
RESEARCH_P = os.path.join(BASE, "customer_research_20261203.json")
DB_P = os.path.join(BASE, "ops.db")
OUT_P = os.path.join(BASE, "customer_review_section_20261203.json")

roster = json.load(open(ROSTER_P, encoding="utf-8"))
research = json.load(open(RESEARCH_P, encoding="utf-8"))["research"]
customers = roster["customers"]

# ---- 只读库：台账 last_date 复核 ----
con = sqlite3.connect("file:" + DB_P.replace("\\", "/") + "?mode=ro", uri=True)
last_date_db = {}
for _, name, ld in con.execute("select cust_id, name, last_date from customers"):
    last_date_db[name] = ld or ""
con.close()

EMPTY_TEXT = "无成交记录，不评级不推断需求。"

def periods_str(v37):
    return "、".join(v37.get("periods") or []) or "无"

def cats_str(cats):
    if not cats:
        return "无"
    return "、".join(f"{k}{v}笔" for k, v in cats.items())

def build_empty(c, r):
    return {
        "cust_id": c.get("cust_id", "") or "",
        "review": {
            "stability": EMPTY_TEXT,
            "repurchase": EMPTY_TEXT,
            "risk": EMPTY_TEXT,
            "advice": "补充台账与 v37 成交记录后再复盘定级；主体信息待 P-02 核验（本轮 P-04 阻断不联网检索）。",
            "basis": f"底册 in_db={str(c['in_db']).lower()}，台账无成交记录；v37 去重整单 orders={c['v37'].get('orders', 0)}、amt_wan={c['v37'].get('amt_wan', 0)}、last_date 为空、periods 为空。",
            "evidence": "待核实",
        },
    }

def build_thin(c, r):
    v = c["v37"]
    gaps = "；".join(r.get("data_gaps") or [])
    return {
        "cust_id": c.get("cust_id", "") or "",
        "review": {
            "stability": (
                f"样本薄、结论置信度低：现有 v37 去重整单 {v.get('orders', 0)} 笔、最近成交 {v.get('last_date') or '无'}，"
                f"有单月份 {periods_str(v)}；台账 customers 无记录。仅凭少量成交不外推连续性与复购规律。"
            ),
            "repurchase": (
                f"样本薄：现有 v37 品类分布 {cats_str(v.get('cats'))}；复购频次、跨品类结构待后续订单数据验证，不外推复购规律。"
            ),
            "risk": (
                f"台账记录缺失、主体资质与复购频次待核实；v37 订单状态/退款过滤口径待 05 炒锅从库内明细复核；样本不足，不出成交型结论。"
                + (f"待补材料：{gaps}" if gaps else "")
            ),
            "advice": "核对订单归属并补录台账，待成交样本与主体信息齐备后再复盘定级；本轮不主动对外联系客户。",
            "basis": (
                f"依据 v37 字段 orders={v.get('orders')}、amt_wan={v.get('amt_wan')}、last_date={v.get('last_date')}、"
                f"periods={v.get('periods')}、cats={v.get('cats')}；台账 in_db={str(c['in_db']).lower()}。"
                "推断与待核实项见研究底稿 data_gaps；本轮未联网检索。"
            ),
            "evidence": "事实/待核实",
        },
    }

def stability_db(c, r):
    v = c["v37"]
    ld = last_date_db.get(c["name"], "")
    facts = (
        f"【事实】台账口径：{c['orders']} 笔、{c['months']} 个有单月、复购 {c['repurchase']} 笔，"
        f"台账最近成交 {ld or '底册未载'}（customers 表 last_date）；"
        f"v37 去重整单：{v.get('orders', 0)} 笔、有单月 {periods_str(v)}，最近成交 {v.get('last_date') or '无记录'}。"
    )
    note = []
    pn = len(v.get("periods") or [])
    if v.get("orders", 0) > 0 and pn >= 2:
        if c["orders"] <= 2:
            note.append(
                "【推断】v37 侧多月份有成交记录；推理链：v37 多月份有单且最近成交落在近月，"
                "但台账样本仅少量成交、两口径差额与订单状态尚未复核，连续性判断置信度低、结论受限。"
            )
        else:
            note.append(
                "【推断】近月多月份有成交记录，短期连续性尚可；推理链：v37 多月份有单且最近成交落在近月，"
                "但两口径差额与订单状态尚未复核，稳定性结论受限；置信度中。"
            )
    elif v.get("orders", 0) > 0 and pn == 1:
        note.append(
            "【推断】成交集中于单一月份，持续性样本短；推理链：v37 仅有一个有单月，未见跨月连续记录；置信度低。"
        )
    elif v.get("orders", 0) == 0:
        note.append("【待核实】v37 侧无记录，成交仅见于台账口径，跨口径复核待 05 炒锅补源；近期活跃度无法从 v37 核验。")
    if "近期沉默" in (c.get("risk_tags") or ""):
        note.append("台账标注近期沉默，最近成交时点与订单状态待核，不据此认定流失。")
    return facts + " " + " ".join(note)

def repurchase_db(c, r):
    v = c["v37"]
    facts = (
        f"【事实】台账复购 {c['repurchase']} 笔、{c['categories']} 个品类；结构类型「{c['struct_type']}」；"
        f"主力二级品类 {c.get('repeat_l2') or '无记录'}，组合品类 {c.get('combo') or '无记录'}；"
        f"v37 品类分布 {cats_str(v.get('cats'))}。"
    )
    st = c["struct_type"]
    judge = []
    if c["orders"] <= 2 or c["repurchase"] <= 1:
        judge.append("【待核实】成交/复购样本不足，复购规律与客户粘性待后续订单数据验证。")
    elif "多品类" in st:
        judge.append("【推断】复购覆盖多品类，交叉结构相对较宽；推理链：台账品类数与 v37 品类分布均不止一类；置信度中。品类宽度以台账/v37 记录为准。")
    elif "双品类" in st:
        judge.append("【推断】双品类复购，结构偏窄；推理链：台账品类数为 2，跨品类扩展记录不足；置信度中。")
    elif "单品类" in st:
        judge.append("【推断】台账口径复购集中在单一品类，跨品类交叉销售空间未验证；推理链：台账品类数为 1、结构类型标单品类集中；置信度中。v37 侧品类分布与台账口径的差异待 05 炒锅复核。")
    return facts + " " + " ".join(judge)

def risk_db(c, r):
    tags = c.get("risk_tags") or "无"
    if tags == "无":
        out = ["台账未标注风险标签（无台账待核标记，非已认定风险）。"]
    else:
        out = [f"台账风险标记「{tags}」（台账待核标记，非已认定风险）。"]
    # 研究底稿存疑疑点前置
    tc = r.get("tier_check") or ""
    if "存疑" in tc:
        out.append(f"待核疑点：{tc}。")
    for ws in r.get("weak_signals") or []:
        out.append(f"迹象：{ws}。")
    if "红冲/退款" in tags:
        out.append("红冲/退款订单占比与净额口径待 05 炒锅从库内明细复核；当前无成本与利润核算数据，不推算净额与利润。")
    if "品类集中" in tags:
        out.append(f"品类集中于 {c.get('top_l2') or '主力品类'}，结构宽度待后续记录验证。")
    gaps = r.get("data_gaps") or []
    if gaps:
        out.append("待补材料：" + "；".join(gaps) + "。")
    return " ".join(out)

def advice_db(c, r):
    tags = c.get("risk_tags") or ""
    st = c["struct_type"]
    acts = []
    if "红冲/退款" in tags:
        acts.append("复核红冲/退款订单明细与净额口径后再评估成交质量")
    if "近期沉默" in tags:
        acts.append("核实最近成交时点与订单状态，判断转入培育观察的时点")
    if "存疑" in (r.get("tier_check") or ""):
        acts.append("核对台账与 v37 两套口径差额及过滤规则（本轮不相加、不互算同比）")
    if "单品类" in st:
        acts.append("复盘品类集中成因，待授权后验证跨品类需求，不做成交承诺")
    elif "多品类" in st:
        acts.append("复盘复购与品类交叉结构，沉淀成交与复购记录")
    else:
        acts.append("复盘现有成交结构与薄弱迹象，待授权后再验证后续需求")
    if c["orders"] <= 2:
        acts.append("补充成交与复购样本后再评估客户分层与稳定性")
    acts.append("对外接触客户须经 00 杨炒饭授权，本轮不发起对外商务承诺")
    return "；".join(acts) + "。"

def basis_db(c, r):
    v = c["v37"]
    parts = [
        "依据底册字段：tier、amt_wan、orders、months、repurchase、categories、risk_level、risk_tags、struct_type、"
        "top_l1/top_l2、repeat_l2、combo、verify_status、v37{orders,amt_wan,last_date,periods,cats}",
        f"台账 last_date 取自只读库 customers 表；v37 为去重整单口径，与台账口径分别列示、不相加。",
    ]
    if "存疑" in (r.get("tier_check") or ""):
        parts.append("存疑疑点引自研究底稿 tier_check/weak_signals/data_gaps，未新增外部检索结论。")
    parts.append("推断项已在 stability/repurchase 内写推理链与置信度；落不回字段的事项均标待核实。")
    return " ".join(parts)

def evidence_db(c, r):
    ev = r.get("evidence", "待核实")
    blob = stability_db(c, r) + repurchase_db(c, r) + risk_db(c, r)
    has_infer = "【推断】" in blob
    has_pending = "【待核实】" in blob
    if ev == "待核实":
        return "待核实"
    parts = []
    if ev != "待核实":
        parts.append("事实")
    if has_infer:
        parts.append("推断")
    if has_pending or ev == "事实/待核实":
        parts.append("待核实")
    return "/".join(dict.fromkeys(parts)) if parts else ev

def build_db(c, r):
    return {
        "cust_id": c.get("cust_id", "") or "",
        "review": {
            "stability": stability_db(c, r),
            "repurchase": repurchase_db(c, r),
            "risk": risk_db(c, r),
            "advice": advice_db(c, r),
            "basis": basis_db(c, r),
            "evidence": evidence_db(c, r),
        },
    }

review = {}
counts = collections.Counter()
for c in customers:
    name = c["name"]
    r = research.get(name, {})
    if c["roster_status"] == "已有台账":
        review[name] = build_db(c, r)
        counts["db"] += 1
    elif "薄样本" in c["roster_status"]:
        review[name] = build_thin(c, r)
        counts["thin"] += 1
    else:
        review[name] = build_empty(c, r)
        counts["empty"] += 1

# 近似主体不合并提示：珠海奕源材料技术有限公司（空态）与珠海奕源科技有限公司（台账）
if "珠海奕源材料技术有限公司" in review:
    review["珠海奕源材料技术有限公司"]["review"]["risk"] += (
        "另：名单「珠海奕源材料技术有限公司」与台账「珠海奕源科技有限公司」分别保留、不合并，主体关系待 P-02 核实。"
    )

out = {
    "meta": {
        "generated_at": "2026-12-03",
        "owner": "杨帆",
        "sources": ["customer_roster_20261203.json", "customer_research_20261203.json"],
        "note": "复盘结论；内部进度不等同成交；三态分离。台账 amt_wan 与 v37 去重整单 amt_wan 为两套口径，不相加、不互算同比；无成本与利润核算数据，不推算利润；本轮未联网检索。",
    },
    "review": review,
}

with open(OUT_P, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# ---- 自检 ----
ev_counter = collections.Counter(v["review"]["evidence"] for v in review.values())
print("写出:", OUT_P)
print("review 户数:", len(review), dict(counts))
print("证据态分布:", dict(ev_counter))

# 禁词检查
forbidden = ["联系人", "电话", "报价", "折扣", "竞品", "供货周期", "交期承诺", "毛利", "利润率"]
hits = []
for name, item in review.items():
    blob = json.dumps(item["review"], ensure_ascii=False)
    for w in forbidden:
        if w in blob:
            hits.append((name, w))
print("禁词命中:", hits[:10], "共", len(hits))

# 空态/薄样本文案核对
empty_bad = [n for n, v in review.items() if review[n]["review"]["evidence"] == "待核实" and EMPTY_TEXT not in v["review"]["stability"]]
thin_bad = [n for n, v in review.items() if "薄样本" in v["review"]["stability"] or "样本薄" in v["review"]["stability"]]
print("空态文案异常:", empty_bad)
print("薄样本户数:", len(thin_bad), thin_bad)
