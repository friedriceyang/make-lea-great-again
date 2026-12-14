# -*- coding: utf-8 -*-
"""
WP3 商品供货能力库构建脚本（04杨炒蛋·订单交付专员；05杨炒锅台账协、03杨炒饼策略协）
- 只读底座：V2.1 dim_sku / fact_order / fact_order_line；V2.2 G池；V2.3 组合/C、F清单；V2.4 E清单
- 产出：04_供货能力库/supply_capability.csv；H_供应商及供货证据索引.csv
- 标准库：仅 csv/io/os/collections/re/datetime/json；禁 pandas；utf-8-sig BOM
"""
import csv, os, json, collections, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表")
G_POOL = os.path.join(BASE, r"V2.2_真实经营诊断与增长作战战役\05_商品增长机会\G_商品增长机会池.csv")
COMBO = os.path.join(BASE, r"V2.3_真实销售执行闭环战\03_商品组合试点\C_JW商品组合行动卡.csv")
F23 = os.path.join(BASE, r"V2.3_真实销售执行闭环战\04_供货核验\F_商品供货核验清单.csv")
E24 = os.path.join(BASE, r"V2.4_首个真实客户解锁与销售验证战\04_供货核验\E_商品供货核验清单.csv")
V25 = os.path.join(BASE, "V2.5_销售基础设施解锁与业务权限建设战")
OUT = os.path.join(V25, "04_供货能力库")
os.makedirs(OUT, exist_ok=True)

BASE_DATE = "2026-11-28"

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

# ---------- 1. 三批来源 ----------
g = read_csv(G_POOL)
combo = read_csv(COMBO)
f23 = read_csv(F23)
e24 = read_csv(E24)

g_ids = [r["sku_id"].strip() for r in g]
combo_ids = [r["sku_id"].strip() for r in combo]
f23_ids = [r["商品编号"].strip() for r in f23]
e24_ids = [r["商品编号"].strip() for r in e24]

assert set(combo_ids) == set(f23_ids), "V2.3 组合与F清单不一致"

sources = collections.defaultdict(list)
for s in g_ids: sources[s].append("V2.2-G商品增长机会池")
for s in combo_ids: sources[s].append("V2.3-JW商品组合试点")
for s in e24_ids: sources[s].append("V2.4-客户供货核验清单")

union = sorted(set(g_ids) | set(combo_ids) | set(e24_ids))

# ---------- 2. dim_sku ----------
dim = {}
with open(os.path.join(V21, "dim_sku.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        dim[r["sku_id"].strip()] = r

# ---------- 3. 有效口径复算 ----------
orders = {}
with open(os.path.join(V21, "fact_order.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        orders[r["order_id"].strip()] = r
valid_orders = {o for o, r in orders.items() if r["deliver_status"].strip() != "已取消"}

agg = collections.defaultdict(lambda: {"amt": 0.0, "qty": 0.0, "lines": 0, "cust": set(), "orders": set()})
line_units = collections.defaultdict(set)
with open(os.path.join(V21, "fact_order_line.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        o = r["order_id"].strip()
        if o not in valid_orders:
            continue
        s = r["sku_id"].strip()
        a = agg[s]
        a["lines"] += 1
        try: a["amt"] += float(r["line_amt"] or 0)
        except ValueError: pass
        try: a["qty"] += float(r["qty"] or 0)
        except ValueError: pass
        a["orders"].add(o)
        a["cust"].add(orders[o]["cust_id"].strip())
        if r["unit"].strip():
            line_units[s].add(r["unit"].strip())

# ---------- 4. 与既有清单口径交叉核对 ----------
g_check = {r["sku_id"].strip(): r for r in g}
mismatch = []
for s in g_ids:
    a = agg[s]
    rr = g_check[s]
    try:
        amt = float(rr["行金额"] or 0); qty = float(rr["销量"] or 0)
        lines = int(rr["订单行次"] or 0); cust = int(rr["成交客户数"] or 0)
    except ValueError:
        continue
    if abs(a["amt"] - amt) > 0.01 or abs(a["qty"] - qty) > 0.01 or a["lines"] != lines or len(a["cust"]) != cust:
        mismatch.append((s, (amt, qty, lines, cust), (a["amt"], a["qty"], a["lines"], len(a["cust"]))))

combo_check = {r["sku_id"].strip(): r for r in combo}
for s in combo_ids:
    a = agg[s]; rr = combo_check[s]
    if a["lines"] != int(rr["有效行次"] or 0) or len(a["orders"]) != int(rr["涉及订单数"] or 0) or len(a["cust"]) != int(rr["关联客户数"] or 0):
        mismatch.append((s, "combo", (a["lines"], len(a["orders"]), len(a["cust"]))))

# ---------- 5. 组装 supply_capability ----------
HEADERS = ["SKU编号","商品名称","规格","型号","品牌","品类","计量单位","供应商编号","供应商名称",
    "供货渠道","库存状态","库存数量","库存更新时间","授权状态","授权证据","资质状态","资质证据",
    "履约状态","履约证据","交付周期","售后条件","成本来源","价格状态","价格有效期","核验状态",
    "核验人员","核验日期","风险","备注"]

def pick_unit(d, s):
    u = d["unit"].strip()
    if u: return u, "dim_sku"
    lu = sorted(line_units.get(s, set()))
    if lu: return "/".join(lu), "fact_order_line"
    return "", "缺失"

rows = []
anomaly = collections.Counter()
for s in union:
    d = dim[s]
    a = agg.get(s, {"amt": 0.0, "qty": 0.0, "lines": 0, "cust": set(), "orders": set()})
    unit, unit_src = pick_unit(d, s)
    if not unit:
        anomaly["无单位"] += 1
    if not d["spec"].strip(): anomaly["无规格"] += 1
    if d["brand"].strip() in ("", "未披露"): anomaly["品牌未披露"] += 1
    if d["cat_name"].strip() == "其他不匹配": anomaly["品类未分类"] += 1
    if not d["supply_price"].strip() and not d["price_ceiling"].strip(): anomaly["价格空态"] += 1
    if not d["spec"].strip(): anomaly["无型号"] += 1  # 主数据无独立型号字段
    is_placeholder = s.endswith("-None") or (not d["sku_code_jd"].strip() and not d["sku_code_jw"].strip())
    if s.endswith("-None"): anomaly["占位编号"] += 1

    unit_val = unit if unit else "待核验（dim_sku 与明细均缺单位）"
    if unit and unit_src == "fact_order_line":
        unit_note = "单位取自明细行（dim_sku.unit 空），待单位主数据核验"
    elif unit:
        unit_note = "单位取自 dim_sku"
    else:
        unit_note = "单位缺失"

    risk_parts = [
        "缺库存证据：无可售库存/批次数量及库存更新时间来源",
        "缺渠道/供应商证据：厂直/经销/代发归属与供应商编号、名称无授权记录",
        "缺授权证据：品牌/品类授权书及有效期未取得",
        "缺资质证据：检测报告/认证等按品类要求的资质未取得",
        "缺履约证据：交付周期、MOQ、可发区域无证据，不承诺交期",
        "缺价格/成本证据：supply_price/price_ceiling 空，成本未授权，本轮不算毛利",
    ]
    risk_parts.append("主数据空态：规格空；品牌未披露；品类未分类（其他不匹配）；" + unit_note)
    if is_placeholder:
        risk_parts.append("SKU 编号为底座占位（原始编码缺失），商品主体标识待核验，不得作为稳定主键对外引用")
    risk = "；".join(risk_parts)

    code_jd = d["sku_code_jd"].strip(); code_jw = d["sku_code_jw"].strip()
    codes = []
    if code_jd: codes.append("京东编码 " + code_jd)
    if code_jw: codes.append("军网编码 " + code_jw)
    code_part = ("；" + "；".join(codes)) if codes else ""
    note = (
        f"背景指标（有效口径：deliver_status≠已取消）：行金额 {a['amt']:.2f} 元；销量 {a['qty']:.0f}；"
        f"订单行次 {a['lines']}；成交客户数 {len(a['cust'])}；涉及订单 {len(a['orders'])}。"
        f"渠道归属：{d['channel_scope'].strip()}；来源批次：{'、'.join(sources[s])}；"
        f"dim_sku 状态：{d['sku_status'].strip()}{code_part}。"
        "历史成交不代表当前可供货；核验通过前不出报价、不做供货/交期承诺。"
    )

    row = {
        "SKU编号": s,
        "商品名称": d["sku_name"].strip(),
        "规格": "待核验（dim_sku.spec 空，规格以商品名称口径暂记）",
        "型号": "待核验（主数据无独立型号字段）",
        "品牌": "未披露（dim_sku.brand=未披露，待核验；名称文字暂读不作授权依据）",
        "品类": "其他不匹配（品类主数据未建，待映射复核）",
        "计量单位": unit_val,
        "供应商编号": "待核验（无供货系统授权）",
        "供应商名称": "待核验（无供货系统授权）",
        "供货渠道": "待核验（厂直/经销/代发及供应商归属无证据）",
        "库存状态": "待核验",
        "库存数量": "",
        "库存更新时间": "",
        "授权状态": "待核验",
        "授权证据": "无授权证据（品牌/品类授权书未取得访问授权）",
        "资质状态": "待核验",
        "资质证据": "无授权证据（检测报告/认证档案未取得）",
        "履约状态": "待核验",
        "履约证据": "无授权证据（履约记录/承诺档案未取得）",
        "交付周期": "待核验（无履约证据，不填交期天数）",
        "售后条件": "待核验（无售后政策/退换货/质保证据）",
        "成本来源": "",
        "价格状态": "待核验（supply_price/price_ceiling 空，价格依据待授权后补录；本轮不算毛利）",
        "价格有效期": "",
        "核验状态": "待核验",
        "核验人员": "待核验（建库登记：04杨炒蛋·订单交付专员；协作 05杨炒锅·数据台账专员、03杨炒饼·销售策略师）",
        "核验日期": BASE_DATE + "（建库基准日，非核验完成日）",
        "风险": risk,
        "备注": note,
    }
    rows.append(row)

with open(os.path.join(OUT, "supply_capability.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HEADERS)
    w.writeheader()
    w.writerows(rows)

# ---------- 6. H 证据索引 ----------
H_HEADERS = ["证据编号","SKU编号","证据类型","证据描述","来源系统/档案","获取时间","核验状态","风险","备注"]
hrows = []
for i, s in enumerate(union, start=1):
    desc = ("待补六类供货证据：①库存：实时可售库存/批次数量及更新时间；②渠道：厂直/经销/代发及供应商归属；"
            "③授权：品牌/品类授权书及有效期；④资质：检测报告/认证等按品类要求的资质；⑤履约：交付周期/MOQ/可发区域；"
            "⑥价格：供货价/限价/成本来源与有效期。")
    hrows.append({
        "证据编号": f"EV-V25-{i:04d}",
        "SKU编号": s,
        "证据类型": "待补（库存/渠道/授权/资质/履约/价格）",
        "证据描述": desc,
        "来源系统/档案": "占位：待接入供货系统/供应商档案/品牌授权档案/资质档案/履约档案/价格档案；现有可回溯底座：dim_sku.csv、fact_order.csv、fact_order_line.csv（V2.1，只读）",
        "获取时间": "",
        "核验状态": "待核验",
        "风险": "六类证据均缺，未核实前不认定可供货，不承诺库存数量、交期、可发区域与价格；无证据≠不可供货。",
        "备注": f"关联来源批次：{'、'.join(sources[s])}；主表见 supply_capability.csv",
    })

with open(os.path.join(OUT, "H_供应商及供货证据索引.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=H_HEADERS)
    w.writeheader()
    w.writerows(hrows)

# ---------- 7. 自检统计 ----------
recon = {
    "base_date": BASE_DATE,
    "source_counts": {"V2.2_G池": len(g_ids), "V2.3_组合": len(combo_ids), "V2.3_F清单": len(f23_ids), "V2.4_E核验": len(e24_ids)},
    "overlap": {"G∩组合": len(set(g_ids)&set(combo_ids)), "G∩E24": len(set(g_ids)&set(e24_ids)), "组合∩E24": len(set(combo_ids)&set(e24_ids))},
    "union": len(union),
    "dim_hit": sum(1 for s in union if s in dim),
    "valid_orders": len(valid_orders),
    "status_dist": {"可供货": 0, "待核验": len(union), "暂不可供": 0, "已阻断": 0},
    "anomaly": dict(anomaly),
    "cross_check_mismatch": mismatch,
    "channel": dict(collections.Counter(dim[s]["channel_scope"].strip() for s in union)),
    "evidence_rows": len(hrows),
}
with open(os.path.join(V25, r"08_证据索引\wp3_supply_recon.json"), "w", encoding="utf-8") as f:
    json.dump(recon, f, ensure_ascii=False, indent=1)

print(json.dumps(recon, ensure_ascii=False, indent=1))
