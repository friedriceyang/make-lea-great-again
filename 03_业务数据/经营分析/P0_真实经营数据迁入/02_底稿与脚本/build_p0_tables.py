# -*- coding: utf-8 -*-
"""
P0 真实经营数据迁入 —— 表生成脚本（05杨炒锅·数据台账专员口径，06杨炒勺统筹）
基准日 2026-11-28（周六，UTC+8）；基线冻结目录只读，迁入版本另存。
输入：既有本地手工台账（S6，唯一已授权来源）；S1/S2/S3/S5 未授权，实绩表本轮空表。
输出：01_迁入数据表\ 下 10 张基线表 CSV（UTF-8 BOM）；D 映射表；异常种子清单。
"""
import csv, os, re, sys, datetime, json
import openpyxl

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
SCHEMA = os.path.join(BASE, r"G_数据字段及数据结构设计\中间稿\schema_def.py")
sys.path.insert(0, os.path.dirname(SCHEMA))
import schema_def  # noqa

P0 = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入"
DIR_TBL = os.path.join(P0, "01_迁入数据表")
DIR_SCR = os.path.join(P0, "02_底稿与脚本")
DIR_EVI = os.path.join(P0, "03_证据索引")
LEDGER = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx"
T01 = r"D:\makeleagreatagain\03_业务数据\商机档案\商机台账_广东_20261127.xlsx"
TS = "2026-11-28 00:00:00"
TODAY = "2026-11-28"

os.makedirs(DIR_TBL, exist_ok=True)
os.makedirs(DIR_SCR, exist_ok=True)
os.makedirs(DIR_EVI, exist_ok=True)

# ---------- 工具 ----------
def clean(v):
    if v is None:
        return ""
    s = str(v).strip()
    return "" if s.lower() == "none" else s

def write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        for r in rows:
            w.writerow([clean(r.get(h, "")) for h in headers])

def parse_num(s):
    if s is None:
        return None
    s = str(s).replace(",", "").strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None

def parse_budget(text):
    """返回 (amt_value 元 or '', amt_unit 备查, 解析状态)。不可解析留空。"""
    t = clean(text)
    if not t or t in ("待核实", "未披露"):
        return "", "", "unparseable"
    if t.startswith("待核实") or t.startswith("未披露"):
        return "", "", "unparseable"
    # 限价/单价口径（元/台、元/条等）不是总预算，禁止解析入 budget_amt
    if "限价" in t or "单价" in t or "元/台" in t or "元/条" in t or "元/件" in t:
        return "", "", "unparseable"
    # 括号内元值优先
    m = re.search(r"[（(][^）)]*?([\d,]+\.\d+|[\d,]+)\s*元", t)
    if m:
        v = parse_num(m.group(1))
        if v is not None:
            return f"{v:.2f}", "元", "ok"
    # 万元
    m = re.search(r"([\d,]+\.\d+|[\d,]+)\s*万元", t)
    if m:
        v = parse_num(m.group(1))
        if v is not None:
            return f"{v*10000:.2f}", "万元", "ok"
    # 裸元
    m = re.search(r"([\d,]+\.\d+|[\d,]+)\s*元", t)
    if m:
        v = parse_num(m.group(1))
        if v is not None:
            return f"{v:.2f}", "元", "ok"
    return "", "", "unparseable"

def norm_evidence(text):
    t = clean(text)
    if t.startswith("A") or "事实·A" in t:
        return "A"
    if t.startswith("B") or "事实·B" in t:
        return "B"
    return "待核实"

def channel_map(raw, url):
    t = clean(raw) + " " + clean(url)
    if any(k in t for k in ["ebnew", "必联网"]):
        return "ENT", "必联网为企业招投标信息平台，渠道归类待 05 复核"
    if any(k in t for k in ["高校", "hust.edu"]):
        return "DIRECT", "高校自采平台，渠道枚举无 EDU，暂归 DIRECT 待复核"
    if any(k in t for k in ["政府采购", "政采云", "政采商城", "公共资源交易", "zfcg", "ccgp", "ggzy", "mall-view", "商城", "gov.cn", "吉林省政府"]):
        return "GOV", ""
    return "待核实", "来源平台无法判定渠道枚举，待映射"

METHOD_ENUM = {"公开招标", "邀请招标", "竞争性磋商", "协议比价（框采）", "框架协议征集",
               "二次竞价", "网上商城反拍", "待核实"}
def method_map(raw):
    t = clean(raw)
    if t in METHOD_ENUM:
        return t, ""
    if "二次竞价" in t:
        return "二次竞价", "原文「%s」归并到枚举「二次竞价」，留痕待复核" % t
    return t, "采购方式不在基线枚举内，原文留痕待映射（QC-VAL-18）"

ROLE_PREFIX = ["00杨炒饭", "01杨炒面", "02杨炒粉", "03杨炒饼", "04杨炒蛋", "05杨炒锅", "06杨炒勺"]
def role_map(raw):
    t = clean(raw)
    hits = [r for r in ROLE_PREFIX if r in t]
    if hits:
        return "、".join(dict.fromkeys(hits)), ""
    return t, "责任岗位不在七岗枚举内，原文留痕待映射（QC-VAL-12）"

def parse_date(text):
    t = clean(text)
    m = re.search(r"(20\d{2})[-/年](\d{1,2})[-/月](\d{1,2})", t)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return "待核实"

# ---------- 读源台账 ----------
wb = openpyxl.load_workbook(LEDGER, data_only=True)
def sheet_rows(name):
    ws = wb[name]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [clean(x) for x in rows[0]]
    return [dict(zip(hdr, r)) for r in rows[1:] if any(x not in (None, "") for x in r)]

opp_src = sheet_rows("商机主台账")
cust_src = sheet_rows("客户主档案")
task_src = sheet_rows("跟进任务台账")
dq_src = sheet_rows("数据质量与风险台账")
hist_src = sheet_rows("历史采购明细表")
idx_src = sheet_rows("商机关联索引")

# ---------- 建表 ----------
tables = {t["table_name"]: {f[0]: f for f in t["fields"]} for t in schema_def.TABLES}
rows_out = {name: [] for name in tables}
anomalies = []  # 种子异常：dict
mapping_rows = []  # D 映射

def add_mapping(src_file, src_field, tgt_table, tgt_field, status, reason=""):
    mapping_rows.append({
        "源文件": src_file, "源字段": src_field, "基线表": tgt_table,
        "基线字段": tgt_field, "映射状态": status, "待映射原因": reason})

# ===== 1. dim_customer =====
for r in cust_src:
    cid = clean(r["客户编号"])
    name_raw = clean(r["客户单位名称"])
    m = re.match(r"^([^（(]+)", name_raw)
    cname = m.group(1).strip() if m else name_raw
    short = ""
    ms = re.search(r"简称[：:]([^；;）)]+)", name_raw)
    if ms:
        short = ms.group(1).strip()
    else:
        mo = re.search(r"写作[“\"]([^”\"]+)[”\"]", name_raw)
        if mo:
            short = mo.group(1).strip()
        else:
            mo = re.search(r"旧称[：:]([^；;）)]+)", name_raw)
            if mo:
                short = mo.group(1).strip()
    utype = clean(r["单位类型"])
    if "国务院组成部门" in utype:
        ctype = "国务院组成部门"
    elif "公安派出机构" in utype:
        ctype = "公安派出机构"
    else:
        ctype = "其他"
    region = clean(r["所属地区"])
    prov = city = ""
    mp = re.match(r"^([^省市区]+[省市区])?([^市]+市)?", region)
    if "北京" in region:
        prov, city = "中央", "北京"
    elif "浙江" in region:
        prov, city = "浙江", "宁波"
    else:
        prov = region
    tier_tags = clean(r["主要采购品类"]).split("；")[0]
    ev = norm_evidence(utype) if ("事实" in utype) else "A"
    row = {
        "cust_id": cid, "cust_name": cname, "cust_short_name": short,
        "cust_type": ctype, "province": prov, "city": city,
        "parent_cust_id": "", "merge_flag": "N", "owner_sales_id": "",
        "first_deal_date": "", "last_deal_date": "", "avg_interval_days": "",
        "cat_cnt": "", "m_score": "", "f_score": "", "r_score": "", "cfr_score": "",
        "cust_tier": "", "tier_tags": tier_tags, "cust_status": "有效",
        "credit_days": "", "data_source": "既有客户档案", "evidence_level": ev,
        "updated_at": TS,
    }
    rows_out["dim_customer"].append(row)
    add_mapping("客户主档案", "客户编号", "dim_customer", "cust_id", "已映射")
    add_mapping("客户主档案", "客户单位名称", "dim_customer", "cust_name/cust_short_name", "已映射")
    add_mapping("客户主档案", "单位类型", "dim_customer", "cust_type", "已映射")
    add_mapping("客户主档案", "所属地区", "dim_customer", "province/city", "已映射")
    add_mapping("客户主档案", "主要采购品类", "dim_customer", "tier_tags", "已映射")
    add_mapping("客户主档案", "历史公开采购记录", "fact_hist_purchase", "（摘要引用，明细入历史表）", "已映射")
    add_mapping("客户主档案", "采购频率特征", "dim_customer", "（素材留档，avg_interval_days 待订单/历史计算）", "待映射", "间隔天数需 ≥2 条可解析记录，样本不足记空")
    add_mapping("客户主档案", "客户价值等级", "dim_customer", "cust_tier", "待映射", "上游旧文本「中价值（偏上/偏下）」与基线 A/B/C/D 分层过渡期双标注，待 06 按 KPI-CUST-07~11 复算覆盖")
    add_mapping("客户主档案", "价值评级依据", "dim_customer", "（证据备注，无对应基线字段）", "待映射", "基线无备注字段，原文留档于客户研究底稿路径")
    add_mapping("客户主档案", "当前关联商机", "fact_opportunity", "cust_id 反向关联", "已映射")
    add_mapping("客户主档案", "客户研究成果路径", "（证据路径）", "（不落业务数值字段）", "已映射")
    add_mapping("客户主档案", "覆盖能力待核实项", "dim_customer", "risk 类备注（无对应基线字段）", "待映射", "待核实项留档，未核验不转结论")
    add_mapping("客户主档案", "最后更新时间", "dim_customer", "updated_at", "已映射")

# ===== 6. fact_opportunity =====
OPP_CUST = {"OP-20261127-001": "CUST-001", "OP-20261127-002": "CUST-002"}
for r in opp_src:
    oid = clean(r["商机编号"])
    budget_raw = clean(r["预算"])
    bval, bunit, bstatus = parse_budget(budget_raw)
    ch, ch_note = channel_map(clean(r["来源渠道"]), clean(r["来源链接"]))
    pm, pm_note = method_map(clean(r["采购方式"]))
    role, role_note = role_map(clean(r["当前负责人"]))
    status = clean(r["商机状态"])
    stage = "有效商机" if status.startswith("有效") else "线索"
    proj = clean(r["项目编号"])
    if proj in ("未披露", ""):
        proj = ""
    agency = clean(r["代理机构"])
    if agency in ("未披露", "不适用（商城反拍）", ""):
        agency = ""
    row = {
        "opp_id": oid, "opp_name": clean(r["商机名称"]),
        "cust_id": OPP_CUST.get(oid, ""), "cust_name_raw": clean(r["采购单位"]),
        "region": clean(r["采购地区"]), "source_channel": ch, "source_url": clean(r["来源链接"]),
        "notice_date": parse_date(clean(r["公告日期"])), "deadline": clean(r["截止时间"]),
        "budget_amt": bval, "cat_id": "", "opp_grade": clean(r["商机等级"]),
        "opp_status": status, "purchase_method": pm, "stage": stage,
        "stage_enter_date": "", "last_advance_date": "", "owner_role": role,
        "next_action": clean(r["下一步行动"]), "action_deadline": clean(r["行动期限"]),
        "risk_desc": clean(r["风险"]), "verify_status": clean(r["信息核验状态"]),
        "evidence_level": norm_evidence(clean(r["证据等级"])),
        "project_no": proj, "agency_name": agency, "updated_at": TS,
    }
    rows_out["fact_opportunity"].append(row)
    if bstatus == "unparseable":
        anomalies.append({"表": "fact_opportunity", "字段": "budget_amt", "规则ID": "QC-VAL-13",
            "问题类型": "缺失字段", "严重级别": "一般", "样例": oid,
            "描述": "预算文本不可解析：%s" % budget_raw, "建议": "补录公告详情后回填；未披露/待核实不得填 0", "责任岗位": "01杨炒面"})
    if ch_note:
        anomalies.append({"表": "fact_opportunity", "字段": "source_channel", "规则ID": "QC-VAL-01",
            "问题类型": "口径混用", "严重级别": "提示", "样例": oid, "描述": ch_note,
            "建议": "05杨炒锅复核渠道枚举归并", "责任岗位": "05杨炒锅"})
    if pm_note:
        anomalies.append({"表": "fact_opportunity", "字段": "purchase_method", "规则ID": "QC-VAL-18",
            "问题类型": "口径混用", "严重级别": "一般", "样例": oid, "描述": pm_note,
            "建议": "枚举扩充或人工归并后回填；原文已留痕", "责任岗位": "05杨炒锅"})
    if role_note:
        anomalies.append({"表": "fact_opportunity", "字段": "owner_role", "规则ID": "QC-VAL-12",
            "问题类型": "缺失字段", "严重级别": "提示", "样例": oid, "描述": role_note,
            "建议": "00杨炒饭派单后回填责任岗位", "责任岗位": "00杨炒饭"})
    if not row["cust_id"]:
        anomalies.append({"表": "fact_opportunity", "字段": "cust_id", "规则ID": "QC-CON-04",
            "问题类型": "关联悬空", "严重级别": "提示", "样例": oid,
            "描述": "未建档线索，cust_id 留空，禁止凭名称相似度伪造关联", "建议": "02杨炒粉归并核验后回填", "责任岗位": "02杨炒粉"})

for src_f, tgt in [("商机编号", "opp_id"), ("商机名称", "opp_name"), ("采购单位", "cust_name_raw"),
    ("采购地区", "region"), ("来源渠道", "source_channel"), ("来源链接", "source_url"),
    ("公告日期", "notice_date"), ("截止时间", "deadline"), ("预算", "budget_amt"),
    ("商机等级", "opp_grade"), ("商机状态", "opp_status"), ("采购方式", "purchase_method"),
    ("当前负责人", "owner_role"), ("下一步行动", "next_action"), ("行动期限", "action_deadline"),
    ("风险", "risk_desc"), ("信息核验状态", "verify_status"), ("证据等级", "evidence_level"),
    ("项目编号", "project_no"), ("代理机构", "agency_name"), ("最后更新时间", "updated_at")]:
    add_mapping("商机主台账", src_f, "fact_opportunity", tgt, "已映射")
add_mapping("商机主台账", "采购品类", "fact_opportunity", "cat_id/cat 文本", "待映射", "品类主数据 dim_category 待接入；品类原文留 ODS 底稿")
add_mapping("商机主台账", "关键资格条件", "fact_opportunity", "（无对应基线字段）", "待映射", "资格条件素材留档，待标书研判阶段引用")
add_mapping("商机主台账", "数量/标包", "fact_opportunity", "（无对应基线字段）", "待映射", "数量/标包素材留档；成交后入 fact_order_line.qty")
add_mapping("商机主台账", "公告公开联系方式", "（隐私字段，不入库）", "—", "不入库", "仅公告公开电话/经办人，私人联系方式禁止入库")
add_mapping("商机主台账", "上游来源文件路径", "（证据路径）", "—", "已映射")

# ===== 7. fact_follow_task =====
for i, r in enumerate(task_src, 1):
    role, role_note = role_map(clean(r["任务责任岗位"]))
    status = clean(r["执行状态"])
    closed = TS if status == "已完成" else ""
    row = {
        "task_id": clean(r["任务编号"]), "opp_id": clean(r["关联商机编号"]),
        "cust_id": clean(r["关联客户编号"]), "task_content": clean(r["任务内容"]),
        "owner_role": role, "task_priority": clean(r["任务优先级"]),
        "due_date": clean(r["截止日期"]), "exec_status": status,
        "task_result": clean(r["任务成果"]), "fail_reason": clean(r["未完成原因"]),
        "created_at": TS, "closed_at": closed,
    }
    rows_out["fact_follow_task"].append(row)
    if role_note:
        anomalies.append({"表": "fact_follow_task", "字段": "owner_role", "规则ID": "QC-VAL-12",
            "问题类型": "缺失字段", "严重级别": "提示", "样例": row["task_id"], "描述": role_note,
            "建议": "岗位归并后回填", "责任岗位": "00杨炒饭"})
for src_f, tgt in [("任务编号", "task_id"), ("关联商机编号", "opp_id"), ("关联客户编号", "cust_id"),
    ("任务内容", "task_content"), ("任务责任岗位", "owner_role"), ("任务优先级", "task_priority"),
    ("截止日期", "due_date"), ("执行状态", "exec_status"), ("任务成果", "task_result"),
    ("未完成原因", "fail_reason")]:
    add_mapping("跟进任务台账", src_f, "fact_follow_task", tgt, "已映射")

# ===== 10. fact_hist_purchase =====
def hist_kind(text):
    tags = []
    t = clean(text)
    deal_disclosed = ("成交金额" in t or "成交总价" in t) and not any(
        k in t for k in ["未披露", "未检索", "待定", "下浮率", "单价"])
    if "预算" in t:
        tags.append("BUDGET")
    if deal_disclosed:
        tags.append("DEAL")
    if "框架单价" in t or "单价口径" in t or "单价总计" in t:
        tags.append("FRAME_UNIT")
    if "下浮率" in t:
        tags.append("DISCOUNT")
    return "、".join(dict.fromkeys(tags)) if tags else "BUDGET"

def norm_sup(s):
    s = clean(s)
    if not s or any(k in s for k in ["未披露", "未检索", "待定", "未完整摘录", "详见公告"]):
        return "未披露"
    return s

for i, r in enumerate(hist_src, 1):
    kind_raw = clean(r["金额口径（预算/成交/框架单价/下浮率分列）"])
    amt_text = clean(r["金额数值与单位"])
    tags = hist_kind(kind_raw)
    # 金额取值：优先成交总价（披露），否则预算；框架单价/下浮率总额未披露记空
    val, unit, st = "", "", "unparseable"
    deal_disc = "DEAL" in tags
    if deal_disc:
        m = re.search(r"([\d,]+\.\d+|[\d,]+)\s*万元", amt_text)
        if m:
            v = parse_num(m.group(1)); val, unit, st = f"{v*10000:.2f}", "万元", "ok"
        else:
            m = re.search(r"([\d,]+\.\d+|[\d,]+)\s*元", amt_text)
            if m:
                v = parse_num(m.group(1)); val, unit, st = f"{v:.2f}", "元", "ok"
    else:
        v, unit, st = parse_budget(amt_text)
        if st == "ok":
            val = v
    sup = norm_sup(clean(r["中标/成交供应商"]))
    raw_sup = clean(r["中标/成交供应商"])
    if "拟供应商" in raw_sup:
        anomalies.append({"表": "fact_hist_purchase", "字段": "supplier_name", "规则ID": "QC-VAL-12",
            "问题类型": "真实性风险", "严重级别": "提示", "样例": f"HIST-{i:03d}",
            "描述": "单一来源公示拟供应商，非成交结论，不得记为我方/中标方",
            "建议": "成交结果披露后回填；当前留档观察", "责任岗位": "02杨炒粉"})
    if "；" in clean(r["中标/成交供应商"]) or "/" in clean(r["中标/成交供应商"]):
        anomalies.append({"表": "fact_hist_purchase", "字段": "supplier_name/amt_value", "规则ID": "QC-VAL-13",
            "问题类型": "口径混用", "严重级别": "提示", "样例": f"HIST-{i:03d}",
            "描述": "多家分包/多供应商分列金额，amt_value 仅取首个可解析值，各行金额不相加",
            "建议": "补充分包明细后分行登记；当前值仅供参考", "责任岗位": "05杨炒锅"})
    row = {
        "hist_id": f"HIST-{i:03d}", "cust_id": clean(r["客户编号"]),
        "purchase_time_text": clean(r["采购时间"]), "purchase_cat": clean(r["采购品类"]),
        "project_name": clean(r["公开项目名称"]), "amt_kind_tag": tags,
        "amt_text": amt_text, "amt_value": val, "amt_unit": unit,
        "supplier_name": sup, "source_url": clean(r["来源链接"]),
        "evidence_level": norm_evidence(clean(r["证据等级"])),
        "belong_entity": clean(r["归属主体"]), "remark": clean(r["备注（在招互引/缺失说明）"]),
        "updated_at": TS,
    }
    rows_out["fact_hist_purchase"].append(row)
    if st == "unparseable":
        anomalies.append({"表": "fact_hist_purchase", "字段": "amt_value", "规则ID": "QC-VAL-13",
            "问题类型": "口径混用", "严重级别": "提示", "样例": row["hist_id"],
            "描述": "金额不可归一（框架单价/下浮率/未披露）：%s" % amt_text,
            "建议": "留空不汇总；框架单价/下浮率不得乘数量冒充合同额", "责任岗位": "05杨炒锅"})
for src_f, tgt in [("客户编号", "cust_id"), ("采购时间", "purchase_time_text"), ("采购品类", "purchase_cat"),
    ("公开项目名称", "project_name"), ("金额口径（预算/成交/框架单价/下浮率分列）", "amt_kind_tag"),
    ("金额数值与单位", "amt_text/amt_value/amt_unit"), ("中标/成交供应商", "supplier_name"),
    ("来源链接", "source_url"), ("证据等级", "evidence_level"), ("归属主体", "belong_entity"),
    ("备注（在招互引/缺失说明）", "remark")]:
    add_mapping("历史采购明细表", src_f, "fact_hist_purchase", tgt, "已映射")

# ===== 9. fact_data_quality（既有 18 行沿用） =====
ISS_TYPE_MAP = [
    ("关联悬空", "关联悬空"), ("口径混用", "口径混用"), ("真实性风险", "真实性风险"),
    ("缺失字段", "缺失字段"), ("重复风险", "重复风险"), ("截止时间异常", "截止时间异常"),
    ("编号唯一性", "重复风险"),
]
SEV_MAP = {"真实性风险": "严重", "重复风险": "一般", "关联悬空": "严重", "缺失字段": "一般",
           "截止时间异常": "严重", "口径混用": "一般"}
RULE_MAP = {"关联悬空": "QC-CON-04", "口径混用": "QC-VAL-16", "真实性风险": "QC-VAL-12",
            "缺失字段": "QC-CMP-16", "重复风险": "QC-UNI-02", "截止时间异常": "QC-TIM-02"}
def dq_table(obj):
    if "商机" in obj: return "fact_opportunity"
    if "客户" in obj: return "dim_customer"
    if "任务" in obj: return "fact_follow_task"
    if "历史" in obj: return "fact_hist_purchase"
    return "跨表"

for r in dq_src:
    iid = clean(r["数据问题编号"])
    obj = clean(r["对象"])
    itype_raw = clean(r["问题类型"])
    itype = next((v for k, v in ISS_TYPE_MAP if k in itype_raw), "口径混用")
    sev = SEV_MAP.get(itype, "一般")
    status = clean(r["处理状态"])
    closed = TS if status == "已闭环" else ""
    row = {
        "issue_id": iid, "table_name": dq_table(obj), "field_name": clean(r["缺失字段"]),
        "rule_id": RULE_MAP.get(itype, "QC-VAL-12"), "issue_type": itype, "severity": sev,
        "error_count": "1", "sample_desc": obj, "action_desc": clean(r["处理建议"]),
        "owner_role": "05杨炒锅", "issue_status": status, "detected_at": "2026-11-27 00:00:00",
        "closed_at": closed,
    }
    rows_out["fact_data_quality"].append(row)

# ===== 空表：fact_order / fact_order_line / dim_sku / fact_sales_perf / fact_alert =====
for name in ["fact_order", "fact_order_line", "dim_sku", "fact_sales_perf", "fact_alert"]:
    rows_out[name] = []

# ---------- 落盘 10 张表 ----------
counts = {}
for t in schema_def.TABLES:
    name = t["table_name"]
    headers = [f[0] for f in t["fields"]]
    path = os.path.join(DIR_TBL, name + ".csv")
    write_csv(path, headers, rows_out[name])
    counts[name] = len(rows_out[name])

# ---------- D 映射表 ----------
map_path = os.path.join(P0, "D_数据字段映射表.csv")
with open(map_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["源文件", "源字段", "基线表", "基线字段", "映射状态", "待映射原因"])
    w.writeheader()
    w.writerows(mapping_rows)

# ---------- 异常种子落盘（供 QC 脚本合并） ----------
seed_path = os.path.join(DIR_SCR, "anomaly_seed.json")
json.dump(anomalies, open(seed_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- T01 ODS 留档登记 ----------
wb_t01 = openpyxl.load_workbook(T01, data_only=True)
ws_t = wb_t01["商机台账"]
t01_n = sum(1 for _ in ws_t.iter_rows(min_row=2, values_only=True) if any(x not in (None, "") for x in _))
t01_note = {
    "file": T01, "rows": t01_n, "decision": "T01 为广东线索提取稿，无 OP 主键；按基线规则序号不进主键，暂留 ODS 层，不入 fact_opportunity；待 05 分配 opp_id 并完成与主台账 28 行对照后再迁入。",
    "known_diff": "T01 32 条 vs 主台账 28 条差 4 条（QC-CON-13，基线 §8.3 待裁决）；预算合计 1,323.22 万元 vs 复算 1,381.99 万元差 58.77 万元，未裁决前只登记不取舍。"
}
json.dump(t01_note, open(os.path.join(DIR_SCR, "t01_ods_note.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("TABLE COUNTS:", json.dumps(counts, ensure_ascii=False))
print("mapping rows:", len(mapping_rows), "| seed anomalies:", len(anomalies), "| T01 rows:", t01_n)
