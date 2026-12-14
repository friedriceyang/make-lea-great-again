# -*- coding: utf-8 -*-
"""10 主台账生成：A 主体主档。数字由原始 xlsx/ops.db 实时复算；公开核验字段按契约占位。
evidence/公开核验证据表.csv 为外部核验环节已留底的 C 级摘要，仅用于规范全称/证据等级/类型旁证，
公开核验状态/信用代码/登记状态三列仍按契约填「待外部核验」占位。"""
import sys, io, re, os
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx, load_db, RDC_IDS, OUT_DIR

product, summary, detail = load_xlsx()
customers, profile, orders, v37 = load_db()

summary = summary[summary["客户编码"].astype(str).str.startswith("B")].copy()
summary["交易金额(万)"] = pd.to_numeric(summary["交易金额(万)"], errors="coerce").fillna(0)
summary["订单笔数"] = pd.to_numeric(summary["订单笔数"], errors="coerce").fillna(0).astype(int)
detail["金额(元)"] = pd.to_numeric(detail["金额(元)"], errors="coerce").fillna(0)
detail["业务日期"] = pd.to_datetime(detail["业务日期"], errors="coerce")
v37["amount"] = pd.to_numeric(v37["amount"], errors="coerce").fillna(0)
v37["order_date"] = pd.to_datetime(v37["order_date"], errors="coerce")

# ---------- 公开核验证据表（C 级摘要，只读引用） ----------
ev_path = os.path.join(OUT_DIR, "evidence", "公开核验证据表.csv")
ev = pd.read_csv(ev_path, dtype=str).fillna("")
ev_by_name, ev_by_code = {}, {}
for _, r in ev.iterrows():
    nm = r["主体名称(台账现名)"].strip()
    if nm:
        ev_by_name[nm] = r
    if r["客户编码"].strip() and r["客户编码"].strip() != "台账未列客户编码":
        ev_by_code[r["客户编码"].strip()] = r

def match_ev(name, code):
    if code and code in ev_by_code:
        return ev_by_code[code]
    if name in ev_by_name:
        return ev_by_name[name]
    # 简称/全称互含匹配
    for k, r in ev_by_name.items():
        if k and (k in name or name in k):
            return r
    return None

# ---------- 聚合 ----------
det_g = detail.groupby("客户编码").agg(
    det_rows=("订单编号", "count"), det_amt=("金额(元)", "sum"),
    first_date=("业务日期", "min"), last_date=("业务日期", "max"))
v37_named = v37[v37["customer_name"].notna()]
v37_by_name = v37_named.groupby("customer_name").agg(
    v37_rows=("order_code", "count"), v37_amt=("amount", "sum"),
    v37_first=("order_date", "min"), v37_last=("order_date", "max"),
    v37_addr=("address", lambda s: next((str(x) for x in s if pd.notna(x) and str(x).strip()), "")))
v37_by_id = v37_named[v37_named["cust_id"].notna()].groupby("cust_id").agg(
    v37_id_rows=("order_code", "count"), v37_id_amt=("amount", "sum"))
prof = profile.set_index("cust_id")
cust = customers.set_index("cust_id")

PROV = ["黑龙江", "吉林", "辽宁", "内蒙古", "北京", "天津", "河北", "山西", "山东", "河南", "湖北", "湖南",
        "广东", "广西", "海南", "四川", "贵州", "云南", "陕西", "甘肃", "青海", "宁夏", "新疆", "西藏",
        "江苏", "浙江", "安徽", "福建", "江西", "上海", "重庆"]
def region_from_addr(addr):
    if not addr: return "未知", "未知"
    for p in PROV:
        if addr.startswith(p) or p in addr[:4]:
            city = re.search(rf"{p}(省)?([^市区州县]+[市区州县])", addr)
            return p, city.group(2) if city else "未知"
    return "未知", "未知"

TRADE_KW = ["商贸", "贸易", "百货", "经贸", "实业", "电子商务", "工贸", "纺织品", "用品", "批发", "零售", "销售"]
SERVICE_KW = ["旅行社", "供应链", "技术服务"]
HARD_TECH_KW = ["系统集成", "软件开发", "技术推广", "工程管理", "装备", "建筑", "新能源", "光电", "技术开发"]

def classify(name, code, ev_row, main_products):
    scope = str(ev_row["经营范围要点"]) if ev_row is not None else ""
    if code in RDC_IDS:
        return "我方内部结算主体", "内部编码段 B0027/B0037/B0021 + 名称含 RDC；公开渠道无同名独立工商登记（证据表 C 级检索记录）；订单为内部往来调拨【事实·内部台账+C】"
    if ("天章" in name) or ("乐活" in name):
        base = "字号含『天章/乐活』；证据表载股东链含珠海乐活公社/历史股东广东天章信息纸品等间接线索"
        return "我方关联公司", base + "；直接持股未经登记原文页核验，列疑似·待核验【推断·中；待工商股权穿透】"
    if any(k in name for k in SERVICE_KW):
        return "服务商·撮合方", "字号/经营范围指向旅行社/供应链/技术服务类【推断·中：依据字号+经营范围摘要】"
    # 证据表经营范围优先
    if ev_row is not None:
        if any(k in scope for k in ["批发", "零售", "销售", "百货", "贸易", "商贸", "工贸", "纺织品"]):
            return "经销商·贸易商", "公开摘要经营范围含批发/零售/销售类（C 级摘要，见证据表）；具转售分销特征【推断·中】"
        if any(k in scope for k in HARD_TECH_KW):
            return "无法判定", "公开摘要经营范围为技术集成/工程/装备类，无法区分集成商、贸易商或终端；缺工商登记原文与收货单位性质证据【待核验】"
    if any(k in name for k in TRADE_KW):
        return "经销商·贸易商", "字号后缀『%s』，采购品类以链路/办公耗材为主，具转售分销特征；无工商经营范围证据【推断·中：依据字号+品类】" % \
            next((k for k in TRADE_KW if k in name), "")
    return "无法判定", "字号为科技/信息/智能/建筑/装备等泛称，公开摘要亦未取得明确贸易/终端属性；缺工商经营范围、主营品类与收货单位性质证据【待核验：缺工商登记/经营范围字段】"

def suggest_full_name(name, ev_row):
    if ev_row is not None and ev_row["检索用全称"].strip() and ev_row["检索用全称"].strip() != "—（内部结算编码，非工商全称）":
        return ev_row["检索用全称"].strip() + "（全称经第三方摘要核对，登记原文页待复核）"
    s = name
    if "(" in s or ")" in s:
        s = s.replace("(", "（").replace(")", "）")
        return s + "（括号规范为全角，全称待工商核验）"
    if name == "武汉步步通商贸":
        return "武汉步步通商贸（证据表载为中创智信（武汉）曾用名线索，待工商核验）"
    return name + "（全称待工商核验）"

# ---------- 组装 ----------
rows_k2, rows_v37 = [], []
for _, r in summary.iterrows():
    code, name = r["客户编码"], r["客户名称"]
    d = det_g.loc[code] if code in det_g.index else None
    p = prof.loc[code] if code in prof.index else None
    c = cust.loc[code] if code in cust.index else None
    v = v37_by_id.loc[code] if code in v37_by_id.index else None
    ev_row = match_ev(name, code)
    typ, basis = classify(name, code, ev_row, str(c["main_products"]) if c is not None else "")
    prov = p["province"] if p is not None else "未知"
    city = p["city"] if p is not None else "未知"
    addr_feat = v37_by_name.loc[name, "v37_addr"] if name in v37_by_name.index else "xlsx 明细无地址字段"
    ev_level = "C（第三方工商摘要，见 evidence/公开核验证据表.csv）" if ev_row is not None else "D（字号/编码/品类推断；无工商原文）"
    verify = ev_row["核验结论"][:60] if ev_row is not None else "待核（主体未核验）"
    rows_k2.append({
        "客户编码": code, "现名称": name, "规范全称建议": suggest_full_name(name, ev_row),
        "主体类型": typ, "类型判定依据": basis,
        "关联订单笔数": int(r["订单笔数"]), "金额(万元)": round(float(r["交易金额(万)"]), 2),
        "首交易日期": d["first_date"].strftime("%Y-%m-%d") if d is not None and pd.notna(d["first_date"]) else "",
        "末交易日期": d["last_date"].strftime("%Y-%m-%d") if d is not None and pd.notna(d["last_date"]) else "",
        "行政区域": f"{prov}·{city}", "收货地址特征": str(addr_feat)[:80],
        "证据等级": ev_level, "核验状态": verify, "来源口径": "K2 xlsx汇总/K3 customers",
    })

k2_names = set(summary["客户名称"])
for name, r in v37_by_name.iterrows():
    if name in k2_names:
        continue
    ev_row = match_ev(name, "")
    typ, basis = classify(name, "", ev_row, "")
    prov, city = region_from_addr(r["v37_addr"])
    ev_level = "C（第三方工商摘要，见 evidence/公开核验证据表.csv）" if ev_row is not None else "D（字号/地址推断；无工商原文）"
    verify = ev_row["核验结论"][:60] if ev_row is not None else "待核（主体未核验）"
    rows_v37.append({
        "客户编码": "", "现名称": name, "规范全称建议": suggest_full_name(name, ev_row),
        "主体类型": typ, "类型判定依据": basis + "；该主体在 v37_orders 未挂 cust_id【事实·v37】",
        "关联订单笔数": int(r["v37_rows"]), "金额(万元)": round(r["v37_amt"] / 10000, 2),
        "首交易日期": r["v37_first"].strftime("%Y-%m-%d") if pd.notna(r["v37_first"]) else "",
        "末交易日期": r["v37_last"].strftime("%Y-%m-%d") if pd.notna(r["v37_last"]) else "",
        "行政区域": f"{prov}·{city}（由地址推断）", "收货地址特征": str(r["v37_addr"])[:80],
        "证据等级": ev_level, "核验状态": verify, "来源口径": "K5 v37独有（无cust_id）",
    })

# 编号：K2 按 xlsx 金额降序；v37-only 续编
rows_k2.sort(key=lambda x: (-x["金额(万元)"], x["客户编码"], x["现名称"]))
rows_v37.sort(key=lambda x: (-x["金额(万元)"], x["现名称"]))
ent = pd.DataFrame(rows_k2 + rows_v37).reset_index(drop=True)
ent.insert(0, "主体编号", [f"S-{i+1:03d}" for i in range(len(ent))])

A = pd.DataFrame({
    "主体编号": ent["主体编号"], "客户编码": ent["客户编码"], "现名称": ent["现名称"],
    "规范全称建议": ent["规范全称建议"], "主体类型": ent["主体类型"], "类型判定依据": ent["类型判定依据"],
    "关联订单笔数": ent["关联订单笔数"], "金额(万元)": ent["金额(万元)"],
    "首交易日期": ent["首交易日期"], "末交易日期": ent["末交易日期"],
    "行政区域": ent["行政区域"], "收货地址特征": ent["收货地址特征"],
    "公开核验状态": "待外部核验", "统一社会信用代码": "待外部核验", "登记状态": "待外部核验",
    "证据等级": ent["证据等级"], "核验状态": ent["核验状态"],
    "待核验事项": ent.apply(lambda x: "工商全称/统一社会信用代码/登记状态/经营范围原文；" +
        ("股权关联关系（天章/乐活同源待穿透）；" if ("天章" in x["现名称"] or "乐活" in x["现名称"]) else "") +
        "收货单位性质", axis=1),
    "建议动作": ent["主体类型"].map({
        "我方内部结算主体": "不计入对外经营客户池；仅作内部往来跟踪",
        "我方关联公司": "内部先核股权与关联关系，核验前不列入外部客户开发名单",
        "终端采购单位": "外部核验通过后按终端单位建档",
        "经销商·贸易商": "外部核验主体资质后按贸易商分层跟进",
        "服务商·撮合方": "外部核验经营范围后按服务方建档",
        "无法判定": "补工商登记/经营范围证据后再定类型，暂不投入开发动作",
    }),
})

A.to_csv(os.path.join(OUT_DIR, "A_主体主档核查台账.csv"), index=False, encoding="utf-8-sig")
A.to_excel(os.path.join(OUT_DIR, "A_主体主档核查台账.xlsx"), index=False)
ent.to_pickle(os.path.join(OUT_DIR, "evidence", "_ent.pkl"))
ent.to_csv(os.path.join(OUT_DIR, "evidence", "_unified_entities.csv"), index=False, encoding="utf-8-sig")

print("A 表主体数:", len(A), " 类型分布:", A["主体类型"].value_counts().to_dict())
print("可判定率(非无法判定):", round((A["主体类型"] != "无法判定").mean() * 100, 1), "%")
print("K2 户:", len(rows_k2), " v37-only:", len(rows_v37))
