# -*- coding: utf-8 -*-
"""
v22_build_pools.py — 03杨炒饼·销售策略师
基于 02 客户分层(C)、05 商品底座(sku_snapshot/G池)、06 诊断复算成果，
生成 D_客户增长机会池.csv 与 I_增长行动任务台账.csv，并输出 v22_pool_summary.json。

口径红线（build_spec_V22）：
- 有效口径剔 deliver_status=已取消；客户为联系人级·候选，联系人≠主体。
- 无库存/授权/资质证据一律「待核验」，不做供货承诺；不触达/报价/投标/承诺。
- 历史成交客户不得认定为正在采购；fact_opportunity 空表，opp_id 用 OPP22-C-xxx，商机编号待 01杨炒面 接入。
- Python 3.13 仅标准库；CSV 一律 utf-8-sig。
"""
import csv, re, os, json, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.2_真实经营诊断与增长作战战役"
V21 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"

DIR_C = os.path.join(BASE, "02_客户经营分析")
DIR_D = os.path.join(BASE, "03_客户增长机会")
DIR_I = os.path.join(BASE, "06_增长任务台账")
DIR_07 = os.path.join(BASE, "07_数据补缺及质检")
DIR_G = os.path.join(BASE, "05_商品增长机会")

C_PATH = os.path.join(DIR_C, "C_客户分层候选表.csv")
SNAP_PATH = os.path.join(DIR_07, "v22_sku_snapshot.csv")
G_PATH = os.path.join(DIR_G, "G_商品增长机会池.csv")
D_OUT = os.path.join(DIR_D, "D_客户增长机会池.csv")
I_OUT = os.path.join(DIR_I, "I_增长行动任务台账.csv")
SUM_OUT = os.path.join(DIR_07, "v22_pool_summary.json")

D_FIELDS = ["opp_id","cust_id","暂定名称","渠道","机会类型","机会描述","证据金额","证据订单数",
            "最近成交日期","关联商品","需求证据","增长潜力评级","供货能力","数据可信度","优先级",
            "前置条件","建议行动","责任人","证据来源","待核验事项","状态"]
I_FIELDS = ["任务编号","cust_id","opp_id","sku_id","来源数据","责任人","任务目标","优先级",
            "执行状态","前置条件","证据要求","完成标准","截止日期","回填字段","复盘结果"]

# ---------- 读取 ----------
def read_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

C = read_csv(C_PATH)
C_BY = {r["cust_id"]: r for r in C}
dim = {r["cust_id"]: r for r in read_csv(os.path.join(V21, "dim_customer.csv"))}
orders = read_csv(os.path.join(V21, "fact_order.csv"))
lines = read_csv(os.path.join(V21, "fact_order_line.csv"))
skus = {r["sku_id"]: r for r in read_csv(os.path.join(V21, "dim_sku.csv"))}
snap = {r["sku_id"]: r for r in read_csv(SNAP_PATH)}
G = read_csv(G_PATH)
G_BY = {r["sku_id"]: r for r in G}

eff = [o for o in orders if o["deliver_status"] != "已取消"]
order_skus = collections.defaultdict(list)
for ln in lines:
    order_skus[ln["order_id"]].append(ln["sku_id"])
cust_skus = collections.defaultdict(dict)  # cust_id -> {sku_id: qty}
for o in eff:
    for s in order_skus.get(o["order_id"], []):
        cust_skus[o["cust_id"]][s] = cust_skus[o["cust_id"]].get(s, 0) + 1

# ---------- 键质量分类 ----------
def phone_state(ph):
    ph = (ph or "").strip()
    if ph == "":
        return "empty"
    if ph == "1":
        return "placeholder"
    if "*" in ph or "x" in ph.lower():
        return "masked"
    if len(re.sub(r"\D", "", ph)) < 7:
        return "short"
    return "plain"

def name_kind(n):
    n = (n or "").strip()
    if n == "" or re.fullmatch(r"\d+", n) or len(n) <= 1:
        return "placeholder"
    if re.search(r"公司|部队|厂|局|医院|学院|中心|站|所|院", n):
        return "unit"
    if re.fullmatch(r"[A-Za-z一-龥]{0,3}(先生|女士|老师|总)", n):
        return "generic"
    return "plain"

def key_flags(cid):
    d = dim.get(cid, {})
    ps = phone_state(d.get("cust_short_name", ""))
    nk = name_kind(C_BY[cid]["暂定名称"])
    blocked = ps in ("placeholder", "masked", "short", "empty") or nk in ("placeholder", "unit")
    return ps, nk, blocked

def amt(r):
    try: return float(r["有效金额"] or 0)
    except ValueError: return 0.0
def ords(r):
    try: return int(r["有效订单数"] or 0)
    except ValueError: return 0
def rep(r):
    try: return int(r["复购次数"] or 0)
    except ValueError: return 0

def sku_names(cid, limit=5):
    sk = cust_skus.get(cid, {})
    if not sk:
        return "无订单明细（JW 无明细接口，采购宽度为下限）"
    names = []
    for sid in sorted(sk, key=lambda s: -sk[s]):
        nm = skus.get(sid, {}).get("sku_name", sid)
        names.append(nm[:28])
    return "；".join(names[:limit]) + (f" 等{len(sk)}种" if len(sk) > limit else "")

def cooccur(sid):
    s = snap.get(sid)
    return s["Top共现SKU"] if s and s["Top共现SKU"] else ""

SUPPLY = "待核验（无库存/授权/资质证据，不做供货承诺）"
SRC_BASE = "fact_order.csv;fact_order_line.csv;dim_customer.csv;dim_sku.csv（V2.1 底座，有效口径）"

# ---------- D 池组装 ----------
D = []
seen = set()
opp_seq = 0

def add_opp(r, otype, desc, goods, need_evid, rating, prio, precond, action, owner,
            cred, verify, src, evidence_bound=True):
    global opp_seq
    cid = r["cust_id"]
    key = (cid, otype)
    if key in seen:
        return None
    seen.add(key)
    opp_seq += 1
    opp_id = f"OPP22-C-{opp_seq:03d}"
    ps, nk, blocked = key_flags(cid)
    row = {
        "opp_id": opp_id,
        "cust_id": cid,
        "暂定名称": r["暂定名称"],
        "渠道": r["渠道"],
        "机会类型": otype,
        "机会描述": desc,
        "证据金额": f"{amt(r):.2f}",
        "证据订单数": str(ords(r)),
        "最近成交日期": r["最近成交日期"] or "日期待补录",
        "关联商品": goods,
        "需求证据": need_evid,
        "增长潜力评级": rating,
        "供货能力": SUPPLY,
        "数据可信度": cred,
        "优先级": prio,
        "前置条件": precond,
        "建议行动": action,
        "责任人": owner,
        "证据来源": src,
        "待核验事项": verify,
        "状态": "未开始",
    }
    D.append(row)
    return row

# 1) 高价值深耕：S/A 档
deep = []
for r in C:
    if r["候选分层"] not in ("S", "A"):
        continue
    ps, nk, blocked = key_flags(r["cust_id"])
    a, o, rp = amt(r), ords(r), rep(r)
    goods = sku_names(r["cust_id"])
    verify = r["待核验事项"]
    cred = r["数据可信度"]
    if rp >= 1 and r["活跃状态"] == "近期成交":
        prio = "P2" if blocked else "P1"
        rating = "高"
        desc = (f"S/A 候选高价值联系人：全周期有效金额 {a:,.2f} 元、{o} 笔有效单、复购 {rp} 次，"
                f"最近成交 {r['最近成交日期']}（≤90 天）；具备深耕与耗材续单基础。")
        need = (f"事实：C 表有效金额/订单数/复购次数/最近成交日期可由 fact_order 复算；"
                f"推断：深耕优先级按金额、频次、近期成交规则派生；联系人级·候选。")
        pre = ("先完成主体核验（联系人级建档，签约前补单位全称/证件号）；核实关联商品库存与授权资质；"
               "JW 无明细部分采购结构为下限。") if not blocked else "先完成主体核验与联系方式补全（键缺陷联系人最高 P2）；核验前不触达、不建档签约。"
        action = "主体核验通过后，由策略岗梳理历史采购品类与耗材续单窗口，形成深耕方案；供货能力核实前不报价、不承诺。"
        add_opp(r, "高价值深耕", desc, goods, need, rating, prio, pre, action,
                "03杨炒饼·销售策略师", cred, verify, SRC_BASE)
    elif rp >= 1 and r["活跃状态"] == "活跃":
        desc = (f"S/A 候选、历史复购 {rp} 次，金额 {a:,.2f} 元、{o} 笔单，最近成交 {r['最近成交日期']}（91–180 天）；"
                f"未沉默但需关注下一成交窗口。")
        need = "事实：C 表复购次数/金额/最近成交日期；推断：活跃段深耕线索，等待下一成交信号。"
        pre = "主体核验；确认下一采购窗口前不主动承诺；JW 无明细部分为下限。"
        action = "留痕复购节奏与间隔参考，主体核验后评估续单触达时机；不预测复购概率。"
        add_opp(r, "高价值深耕", desc, goods, need, "中", "P2", pre, action,
                "03杨炒饼·销售策略师", cred, verify, SRC_BASE)
    else:
        # 单次大额、无复购：转入新品关联（二次复购观察），不在深耕池
        deep.append(r)

# 2) 新品关联（a）：S/A 单次大额、无复购（装备/信息化头部单品）
for r in deep:
    a, o = amt(r), ords(r)
    goods = sku_names(r["cust_id"])
    desc = (f"单次大额成交：金额 {a:,.2f} 元、{o} 笔有效单，最近成交 {r['最近成交日期']}；"
            f"无复购记录，留痕首单装备/信息化需求，待二次成交信号再定级。")
    need = ("事实：C 表单笔金额/订单数/最近成交日期；行口径商品见 fact_order_line；"
            "推断：二次复购观察线索，本轮不预测复购概率、不认定正在采购。")
    pre = "主体核验；装备类库存/授权/资质核实；分页缺口（JD 约 200 条）补齐前覆盖为下限。"
    action = "登记首单品类与规格，待二次成交信号或主体核验后再评估关联装备推荐；供货核实前不报价。"
    add_opp(r, "新品关联", desc, goods, need, "中", "P2", pre, action,
            "03杨炒饼·销售策略师", r["数据可信度"], r["待核验事项"], SRC_BASE)

# 3) 复购维护：近期/活跃复购，未进入深耕池
maint_pool = []
for r in C:
    if rep(r) < 1:
        continue
    if r["活跃状态"] not in ("近期成交", "活跃"):
        continue
    if (r["cust_id"], "高价值深耕") in seen:
        continue
    maint_pool.append(r)
maint_pool.sort(key=lambda r: (-amt(r), -ords(r)))
n_p1 = n_p2 = 0
for r in maint_pool:
    ps, nk, blocked = key_flags(r["cust_id"])
    if r["活跃状态"] == "近期成交" and not blocked and (amt(r) >= 10000 or ords(r) >= 5) and n_p1 < 10:
        prio, rating = "P1", "中"
        n_p1 += 1
        pre = "主体核验；耗材/关联品库存与授权核实；JW 无明细部分为下限。"
        action = "维持成交节奏，按历史采购品类准备耗材续单与关联推荐线索；供货核实前不报价。"
    elif n_p2 < 8:
        prio, rating = "P2", "中"
        n_p2 += 1
        pre = "主体核验；确认联系方式可触达；JW 无明细部分为下限。"
        action = "留痕复购间隔与采购窗口，主体核验后纳入维护名单；不预测复购概率。"
    else:
        continue
    desc = (f"复购联系人：{ords(r)} 笔有效单、复购 {rep(r)} 次、金额 {amt(r):,.2f} 元，"
            f"状态 {r['活跃状态']}，最近成交 {r['最近成交日期']}。")
    need = "事实：C 表复购次数/订单数/金额/活跃状态；推断：维护优先级按近期成交与金额规则派生。"
    add_opp(r, "复购维护", desc, sku_names(r["cust_id"]), need, rating, prio, pre, action,
            "03杨炒饼·销售策略师", r["数据可信度"], r["待核验事项"], SRC_BASE)

# 4) 沉默唤醒
# 4a 键缺陷（掩码/占位/单位抬头）且金额≥1万，已在 B/E 重点名单留痕
blocked_wake = []
for r in C:
    if r["活跃状态"] != "沉默":
        continue
    ps, nk, blocked = key_flags(r["cust_id"])
    if blocked and amt(r) >= 10000:
        blocked_wake.append(r)
blocked_wake.sort(key=lambda r: -amt(r))
for r in blocked_wake[:10]:
    ps, nk, _ = key_flags(r["cust_id"])
    reason = {"placeholder": "占位电话/异常姓名", "masked": "掩码电话", "unit": "单位/部队抬头"}.get(ps, "键缺陷")
    desc = (f"沉默高金额线索：金额 {amt(r):,.2f} 元、{ords(r)} 笔单，最近成交 {r['最近成交日期']}；"
            f"联系方式/主体存疑（{reason}），不可直接触达。")
    need = "事实：C 表金额/订单数/最近成交日期与键状态；待核实：主体身份、明文联系方式；沉默≠流失。"
    pre = "先完成主体核验与明文联系方式补全；归并待裁决项结案前不并码、不挂接；核验前不外呼、不触达。"
    action = "转入数据补缺与主体核验队列；核验通过后再评估唤醒节奏，本轮不出唤醒话术。"
    add_opp(r, "沉默唤醒", desc, sku_names(r["cust_id"]), need, "中", "P2", pre, action,
            "02杨炒粉·客户研究员", r["数据可信度"], r["待核验事项"], SRC_BASE)

# 4b 明文键沉默：历史复购或金额≥1万
plain_wake = []
for r in C:
    if r["活跃状态"] != "沉默":
        continue
    ps, nk, blocked = key_flags(r["cust_id"])
    if blocked:
        continue
    if rep(r) >= 1 or amt(r) >= 10000:
        plain_wake.append(r)
plain_wake.sort(key=lambda r: -amt(r))
wake_p2 = [r for r in plain_wake if rep(r) >= 1 or amt(r) >= 30000][:10]
wake_p3 = [r for r in plain_wake if rep(r) == 0 and 10000 <= amt(r) < 30000][:5]
for r in wake_p2:
    prio, rating = "P2", "中"
    pre = "主体核验；确认明文联系方式可触达；沉默阈值为 >180 天兜底口径，未套间隔倍数。"
    action = "核验主体与可触达性后，按历史品类评估唤醒时机；不认定客户正在采购，不预测流失。"
    desc = (f"沉默联系人：金额 {amt(r):,.2f} 元、{ords(r)} 笔单、复购 {rep(r)} 次，"
            f"最近成交 {r['最近成交日期']}；联系方式为明文，主体待核验。")
    need = "事实：C 表金额/频次/最近成交日期；推断：唤醒优先级按复购与金额规则派生；沉默≠已流失。"
    add_opp(r, "沉默唤醒", desc, sku_names(r["cust_id"]), need, rating, prio, pre, action,
            "03杨炒饼·销售策略师", r["数据可信度"], r["待核验事项"], SRC_BASE)
for r in wake_p3:
    prio, rating = "P3", "低"
    pre = "主体核验；需求品类证据不足（无明细或单次小额），长期观察。"
    action = "列入长期观察名单，待二次成交信号或明细补齐后再定级；本轮不排唤醒动作。"
    desc = (f"沉默单次成交联系人：金额 {amt(r):,.2f} 元、{ords(r)} 笔单，最近成交 {r['最近成交日期']}；"
            f"无复购记录，长期观察。")
    need = "事实：C 表金额/订单数/最近成交日期；待核实：是否再次采购、需求品类；沉默≠已流失。"
    add_opp(r, "沉默唤醒", desc, sku_names(r["cust_id"]), need, rating, prio, pre, action,
            "03杨炒饼·销售策略师", r["数据可信度"], r["待核验事项"], SRC_BASE)

# 5) 新品关联（b）：购买组合搭售锚点 SKU、有 ≥2 种明细的客户
ANCHOR_IDS = [g["sku_id"] for g in G if g["机会类型"] == "组合搭售"]
anchor_set = set(ANCHOR_IDS)
combo_customers = collections.defaultdict(list)
for cid, sk in cust_skus.items():
    hit = [s for s in sk if s in anchor_set]
    if hit and len(sk) >= 2:
        combo_customers[cid] = hit
combo_rows = []
for cid, hits in combo_customers.items():
    if cid in C_BY:
        combo_rows.append(C_BY[cid])
combo_rows.sort(key=lambda r: -amt(r))
for r in combo_rows[:8]:
    hits = combo_customers[r["cust_id"]]
    anchor = hits[0]
    an = skus.get(anchor, {}).get("sku_name", anchor)
    co = cooccur(anchor)
    goods = f"锚点：{an}" + (f"；共现：{co}" if co else "")
    ps, nk, blocked = key_flags(r["cust_id"])
    prio = "P2"
    desc = (f"已采购组合锚点商品「{an[:24]}」，同单存在多种明细；可结合同单共现组合做关联搭售线索。")
    need = ("事实：fact_order_line 同单明细与 snapshot Top共现SKU；下限：JW 2,044 有效单无明细，"
            "共现/覆盖率为下限；品类主数据未建。")
    pre = ("单位/泛称抬头主体先完成核验（V21-07 同类热力/物业主体待裁决）；锚点及共现品库存/授权/资质核实；"
           "搭售建议基于下限共现，正式组合待明细补齐复核。" if blocked else
           "锚点及共现品库存/授权/资质核实；主体核验；搭售建议基于下限共现，正式组合待明细补齐复核。")
    action = "供货核实后，按共现组合整理关联品清单供方案选用；不虚构共现次数外的需求。"
    add_opp(r, "新品关联", desc, goods, need, "中", prio, pre, action,
            "03杨炒饼·销售策略师", r["数据可信度"], r["待核验事项"],
            "v22_sku_snapshot.csv;G_商品增长机会池.csv;" + SRC_BASE)

# 6) 跨渠道核验：同名（全名）跨 JW/JD，电话不同，待并码裁决（V21-04 同类）
by_name = collections.defaultdict(list)
for r in C:
    ps, nk, blocked = key_flags(r["cust_id"])
    if nk == "plain":
        by_name[r["暂定名称"].strip()].append(r)
for name, members in by_name.items():
    chans = {m["渠道"] for m in members}
    if len(chans) < 2:
        continue
    jw = [m for m in members if m["渠道"] == "JW"]
    jd = [m for m in members if m["渠道"] == "JD"]
    # 跨渠道核验仅保留 JW 成员 + 每组首位 JD 代表；JD 侧同名重复另归 ISS22-029 归并核验
    picked = jw + (jd[:1] if jd else [])
    for r in picked:
        desc = (f"跨渠道同名线索：联系人「{name}」在 {r['渠道']} 成交（金额 {amt(r):,.2f} 元、"
                f"{ords(r)} 笔单）；同名不同电话，是否同一主体待裁决，不得凭姓名/电话单字段并码。")
        need = "事实：C 表渠道/金额/订单；待核实：主体是否同一（V21-04 同类，见 ISS22-006）；归并前分立。"
        pre = "主体核验与并码裁决（V21-01~15 未结案）；裁决前不合并复购/金额、不挂接。"
        action = "保留跨渠道线索标签，提交 02杨炒粉 归并复核；裁决结果回填客户档案。"
        add_opp(r, "跨渠道核验", desc, sku_names(r["cust_id"]), need, "低", "P2", pre, action,
                "02杨炒粉·客户研究员", r["数据可信度"], r["待核验事项"], SRC_BASE)

# ---------- I 台账 ----------
I = []
tseq = 0
def add_task(cid, opp_id, sku_id, source, owner, goal, prio, pre, evidence, done, backfill):
    global tseq
    tseq += 1
    I.append({
        "任务编号": f"T22-{tseq:03d}",
        "cust_id": cid or "",
        "opp_id": opp_id or "",
        "sku_id": sku_id or "",
        "来源数据": source,
        "责任人": owner,
        "任务目标": goal,
        "优先级": prio,
        "执行状态": "未开始",
        "前置条件": pre,
        "证据要求": evidence,
        "完成标准": done,
        "截止日期": "待排期",
        "回填字段": backfill,
        "复盘结果": "",
    })

# 客户类任务：逐条对应 D 池
for d in D:
    cid, opp_id, otype, prio = d["cust_id"], d["opp_id"], d["机会类型"], d["优先级"]
    verify = d["待核验事项"]
    if otype == "跨渠道核验":
        add_task(cid, opp_id, "", "C_客户分层候选表.csv；ISS22-006", "02杨炒粉·客户研究员",
                 "核验跨渠道同名联系人是否同一主体，提交并码裁决结论", prio,
                 "主体证据（全称/证件/驻地）补齐；V21 待裁决项结案前保持分立",
                 "fact_order 两侧渠道记录、dim_customer 姓名/电话/地址快照",
                 "形成并码/分立结论并回填归并标记；禁止凭姓名或电话单字段并码",
                 "归并结论;主体全称;是否并码")
        continue
    if otype == "沉默唤醒" and "先完成主体核验" in d["前置条件"]:
        add_task(cid, opp_id, "", "C_客户分层候选表.csv；E_沉默客户及复购客户分析.md", "02杨炒粉·客户研究员",
                 "补全明文联系方式并完成主体核验，解除触达阻断", prio,
                 "业务侧补录明文电话/单位全称；掩码/占位号不参与归并查重",
                 "dim_customer 键状态、fact_order 历史成交记录",
                 "联系方式可触达且主体身份留痕；核验不通过则维持阻断并标注原因",
                 "联系方式状态;主体核验结论;可触达标记")
    # 策略主任务
    owner = "03杨炒饼·销售策略师"
    if otype == "高价值深耕":
        goal = "主体核验后形成高价值联系人深耕与耗材续单方案"
        backfill = "深耕方案;关联品类清单;下次采购窗口"
    elif otype == "复购维护":
        goal = "维护复购成交节奏，准备耗材续单与关联推荐线索"
        backfill = "维护记录;续单窗口;关联推荐线索"
    elif otype == "沉默唤醒":
        goal = "核验通过后评估唤醒时机，形成合规唤醒线索（不出触达话术）"
        backfill = "唤醒评估结论;建议时机;阻断原因"
    elif otype == "新品关联":
        goal = "梳理首单品类/共现组合，形成关联品开发线索（供货核实后选用）"
        backfill = "关联品清单;锚点SKU;共现依据"
    else:
        goal = "跟进机会线索并回填证据"
        backfill = "跟进记录"
    add_task(cid, opp_id, "", "D_客户增长机会池.csv；C_客户分层候选表.csv", owner, goal, prio,
             d["前置条件"], d["需求证据"],
             "方案/线索可回填到 cust_id 与商品编号；供货能力、主体核验结论留痕；未授权不触达/报价/承诺",
             backfill)

# 商品组合类任务：G 池 P1 组合搭售锚点
for g in G:
    if g["机会类型"] == "组合搭售" and g["优先级"] == "P1":
        add_task("", "", g["sku_id"], "G_商品增长机会池.csv；v22_sku_snapshot.csv", "05杨炒锅·数据台账专员",
                 "复核锚点 SKU 共现组合与覆盖下限，维护组合搭售线索底表", "P1",
                 "JW 明细缺口补齐前共现仅作下限；品类主数据未建",
                 "fact_order_line 同单共现、snapshot Top共现SKU、成交客户数/行次",
                 "锚点—共现品组合清单可回填 sku_id；标注覆盖率下限与待核验项",
                 "共现组合;覆盖下限标记;待核验事项")

# 走量耗材代表任务（天章纸品 JW 复购走量）
paper = [g for g in G if g["机会类型"] == "走量耗材" and "天章" in g["sku_name"] or "复印纸" in g["sku_name"]]
for g in paper[:3]:
    add_task("", "", g["sku_id"], "G_商品增长机会池.csv；v22_sku_snapshot.csv", "04杨炒蛋·订单交付专员",
             "核实纸品耗材库存/供货稳定性，支撑 JW 耗材续单节奏跟踪", "P2",
             "库存/授权/资质证据待核验；供货价成本口径未授权，不做毛利测算",
             "fact_order_line 行金额/销量/复购订单数、成交客户数",
             "库存与供货状态留痕；缺货/延迟风险标注；不录未授权成本",
             "库存状态;供货风险;复购订单数")

# 渠道差异化跟踪任务
add_task("", "", "", "H_渠道经营分析报告.md；v22_diag_stat.json", "06杨炒勺·销售复盘专员",
         "跟踪 JW 复购耗材续单节奏（335 复购联系人、复购金额 16,369,440.83 元口径），按渠道复盘", "P2",
         "JW 2,044 有效单无明细，品类结论为下限；主体核验后复核复购口径",
         "fact_order 渠道复购人数/金额、近 90 天窗口对照",
         "渠道复购与续单节奏可回填到联系人/SKU；口径与锚点一致",
         "JW 复购跟踪记录;续单转化率线索")
add_task("", "", "", "H_渠道经营分析报告.md；G_商品增长机会池.csv", "06杨炒勺·销售复盘专员",
         "跟踪 JD 装备/安防信息化头部 SKU 二次复购与客户沉淀（99 复购联系人、2.51% 口径）", "P2",
         "JD 约 200 条分页缺口待补拉；头部大额为单笔波动，不构成稳定走量结构",
         "fact_order_line 头部 SKU 行金额/成交客户数、fact_order 渠道复购",
         "头部 SKU 复购观察清单可回填 sku_id；标注单笔波动与下限",
         "JD 头部SKU观察记录;复购信号")
add_task("", "", "", "ISS22-025；fact_opportunity.csv（空表）", "01杨炒面·商机获客专员",
         "待 fact_opportunity 来源接入后，回填正式商机编号并与本池 opp_id 挂接", "P3",
         "四张业务空表无来源；接入前 D/I 台账仅建模板不填实商机值",
         "fact_opportunity 表头；本池 OPP22-C-xxx 编号映射",
         "每条机会可回填正式商机编号；商机预算/中标不计入我方业绩",
         "正式商机编号;商机来源;挂接 opp_id")

# ---------- 写出 ----------
os.makedirs(DIR_D, exist_ok=True)
os.makedirs(DIR_I, exist_ok=True)

def _clean(v):
    return re.sub(r"[\r\n]+", " ", str(v if v is not None else "")).strip()

def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: _clean(r.get(k, "")) for k in fields})

write_csv(D_OUT, D_FIELDS, D)
write_csv(I_OUT, I_FIELDS, I)

# ---------- 汇总 ----------
by_type = collections.Counter(d["机会类型"] for d in D)
by_prio = collections.Counter(d["优先级"] for d in D)
by_channel = collections.Counter(d["渠道"] for d in D)
i_status = collections.Counter(t["执行状态"] for t in I)
i_owner = collections.Counter(t["责任人"] for t in I)
# 证据绑定：有真实成交明细行的客户 vs 无明细线索
bound_detail = [d["cust_id"] for d in D if cust_skus.get(d["cust_id"])]
no_detail = [d["opp_id"] for d in D if not cust_skus.get(d["cust_id"])]
# 合法性校验：D 中 cust_id 必须存在于 C 表
missing = [d["cust_id"] for d in D if d["cust_id"] not in C_BY]

summary = {
    "meta": {
        "基准日": "2026-11-28",
        "出具岗位": "03杨炒饼·销售策略师",
        "口径": "有效口径（剔已取消）；联系人级·候选；行口径≠订单销售额；供货能力待核验",
        "脚本": "07_数据补缺及质检/v22_build_pools.py",
    },
    "anchors": {
        "有效订单": 6834, "有效金额": 42179813.42, "有效成交联系人": 4789,
        "复购联系人": 434, "沉默联系人": 3622,
        "JW": {"订单": 2474, "金额": 24150149.72, "联系人": 839, "复购": 335},
        "JD": {"订单": 4360, "金额": 18029663.70, "联系人": 3950, "复购": 99},
        "近90天": {"订单": 955, "金额": 6018447.12, "联系人": 722},
    },
    "D池": {
        "总条数": len(D),
        "按优先级": dict(by_prio),
        "按机会类型": dict(by_type),
        "按渠道": dict(by_channel),
        "证据绑定": {
            "有C表成交证据机会": len(D),
            "无表内成交证据机会": 0,
            "有订单行明细客户数": len(set(bound_detail)),
            "无明细（JW 无接口/下限）机会条数": len(no_detail),
        },
        "无明细opp_id": no_detail,
        "cust_id不在C表条数": len(missing),
        "缺失cust_id": missing,
    },
    "I台账": {
        "总条数": len(I),
        "按执行状态": dict(i_status),
        "按责任人": dict(i_owner),
    },
    "交付物": {
        "D池": os.path.relpath(D_OUT, BASE),
        "I台账": os.path.relpath(I_OUT, BASE),
        "汇总JSON": os.path.relpath(SUM_OUT, BASE),
    },
}
with open(SUM_OUT, "w", encoding="utf-8-sig", newline="") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print("D 池条数:", len(D))
print("优先级:", dict(by_prio))
print("类型:", dict(by_type))
print("渠道:", dict(by_channel))
print("I 台账条数:", len(I), "状态:", dict(i_status))
print("有明细客户:", len(set(bound_detail)), "无明细机会:", len(no_detail))
print("缺失 cust_id:", missing)
