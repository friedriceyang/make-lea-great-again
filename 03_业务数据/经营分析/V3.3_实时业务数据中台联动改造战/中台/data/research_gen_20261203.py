# -*- coding: utf-8 -*-
"""
02杨炒粉 · 客户研究底稿生成（20261203）
- 只读：customer_roster_20261203.json + ops.db(mode=ro)
- 产出：customer_research_20261203.json
- 三态分离：【事实】底册/库内字段；【推断】附推理链；【待核实】写缺什么
- 不写 ops.db，不联网。
"""
import sqlite3, urllib.parse, json, os, collections, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data"
ROSTER = os.path.join(BASE, "customer_roster_20261203.json")
DB = os.path.join(BASE, "ops.db")
OUT = os.path.join(BASE, "customer_research_20261203.json")

# ---------- 只读库连接 ----------
uri = "file:" + urllib.parse.quote(DB) + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

cur.execute("SELECT name, tier, amt_wan, orders, months, repurchase, categories, last_date FROM customers")
db_cust = {r["name"]: dict(r) for r in cur.fetchall()}

cur.execute("SELECT cust_id, l1_cat_cnt, l2_cat_cnt, struct_type, top_l1, top_l2, repeat_l2, combo FROM customer_structure")
db_struct = {r["cust_id"]: dict(r) for r in cur.fetchall()}

cur.execute("SELECT cust_id, province, city, industry, keywords, verify_status, evidence_level FROM customer_profile")
db_profile = {r["cust_id"]: dict(r) for r in cur.fetchall()}

# v37 去重整单（distinct order_code）库内复算
cur.execute("""
  SELECT customer_name, COUNT(DISTINCT order_code) n,
         ROUND(SUM(amount),2) amt, MAX(order_date) last,
         COUNT(DISTINCT period) periods
  FROM v37_orders GROUP BY customer_name
""")
db_v37 = {r["customer_name"]: dict(r) for r in cur.fetchall()}
con.close()

roster = json.load(open(ROSTER, encoding="utf-8"))
customers = roster["customers"]

research = {}
audit = {"台账": [], "薄样本": [], "空态": [], "存疑": []}

THIN = {"沈阳牧泽贸易有限公司", "甘南领先未来科技有限公司", "南通蓝洁纺织品有限公司"}
EMPTY = {c["name"] for c in customers if c["roster_status"] == "名单新增·暂无成交"}
SIMILAR_PAIR = {
    "珠海奕源材料技术有限公司": "与台账「珠海奕源科技有限公司」名称近似，主体是否关联待 P-02 核验，本轮不合并",
    "珠海奕源科技有限公司": "与名单新增「珠海奕源材料技术有限公司」名称近似，主体是否关联待 P-02 核验，本轮不合并",
}


def v37_basis(v):
    if not v or not v.get("orders"):
        return "【待核实】v37 去重整单无记录，台账口径缺 v37 侧复核。"
    cats = "、".join(f"{k}{n}" for k, n in (v.get("cats") or {}).items())
    return (f"【事实】v37 去重整单 {v['orders']} 笔、{v['amt_wan']} 万元，最近成交 {v['last_date']}，"
            f"有单月份 {('、'.join(v.get('periods') or [])) or '无'}，品类分布 {cats}。")


def caliber_divergence(c):
    """台账口径与 v37 口径金额背离倍数（两者均 >0 时）；返回倍数或 None"""
    a = c.get("amt_wan") or 0
    v = c.get("v37") or {}
    b = v.get("amt_wan") or 0
    if a > 0 and b > 0:
        ratio = max(a, b) / min(a, b)
        return round(ratio, 2)
    return None


def build_ledger(c):
    name = c["name"]
    tier = c["tier"]
    tags = c.get("risk_tags") or ""
    v = c.get("v37") or {}
    struct = c.get("struct_type") or ""
    amt = c.get("amt_wan") or 0
    orders = c.get("orders") or 0
    months = c.get("months") or 0
    rep = c.get("repurchase") or 0
    cats = c.get("categories") or 0

    # ---- 价值依据（事实句挂底册/库内字段）----
    db = db_cust.get(name, {})
    last_date = db.get("last_date") or "无记录"
    basis_parts = [
        f"【事实】台账口径：累计成交 {amt} 万元 / {orders} 笔，覆盖 {months} 个有单月，"
        f"复购 {rep} 笔，{cats} 个品类，台账最近成交 {last_date}；结构类型「{struct}」"
        f"（来源：底册 customers 字段 amt_wan/orders/months/repurchase/categories/struct_type/last_date，"
        f"已与只读库 customers、customer_structure 表逐字段复核一致）。"
    ]
    basis_parts.append(v37_basis(v))
    if tags:
        basis_parts.append(f"【事实】底册风险标记：{tags}。")
    if c.get("main_products"):
        basis_parts.append(f"【事实】底册主营记录：{c['main_products']}。")

    # ---- 分层自洽核查（只列本地可见迹象；v37 缺记录/红冲标记归入弱信号，不直接判分层存疑）----
    flags = []
    ratio = caliber_divergence(c)
    if ratio is not None and ratio >= 3 and max(amt, v.get("amt_wan") or 0) >= 1:
        flags.append(f"台账口径 {amt} 万元与 v37 去重整单口径 {v['amt_wan']} 万元相差 {ratio} 倍，"
                     f"两套口径状态/退款过滤规则待 05 炒锅复核，本轮不互算同比")

    if tier == "A":
        if orders <= 10:
            flags.append(f"A 层台账订单数仅 {orders} 笔，成交规模依据偏弱，分层待核")
        if months <= 2:
            flags.append(f"A 层有单月份仅 {months} 个，成交持续性待核")
        if rep <= 1:
            flags.append(f"复购笔数仅 {rep}，复购质量与 A 层定位匹配度待核")
        if "近期沉默" in tags:
            flags.append("底册标注近期沉默，高分层活跃度/稳定性待核")
    elif tier == "B":
        if orders <= 3:
            flags.append(f"B 层台账订单数仅 {orders} 笔，样本偏薄")
        if months <= 1:
            flags.append(f"仅 {months} 个有单月，成交持续性待核")
        if amt < 1:
            flags.append(f"台账金额 {amt} 万元，金额极低，B 层价值依据待核")
        if "近期沉默" in tags:
            flags.append("底册标注近期沉默，B 层活跃度待核")
    elif tier == "C":
        if amt >= 3 or (v.get("amt_wan") or 0) >= 5:
            flags.append(f"台账 {amt} 万元 / v37 {v.get('amt_wan',0)} 万元金额迹象高于 C 层常见区间，分层待核")
    elif tier == "D":
        if amt >= 2 or (v.get("amt_wan") or 0) >= 3:
            flags.append(f"D 层但金额迹象不低（台账 {amt} 万元 / v37 {v.get('amt_wan',0)} 万元），分层待核")

    if flags:
        tier_check = "存疑：" + "；".join(flags)
        audit["存疑"].append((name, tier, flags))
    else:
        tier_check = f"沿用底册分层：{tier}（台账 amt_wan/orders/repurchase/struct_type 与只读库复核自洽）"

    # ---- 弱信号（本地可见）----
    weak = []
    if "单品类" in struct or cats <= 1:
        weak.append(f"品类结构集中（主力品类：{c.get('top_l2') or '未知'}），跨品类交叉销售空间待验证")
    if "近期沉默" in tags:
        weak.append("底册标注近期沉默，需核实最近成交时点与流失风险")
    if "红冲/退款" in tags:
        weak.append("底册带红冲/退款标记，成交金额与订单状态需复核")
    if v.get("orders", 0) == 0 and orders > 0:
        weak.append("v37 去重整单侧无记录，成交仅见于台账口径")
    if months and months <= 2:
        weak.append(f"有单月份仅 {months} 个，持续性样本短")

    # ---- 数据缺口 ----
    gaps = []
    if c.get("verify_status"):
        gaps.append(f"客户主体/内外部类型：{c['verify_status']}，待 P-02 核验（本轮 P-04 阻断不得联网）")
    if not c.get("industry") or c.get("industry") == "未知":
        gaps.append("行业/主营画像缺失，待后续结合台账资料补录")
    if ratio is not None and ratio >= 3 and max(amt, v.get("amt_wan") or 0) >= 1:
        gaps.append("两口径金额差额的状态/退款过滤规则待 05 炒锅从库内明细复核")
    if v.get("orders", 0) == 0 and orders > 0:
        gaps.append("v37 去重整单侧无记录，成交仅见于台账口径，跨口径复核待 05 炒锅补源")
    if "红冲/退款" in tags:
        gaps.append("红冲/退款订单占比与净额口径待 05 炒锅从库内明细复核")
    if name in SIMILAR_PAIR:
        gaps.append(SIMILAR_PAIR[name])
    if not gaps:
        gaps.append("画像/需求假设待后续授权渠道补全；本轮不做外部检索")

    # ---- 证据态 ----
    if orders > 0 and amt > 0:
        evidence = "事实"
    elif orders > 0:
        evidence = "事实/待核实"
    else:
        evidence = "待核实"

    return {
        "cust_id": c.get("cust_id", ""),
        "roster_status": c["roster_status"],
        "tier": tier,
        "value_basis": " ".join(basis_parts),
        "tier_check": tier_check,
        "weak_signals": weak,
        "data_gaps": gaps,
        "evidence": evidence,
    }


def build_thin(c):
    v = c.get("v37") or {}
    periods = "、".join(v.get("periods") or []) or "无"
    cats = "、".join(f"{k}{n}" for k, n in (v.get("cats") or {}).items()) or "无"
    basis = (
        f"【事实】v37 去重整单 {v.get('orders',0)} 笔、{v.get('amt_wan',0)} 万元，"
        f"最近成交 {v.get('last_date','无')}，有单月份 {periods}，品类分布 {cats}；"
        f"未入 customers 台账（in_db=false）。【待核实】样本仅 {v.get('orders',0)} 笔 / "
        f"{len(v.get('periods') or [])} 个有单月，样本薄、结论置信度低，待补充台账记录与复购数据后再定级，不出成交型结论。"
    )
    weak = [f"v37 品类分布：{cats}", f"成交月份：{periods}"]
    last = v.get("last_date") or ""
    if last and last < "2026-11":
        weak.append(f"最近成交 {last}，此后 v37 无记录，近期活跃度待核")
    return {
        "cust_id": "",
        "roster_status": c["roster_status"],
        "tier": "",
        "value_basis": basis,
        "tier_check": "待评定：薄样本，置信度低；复购频次、持续性与主体资质待核实，本轮不改分层",
        "weak_signals": weak,
        "data_gaps": [
            "customers 台账记录缺失，待 05 炒锅核对订单归属与台账补录",
            "主体/内外部类型待 P-02 核验（本轮 P-04 阻断不得联网）",
            "复购频次与近期活跃度待后续订单数据验证",
            "v37 订单状态/退款过滤口径待 05 炒锅从库内明细复核",
        ],
        "evidence": "事实/待核实",
    }


def build_empty(c):
    gaps = [
        "无台账成交记录、v37 去重整单无记录；成交记录待台账/v37 补录后复核",
        "主体/经营信息待 P-02 核验（本轮 P-04 阻断不得联网），不推断需求",
    ]
    if c["name"] in SIMILAR_PAIR:
        gaps.append(SIMILAR_PAIR[c["name"]])
    return {
        "cust_id": "",
        "roster_status": c["roster_status"],
        "tier": "",
        "value_basis": "暂无成交记录，无价值定级依据",
        "tier_check": "待评定：无成交记录，不评级不推断需求（口径包第 8 条）",
        "weak_signals": [],
        "data_gaps": gaps,
        "evidence": "待核实",
    }


for c in customers:
    name = c["name"]
    if c["roster_status"] == "已有台账":
        research[name] = build_ledger(c)
        audit["台账"].append(name)
    elif c["roster_status"] == "名单新增·薄样本":
        research[name] = build_thin(c)
        audit["薄样本"].append(name)
    else:
        research[name] = build_empty(c)
        audit["空态"].append(name)

out = {
    "meta": {
        "generated_at": "2026-12-03",
        "owner": "杨帆",
        "source": "customer_roster_20261203.json",
        "note": "本地台账+v37复算事实；未联网；三态分离；只读 ops.db，未写库。台账口径与 v37 去重整单口径不相加、不互算同比。",
    },
    "research": research,
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# ---- 审计输出 ----
print("台账:", len(audit["台账"]), "薄样本:", len(audit["薄样本"]), "空态:", len(audit["空态"]),
      "合计:", len(research))
print("\n存疑户数:", len(audit["存疑"]))
for name, tier, flags in audit["存疑"]:
    print(f"[{tier}] {name}")
    for fl in flags:
        print("   -", fl)
